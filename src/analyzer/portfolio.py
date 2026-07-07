from typing import List, Dict, Any


def analyze_portfolio(normalized: Dict[str, Any], enriched: List[Dict[str, Any]]) -> Dict[str, Any]:
    funds = normalized["portfolio"]["funds"]
    total = normalized["portfolio"]["total_invested"]
    enriched_map = {e["isin"]: e for e in enriched}

    fund_analyses = []
    for f in funds:
        isin = f["isin"]
        details = enriched_map.get(isin, {})
        fund_analyses.append({
            "isin": isin,
            "name": f["name"],
            "amount": f["amount"],
            "weight_pct": f["weight_pct"],
            "category": details.get("category", "Desconocida"),
            "risk_level": details.get("risk_level", 0),
            "ter": details.get("ter", 0.0),
            "management_company": details.get("management_company", "Desconocida"),
            "geography": details.get("geography", []),
            "asset_allocation": details.get("asset_allocation", {}),
        })

    avg_risk = _average_risk(fund_analyses)
    diversity_score = _diversity_score(fund_analyses)

    return {
        "total_invested": total,
        "fund_count": len(fund_analyses),
        "funds": fund_analyses,
        "average_risk": round(avg_risk, 1),
        "diversity_score": round(diversity_score, 1),
        "asset_distribution": _asset_distribution(fund_analyses),
    }


def _average_risk(funds: List[Dict[str, Any]]) -> float:
    risks = [f["risk_level"] for f in funds if f["risk_level"] > 0]
    return sum(risks) / len(risks) if risks else 0.0


def _diversity_score(funds: List[Dict[str, Any]]) -> float:
    if len(funds) <= 1:
        return 0.0
    categories = {f["category"] for f in funds if f["category"]}
    companies = {f["management_company"] for f in funds if f["management_company"]}
    cat_score = min(len(categories) * 15, 40)
    comp_score = min(len(companies) * 10, 30)
    size_score = min(len(funds) * 5, 30)
    return float(cat_score + comp_score + size_score)


def _asset_distribution(funds: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    dist = {}
    for f in funds:
        cat = f["category"] or "Desconocida"
        dist[cat] = dist.get(cat, 0.0) + f["weight_pct"]
    return [{"category": cat, "weight_pct": round(w, 2)} for cat, w in sorted(dist.items(), key=lambda x: -x[1])]
