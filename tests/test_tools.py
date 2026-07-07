from tools.models import FundSummary, FundDetails, AssetAllocation
from tools.myinvestor_mock import MyInvestorMock


class TestMyInvestorMock:

    def setup_method(self):
        self.tool = MyInvestorMock()

    def test_search_funds(self):
        results = self.tool.search_funds("Vanguard")
        assert len(results) >= 1
        assert all("vanguard" in r.name.lower() for r in results)

    def test_search_funds_empty(self):
        results = self.tool.search_funds("NONEXISTENT12345")
        assert len(results) == 0

    def test_get_fund_details(self):
        details = self.tool.get_fund_details("IE00B5456744")
        assert details.isin == "IE00B5456744"
        assert details.name == "Vanguard FTSE All-World UCITS ETF USD Acc"
        assert details.risk_level > 0
        assert details.ter > 0

    def test_get_fund_details_unknown(self):
        import pytest
        with pytest.raises(ValueError, match="Fondo no encontrado"):
            self.tool.get_fund_details("XX0000000000")

    def test_compare_funds(self):
        result = self.tool.compare_funds(["IE00B5456744", "LU0996178371"])
        assert len(result.funds) == 2

    def test_fund_summary_model(self):
        f = FundSummary(isin="IE00B5456744", name="Test Fund")
        assert f.isin == "IE00B5456744"
        assert f.name == "Test Fund"

    def test_fund_details_model(self):
        f = FundDetails(isin="X", name="Y", risk_level=5, ter=0.5,
                        asset_allocation=AssetAllocation(equity_pct=60.0))
        assert f.risk_level == 5
        assert f.asset_allocation.equity_pct == 60.0
