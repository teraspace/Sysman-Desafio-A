# Informe de validación de propuesta asistida por IA

**Estado:** la propuesta mínima PL/SQL para `LEGACY-001` se validó técnicamente en `CHAR_CANDIDATE`; sigue siendo hipótesis. No se generó ni comparó una conversión Java, y no hay aprobación de BA.

## Propuesta y fuente

`TRG_STOCK_ALERT_CHECK` original se recuperó exclusivamente mediante exports Oracle. La propuesta del asistente mueve la lectura de `REORDER_MIN` a un `SELECT INTO` en `AFTER EACH ROW`, manteniendo `<=`, la colección compound, la deduplicación y el momento `AFTER STATEMENT`. Procedencia, contexto y límites en [`AI_PROPOSAL_LEGACY-001.md`](AI_PROPOSAL_LEGACY-001.md).

## Resultados

| Comprobación | Baseline | Candidate |
|---|---|---|
| Estado de trigger | `INVALID`; `PLS-00405` | `VALID`; cero errores |
| Runtime en actualización de stock | `PLACE_ORDER` obtiene `ORA-04098`; stock/orden revierten | Actualizaciones sintéticas ejecutadas; trigger generó alertas según la fuente candidate |
| Aserciones de caracterización | 6/6, resultado de error esperado | 19/19 |
| Seed sintética | 8/8 conteos | 8/8 conteos |
| DBMS_PROFILER línea | 11/69 (15.94%) en unidades válidas; trigger inválido N/A | 84/87 (96.55%) |

El fixture candidate verificó forecast 64 para dos consumos relativos y fallback sin demanda 0 (`C-01`, `C-02`). Esta es ejecución Oracle, no equivalencia Java ni validación de la política comercial. `C-16` confirmó que `RUN_REORDER_SCAN` duplica alertas y aplica piso 5 al mismo producto donde el trigger guardó forecast 0. Los números de línea no miden ramas; no se probó concurrencia.

Ver los resultados fila por fila en [`evidence/assertion_matrix.csv`](evidence/assertion_matrix.csv), la matriz por artefacto en [`evidence/coverage_matrix.csv`](evidence/coverage_matrix.csv) y la síntesis en [`COVERAGE_REPORT.md`](COVERAGE_REPORT.md).

## Revisión pendiente

- BA/responsable funcional: cruce de umbral, alertas resueltas, duplicados concurrentes, relación entre trigger y scan, forecast y límite transaccional.
- Desarrollador PL/SQL: revisar el costo del `SELECT INTO` por fila y su manejo de `NO_DATA_FOUND`.
- Java: no iniciado; no hay conversión ni resultado comparativo.
- PostgreSQL: no iniciado ni usado.

No se presenta la salida del modelo como hecho o aprobación; las aserciones solo muestran el comportamiento de este código con datos sintéticos.

## Límites y pendientes al cierre del Desafío A

- **OBSERVADO:** se caracterizó un fixture público MIT, no un ERP Sysman. La seed v2 es ficticia; el inventario estadístico original fue un corte posterior a una seed parcial.
- **NO MEDIDO:** latencia, throughput, carga máxima, concurrencia, cobertura de ramas/condiciones y telemetría histórica de usuarios. DBMS_PROFILER aporta líneas ejecutadas en las suites sintéticas.
- **PENDIENTE DE VALIDAR por BA:** alerta ante cualquier update bajo o solo cruce del umbral; tratamiento de alertas resueltas; clave e idempotencia concurrente; diferencia trigger/scan; pesos, ventana y lead time del forecast; límites de commit, rollback y auditoría autónoma.
- **NO EJECUTADO:** conversión/equivalencia Java, despliegue, pruebas de cutover, rollback de producción, certificación PostgreSQL o carga con datos empresariales.
- **NO VERIFICADO:** tokens y costo facturable de la asistencia de IA de esta sesión. El escenario API en COST_ESTIMATION.md es una proyección, no una factura ni autorización de gasto.

La síntesis y el índice de evidencias están en FINAL_HANDOFF.md.
