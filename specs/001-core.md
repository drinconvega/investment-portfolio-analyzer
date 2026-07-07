# SPEC — Portfolio AI Analyzer

## 1. Descripción del Proyecto

**Portfolio AI Analyzer** es un sistema multiagente que permite analizar carteras de inversión. El usuario introduce su cartera (Google Sheet, CSV o Excel), el sistema la normaliza, consulta datos de los fondos mediante una API externa (MyInvestor o su simulador Mock), realiza un análisis con IA, y genera un dashboard HTML con resultados visuales y recomendaciones.

## 2. Objetivos

1. Recibir datos de cartera desde múltiples formatos (Google Sheet, CSV, Excel).
2. Normalizar los datos a un JSON interno consistente.
3. Enriquecer los datos consultando información detallada de fondos.
4. Analizar la cartera: pesos, diversificación, riesgo, concentración, solapamientos.
5. Generar un dashboard HTML autónomo con resultados y recomendaciones IA.
6. Demostrar un flujo multiagente con orquestación, revisión y gates de aprobación.
7. Demostrar eficiencia de tokens comparando flujo ingenuo vs. optimizado.

## 3. Requisitos Funcionales

| ID     | Descripción |
|--------|-------------|
| RF-01  | El sistema debe aceptar entrada desde Google Sheet (CSV exportable), archivo CSV y archivo Excel. |
| RF-02  | El sistema debe validar que cada fondo tenga ISIN, nombre e importe. |
| RF-03  | El sistema debe rechazar ISINs inválidos, importes <= 0 y registros duplicados. |
| RF-04  | El sistema debe convertir cualquier entrada a un JSON normalizado con esquema fijo. |
| RF-05  | El sistema debe consultar datos de cada fondo (categoría, riesgo, geografía, gestora) desde MyInvestor MCP o su Mock. |
| RF-06  | El sistema debe permitir conmutar entre MCP real y Mock mediante configuración (variable de entorno o archivo). |
| RF-07  | El sistema debe calcular peso porcentual de cada fondo sobre el total. |
| RF-08  | El sistema debe calcular distribución de activos (renta variable, renta fija, mixto, etc.). |
| RF-09  | El sistema debe estimar riesgo global de la cartera. |
| RF-10  | El sistema debe calcular diversificación (número de fondos, correlación estimada). |
| RF-11  | El sistema debe detectar concentración por gestora. |
| RF-12  | El sistema debe detectar concentración geográfica. |
| RF-13  | El sistema debe detectar solapamientos entre fondos. |
| RF-14  | El sistema debe generar alertas automáticas (excesiva concentración, riesgo alto, etc.). |
| RF-15  | El sistema debe generar recomendaciones basadas en IA. |
| RF-16  | El sistema debe generar un dashboard HTML auto-contenido (sin servidor). |
| RF-17  | El sistema debe ejecutar un flujo multiagente: SPEC → PLAN → CODE → REVIEW → COMMIT. |
| RF-18  | El sistema debe incluir un gate de aprobación entre cada fase del flujo. |
| RF-19  | El skill `portfolio-normalizer` debe ser auto-activable. |
| RF-20  | El reviewer debe emitir PASS, WARNING o FAIL tras cada revisión. |
| RF-21  | El sistema debe persistir artefactos entre fases para permitir reanudación. |
| RF-22  | El sistema debe incluir una comparativa cuantificable de eficiencia de tokens. |

## 4. Requisitos No Funcionales

| ID      | Descripción |
|---------|-------------|
| RNF-01  | Stack: Python puro. Sin frameworks web. Sin bases de datos. |
| RNF-02  | Frontend: HTML + CSS + Jinja2 (opcional). Sin JavaScript frameworks. |
| RNF-03  | Testing: Pytest con cobertura mínima del 80 %. |
| RNF-04  | Tipado: Type hints en todas las funciones. |
| RNF-05  | Código modular: separación clara entre agentes, skills, herramientas y lógica de negocio. |
| RNF-06  | Documentación: specs/001-core.md, ARCHITECTURE.md, AGENTS.md, EFFICIENCY.md obligatorios. |
| RNF-07  | Sin dependencias externas no justificadas. |
| RNF-08  | El dashboard HTML debe ser visualizable directamente en navegador (sin servidor). |

## 5. Arquitectura del Sistema

### 5.1 Flujo Multiagente

```
SPEC ──gate──> PLAN ──gate──> CODE ──gate──> REVIEW ──gate──> COMMIT
  ^                                                        |
  └─────────────────────── ciclo ──────────────────────────┘
```

Cada fase produce un artefacto que persiste en disco (JSON/MD). Si una fase falla en el gate, se cicla hasta que pase.

### 5.2 Componentes

| Componente | Responsabilidad |
|------------|-----------------|
| **Orchestrator** | Coordina el flujo, invoca skills y herramientas, llama al Reviewer, gestiona gates y aprueba commits. Sin lógica de negocio. |
| **Reviewer** | Auditor adversarial. Revisa diffs, emite crítica, detecta incumplimientos. Resultado: PASS / WARNING / FAIL. |
| **Skill: portfolio-normalizer** | Normaliza datos de entrada a JSON. Validaciones: ISIN, importe, duplicados, formato. Auto-activable. |
| **Tool: myinvestor-mcp** | Cliente para el MCP oficial de MyInvestor. Consulta: search_funds, get_fund_details, compare_funds. |
| **Tool: myinvestor-mock** | Simulación del MCP con datos prefijados. Misma interfaz. Conmutable por config. |

### 5.3 Flujo de Datos (Aplicación)

```
[CSV/Excel/Sheet] ──> portfolio-normalizer ──> JSON normalizado
                                                      │
                                                      v
                                          myinvestor-mcp/mock ──> Funds Enriched
                                                      │
                                                      v
                                              AI Analyzer ──> Dashboard HTML
```

## 6. Esquema de Datos

### 6.1 JSON Normalizado (Salida del Skill)

```json
{
  "portfolio": {
    "total_invested": 23000,
    "currency": "EUR",
    "funds": [
      {
        "isin": "IE00B4L5Y983",
        "name": "Vanguard S&P500",
        "amount": 10000,
        "weight_pct": 43.48
      }
    ]
  },
  "metadata": {
    "source": "csv",
    "source_file": "portfolio.csv",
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

### 6.2 JSON Enriquecido (Salida tras MCP)

```json
{
  "isin": "IE00B4L5Y983",
  "name": "Vanguard S&P500",
  "amount": 10000,
  "weight_pct": 43.48,
  "fund_details": {
    "category": "Renta Variable",
    "risk_level": 6,
    "geography": ["EE.UU.", "Global"],
    "management_company": "Vanguard",
    "ter": 0.07,
    "currency": "USD",
    "asset_allocation": {
      "equity_pct": 99.5,
      "fixed_income_pct": 0.0,
      "other_pct": 0.5
    }
  }
}
```

## 7. Dashboard HTML

El dashboard debe contener:

- **Header**: Título, fecha, total invertido
- **Tabla de fondos**: ISIN, nombre, importe, peso %, categoría, riesgo
- **Gráfico distribución**: Barras o tabla de tipos de activo
- **Métrica de riesgo**: Score numérico + etiqueta (Bajo/Medio/Alto)
- **Concentración por gestora**: Tabla o gráfico
- **Concentración geográfica**: Tabla
- **Solapamientos**: Lista de solapamientos detectados
- **Alertas**: Lista de alertas generadas
- **Recomendaciones IA**: Texto generado por análisis
- **Footer**: Generado por Portfolio AI Analyzer

## 8. Skills

### portfolio-normalizer

**Entrada**: CSV, Excel o Google Sheet exportado.

**Salida**: JSON normalizado.

**Validaciones**:
- ISIN: 12 caracteres alfanuméricos (2 letras + 10 alfanuméricos).
- Importe: numérico, > 0.
- Sin duplicados de ISIN.
- Nombre no vacío.
- Archivo no vacío.

**Auto-activable**: Si el sistema detecta un archivo de entrada sin procesar, invoca el skill automáticamente.

## 9. Herramientas

### myinvestor-mcp

Implementa:

- `search_funds(query: str) -> List[FundSummary]`
- `get_fund_details(isin: str) -> FundDetails`
- `compare_funds(isins: List[str]) -> ComparisonResult`

### myinvestor-mock

Misma interfaz que myinvestor-mcp. Devuelve datos prefijados para cada ISIN conocido. Permite ejecución offline y testing.

**Conmutación**: Mediante variable de entorno `MYINVESTOR_MODE=mock|mcp` o archivo de configuración.

## 10. Eficiencia de Tokens

El sistema debe demostrar:

| Aspecto | Flujo Ingenuo | Flujo Optimizado |
|---------|---------------|-------------------|
| Modelo | Un solo modelo para todo | Modelo específico por tarea |
| Contexto | Todo el historial en cada paso | Contexto mínimo por agente |
| Persistencia | Sin artefactos | Artefactos en disco |
| Skills | Sin reutilización | Skill auto-activable |
| Costo estimado | Alto | Reducido (X %) |

Ver EFFICIENCY.md para detalle cuantificable.

## 11. Entregables

| Archivo | Descripción |
|---------|-------------|
| `README.md` | Qué hace el producto |
| `specs/001-core.md` | Especificación base del proyecto |
| `ARCHITECTURE.md` | Cómo está construido (modelos por tarea) |
| `AGENTS.md` | Instalar, usar y reproducir con IA |
| `agents/orchestrator.md` | Rol, modelo, bucle y gates |
| `agents/reviewer.md` | Rol, modelo y referencia a rules.md |
| `rules.md` | Reglas del auditor (PASS/WARN/FAIL) |
| `skills/portfolio-normalizer.md` | Skill reutilizable (auto-activable) |
| `tools/myinvestor_mcp/` | Cliente MCP real (módulo Python) |
| `tools/myinvestor_mock/` | Mock API conmutable (módulo Python) |
| `src/` | Código fuente de la aplicación |
| `tests/` | Tests con pytest |
| `tests/golden.jsonl` | Dataset de validación (si aplica) |
| `EFFICIENCY.md` | Tokens: línea base vs. optimizado |

## 12. Criterios de Evaluación (Práctica)

| Criterio | Peso estimado |
|----------|---------------|
| Orquestación multiagente completa | 25 % |
| Skills + herramientas implementadas | 20 % |
| Eficiencia de tokens demostrada | 15 % |
| Calidad de la documentación | 15 % |
| Aplicación funcional (dashboard) | 15 % |
| Testing y calidad del código | 10 % |

## 13. Riesgos y Mitigaciones

| Riesgo | Impacto | Mitigación |
|--------|---------|------------|
| MCP real no disponible | Alto | Mock completo y conmutable |
| Complejidad excesiva | Medio | Stack mínimo: Python puro + Jinja2 |
| Tiempo limitado | Alto | Priorizar core funcional, iterar después |
| Token overhead en agentes | Medio | Diseño por contexto mínimo y artefactos |

## 14. Glosario

| Término | Definición |
|---------|------------|
| ISIN | International Securities Identification Number. Código de 12 caracteres que identifica un valor financiero. |
| MCP | Model Context Protocol. Protocolo para que modelos de IA interactúen con herramientas externas. |
| TER | Total Expense Ratio. Comisión total anual de un fondo. |
| Gate | Punto de control en el flujo que debe ser aprobado para avanzar. |
| Skill | Capacidad reutilizable que el sistema puede invocar. |
