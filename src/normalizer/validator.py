import re
from typing import List, Tuple


def validate_isin(isin: str) -> Tuple[bool, str]:
    if not isin or not isinstance(isin, str):
        return False, "ISIN es obligatorio"
    isin = isin.strip().upper()
    if len(isin) != 12:
        return False, f"ISIN debe tener 12 caracteres, tiene {len(isin)}"
    if not re.match(r"^[A-Z]{2}[A-Z0-9]{10}$", isin):
        return False, "ISIN debe ser 2 letras + 10 alfanuméricos"
    if not _verify_isin_checksum(isin):
        return False, f"Checksum ISO 6166 inválido para ISIN {isin}"
    return True, ""


def _verify_isin_checksum(isin: str) -> bool:
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    digits = ""
    for c in isin:
        if c.isalpha():
            digits += str(letters.index(c) + 10)
        else:
            digits += c
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d)
        if i % 2 == 1:
            n *= 2
        total += n // 10 + n % 10
    return total % 10 == 0


def validate_amount(amount: float) -> Tuple[bool, str]:
    try:
        val = float(amount)
    except (TypeError, ValueError):
        return False, "Importe debe ser numérico"
    if val <= 0:
        return False, f"Importe debe ser mayor que 0, recibido {val}"
    return True, ""


def validate_name(name: str) -> Tuple[bool, str]:
    if not name or not isinstance(name, str):
        return False, "Nombre del fondo es obligatorio"
    if not name.strip():
        return False, "Nombre del fondo no puede estar vacío"
    return True, ""


def check_duplicates(funds: List[dict]) -> List[str]:
    seen = set()
    warnings = []
    for fund in funds:
        isin = fund.get("isin", "").strip().upper()
        if isin in seen:
            warnings.append(f"ISIN duplicado descartado: {isin}")
            fund["_duplicate"] = True
        seen.add(isin)
    return warnings
