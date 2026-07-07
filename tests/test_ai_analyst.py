from src.ai.analyst import generate_alerts, generate_recommendations


SAMPLE_ANALYSIS = {
    "total_invested": 23000.0,
    "fund_count": 3,
    "funds": [
        {"isin": "A", "name": "Fund A", "weight_pct": 50.0, "category": "RV", "risk_level": 6, "ter": 0.07, "management_company": "Vanguard", "geography": ["EE.UU."]},
        {"isin": "B", "name": "Fund B", "weight_pct": 30.0, "category": "RV", "risk_level": 5, "ter": 0.22, "management_company": "Vanguard", "geography": ["Global"]},
        {"isin": "C", "name": "Fund C", "weight_pct": 20.0, "category": "RF", "risk_level": 3, "ter": 1.20, "management_company": "Pictet", "geography": ["Europa"]},
    ],
    "average_risk": 4.7,
    "diversity_score": 45.0,
    "asset_distribution": [{"category": "RV", "weight_pct": 80.0}, {"category": "RF", "weight_pct": 20.0}],
}

SAMPLE_CONCENTRATION = {
    "by_company": [
        {"company": "Vanguard", "weight_pct": 80.0, "fund_count": 2},
        {"company": "Pictet", "weight_pct": 20.0, "fund_count": 1},
    ],
    "by_geography": [
        {"geography": "EE.UU.", "weight_pct": 55.0},
        {"geography": "Global", "weight_pct": 30.0},
        {"geography": "Europa", "weight_pct": 15.0},
    ],
}

SAMPLE_OVERLAPS = [
    {"fund_a": "A", "fund_b": "B", "reasons": ["Misma categoría", "Misma gestora"], "combined_weight": 80.0},
]


class TestGenerateAlerts:

    def test_risk_alert(self):
        alerts = generate_alerts(SAMPLE_ANALYSIS, SAMPLE_CONCENTRATION, [])
        types = [a["type"] for a in alerts]
        assert "risk" in types
        risk_alerts = [a for a in alerts if a["type"] == "risk"]
        assert any(a["severity"] in ("media", "alta") for a in risk_alerts)

    def test_concentration_alert(self):
        alerts = generate_alerts(SAMPLE_ANALYSIS, SAMPLE_CONCENTRATION, [])
        types = [a["type"] for a in alerts]
        assert "concentration" in types

    def test_overlap_alert(self):
        alerts = generate_alerts(SAMPLE_ANALYSIS, SAMPLE_CONCENTRATION, SAMPLE_OVERLAPS)
        types = [a["type"] for a in alerts]
        assert "overlap" in types

    def test_cost_alert_high_ter(self):
        alerts = generate_alerts(SAMPLE_ANALYSIS, SAMPLE_CONCENTRATION, [])
        types = [a["type"] for a in alerts]
        assert "cost" in types

    def test_no_alerts_well_diversified(self):
        well_diversified = {
            "total_invested": 50000.0,
            "fund_count": 6,
            "funds": [
                {"isin": "A", "name": "A", "weight_pct": 20.0, "category": "RV", "risk_level": 3, "ter": 0.20, "management_company": "A", "geography": ["Global"]},
                {"isin": "B", "name": "B", "weight_pct": 20.0, "category": "RF", "risk_level": 2, "ter": 0.15, "management_company": "B", "geography": ["Europa"]},
                {"isin": "C", "name": "C", "weight_pct": 20.0, "category": "RV", "risk_level": 3, "ter": 0.18, "management_company": "C", "geography": ["Asia"]},
                {"isin": "D", "name": "D", "weight_pct": 20.0, "category": "RF", "risk_level": 2, "ter": 0.12, "management_company": "D", "geography": ["Global"]},
            ],
            "average_risk": 2.5,
            "diversity_score": 85.0,
            "asset_distribution": [{"category": "RV", "weight_pct": 50.0}, {"category": "RF", "weight_pct": 50.0}],
        }
        low_conc = {"by_company": [{"company":"A","weight_pct":25,"fund_count":1},{"company":"B","weight_pct":25,"fund_count":1},{"company":"C","weight_pct":25,"fund_count":1},{"company":"D","weight_pct":25,"fund_count":1}], "by_geography": []}
        alerts = generate_alerts(well_diversified, low_conc, [])
        assert len(alerts) == 0


class TestGenerateRecommendations:

    def test_company_concentration_rec(self):
        recs = generate_recommendations(SAMPLE_ANALYSIS, SAMPLE_CONCENTRATION, SAMPLE_OVERLAPS, [])
        texts = " ".join(recs)
        assert "Vanguard" in texts

    def test_overlap_rec(self):
        recs = generate_recommendations(SAMPLE_ANALYSIS, SAMPLE_CONCENTRATION, SAMPLE_OVERLAPS, [])
        texts = " ".join(recs)
        assert "solapados" in texts

    def test_geography_rec(self):
        recs = generate_recommendations(SAMPLE_ANALYSIS, SAMPLE_CONCENTRATION, SAMPLE_OVERLAPS, [])
        texts = " ".join(recs)
        assert any(geo in texts for geo in ["EE.UU.", "regiones"])

    def test_all_equity_rec(self):
        all_equity = dict(SAMPLE_ANALYSIS)
        all_equity["funds"] = [dict(f) for f in all_equity["funds"]]
        for f in all_equity["funds"]:
            f["risk_level"] = 6
        recs = generate_recommendations(all_equity, SAMPLE_CONCENTRATION, [], [])
        texts = " ".join(recs)
        assert "renta fija" in texts
