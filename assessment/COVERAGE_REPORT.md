# Cobertura y resultados de caracterización

**Estado:** ejecutado en `CHAR_BASELINE` y `CHAR_CANDIDATE` dentro de `FREEPDB1`. Todos los datos son sintéticos. La suite no usó LLM en tiempo de ejecución.

## Resultado de línea

| Variante | Líneas ejecutables instrumentadas | Líneas ejecutadas | Cobertura de línea |
|---|---:|---:|---:|
| Baseline válido | 69 | 11 | 15.94% |
| Candidate corregido | 87 | 84 | 96.55% |

La matriz por artefacto, líneas no ejecutadas y denominadores están en [`evidence/coverage_matrix.csv`](evidence/coverage_matrix.csv), [`evidence/profiler_line_details.csv`](evidence/profiler_line_details.csv) y [`evidence/profiler_raw.txt`](evidence/profiler_raw.txt). El registro de cada aserción y su regla está en [`evidence/assertion_matrix.csv`](evidence/assertion_matrix.csv); la cobertura de reglas está en [`evidence/business_rule_coverage.csv`](evidence/business_rule_coverage.csv). El denominador es el número de líneas que `DBMS_PROFILER` instrumentó en el artefacto. Para triggers válidos no ejecutados en baseline se usó la instrumentación del mismo fuente en candidate; `TRG_STOCK_ALERT_CHECK` inválido no tiene denominador ejecutable. La especificación del paquete no es ejecutable. Los números de líneas de fuente se muestran aparte en la matriz.

Esto es cobertura por línea, no cobertura de ramas ni de condiciones. El profiler también registró bloques anónimos de la harness; están excluidos de la cobertura de artefactos del producto.

## Cobertura de reglas

Las reglas BR-001 a BR-007 tuvieron al menos una aserción de ejecución en candidate; BR-005/LEGACY-001 sigue siendo una regla candidata, no una política funcional aprobada. BR-008 (vistas) no se probó. En BR-009 se validaron inserciones sintéticas compatibles con las restricciones, pero no pruebas negativas exhaustivas. El detalle está en [`evidence/business_rule_coverage.csv`](evidence/business_rule_coverage.csv).

## Cobertura por aserciones

- Seed v2: 8/8 conteos exactos pasaron en cada esquema; las ocho tablas contienen filas ficticias.
- Baseline: 6/6 aserciones pasaron, incluida compilación inválida esperada, error runtime ORA-04098 y rollback de stock/orden.
- Candidate: compilación 1/1 y suite 19/19 aserciones pasaron.
- El estado PASS demuestra la salida observada de este fixture; no constituye aprobación del BA ni valida todas las decisiones de negocio.

## Comportamiento observado y discrepancias

- **Baseline:** el trigger se compiló `INVALID` con `PLS-00405`; al llamar `PLACE_ORDER`, el update terminó en `ORA-04098`. La cantidad y las filas de orden quedaron iguales al estado previo por el rollback del paquete.
- **Candidate:** `TRG_STOCK_ALERT_CHECK` compiló `VALID`; stock igual al mínimo crea una alerta; sobre el mínimo no; alerta abierta evita duplicado secuencial; historial solo resuelto permite insertar una nueva alerta; un update de dos filas creó ambas alertas.
- **Discrepancia confirmada en el fixture:** `RUN_REORDER_SCAN` insertó otra alerta aun existiendo una abierta y aplicó `GREATEST(pronóstico, reorder_min)`. El trigger candidate evita la duplicación secuencial y guarda el pronóstico sin ese piso. La prueba constata comportamiento del fuente; BA debe decidir si es divergencia intencional.
- **Límites transaccionales:** el rollback explícito revirtió el update y preservó la alerta previa. Los procedimientos que hacen `COMMIT` y los triggers/transacciones autónomas produjeron los efectos afirmados por las aserciones; no se midió concurrencia.
- Las invocaciones se cuentan desde el harness y los eventos DML conocidos, no desde telemetría histórica. El detalle está en `coverage_matrix.csv`.

## Decisiones funcionales pendientes

1. Alertar ante cualquier update que deje stock bajo o solo al cruzar el umbral.
2. Mantener una alerta resuelta y crear otra cuando el stock vuelve a quedar bajo.
3. Definir unicidad lógica y comportamiento de dos sesiones concurrentes.
4. Alinear o diferenciar la deduplicación y cantidad sugerida de `RUN_REORDER_SCAN`.
5. Confirmar pesos/días del forecast y el tratamiento de proveedor/lead time/lookback.
6. Aprobar el límite de commit y las transacciones autónomas de orden, recepción, cancelación y log.

No se registró aprobación de BA. No se inició Java ni PostgreSQL.
