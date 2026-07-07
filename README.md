# Portfolio AI Analyzer

Analiza carteras de fondos de inversión desde CSV, Excel o Google Sheet. Normaliza los datos, consulta información de los fondos (MCP MyInvestor o Mock), analiza riesgos, diversificación y solapamientos, y genera un dashboard HTML con recomendaciones IA.

## Inicio rápido

```bash
# 1. Crear y activar entorno virtual
python3 -m venv .venv
source .venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar análisis (con dataset de prueba)
python src/main.py -i tests/golden.jsonl -o dashboard.html

# 4. Ver resultado
open dashboard.html
```

### Probar con tu propia cartera

Crea un archivo `cartera.csv` con este formato:

```csv
isin, nombre, importe
IE00B5456744, Vanguard FTSE All-World, 10000
LU0996178371, Amundi S&P 500 ESG, 8000
```

Ejecuta:

```bash
source .venv/bin/activate
python src/main.py -i cartera.csv -o dashboard.html
open dashboard.html
```

### Modo MCP real (online)

Por defecto usa datos simulados (Mock). Para consultar el catálogo real de MyInvestor:

```bash
MYINVESTOR_MODE=mcp python src/main.py -i cartera.csv -o dashboard.html
```

### Ejecutar tests

```bash
source .venv/bin/activate
pytest tests/ -v
```

## Documentación

| Archivo | Descripción |
|---------|-------------|
| `specs/index.md` | Índice de especificaciones del proyecto |
| `specs/001-core.md` | Especificación base (22 RF, 8 RNF) |
| `ARCHITECTURE.md` | Arquitectura y modelos por tarea |
| `AGENTS.md` | Instalación, uso y reproducción con IA |
| `agents/orchestrator.md` | Instrucciones del agente Orchestrator |
| `agents/reviewer.md` | Instrucciones del agente Reviewer |
| `rules.md` | Reglas de auditoría |
| `skills/portfolio-normalizer.md` | Skill de normalización de carteras |
| `EFFICIENCY.md` | Comparativa de eficiencia de tokens |
