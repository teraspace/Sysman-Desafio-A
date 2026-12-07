# Inventario Oracle

**Corte:** 2026-12-07. **Estado:** Discovery completado sobre el esquema sintético `SRC_OWNER`; la seed quedó parcial.

## Cómo leer los hallazgos

- **OBSERVADO:** aparece en una exportación Oracle, un log o una consulta identificada.
- **INFERIDO:** interpretación estática del código o del grafo; requiere caracterización para confirmar su efecto.
- **SUPUESTO:** decisión provisional del laboratorio, no requisito confirmado de Sysman.
- **PENDIENTE DE VALIDAR:** falta ejecución controlada, evidencia de uso o aprobación funcional.

El checkout original no estuvo disponible para el análisis de Discovery. La fuente de PL/SQL son las filas exportadas desde `DBA_SOURCE` a [`exports/source.csv`](exports/source.csv). La revisión de un esquema público de demostración no describe el ERP real de Sysman.

## Alcance y procedencia

- **OBSERVADO:** fixture público `itshussainsprojects/smart-inventory-plsql`, commit `9e5c042c7fb0d35b6921d6e869c780b6e2dbe761`, licencia MIT y cinco archivos del cargador fijados por SHA-256 en [`../fixtures/reference-manifest.json`](../fixtures/reference-manifest.json).
- **OBSERVADO:** Oracle Database `23.26.3.0.0`, PDB `FREEPDB1`, esquema `SRC_OWNER`. Exportación hecha por `DISCOVERY` a través de vistas propias filtradas al esquema y `WITH READ ONLY`; ver [`exports/manifest.json`](exports/manifest.json), [`../lab/discovery_catalog.sql`](../lab/discovery_catalog.sql) y [`../lab/discovery_export.py`](../lab/discovery_export.py).
- **OBSERVADO:** SQLcl MCP se ejecutó en `-R 4`; se usaron `connect`, `sql_run` y `disconnect`. El checkout temporal se eliminó antes de analizar el código exportado.
- **OBSERVADO:** validación administrativa posterior a la ampliación del catálogo: `DISCOVERY` tiene solo `CREATE SESSION`, cero roles, 29 grants `SELECT` a vistas `DISCOVERY_CATALOG`, cero grants de objetos sobre `SRC_OWNER`; las 29 vistas están `VALID` y `READ_ONLY=Y`. Los resultados están resumidos en [`EXECUTION_LOG.md`](EXECUTION_LOG.md).

## Objetos encontrados

| Tipo | Cantidad | Estado/evidencia |
|---|---:|---|
| Tablas | 8 | `VALID`; [`exports/tables.csv`](exports/tables.csv) |
| Columnas de tablas y vistas | 63 | 0 virtuales, 0 ocultas, 63 de usuario; [`exports/columns.csv`](exports/columns.csv) |
| Paquete | 1 especificación + 1 cuerpo | ambos `VALID`; [`exports/objects.csv`](exports/objects.csv) |
| Operaciones públicas del paquete | 4 | `PLACE_ORDER`, `RECEIVE_STOCK`, `FORECAST_REORDER_QTY`, `RUN_REORDER_SCAN`; [`exports/procedures.csv`](exports/procedures.csv), [`exports/source.csv`](exports/source.csv) |
| Triggers | 3 | metadata los marca `ENABLED`; 2 objetos `VALID`, `TRG_STOCK_ALERT_CHECK` `INVALID`; [`exports/triggers.csv`](exports/triggers.csv), [`exports/objects.csv`](exports/objects.csv) |
| Vistas | 4 | `VALID`; [`exports/views.csv`](exports/views.csv) |
| Vistas materializadas | 0 | consulta explícita a `V_MATERIALIZED_VIEWS`; [`exports/materialized_views.csv`](exports/materialized_views.csv) |
| Índices | 9 | todos `NORMAL`, `VALID`, visibles; [`exports/indexes.csv`](exports/indexes.csv) |
| Índices por expresión | 0 | consulta explícita a `DBA_IND_EXPRESSIONS`; [`exports/index_expressions.csv`](exports/index_expressions.csv) |
| Columnas de índice | 10 | nueve índices; uno es compuesto; [`exports/index_columns.csv`](exports/index_columns.csv) |
| Constraints | 50 | 35 `CHECK`/`NOT NULL`, 8 PK, 6 FK, 1 UNIQUE; [`exports/constraints.csv`](exports/constraints.csv) |
| Secuencias | 7 | generadas por identidad; [`exports/sequences.csv`](exports/sequences.csv) |
| Sinónimos | 0 | [`exports/synonyms.csv`](exports/synonyms.csv) |
| Database links | 0 | [`exports/database_links.csv`](exports/database_links.csv) |
| Tipos definidos por usuario / atributos | 0 / 0 | [`exports/types.csv`](exports/types.csv), [`exports/type_attributes.csv`](exports/type_attributes.csv) |
| Scheduler jobs / `DBMS_JOB` | 0 / 0 | [`exports/scheduler_jobs.csv`](exports/scheduler_jobs.csv), [`exports/jobs.csv`](exports/jobs.csv) |
| Dependencias de diccionario | 37 | 29 internas y 8 a objetos externos; [`exports/dependencies.csv`](exports/dependencies.csv) |

El inventario general suma **33 objetos Oracle**: 32 `VALID` y 1 `INVALID`. Las vistas de aplicación reportan `READ_ONLY=N`, es decir, no declaran la opción Oracle `WITH READ ONLY`; esto no prueba que los usuarios de aplicación tengan grants para modificarlas.

## Tablas y relaciones

| Tabla | Propósito inferido por nombre y referencias | Relaciones declaradas |
|---|---|---|
| `SUPPLIERS` | Proveedores y plazo de entrega | `PRODUCTS` puede referir un proveedor |
| `WAREHOUSES` | Bodegas | Referenciada por órdenes y existencias |
| `PRODUCTS` | Catálogo, SKU, precio y mínimo de reorden | Referida por partidas y existencias |
| `PRODUCT_STOCK` | Existencia por producto y bodega | PK compuesta producto/bodega; FKs a `PRODUCTS`, `WAREHOUSES` |
| `ORDERS` | Cabecera de pedido y estado | FK a `WAREHOUSES` |
| `ORDER_ITEMS` | Partidas de pedido y cantidad | FKs a `ORDERS`, `PRODUCTS` |
| `LOW_STOCK_ALERTS` | Alertas abiertas/resueltas | No tiene FK declarada |
| `STOCK_TXN_LOG` | Registro de movimientos | No tiene FK declarada |

Los propósitos son **INFERIDOS** de nombres, comentarios, constraints, vistas y cuerpo del paquete; no son reglas aprobadas por un responsable funcional. Las relaciones exactas están en [`exports/constraints.csv`](exports/constraints.csv) y [`exports/constraint_columns.csv`](exports/constraint_columns.csv).

## Funcionalidad de Oracle observada en el código

- **OBSERVADO:** paquete PL/SQL, triggers por fila y un compound trigger.
- **OBSERVADO:** `PRAGMA AUTONOMOUS_TRANSACTION`, `COMMIT` y `ROLLBACK` dentro de rutinas y triggers.
- **OBSERVADO:** bloqueo de fila `SELECT ... FOR UPDATE`, `MERGE`, `RAISE_APPLICATION_ERROR`, `DUAL`, `SYSDATE`, `SYSTIMESTAMP`, `TRUNC`, `NVL`, `NULLIF`, `CEIL`, `GREATEST` y `ROWNUM`.
- **OBSERVADO:** siete secuencias de identidad generadas por Oracle; no se encontraron tipos SQL de usuario, jobs ni enlaces a otras bases.
- **PENDIENTE DE VALIDAR:** compatibilidad semántica de transacciones, fechas, identidad y paginación al mover estas construcciones a Java/PostgreSQL.

## Límites de evidencia

- La seed se detuvo al llamar `PKG_INVENTORY.PLACE_ORDER`: `ORA-04098` por el trigger inválido. Los datos del esquema son parciales; no se repitió la seed.
- Las cifras de filas provienen de estadísticas Oracle con muestra del 100% y son un corte de ese momento, no una medición de producción ni una prueba funcional.
- No se exportaron métricas de ejecución, telemetría de llamadas ni resultados de pruebas con aserciones. El uso real y la cobertura son **PENDIENTES DE VALIDAR**.
- La consulta específica de índices por expresión, vistas materializadas y columnas virtuales devolvió cero filas; no se dedujo su ausencia a partir de una exportación que no las consultara.
