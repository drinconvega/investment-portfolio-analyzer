# AGENTS — Portfolio AI Analyzer

## ¿Qué es esto?

Este documento describe cómo instalar, usar y reproducir este proyecto con la ayuda de un agente de IA (Claude, GPT, etc.).

El proyecto **Portfolio AI Analyzer** está diseñado para ser construido y mantenido por una IA siguiendo el flujo definido en `agents/orchestrator.md` y validado por `agents/reviewer.md`.

## Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/drinconvega/investment-portfolio-analyzer.git
cd investment-portfolio-analyzer

# 2. Crear y activar entorno virtual
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt
```

No requiere base de datos ni servicios externos. El modo mock funciona sin conexión.

## Uso

### Modo interactivo (con IA)

Abre el proyecto con un asistente IA (Claude, Cursor, etc.) y proporciona el prompt de arranque:

```
Eres el Orchestrator de Portfolio AI Analyzer.
Lee AGENTS.md, agents/orchestrator.md, rules.md y ejecuta el flujo.
```

Luego proporciona un archivo CSV/Excel con la cartera a analizar.

### Modo autónomo (sin IA)

```bash
# Analizar cartera desde CSV
python src/main.py --input cartera.csv --output dashboard.html

# Usar MCP real en lugar de mock
MYINVESTOR_MODE=mcp python src/main.py --input cartera.csv
```

## Reproducir con IA

Para que una IA reproduzca este proyecto desde cero:

### Paso 1: Contexto inicial

Proporciona estos archivos a la IA en orden:

1. `specs/` — Especificaciones del proyecto (empezar por `specs/index.md`)
2. `ARCHITECTURE.md` — Cómo está construido
3. `AGENTS.md` — Este documento
4. `agents/orchestrator.md` — Instrucciones del Orchestrator
5. `agents/reviewer.md` — Instrucciones del Reviewer
6. `rules.md` — Reglas de auditoría
7. `skills/portfolio-normalizer.md` — Skill a implementar

### Paso 2: Ejecutar el flujo

La IA (actuando como Orchestrator) debe ejecutar:

```
FASE 1: Leer specs/ (especialmente specs/001-core.md) y ARCHITECTURE.md
FASE 2: Generar PLAN detallado
FASE 3: Implementar skill portfolio-normalizer
FASE 4: Implementar tools (MCP + Mock)
FASE 5: Implementar src/ (app)
FASE 6: Implementar tests
FASE 7: Generar dashboard HTML
FASE 8: Revisar con rules.md
FASE 9: Generar EFFICIENCY.md
FASE 10: Commit final
```

Cada fase requiere revisión del Reviewer antes de avanzar.

### Paso 3: Verificación

```bash
# Ejecutar tests
pytest tests/ -v

# Ejecutar análisis de ejemplo
python src/main.py --input tests/golden.jsonl --output dashboard.html

# Abrir dashboard
open dashboard.html
```

## Estructura de Archivos para la IA

```
agents/orchestrator.md   → Qué debe hacer el Orchestrator
agents/reviewer.md       → Qué debe hacer el Reviewer
rules.md                 → Reglas que debe cumplir el Reviewer
skills/*.md              → Skills que debe implementar el Orchestrator
```

La IA lee estos `.md` como instrucciones y actúa en consecuencia.

## Variables de Entorno

| Variable | Valor por defecto | Descripción |
|----------|-------------------|-------------|
| `MYINVESTOR_MODE` | `mock` | `mock` o `mcp` |
| `MCP_API_KEY` | `""` | API key para MCP real |
| `MODEL_PROVIDER` | `anthropic` | `anthropic` o `openai` |
| `ARTIFACT_DIR` | `.artifact` | Directorio de artefactos |
