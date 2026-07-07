import json
import os
import tempfile

from src.normalizer import normalize_portfolio


class TestNormalizer:

    def test_normalize_jsonl(self):
        path = "tests/golden.jsonl"
        result = normalize_portfolio(path)
        assert result["metadata"]["validation"]["status"] == "valid"
        assert result["metadata"]["fund_count"] == 3
        assert result["portfolio"]["total_invested"] == 23000.0
        assert len(result["portfolio"]["funds"]) == 3

    def test_weights_sum_to_100(self):
        path = "tests/golden.jsonl"
        result = normalize_portfolio(path)
        total_weight = sum(f["weight_pct"] for f in result["portfolio"]["funds"])
        assert abs(total_weight - 100.0) < 0.1

    def test_normalize_csv(self):
        content = "isin,name,amount\nIE00B5456744,Vanguard FTSE All-World,10000\nLU0996178371,Amundi S&P 500,5000\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(content)
            csv_path = f.name
        try:
            result = normalize_portfolio(csv_path)
            assert result["metadata"]["fund_count"] == 2
            assert result["metadata"]["validation"]["status"] == "valid"
        finally:
            os.unlink(csv_path)

    def test_reject_duplicate_isins(self):
        content = "isin,name,amount\nIE00B5456744,Vanguard,10000\nIE00B5456744,Vanguard dup,5000\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(content)
            csv_path = f.name
        try:
            result = normalize_portfolio(csv_path)
            assert result["metadata"]["fund_count"] == 1
            assert len(result["metadata"]["validation"]["warnings"]) == 1
        finally:
            os.unlink(csv_path)

    def test_artifact_persisted(self):
        path = "tests/golden.jsonl"
        normalize_portfolio(path)
        assert os.path.exists(".artifact/portfolio_normalized.json")
        with open(".artifact/portfolio_normalized.json") as f:
            data = json.load(f)
            assert "portfolio" in data
