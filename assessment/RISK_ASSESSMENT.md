# Evaluación de riesgos

Los niveles expresan prioridad de caracterización del fixture, no probabilidad ni severidad del ERP real.

| ID | Nivel | Hallazgo y evidencia | Estado | Siguiente comprobación segura |
|---|---|---|---|---|
| LEGACY-001 | Bloqueante para la ruta de stock | `TRG_STOCK_ALERT_CHECK` está `INVALID`; `PLS-00405` exportado y `ORA-04098` observado en instalación inicial y en `CHAR_BASELINE`. | Defecto y fallo runtime **REPRODUCIDOS**; parche técnico candidate compila/pasa fixture, BA pendiente | Ver [`LEGACY_DEFECTS.md`](LEGACY_DEFECTS.md); validar regla y concurrencia antes de piloto. `SRC_OWNER` no se modificó. |
| R-02 | Alto | La seed parcial permanece solo en `SRC_OWNER`; `seed-v2` completa y reproducible está en ambos schemas `CHAR_*`. | **OBSERVADO** | No repetir la seed original; restaurar únicamente los esquemas `CHAR_*` con su runbook. |
| R-03 | Alto | `LOG_TXN`, dos triggers y rutinas contienen transacciones autónomas y commits internos; tests confirmaron log, cancelación y resolución en fixtures sintéticos. | Mecanismos **OBSERVADOS**; recuperación ante fallos externos/concurrencia sigue pendiente | Acordar commit/rollback y probar fallos parciales antes de migrar. |
| R-04 | Alto | `RUN_REORDER_SCAN` no consulta alertas abiertas; `C-16` observó duplicado y piso de cantidad, frente al trigger candidate. | Discrepancia **OBSERVADA en fixture**; intención funcional pendiente | BA debe decidir idempotencia y política de sugerido; concurrencia no fue probada. |
| R-05 | Alto | Pronóstico: el comentario asigna peso 30 al día anterior, pero la fórmula asigna 29; el denominador suma solo días con `ISSUE`. La prueba comprobó una salida sintética de 64. | Diferencia código/comentario **OBSERVADA**; política comercial **PENDIENTE** | BA debe definir días vacíos, día actual, límite lookback y tratamiento de lead time antes de cambiar o migrar. |
| R-06 | Medio/alto | `LOW_STOCK_ALERTS` y `STOCK_TXN_LOG` no declaran FKs a producto/bodega; podrían quedar filas huérfanas si se borran padres. | Constraints ausentes **OBSERVADO**; consecuencia **INFERIDA** | Confirmar políticas de borrado y consultar datos en una copia controlada. |
| R-07 | Medio/alto | `PLACE_ORDER` y `RECEIVE_STOCK` confirman internamente. La auditoría autónoma puede separarse de la transacción que llama. | **OBSERVADO** | Definir propietario de transacción y contrato de auditoría antes de extraer. |
| R-08 | Medio | La API PL/SQL acepta cantidades `NUMBER` sin escala declarada; `ORDER_ITEMS.QTY_ORDERED` es `NUMBER(8,0)` y la constraint solo exige `> 0`. | **OBSERVADO**; redondeo/rechazo de fracciones **PENDIENTE DE VALIDAR** | Caracterizar cantidades fraccionarias, cero, negativas y límites de precisión. |
| R-09 | Alto para estimar modernización | `DBMS_PROFILER` midió líneas solo en las suites sintéticas; no hay telemetría histórica, frecuencia de llamadas ni carga representativa. | Cobertura local **OBSERVADA**; uso real **DESCONOCIDO** | Obtener telemetría autorizada del sistema real; no inferir ausencia de uso ni representatividad del ERP. |
| R-10 | Alto para siguiente fase | Existen esquemas `CHAR_*`, seed y restauración verificadas; no hay equivalencia Java ni piloto PostgreSQL ejecutado. | **OBSERVADO** | Resolver decisiones BA y presentar alcance Java separado para aprobación específica. |
| R-11 | Alto para extrapolación | La referencia es un proyecto público pequeño y sintético, no código ni volúmenes de Sysman. | **OBSERVADO** | Usarlo para demostrar método; tratar cualquier extrapolación al ERP como hipótesis hasta hacer discovery autorizado. |
| R-12 | Alto de capacidad local | Oracle está limitado a 2.5 GiB y llegó a 2.435 GiB durante la prueba; `postgresql@17` era un servicio preexistente activo del host. | **OBSERVADO**; este trabajo no inició ni consultó PostgreSQL | No iniciar otra base en paralelo; no detener ni cambiar servicios externos sin decisión explícita. |

## Limitación de decisión

Se ejecutaron rutinas solo en los schemas `CHAR_*` con datos ficticios. La salida confirma comportamiento del fixture, no reglas aprobadas ni impacto de producción. El parche queda solo en `CHAR_CANDIDATE`; no se tocó `SRC_OWNER`, no se inició Java/PostgreSQL y quedan decisiones BA pendientes.
