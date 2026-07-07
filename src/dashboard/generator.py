import json
import os
from datetime import datetime, timezone
from jinja2 import Environment, FileSystemLoader
from src.config import ARTIFACT_DIR
from src.analyzer.portfolio import analyze_portfolio
from src.analyzer.concentration import analyze_concentration
from src.analyzer.overlap import detect_overlaps
from src.ai.analyst import generate_ai_analysis, generate_alerts, generate_recommendations


def generate_dashboard(normalized_path: str, enriched_path: str, output_path: str):
    with open(normalized_path, "r", encoding="utf-8") as f:
        normalized = json.load(f)
    with open(enriched_path, "r", encoding="utf-8") as f:
        enriched = json.load(f).get("enriched_funds", [])

    analysis = analyze_portfolio(normalized, enriched)
    concentration = analyze_concentration(analysis["funds"])
    overlaps = detect_overlaps(analysis["funds"])
    summary = generate_ai_analysis(analysis, concentration, overlaps)
    alerts = generate_alerts(analysis, concentration, overlaps)
    recommendations = generate_recommendations(analysis, concentration, overlaps, alerts)

    risk_label = "Bajo" if analysis["average_risk"] <= 2 else "Medio" if analysis["average_risk"] <= 4 else "Alto"
    distribution = analysis.get("asset_distribution", [])

    template_dir = os.path.join(os.path.dirname(__file__), "templates")
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template("dashboard.html")
    html = template.render(
        generation_date=datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC"),
        analysis=analysis,
        concentration=concentration,
        overlaps=overlaps,
                summary=summary,
        alerts=alerts,
        recommendations=recommendations,
        distribution=distribution,
        risk_label=risk_label,
    )

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    dashboard_path = os.path.join(ARTIFACT_DIR, "dashboard.html")
    with open(dashboard_path, "w", encoding="utf-8") as f:
        f.write(html)

    return output_path
