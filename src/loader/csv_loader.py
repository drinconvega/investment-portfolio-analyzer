import csv
from typing import List, Optional, Dict, Any

COLUMN_ALIASES = {
    "isin": ["isin", "isín"],
    "name": ["nombre", "name", "fondo", "fund"],
    "amount": ["importe", "amount", "inversion", "investment", "valor"],
}


def _detect_delimiter(sample: str) -> str:
    delimiters = [",", ";", "\t"]
    counts = {d: sample.count(d) for d in delimiters}
    return max(counts, key=counts.get)


def _normalize_column(col: str) -> Optional[str]:
    col_clean = col.strip().lower().replace(" ", "_").replace("-", "_")
    for key, aliases in COLUMN_ALIASES.items():
        if col_clean in aliases:
            return key
    return None


def load_csv(filepath: str) -> List[Dict[str, Any]]:
    with open(filepath, "r", encoding="utf-8-sig") as f:
        sample = f.read(4096)
        f.seek(0)
        delimiter = _detect_delimiter(sample)
        reader = csv.DictReader(f, delimiter=delimiter)

        column_map = {}
        for raw_col in reader.fieldnames or []:
            normalized = _normalize_column(raw_col)
            if normalized:
                column_map[raw_col] = normalized

        if "isin" not in column_map.values():
            raise ValueError("No se encontró columna ISIN en el archivo CSV")
        if "amount" not in column_map.values():
            raise ValueError("No se encontró columna de importe en el archivo CSV")

        records = []
        for row in reader:
            mapped = {}
            for raw_col, normalized in column_map.items():
                mapped[normalized] = row[raw_col].strip() if row.get(raw_col) else ""
            records.append(mapped)

        return records
