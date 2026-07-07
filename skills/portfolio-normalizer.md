# Skill: portfolio-normalizer

## Descripción

Normaliza datos de carteras de inversión desde múltiples formatos de entrada (CSV, Excel, Google Sheet) a un JSON interno consistente. Es auto-activable: el Orchestrator la invoca automáticamente al detectar un archivo de entrada no procesado.

## Entrada

Archivo en uno de estos formatos:

| Formato | Extensión | Notas |
|---------|-----------|-------|
| CSV | `.csv` | Delimitado por comas o punto y coma. Cabecera obligatoria. |
| Excel | `.xlsx` | Primera hoja. Cabecera en primera fila. |
| JSONL | `.jsonl` | Una línea por fondo (para tests/depuración). |

### Columnas esperadas

Las columnas pueden nombrarse de las siguientes formas (case-insensitive):

| Dato | Nombres aceptados |
|------|-------------------|
| ISIN | `isin`, `isín` |
| Nombre | `nombre`, `name`, `fondo`, `fund` |
| Importe | `importe`, `amount`, `inversion`, `investment`, `valor` |

## Salida

Archivo JSON en `.artifact/portfolio_normalized.json` con el siguiente esquema:

```json
{
  "portfolio": {
    "total_invested": 23000.0,
    "currency": "EUR",
    "funds": [
      {
        "isin": "IE00B4L5Y983",
        "name": "Vanguard S&P500",
        "amount": 10000.0,
        "weight_pct": 43.48
      }
    ]
  },
  "metadata": {
    "source": "csv",
    "source_file": "cartera.csv",
    "normalized_at": "2026-07-07T12:00:00Z",
    "fund_count": 3,
    "validation": {
      "status": "valid",
      "errors": [],
      "warnings": []
    }
  }
}
```

## Validaciones

### ISIN
- 12 caracteres alfanuméricos.
- Los 2 primeros son letras (código de país).
- Los 10 restantes son alfanuméricos.
- Checksum: El último dígito debe validar el checksum ISO 6166.
- Si el checksum falla, se emite WARNING (no FAIL) para no bloquear datos incorrectos pero informativos.

### Importe
- Numérico.
- Mayor que 0.
- Se redondea a 2 decimales.

### Duplicados
- No se permiten dos fondos con el mismo ISIN.
- Si hay duplicados, se descartan los segundos y se emite WARNING.

### Nombre
- No vacío.
- Se recorta (strip) de espacios.

### Archivo
- No vacío.
- Debe contener al menos un registro válido.

## Lógica de implementación

1. Detectar tipo de archivo por extensión.
2. Cargar datos según el formato.
3. Mapear nombres de columna a nombres internos.
4. Validar cada registro contra las reglas anteriores.
5. Si hay errores, FAIL con lista de errores.
6. Si hay warnings, se registran pero el proceso continúa.
7. Calcular peso porcentual de cada fondo: `(amount / total) * 100`.
8. Escribir JSON de salida en `.artifact/portfolio_normalized.json`.
9. Escribir metadata con timestamp, source, estado de validación.

## Auto-activación

El Orchestrator invoca esta skill automáticamente cuando:

- Se proporciona un archivo de entrada (`--input`) y no existe `.artifact/portfolio_normalized.json`.
- O existe un archivo sin procesar en el directorio de trabajo con extensión `.csv`, `.xlsx` o `.jsonl`.

## Dependencias

- `csv` (stdlib)
- `json` (stdlib)
- `openpyxl` (para Excel)
- `re` (stdlib, para validación ISIN)
- `datetime` (stdlib, para timestamp)

## Modelo

- **Mayoría del trabajo**: Reglas deterministas (Python puro).
- **Solo en caso de ambigüedad**: `claude-3-5-haiku` para decidir mapeo de columnas ambiguas.
