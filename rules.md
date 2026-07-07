# Rules — Reglas de Auditoría del Reviewer

## 1. JSON Válido

- RFC 8259 compliant.
- Sin trailing commas.
- Sin comentarios.
- Sin valores `undefined`.
- Tipos correctos (strings con comillas dobles, números sin comillas).

## 2. Arquitectura

- El código respeta la estructura definida en ARCHITECTURE.md.
- Skills en `skills/*.md`, tools en `tools/`, app en `src/`.
- Agentes en `agents/*.md`, no como código Python.

## 3. Sin Hardcodes

- No hay API keys en el código.
- No hay rutas absolutas del sistema de archivos local.
- No hay configuraciones específicas del desarrollador.
- Las variables de entorno se usan para configuración.
- Los valores por defecto son seguros (modo mock).

## 4. Tests Correctos

- Tests ejecutables con `pytest`.
- Cada test tiene un nombre descriptivo.
- Tests unitarios para lógica de negocio.
- Tests para casos borde (ISIN inválido, importe cero, archivo vacío).
- Cobertura mínima: 80 % en módulos core.

## 5. Tipado Correcto

- Type hints en todas las funciones y métodos.
- Uso de `typing` module (`List`, `Dict`, `Optional`, etc.).
- Clases con `@dataclass` o `TypedDict` para estructuras de datos.
- Sin `Any` a menos que sea estrictamente necesario.

## 6. HTML Funcional

- El dashboard debe abrirse directamente en el navegador (sin servidor).
- CSS inline o embebido en `<style>`.
- Sin dependencias externas (CDN, scripts remotos).
- Tablas con datos de la cartera.
- Secciones: distribución, riesgo, concentración, solapamientos, alertas, recomendaciones.
- Diseño responsive básico.

## 7. Cobertura Mínima

- Mínimo 80 % de cobertura en `src/analyzer/`.
- Mínimo 80 % de cobertura en `src/normalizer/`.
- Al menos un test de integración que ejecute el flujo completo.

## 8. Cumplimiento de Specs

- Todos los requisitos funcionales y no funcionales definidos en `specs/` están implementados.
- Para la spec core: RF-01 a RF-22 y RNF-01 a RNF-08.
- No hay funcionalidades no especificadas que añadan complejidad innecesaria.
- Cada nueva feature debe tener su spec en `specs/` antes de implementarse.

## 9. Cumplimiento de ARCHITECTURE

- La implementación respeta la arquitectura de componentes.
- Los agentes se definen en `.md`, no en código.
- La conmutación mock/mcp funciona por variable de entorno.
- Los artefactos se persisten en `.artifact/`.

## 10. Cumplimiento de AGENTS

- El flujo Orchestrator sigue lo definido en `agents/orchestrator.md`.
- El Reviewer sigue lo definido en `agents/reviewer.md`.
- Los gates se respetan.
- Los artefactos se persisten entre fases.

## Checklist de Revisión

```
[ ] RF-01: Entrada múltiples formatos (especificado en specs/001-core.md)
[ ] RF-02: Validación ISIN, nombre, importe
[ ] RF-03: Rechazo ISIN inválido, importe <= 0, duplicados
[ ] RF-04: JSON normalizado con esquema fijo
[ ] RF-05: Consulta MCP/Mock por fund_details
[ ] RF-06: Conmutación mock/mcp por config
[ ] RF-07: Cálculo peso porcentual
[ ] RF-08: Distribución de activos
[ ] RF-09: Riesgo estimado
[ ] RF-10: Diversificación
[ ] RF-11: Concentración por gestora
[ ] RF-12: Concentración geográfica
[ ] RF-13: Solapamientos detectados
[ ] RF-14: Alertas automáticas
[ ] RF-15: Recomendaciones IA
[ ] RF-16: Dashboard HTML auto-contenido
[ ] RF-17: Flujo multiagente completo
[ ] RF-18: Gates de aprobación
[ ] RF-19: Skill auto-activable
[ ] RF-20: Reviewer PASS/WARNING/FAIL
[ ] RF-21: Artefactos persistentes
[ ] RF-22: Comparativa eficiencia de tokens
```

Marcar cada requisito como cumplido o incumplido en el informe de revisión.
