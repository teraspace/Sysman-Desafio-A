# Propuesta de piloto Java (no iniciado)

**Estado:** proceso representativo seleccionado; caracterización Oracle completada en esquemas aislados de la instancia existente. El usuario indicó que aún no se inicie Java ni PostgreSQL. `missions/PILOT.md` requiere aprobación específica del piloto.

## Proceso representativo seleccionado

**Evaluar stock bajo y registrar alerta:** al actualizar `PRODUCT_STOCK`, comparar `QTY_ON_HAND` con `PRODUCTS.REORDER_MIN`; cuando aplica, verificar alerta abierta, calcular cantidad sugerida con `PKG_INVENTORY.FORECAST_REORDER_QTY` y escribir `LOW_STOCK_ALERTS`.

La ruta es representativa porque involucra una regla, tres tablas, un trigger compound, deduplicación y un cálculo. El cambio candidate compiló y pasó pruebas deterministas sintéticas. La frecuencia y criticidad en un ERP real son desconocidas; no se afirma representatividad estadística.

## Alcance Java propuesto

- Caso de uso `EvaluateLowStock` con dominio independiente del motor.
- Puerto de lectura de stock/mínimo, consulta de alerta abierta y forecast; puerto de escritura de alerta.
- Adaptador Oracle como persistencia inicial; no escribir en Discovery ni en `SRC_OWNER`.
- Retirar el trigger únicamente en un esquema experimental si BA y pruebas aprueban el cambio de límites transaccionales.
- Contrato REST solo si la demostración lo necesita; sería ficticio porque los exports no contienen una API real.
- PostgreSQL queda para otra etapa, secuencial y sujeta a aprobación; no es necesario para demostrar extracción inicial.

## Decisiones que bloquean el piloto

El BA/responsable funcional debe validar alertar por todo update bajo o solo por cruce; crear una alerta nueva ante historial resuelto; clave lógica y carreras concurrentes; la diferencia entre trigger y `RUN_REORDER_SCAN` (duplicación y piso de sugerido); pesos/ventana/fallback del forecast; y efectos autónomos/commit.

Las pruebas candidate observan el código actual, no resuelven estas decisiones ni equivalen a aprobación BA. No mover la regla ni cambiar su semántica hasta que las decisiones queden registradas.

## Criterios de aceptación a proponer

1. Requisitos firmados por BA y contrato/error semantics aprobados.
2. Pruebas deterministas cubren arriba/igual/debajo del mínimo, abierta/resuelta, multi-row, rollback, concurrencia acordada, pedidos y recepciones.
3. Cada fixture compara salidas Oracle y Java por filas, errores y efectos laterales.
4. Dominio compila sin dependencias de Oracle/JDBC, PostgreSQL ni ORM.
5. Se acuerdan cargas sintéticas y umbrales p50/p95 antes de medir.
6. Existe reversión de despliegue que no toca Discovery ni la fuente original.

## Recursos y secuencia

La caracterización se ejecutó en `sysman-oracle-discovery`, cuyo límite es 2.5 GiB; midió 2.435 GiB después de pruebas. No crear otra base simultánea en el host de 8 GiB. Un piloto PostgreSQL, si se aprueba, debe ejecutarse en una fase secuencial cuando no sea necesario Oracle o en otro host autorizado. No parar ni cambiar servicios externos sin decisión explícita.

## Reversión

Los esquemas Oracle pueden reconstruirse sin tocar el usuario ni el volumen mediante los scripts descritos en [`CHARACTERIZATION_PLAN.md`](CHARACTERIZATION_PLAN.md). El candidate y los logs del profiler quedan guardados como evidencia; no borrar volúmenes, snapshots ni datos sin autorización.

## Evaluación final de selección

### Representatividad del proceso

- **OBSERVADO:** el fixture tiene 33 objetos Oracle, 265 líneas PL/SQL, 8 tablas, 4 vistas, un paquete con cuatro operaciones públicas y tres triggers. La ruta elegida atraviesa PRODUCT_STOCK, PRODUCTS.REORDER_MIN, PKG_INVENTORY.FORECAST_REORDER_QTY y LOW_STOCK_ALERTS; las rutas vecinas incluyen pedido, recepción, cancelación y scan.
- **INFERIDO:** la ruta representa una clase arquitectónica útil para un piloto: regla activada por DML, cálculo en PL/SQL, efecto lateral, deduplicación y límite transaccional. Hace visible el desacoplamiento de una regla y sus efectos.
- **NO DEMOSTRADO:** frecuencia, criticidad, cardinalidad, concurrencia y proporción de procesos equivalentes en Sysman. La selección es adecuada para demostrar un método sobre una muestra pequeña; no permite una extrapolación estadística al ERP.

### Métricas experimentales y ausentes

| Indicador | Resultado observado | Interpretación |
|---|---:|---|
| Candidate, aserciones de suite | 19/19 PASS | Solo código y datos sintéticos; no aprueba reglas |
| Candidate, líneas instrumentadas/ejecutadas | 84/87 (96,55%) | DBMS_PROFILER; tres líneas WHEN OTHERS no ejecutadas |
| Baseline, unidades válidas | 11/69 (15,94%) | El trigger inválido no tiene denominador de línea |
| Memoria Oracle | 2,324 GiB antes y 2,435 GiB durante la prueba, de 2,5 GiB | Máximo muestreado 97,4% del límite |
| Latencia p50/p95/p99, throughput, CPU por rutina, espera SQL y tiempo por DML | No medidos | No hay baseline de rendimiento o SLO empresarial |
| Concurrencia, colisiones y contención | No medidas | Deben caracterizarse antes del piloto |

La cobertura de líneas no es una métrica de rendimiento. Los contadores de DBMS_PROFILER no se presentan como benchmark. El pico de memoria hace alto el riesgo de ejecutar otra base pesada en el host actual. No se levantó otra instancia Oracle ni se inició una base PostgreSQL de laboratorio.

### Riesgos de selección

| Riesgo | Prioridad de planificación | Base de la valoración |
|---|---|---|
| Semántica de alerta, historial, forecast | Alta | Decisiones funcionales pendientes del BA |
| Side effects y transacciones autónomas | Alta | Commits, rollbacks y autonomía observados |
| Concurrencia e idempotencia | Alta | No se ejecutaron carreras de sesiones ni se probó unicidad |
| Rendimiento desconocido | Alta | Sin carga representativa, latencias o telemetría |
| Capacidad local | Alta | Oracle alcanzó 2,435/2,5 GiB |
| Validez externa | Alta | Fixture pequeño y público, separado del ERP real |

Estos niveles son juicio de planificación del laboratorio, no probabilidad de fallo ni análisis cuantitativo de producción.

### Medición propuesta para una fase futura

Antes de ejecutarla, el BA y plataforma deben aprobar el conjunto de carga, concurrencia y SLO. Medir comparablemente en Oracle y candidato: p50/p95/p99, throughput, errores, CPU/RAM, esperas/locks, filas leídas y escritas, rollback, duplicados y reconciliación de salidas. Incluir carga fría/caliente y varios niveles de concurrencia sobre datos autorizados. No se fijan umbrales numéricos sin un SLO confirmado. Esta propuesta no inicia Java.
