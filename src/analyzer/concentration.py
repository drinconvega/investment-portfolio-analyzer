from typing import List, Dict, Any


def analyze_concentration(funds: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {
        "by_company": _concentration_by_company(funds),
        "by_geography": _concentration_by_geography(funds),
    }


def _concentration_by_company(funds: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    company_weights: Dict[str, float] = {}
    for f in funds:
        company = f.get("management_company") or "Desconocida"
        company_weights[company] = company_weights.get(company, 0.0) + f["weight_pct"]
    result = [
        {"company": c, "weight_pct": round(w, 2), "fund_count": sum(1 for f in funds if (f.get("management_company") or "Desconocida") == c)}
        for c, w in sorted(company_weights.items(), key=lambda x: -x[1])
    ]
    return result


def _concentration_by_geography(funds: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    geo_weights: Dict[str, float] = {}
    for f in funds:
        geographies = f.get("geography") or []
        if not geographies:
            geo_weights["Sin clasificar"] = geo_weights.get("Sin clasificar", 0.0) + f["weight_pct"]
        else:
            weight_share = f["weight_pct"] / len(geographies)
            for geo in geographies:
                geo_weights[geo] = geo_weights.get(geo, 0.0) + weight_share
    result = [
        {"geography": g, "weight_pct": round(w, 2)}
        for g, w in sorted(geo_weights.items(), key=lambda x: -x[1])
    ]
    return result
