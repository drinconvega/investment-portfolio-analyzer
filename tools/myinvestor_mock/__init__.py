from typing import List

from tools.models import MyInvestorTool, FundSummary, FundDetails, ComparisonResult, FundComparison
from tools.myinvestor_mock.mock_data import MOCK_FUNDS


class MyInvestorMock(MyInvestorTool):

    def search_funds(self, query: str) -> List[FundSummary]:
        q = query.lower()
        results = []
        for fund in MOCK_FUNDS.values():
            if q in fund.name.lower() or q in fund.isin.lower():
                results.append(FundSummary(
                    isin=fund.isin,
                    name=fund.name,
                    category=fund.category,
                    risk_level=fund.risk_level,
                    currency=fund.currency,
                ))
        return results

    def get_fund_details(self, isin: str) -> FundDetails:
        fund = MOCK_FUNDS.get(isin.upper())
        if fund is None:
            raise ValueError(f"Fondo no encontrado para ISIN: {isin}")
        return fund

    def compare_funds(self, isins: List[str]) -> ComparisonResult:
        comparisons = []
        for isin in isins:
            fund = MOCK_FUNDS.get(isin.upper())
            if fund:
                comparisons.append(FundComparison(
                    isin=fund.isin,
                    name=fund.name,
                    ter=fund.ter,
                    risk_level=fund.risk_level,
                    category=fund.category,
                ))
        return ComparisonResult(funds=comparisons)
