import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    parser = argparse.ArgumentParser(description="Portfolio AI Analyzer")
    parser.add_argument("--input", "-i", required=True, help="Archivo de entrada (CSV, XLSX o JSONL)")
    parser.add_argument("--output", "-o", default="dashboard.html", help="Archivo de salida del dashboard")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: Archivo no encontrado: {args.input}")
        sys.exit(1)

    print(f"Portfolio AI Analyzer")
    print(f"{'=' * 40}")
    print(f"Archivo: {args.input}")
    print(f"Output:  {args.output}")
    print()

    print("[1/4] Normalizando cartera...")
    from src.normalizer import normalize_portfolio
    normalized = normalize_portfolio(args.input)
    status = normalized["metadata"]["validation"]["status"]
    print(f"  Estado: {status}")
    if normalized["metadata"]["validation"]["errors"]:
        for e in normalized["metadata"]["validation"]["errors"]:
            print(f"  ERROR: {e}")
        sys.exit(1)
    print(f"  Fondos válidos: {normalized['metadata']['fund_count']}")
    print(f"  Total invertido: {normalized['portfolio']['total_invested']:.2f} EUR")
    print()

    print("[2/4] Enriqueciendo datos de fondos...")
    from src.enricher import enrich_portfolio
    enriched_path = enrich_portfolio(".artifact/portfolio_normalized.json")
    print(f"  Fondos enriquecidos: OK")
    print()

    print("[3/4] Analizando cartera...")
    from src.dashboard.generator import generate_dashboard
    output = generate_dashboard(".artifact/portfolio_normalized.json", enriched_path, args.output)
    print(f"  Dashboard generado: {output}")
    print()

    print("[4/4] Análisis completado")
    print(f"Abre el dashboard: open {output}")
    print()


if __name__ == "__main__":
    main()
