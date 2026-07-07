from dataclasses import dataclass, field
from typing import List, Optional
from abc import ABC, abstractmethod


@dataclass
class FundSummary:
    isin: str
    name: str
    category: str = ""
    risk_level: int = 0
    currency: str = "EUR"


@dataclass
class AssetAllocation:
    equity_pct: float = 0.0
    fixed_income_pct: float = 0.0
    other_pct: float = 0.0


@dataclass
class FundDetails:
    isin: str
    name: str
    category: str = ""
    risk_level: int = 0
    geography: List[str] = field(default_factory=list)
    management_company: str = ""
    ter: float = 0.0
    currency: str = "EUR"
    asset_allocation: AssetAllocation = field(default_factory=AssetAllocation)


@dataclass
class FundComparison:
    isin: str
    name: str
    ter: float = 0.0
    risk_level: int = 0
    category: str = ""


@dataclass
class ComparisonResult:
    funds: List[FundComparison] = field(default_factory=list)


class MyInvestorTool(ABC):

    @abstractmethod
    def search_funds(self, query: str) -> List[FundSummary]:
        ...

    @abstractmethod
    def get_fund_details(self, isin: str) -> FundDetails:
        ...

    @abstractmethod
    def compare_funds(self, isins: List[str]) -> ComparisonResult:
        ...
