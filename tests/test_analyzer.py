import json

from src.analyzer.portfolio import analyze_portfolio, _average_risk, _diversity_score
from src.analyzer.concentration import analyze_concentration
from src.analyzer.overlap import detect_overlaps


SAMPLE_NORMALIZED = {
    "portfolio": {
        "total_invested": 23000.0,
        "funds": [
            {"isin": "IE00B5456744", "name": "Vanguard FTSE All-World", "amount": 10000, "weight_pct": 43.48},
            {"isin": "LU0996178371", "name": "Amundi S&P 500 ESG", "amount": 8000, "weight_pct": 34.78},
            {"isin": "IE00BJN4RG66", "name": "iShares Global Corp Bond", "amount": 5000, "weight_pct": 21.74},
        ],
    }
}

SAMPLE_ENRICHED = [
    {"isin": "IE00B5456744", "name": "Vanguard FTSE All-World", "amount": 10000, "weight_pct": 43.48,
     "category": "Renta Variable Global", "risk_level": 5, "ter": 0.22, "management_company": "Vanguard",
     "geography": ["Global"], "asset_allocation": {"equity_pct": 99.0, "fixed_income_pct": 0.0, "other_pct": 1.0}},
    {"isin": "LU0996178371", "name": "Amundi S&P 500 ESG", "amount": 8000, "weight_pct": 34.78,
     "category": "Renta Variable", "risk_level": 4, "ter": 0.10, "management_company": "Amundi",
     "geography": ["EE.UU."], "asset_allocation": {"equity_pct": 100.0, "fixed_income_pct": 0.0, "other_pct": 0.0}},
    {"isin": "IE00BJN4RG66", "name": "iShares Global Corp Bond", "amount": 5000, "weight_pct": 21.74,
     "category": "Renta Fija Global", "risk_level": 3, "ter": 0.20, "management_company": "BlackRock",
     "geography": ["Global"], "asset_allocation": {"equity_pct": 0.0, "fixed_income_pct": 98.0, "other_pct": 2.0}},
]


class TestAnalyzePortfolio:

    def test_analyze_basic(self):
        result = analyze_portfolio(SAMPLE_NORMALIZED, SAMPLE_ENRICHED)
        assert result["fund_count"] == 3
        assert result["total_invested"] == 23000.0
        assert result["average_risk"] > 0
        assert result["diversity_score"] > 0

    def test_asset_distribution(self):
        result = analyze_portfolio(SAMPLE_NORMALIZED, SAMPLE_ENRICHED)
        dist = result["asset_distribution"]
        categories = {d["category"] for d in dist}
        assert "Renta Variable Global" in categories
        assert "Renta Variable" in categories
        assert "Renta Fija Global" in categories

    def test_avg_risk_calculation(self):
        funds = [
            {"risk_level": 5}, {"risk_level": 4}, {"risk_level": 3},
        ]
        avg = _average_risk(funds)
        assert avg == 4.0

    def test_diversity_score(self):
        funds = [
            {"category": "RV", "management_company": "Vanguard"},
            {"category": "RF", "management_company": "BlackRock"},
        ]
        score = _diversity_score(funds)
        assert score > 0


class TestConcentration:

    def test_by_company(self):
        result = analyze_portfolio(SAMPLE_NORMALIZED, SAMPLE_ENRICHED)
        concentration = analyze_concentration(result["funds"])
        companies = [c["company"] for c in concentration["by_company"]]
        assert "Vanguard" in companies
        assert "Amundi" in companies
        assert "BlackRock" in companies

    def test_by_geography(self):
        result = analyze_portfolio(SAMPLE_NORMALIZED, SAMPLE_ENRICHED)
        concentration = analyze_concentration(result["funds"])
        geos = [g["geography"] for g in concentration["by_geography"]]
        assert "Global" in geos


class TestOverlap:

    def test_detect_overlaps(self):
        result = analyze_portfolio(SAMPLE_NORMALIZED, SAMPLE_ENRICHED)
        overlaps = detect_overlaps(result["funds"])
        assert len(overlaps) >= 1
        for o in overlaps:
            assert "fund_a" in o
            assert "fund_b" in o
            assert "reasons" in o
