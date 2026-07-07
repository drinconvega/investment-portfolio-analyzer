from typing import List, Dict, Any


def detect_overlaps(funds: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    overlaps = []
    for i, a in enumerate(funds):
        for j, b in enumerate(funds):
            if i >= j:
                continue
            reasons = []
            if _same_category(a, b):
                reasons.append("Misma categoría")
            if _same_geography(a, b):
                reasons.append("Misma geografía")
            if _same_company(a, b):
                reasons.append("Misma gestora")
            if reasons:
                overlaps.append({
                    "fund_a": a["isin"],
                    "fund_a_name": a["name"],
                    "fund_b": b["isin"],
                    "fund_b_name": b["name"],
                    "reasons": reasons,
                    "combined_weight": round(a["weight_pct"] + b["weight_pct"], 2),
                })
    return overlaps


def _same_category(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    cat_a = (a.get("category") or "").lower()
    cat_b = (b.get("category") or "").lower()
    return bool(cat_a and cat_b and cat_a == cat_b)


def _same_geography(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    geo_a = set(g.lower() for g in (a.get("geography") or []))
    geo_b = set(g.lower() for g in (b.get("geography") or []))
    return bool(geo_a and geo_b and geo_a & geo_b)


def _same_company(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    comp_a = (a.get("management_company") or "").lower()
    comp_b = (b.get("management_company") or "").lower()
    return bool(comp_a and comp_b and comp_a == comp_b)
