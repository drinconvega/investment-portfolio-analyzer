# ARCHITECTURE — Portfolio AI Analyzer

## 1. Principios Arquitectónicos

1. **Separación de responsabilidades**: Agentes orquestan, no implementan lógica de negocio. Skills y herramientas implementan capacidades concretas.
2. **Conmutabilidad**: MCP real y Mock comparten interfaz. Se intercambian vía configuración.
3. **Persistencia por artefactos**: Cada fase del flujo produce un archivo JSON/MD que permite reanudación.
4. **Contexto mínimo**: Cada agente recibe solo el contexto necesario para su tarea.
5. **Modelo por tarea**: Cada agente usa el modelo más adecuado (costo vs. capacidad).

## 2. Vista General

```
┌─────────────────────────────────────────────────────────────────┐
│                        ORCHESTRATOR                             │
│  (modelo: claude-3-5-haiku)                                     │
│  Lee SPEC → genera PLAN → asigna tareas → invoca → llama       │
│  al Reviewer → gestiona gates → COMMIT                         │
└──────┬──────────┬──────────┬──────────┬──────────┬──────────────┘
       │          │          │          │          │
       ▼          ▼          ▼          ▼          ▼
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│  SKILL   │ │  TOOL    │ │  TOOL    │ │ REVIEWER │ │   APP    │
│ Portfolio│ │MyInvestor│ │MyInvestor│ │(modelo:  │ │ Portfolio│
│Normalizer│ │  MCP     │ │  Mock    │ │claude-3-5│ │ Analyzer │
│(Haiku)   │ │(Sonnet)  │ │(reglas)  │ │-sonnet)  │ │(ejecuta  │
│          │ │          │ │          │ │          │ │análisis) │
└──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘
```

## 3. Modelos por Tarea

| Agente / Componente | Modelo Propuesto | Justificación |
|---------------------|------------------|---------------|
| **Orchestrator** | `claude-3-5-haiku` | Tareas de coordinación: leer, planificar, invocar. No requiere razonamiento profundo. Bajo costo. |
| **Reviewer** | `claude-3-5-sonnet` | Requiere razonamiento crítico, detección de incumplimientos, validación de código y documentos. |
| **Skill portfolio-normalizer** | Reglas + `claude-3-5-haiku` | Validación ISIN, importes, formato: mayormente reglas deterministas. El modelo solo interviene si hay ambigüedad. |
| **Tool myinvestor-mcp** | `claude-3-5-sonnet` | Consulta a API externa. Requiere parsing de respuestas y estructuración. |
| **Tool myinvestor-mock** | Reglas | Devuelve datos prefijados. Sin modelo. |
| **AI Analyzer (src)** | `claude-3-5-sonnet` | Análisis financiero, detección de solapamientos, recomendaciones. Requiere el modelo más capaz. |

### 3.1 Impacto en Eficiencia de Tokens

| Escenario | Modelo único (ingenuo) | Modelo por tarea (optimizado) |
|-----------|----------------------|------------------------------|
| Orchestrator | Sonnet: ~2K tokens/tarea | Haiku: ~0.5K tokens/tarea |
| Normalizer | Sonnet: ~3K tokens/tarea | Reglas + Haiku: ~0.3K tokens |
| Reviewer | Sonnet: ~4K tokens/revisión | Sonnet: ~4K tokens (igual) |
| Analyzer | Sonnet: ~5K tokens/análisis | Sonnet: ~5K tokens (igual) |
| **Total estimado** | **~14K tokens/ciclo** | **~9.8K tokens/ciclo (30% ahorro)** |

Ver EFFICIENCY.md para desglose completo.

## 4. Arquitectura de Componentes

### 4.1 Orchestrator (definición en `agents/orchestrator.md`)

El archivo `orchestrator.md` contiene:

- **Rol**: Coordinador del flujo multiagente.
- **Modelo**: `claude-3-5-haiku`.
- **Bucle**: SPEC → PLAN → CODE → REVIEW → COMMIT.
- **Gates**: Puntos de control que requieren aprobación del Reviewer para avanzar.
- **Responsabilidades**: Leer SPEC, generar PLAN, invocar skills y herramientas, llamar al Reviewer, gestionar gates, aprobar commits.

La IA que actúa como Orchestrator lee este archivo .md y ejecuta el flujo según las instrucciones.

**Flujo interno del Orchestrator**:
1. Lee las specs en `specs/` (especialmente `specs/001-core.md`) y construye plan inicial.
2. Para cada tarea del plan: invoca skill o herramienta.
3. Tras cada fase, llama al Reviewer con el artefacto generado.
4. Si Reviewer → FAIL: cicla con feedback.
5. Si Reviewer → WARNING: registra y continúa.
6. Si Reviewer → PASS: avanza a siguiente fase.
7. Al completar todas las fases: COMMIT.

### 4.2 Reviewer (definición en `agents/reviewer.md`)

El archivo `reviewer.md` contiene:

- **Rol**: Auditor adversarial del flujo.
- **Modelo**: `claude-3-5-sonnet`.
- **Referencia**: `rules.md` (reglas de auditoría).
- **Output**: PASS, WARNING o FAIL con crítica detallada.

**Reglas de evaluación** (definidas en rules.md):
- JSON válido
- Código sigue la arquitectura
- Sin hardcodes innecesarios
- Tests correctos
- Tipado correcto
- HTML funcional
- Cobertura mínima
- Cumplimiento de SPEC
- Cumplimiento de ARCHITECTURE
- Cumplimiento de AGENTS

### 4.3 Skill: portfolio-normalizer

```
skills/
└── portfolio-normalizer.md   # Definición de la skill (auto-activable)
```

**Implementación**: Las skills se definen como documentos markdown con interfaz clara. El Orchestrator lee la skill y la ejecuta contra los datos.

**Auto-activación**: Si el Orchestrator detecta un archivo de entrada no procesado (CSV, Excel, Sheet) en el directorio de trabajo, invoca el skill automáticamente sin esperar instrucción explícita.

**Interfaz**:
```
Entrada:  archivo CSV/Excel/Sheet
Salida:   JSON normalizado (portfolio_normalized.json)
Validaciones: ISIN, importe > 0, sin duplicados, formato
```

**Lógica**:
1. Detectar tipo de archivo por extensión.
2. Parsear según formato.
3. Validar cada registro.
4. Calcular pesos porcentuales.
5. Escribir JSON de salida + metadata.

### 4.4 Tools: MyInvestor MCP y Mock

```
tools/
├── myinvestor_mcp/
│   ├── __init__.py
│   ├── client.py       # Cliente MCP
│   └── models.py       # Tipos compartidos
└── myinvestor_mock/
    ├── __init__.py
    ├── mock_data.py    # Datos prefijados
    └── models.py       # Mismos tipos que MCP
```

**Interfaz común**:
```python
class MyInvestorTool(ABC):
    def search_funds(query: str) -> List[FundSummary]
    def get_fund_details(isin: str) -> FundDetails
    def compare_funds(isins: List[str]) -> ComparisonResult
```

**Conmutación**:
```python
# config.py
MODE = os.getenv("MYINVESTOR_MODE", "mock")  # "mcp" o "mock"

if MODE == "mcp":
    from tools.myinvestor_mcp import MyInvestorMCP as MyInvestor
else:
    from tools.myinvestor_mock import MyInvestorMock as MyInvestor
```

### 4.5 Aplicación (src/)

```
src/
├── __init__.py
├── main.py              # Punto de entrada de la app
├── config.py            # Configuración unificada
├── loader/
│   ├── __init__.py
│   ├── csv_loader.py
│   ├── excel_loader.py
│   └── sheet_loader.py
├── normalizer/
│   ├── __init__.py      
│   └── validator.py     # Validación ISIN, importes, etc.
├── analyzer/
│   ├── __init__.py
│   ├── portfolio.py     # Cálculos de cartera (pesos, riesgo, diversificación)
│   ├── concentration.py # Concentración por gestora y geografía
│   └── overlap.py       # Detección de solapamientos
├── dashboard/
│   ├── __init__.py
│   ├── generator.py     # Genera HTML con Jinja2
│   └── templates/
│       └── dashboard.html  # Template Jinja2
└── ai/
    ├── __init__.py
    └── analyst.py       # Llamada al modelo para análisis y recomendaciones
```

## 5. Flujo de Datos Detallado

```
[CSV/Excel/Sheet]
       │
       ▼
src/loader/ ───> archivo temporal (raw)
       │
       ▼
skills/portfolio-normalizer ───> portfolio_normalized.json
       │
       ▼
tools/myinvestor_mcp o mock ───> portfolio_enriched.json
       │
       ▼
src/analyzer/ ───> portfolio_analysis.json
       │
       ▼
src/ai/analyst ───> recommendations.json
       │
       ▼
src/dashboard/generator ───> dashboard.html
```

### 5.1 Artefactos Persistentes

| Fase | Archivo | Propósito |
|------|---------|-----------|
| PLAN | `.artifact/plan.json` | Plan de trabajo generado |
| NORMALIZE | `.artifact/portfolio_normalized.json` | Datos normalizados |
| ENRICH | `.artifact/portfolio_enriched.json` | Datos enriquecidos con MCP |
| ANALYZE | `.artifact/portfolio_analysis.json` | Resultados del análisis |
| REVIEW | `.artifact/review_report.json` | Informe de revisión |
| DASHBOARD | `.artifact/dashboard.html` | Dashboard generado |
| STATE | `.artifact/state.json` | Estado del flujo (para reanudación) |

Los artefactos permiten:
- Reanudar el flujo desde cualquier fase.
- Comparar ejecuciones.
- Depurar sin repetir llamadas al modelo.

## 6. Sistema de Gates

Cada gate evalúa:

| Gate | Evalúa | Criterio de aprobación |
|------|--------|------------------------|
| SPEC → PLAN | Plan completo y coherente | Reviewer → PASS |
| PLAN → CODE | Skill/herramienta implementada según plan | Reviewer → PASS |
| CODE → REVIEW | Código correcto y testeado | Reviewer → PASS/WARNING |
| REVIEW → COMMIT | Todo el flujo completo | Reviewer → PASS |

Si un gate retorna FAIL:
1. Reviewer emite crítica detallada.
2. Orchestrator ajusta el plan o el código.
3. Se vuelve a ejecutar la fase.
4. Se reintenta el gate.
5. Máximo 3 reintentos por gate.

## 7. Estrategia de Persistencia y Reanudación

```
.artifact/
├── state.json           # {
│                        #   "phase": "code",
│                        #   "attempts": 2,
│                        #   "last_gate": "plan",
│                        #   "timestamp": "..."
│                        # }
├── plan.json
├── portfolio_normalized.json
├── portfolio_enriched.json
├── portfolio_analysis.json
├── review_report.json
└── dashboard.html
```

**Reanudación**: Al iniciar, el Orchestrator lee `state.json`. Si existe y está en una fase intermedia, retoma desde ahí sin repetir fases completadas.

## 8. Tecnologías y Dependencias

| Dependencia | Versión | Uso |
|-------------|---------|-----|
| Python | 3.12+ | Lenguaje base |
| pytest | 8.x | Testing |
| Jinja2 | 3.x | Template engine para dashboard |
| openpyxl | 3.x | Lectura de Excel |
| httpx | 0.x (opcional) | Cliente HTTP para MCP real |

**Justificación de cada dependencia**:
- **Jinja2**: Generación de HTML limpio y mantenible. Alternativa: f-strings, pero Jinja2 permite templates reutilizables y mejor separación.
- **openpyxl**: Única dependencia para Excel. Si no hay Excel, se puede omitir.
- **httpx**: Solo necesaria si se usa MCP real. No requerida para mock.
- **Sin base de datos**: Todo es JSON. Suficiente para el alcance.

## 9. Seguridad y Configuración

```python
# src/config.py

MYINVESTOR_MODE = os.getenv("MYINVESTOR_MODE", "mock")  # "mock" | "mcp"
MCP_API_KEY = os.getenv("MCP_API_KEY", "")               # Solo para MCP real
MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "anthropic")   # "anthropic" | "openai"
ARTIFACT_DIR = os.getenv("ARTIFACT_DIR", ".artifact")
```

Variables de entorno. Nunca hardcodeadas.

## 10. Decisión: Mock vs MCP Real

| Aspecto | Mock | MCP Real |
|---------|------|----------|
| Datos | Prefijados | Reales de MyInvestor |
| Dependencia | Ninguna | httpx + API key |
| Velocidad | Instantáneo | Latencia de red |
| Testing | Ideal | Requiere mocking |
| Entrega | Incluido siempre | Opcional |

**Por defecto**: Mock. Con `MYINVESTOR_MODE=mcp` se activa el real.

## 11. Resumen de Decisión Arquitectónica

| Decisión | Opción elegida | Alternativa descartada | Motivo |
|----------|---------------|----------------------|--------|
| Lenguaje | Python | TypeScript/Node | Simplicidad, librerías financieras, pytest |
| Frontend | HTML+CSS+Jinja2 | React/Vue | Sin servidor, auto-contenido, máxima nota |
| Persistencia | JSON (archivos) | SQLite/Postgres | Suficiente, sin setup, reanudable |
| Modelo IA | Claude por tarea (Haiku/Sonnet) | Modelo único | 30% ahorro de tokens, mejor calidad por tarea |
| MCP | Conmutable mock/real | Solo real | Entrega offline, testing, flexibilidad |
| Tests | Pytest | unittest | Más simple, mejor output, fixture support |
