import json
import os
from typing import Any, Dict, List

from src.config import ARTIFACT_DIR
from tools import get_myinvestor_tool


def enrich_portfolio(normalized_path: str) -> str:
    with open(normalized_path, "r", encoding="utf-8") as f:
        normalized = json.load(f)

    funds = normalized["portfolio"]["funds"]
    tool = get_myinvestor_tool()
    enriched = []

    for fund in funds:
        isin = fund["isin"]
        try:
            details = tool.get_fund_details(isin)
            enriched.append({
                "isin": isin,
                "name": fund["name"],
                "amount": fund["amount"],
                "weight_pct": fund["weight_pct"],
                "category": details.category,
                "risk_level": details.risk_level,
                "ter": details.ter,
                "management_company": details.management_company,
                "geography": details.geography,
                "asset_allocation": {
                    "equity_pct": details.asset_allocation.equity_pct,
                    "fixed_income_pct": details.asset_allocation.fixed_income_pct,
                    "other_pct": details.asset_allocation.other_pct,
                },
            })
        except ValueError as e:
            enriched.append({
                "isin": isin,
                "name": fund["name"],
                "amount": fund["amount"],
                "weight_pct": fund["weight_pct"],
                "category": "Desconocida",
                "risk_level": 0,
                "ter": 0.0,
                "management_company": "Desconocida",
                "geography": [],
                "asset_allocation": {"equity_pct": 0.0, "fixed_income_pct": 0.0, "other_pct": 0.0},
                "error": str(e),
            })

    result = {
        "enriched_funds": enriched,
        "fund_count": len(enriched),
        "errors": sum(1 for e in enriched if "error" in e),
    }

    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    out_path = os.path.join(ARTIFACT_DIR, "portfolio_enriched.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    return out_path
