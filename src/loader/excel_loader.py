from typing import List, Dict, Any, Optional


def load_excel(filepath: str) -> List[Dict[str, Any]]:
    try:
        import openpyxl
    except ImportError:
        raise ImportError("openpyxl es necesario para leer archivos Excel. "
                          "Instálalo con: pip install openpyxl")

    wb = openpyxl.load_workbook(filepath, read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    if not rows:
        raise ValueError("El archivo Excel está vacío")

    headers = [str(c).strip().lower() if c else "" for c in rows[0]]
    column_map = _map_columns(headers)

    if "isin" not in column_map.values():
        raise ValueError("No se encontró columna ISIN en el archivo Excel")
    if "amount" not in column_map.values():
        raise ValueError("No se encontró columna de importe en el archivo Excel")

    records = []
    for row in rows[1:]:
        mapped = {}
        for idx, header in enumerate(headers):
            normalized = column_map.get(header)
            if normalized:
                val = row[idx] if idx < len(row) and row[idx] is not None else ""
                mapped[normalized] = str(val).strip()
        if any(v for v in mapped.values()):
            records.append(mapped)

    return records


COLUMN_ALIASES = {
    "isin": ["isin", "isín"],
    "name": ["nombre", "name", "fondo", "fund"],
    "amount": ["importe", "amount", "inversion", "investment", "valor"],
}


def _map_columns(headers: List[str]) -> Dict[str, Optional[str]]:
    mapping = {}
    for header in headers:
        header_clean = header.strip().lower().replace(" ", "_").replace("-", "_")
        for key, aliases in COLUMN_ALIASES.items():
            if header_clean in aliases:
                mapping[header] = key
                break
    return mapping
