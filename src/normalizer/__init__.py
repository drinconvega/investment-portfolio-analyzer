import csv
import json
import os
from datetime import datetime, timezone
from typing import List, Dict, Any
from src.normalizer.validator import validate_isin, validate_amount, validate_name, check_duplicates
from src.config import ARTIFACT_DIR


def normalize_portfolio(filepath: str) -> Dict[str, Any]:
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".csv":
        from src.loader.csv_loader import load_csv
        records = load_csv(filepath)
    elif ext == ".xlsx":
        from src.loader.excel_loader import load_excel
        records = load_excel(filepath)
    elif ext == ".jsonl":
        records = _load_jsonl(filepath)
    else:
        raise ValueError(f"Formato no soportado: {ext}")

    if not records:
        raise ValueError("El archivo no contiene registros")

    errors = []
    warnings = []
    valid_funds = []

    dup_warnings = check_duplicates(records)
    warnings.extend(dup_warnings)

    for r in records:
        if r.get("_duplicate"):
            continue
        isin = str(r.get("isin", "")).strip().upper()
        name = str(r.get("name", "")).strip()
        amount_raw = r.get("amount", "")
        amount_str = str(amount_raw).strip() if amount_raw is not None else ""

        isin_valid, isin_msg = validate_isin(isin)
        if not isin_valid:
            errors.append(f"{isin}: {isin_msg}")
            continue
        name_valid, name_msg = validate_name(name)
        if not name_valid:
            errors.append(f"{isin}: {name_msg}")
            continue
        try:
            amount = float(amount_str.replace(",", "."))
        except (ValueError, AttributeError):
            errors.append(f"{isin}: Importe inválido: '{amount_str}'")
            continue
        amount_valid, amount_msg = validate_amount(amount)
        if not amount_valid:
            errors.append(f"{isin}: {amount_msg}")
            continue
        valid_funds.append({"isin": isin, "name": name, "amount": round(amount, 2)})

    if errors:
        status = "invalid"
    elif warnings:
        status = "valid_with_warnings"
    else:
        status = "valid"

    total = sum(f["amount"] for f in valid_funds)
    for f in valid_funds:
        f["weight_pct"] = round((f["amount"] / total) * 100, 2) if total > 0 else 0.0

    result = {
        "portfolio": {
            "total_invested": round(total, 2),
            "currency": "EUR",
            "funds": valid_funds,
        },
        "metadata": {
            "source": ext.lstrip("."),
            "source_file": os.path.basename(filepath),
            "normalized_at": datetime.now(timezone.utc).isoformat(),
            "fund_count": len(valid_funds),
            "validation": {
                "status": status,
                "errors": errors,
                "warnings": warnings,
            },
        },
    }
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    out_path = os.path.join(ARTIFACT_DIR, "portfolio_normalized.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    return result


def _load_jsonl(filepath: str) -> List[Dict[str, Any]]:
    records = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            records.append(json.loads(line))
    return records
