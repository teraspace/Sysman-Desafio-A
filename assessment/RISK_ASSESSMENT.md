# Evaluación de riesgos

Los niveles expresan prioridad de caracterización del fixture, no probabilidad ni severidad del ERP real.

| ID | Nivel | Hallazgo y evidencia | Estado | Siguiente comprobación segura |
|---|---|---|---|---|
| LEGACY-001 | Bloqueante para la ruta de stock | `TRG_STOCK_ALERT_CHECK` está `INVALID`; `exports/errors.csv` muestra `PLS-00405` y la fuente exportada contiene la subconsulta dentro de `IF`. | Compilación inválida **OBSERVADA**; consecuencia runtime **PENDIENTE DE REPRODUCIR** | Ver [`LEGACY_DEFECTS.md`](LEGACY_DEFECTS.md) y [`CHARACTERIZATION_PLAN.md`](CHARACTERIZATION_PLAN.md); no editar la evidencia baseline. |
| R-02 | Alto | La seed está parcial: cuatro tablas tienen 2 filas y cuatro aparecen con 0 en las estadísticas posteriores al fallo. | **OBSERVADO** | Aprobar y construir un fixture limpio/restaurable antes de pruebas de comportamiento. |
| R-03 | Alto | `LOG_TXN`, dos triggers y rutinas contienen transacciones autónomas y commits internos; cancelación puede actualizar existencias y registrar auditoría en una transacción distinta. | Código **OBSERVADO**; divergencia ante rollback **INFERIDA** | Caracterizar commit/rollback en una copia aislada con aserciones explícitas. |
| R-04 | Alto | `RUN_REORDER_SCAN` inserta una alerta en cada pasada para cada stock bajo mínimo; no consulta alertas existentes ni hay constraint única por producto/bodega/estado. El trigger inválido sí intenta evitar duplicados. | **OBSERVADO EN CÓDIGO**; duplicación bajo repetición **INFERIDA** | Probar dos ejecuciones y concurrencia en datos restaurables; acordar idempotencia esperada. |
| R-05 | Alto | Pronóstico: el comentario asigna peso 30 al día anterior, pero la fórmula con diferencia de fechas asigna 29; el denominador suma pesos solo de días con transacciones `ISSUE`. | Diferencia de comentario/código **OBSERVADA**; impacto comercial **PENDIENTE** | Business Analyst debe definir días sin consumo, día actual y límites del lookback antes de corregir o migrar. |
| R-06 | Medio/alto | `LOW_STOCK_ALERTS` y `STOCK_TXN_LOG` no declaran FKs a producto/bodega; podrían quedar filas huérfanas si se borran padres. | Constraints ausentes **OBSERVADO**; consecuencia **INFERIDA** | Confirmar políticas de borrado y consultar datos en una copia controlada. |
| R-07 | Medio/alto | `PLACE_ORDER` y `RECEIVE_STOCK` confirman internamente. La auditoría autónoma puede separarse de la transacción que llama. | **OBSERVADO** | Definir propietario de transacción y contrato de auditoría antes de extraer. |
| R-08 | Medio | La API PL/SQL acepta cantidades `NUMBER` sin escala declarada; `ORDER_ITEMS.QTY_ORDERED` es `NUMBER(8,0)` y la constraint solo exige `> 0`. | **OBSERVADO**; redondeo/rechazo de fracciones **PENDIENTE DE VALIDAR** | Caracterizar cantidades fraccionarias, cero, negativas y límites de precisión. |
| R-09 | Alto para estimar modernización | No hay métricas de llamadas, historial de cambios, cobertura por aserciones ni carga representativa en el export. | Ausencia de evidencia del laboratorio **OBSERVADA** | Obtener telemetría y suites autorizadas del sistema real; no marcar objetos como obsoletos por no verlos. |
| R-10 | Alto para siguiente fase | No existe evidencia de un usuario `PILOT_TEST`, una copia limpia restaurable ni una conversión Java/PostgreSQL ejecutada. | **OBSERVADO** | Presentar el plan de piloto y sus dependencias para aprobación específica. |
| R-11 | Alto para extrapolación | La referencia es un proyecto público pequeño y sintético, no código ni volúmenes de Sysman. | **OBSERVADO** | Usarlo para demostrar método; tratar cualquier extrapolación al ERP como hipótesis hasta hacer discovery autorizado. |

## Limitación de decisión

No se ejecutaron procedimientos de negocio para comprobar hipótesis, no se parcheó el trigger inválido y no se comenzó el piloto. Las reglas descritas en [`BUSINESS_RULES.md`](BUSINESS_RULES.md) son extracción estática pendiente de revisión funcional.
