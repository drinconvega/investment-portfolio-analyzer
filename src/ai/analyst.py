import json
import os
from typing import Any, Dict, List

from src.config import ARTIFACT_DIR


def generate_alerts(analysis: Dict[str, Any], concentration: Dict[str, Any], overlaps: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    alerts = []
    funds = analysis.get("funds", [])
    avg_risk = analysis.get("average_risk", 0)

    if avg_risk >= 5:
        alerts.append({"type": "risk", "severity": "alta", "message": f"Riesgo medio alto ({avg_risk}/7). Cartera orientada a renta variable."})
    elif avg_risk >= 3:
        alerts.append({"type": "risk", "severity": "media", "message": f"Riesgo medio ({avg_risk}/7). Cartera equilibrada."})

    by_company = concentration.get("by_company", [])
    for c in by_company:
        if c["weight_pct"] > 50:
            alerts.append({"type": "concentration", "severity": "alta", "message": f"Alta concentración en {c['company']}: {c['weight_pct']}% de la cartera."})
        elif c["weight_pct"] > 30:
            alerts.append({"type": "concentration", "severity": "media", "message": f"Concentración significativa en {c['company']}: {c['weight_pct']}%."})

    by_geo = concentration.get("by_geography", [])
    for g in by_geo:
        if g["weight_pct"] > 60:
            alerts.append({"type": "geography", "severity": "alta", "message": f"Alta concentración geográfica en {g['geography']}: {g['weight_pct']}%."})

    if overlaps:
        alerts.append({"type": "overlap", "severity": "media", "message": f"Se detectaron {len(overlaps)} solapamientos entre fondos. Revisar para evitar duplicidad."})

    low_ter = [f for f in funds if f.get("ter", 1) < 0.3]
    high_ter = [f for f in funds if f.get("ter", 0) > 1.0]
    if high_ter:
        names = ", ".join(f["name"] for f in high_ter[:3])
        alerts.append({"type": "cost", "severity": "media", "message": f"Fondos con comisiones altas (>1% TER): {names}."})
    if low_ter and high_ter:
        alerts.append({"type": "cost", "severity": "baja", "message": "Mezcla de fondos caros y baratos. Revisar si el coste está justificado por el rendimiento."})

    diversity = analysis.get("diversity_score", 0)
    if diversity < 30:
        alerts.append({"type": "diversity", "severity": "alta", "message": f"Baja diversificación (score: {diversity}/100). La cartera está muy concentrada."})
    elif diversity < 60:
        alerts.append({"type": "diversity", "severity": "media", "message": f"Diversificación media (score: {diversity}/100). Podría mejorarse."})

    return alerts


def generate_recommendations(analysis: Dict[str, Any], concentration: Dict[str, Any], overlaps: List[Dict[str, Any]], alerts: List[Dict[str, str]]) -> List[str]:
    recs = []
    funds = analysis.get("funds", [])
    by_company = concentration.get("by_company", [])

    if by_company and by_company[0]["weight_pct"] > 40:
        recs.append(f"Distribuir la exposición a {by_company[0]['company']} incorporando fondos de otras gestoras.")
    for g in concentration.get("by_geography", []):
        if g["weight_pct"] > 50:
            recs.append(f"Aumentar exposición a otras regiones para reducir la dependencia de {g['geography']}.")
    if overlaps:
        recs.append("Revisar los fondos solapados: considera quedarte con el de menor coste (TER) de cada par solapado.")
    low_risk = [f for f in funds if 1 <= f.get("risk_level", 0) <= 3]
    high_risk = [f for f in funds if f.get("risk_level", 0) >= 5]
    if not low_risk and high_risk:
        recs.append("La cartera es 100% renta variable. Considera añadir un fondo de renta fija para reducir la volatilidad.")
    if low_risk and not high_risk:
        recs.append("La cartera es muy conservadora. Si tu horizonte es largo, podrías aumentar la exposición a renta variable.")

    total = analysis.get("total_invested", 0)
    if len(funds) < 3 and total > 0:
        recs.append("Con solo 2-3 fondos, considera usar un índice global (FTSE All-World) como núcleo de la cartera.")

    if not recs:
        recs.append("La cartera está bien diversificada. Realiza un seguimiento periódico y rebalancea si es necesario.")

    return recs


def generate_ai_analysis(analysis: Dict[str, Any], concentration: Dict[str, Any], overlaps: List[Dict[str, Any]]) -> str:
    alerts = generate_alerts(analysis, concentration, overlaps)
    recommendations = generate_recommendations(analysis, concentration, overlaps, alerts)

    fund_count = analysis.get("fund_count", 0)
    total = analysis.get("total_invested", 0)
    avg_risk = analysis.get("average_risk", 0)
    diversity = analysis.get("diversity_score", 0)

    risk_label = "Bajo" if avg_risk <= 2 else "Medio" if avg_risk <= 4 else "Alto"
    div_label = "Baja" if diversity < 30 else "Media" if diversity < 60 else "Buena"

    summary = (
        f"La cartera está compuesta por {fund_count} fondos, con un total invertido de {total:,.2f} EUR. "
        f"El riesgo estimado es {risk_label} ({avg_risk}/7) y la diversificación es {div_label} ({diversity}/100)."
    )

    result = {
        "summary": summary,
        "alerts": alerts,
        "recommendations": recommendations,
    }

    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    with open(os.path.join(ARTIFACT_DIR, "recommendations.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    return summary
