# Volumetría del esquema de laboratorio

**Corte:** 2026-12-07. Las medidas corresponden al esquema sintético `SRC_OWNER` y a la seed parcial.

## Objetos y código

| Medida | Resultado | Tipo de medida |
|---|---:|---|
| Objetos Oracle | 33 | Observado en `DBA_OBJECTS` exportado |
| Objetos `VALID` / `INVALID` | 32 / 1 | Observado en `exports/objects.csv` |
| Tablas / vistas / vistas materializadas | 8 / 4 / 0 | Vistas de diccionario filtradas |
| Paquete y cuerpo | 1 + 1 | Observado |
| Subprogramas públicos del paquete | 4 | Conteo de `DBA_PROCEDURES` y fuente |
| Triggers | 3 | Observado; uno inválido |
| Líneas de fuente | 265 | Exactas como filas/líneas de `DBA_SOURCE` |
| Caracteres de fuente exportada | 9.510 | Longitud de texto exportado; no equivale a tokens |

| Unidad | Líneas |
|---|---:|
| Especificación `PKG_INVENTORY` | 28 |
| Cuerpo `PKG_INVENTORY` | 153 |
| `TRG_ORDER_CANCEL_RESTOCK` | 17 |
| `TRG_RESOLVE_ALERT_ON_RECEIPT` | 19 |
| `TRG_STOCK_ALERT_CHECK` | 48 |

Fuente: [`exports/source.csv`](exports/source.csv); conteos reproducibles desde ese CSV. El número de líneas no mide complejidad cognitiva ni esfuerzo de migración.

## Filas según estadísticas Oracle

Las estadísticas se recopilaron con `DBMS_STATS.GATHER_SCHEMA_STATS`, `estimate_percent=100`, `method_opt='FOR ALL COLUMNS SIZE 1'`, grado 1 y `cascade=TRUE`. Son estadísticas de un corte tras el fallo del seed; no se ejecutó `COUNT(*)` en las tablas de negocio.

| Tabla | `NUM_ROWS` | `SAMPLE_SIZE` | Interpretación |
|---|---:|---:|---|
| `LOW_STOCK_ALERTS` | 0 | 0 | Sin filas reflejadas en estadísticas |
| `ORDERS` | 0 | 0 | Sin filas reflejadas en estadísticas |
| `ORDER_ITEMS` | 0 | 0 | Sin filas reflejadas en estadísticas |
| `PRODUCTS` | 2 | 2 | Muestra igual a las filas reportadas |
| `PRODUCT_STOCK` | 2 | 2 | Muestra igual a las filas reportadas |
| `STOCK_TXN_LOG` | 0 | 0 | Sin filas reflejadas en estadísticas |
| `SUPPLIERS` | 2 | 2 | Muestra igual a las filas reportadas |
| `WAREHOUSES` | 2 | 2 | Muestra igual a las filas reportadas |

Fuente: [`exports/table_statistics.csv`](exports/table_statistics.csv). No interpretar estos valores como volumen de un ERP municipal ni como evidencia de carga representativa.

## Espacio asignado

| Segmentos observados | Segmentos | Bytes asignados |
|---|---:|---:|
| Tablas | 6 | 393.216 (384 KiB) |
| Índices | 7 | 458.752 (448 KiB) |
| **Total** | **13** | **851.968 (832 KiB)** |

Es espacio asignado en extents reportado por `DBA_SEGMENTS`, no bytes de datos útiles ni tamaño de respaldo. `LOW_STOCK_ALERTS` y `STOCK_TXN_LOG` no tenían segmento asignado en este corte; Oracle puede asignarlo al insertar. Fuente: [`exports/segments.csv`](exports/segments.csv).

## Estructura física y restricciones

- 9 índices `NORMAL`, todos `VALID` y visibles; 8 generados por constraints y 1 índice explícito. Hay 10 filas de columnas de índice; una clave es compuesta. No aparecen expresiones en `DBA_IND_EXPRESSIONS`.
- 50 constraints: 8 claves primarias, 6 foráneas, 1 única y 35 de tipo `CHECK` (incluye not-null generados por Oracle).
- 63 columnas de usuario exportadas en las 8 tablas y 4 vistas; 0 marcadas `VIRTUAL_COLUMN=YES`, 0 `HIDDEN_COLUMN=YES`.
- Ninguna tabla está particionada; no se observan segmentos de LOB ni tablas particionadas.

Fuentes: [`exports/indexes.csv`](exports/indexes.csv), [`exports/index_columns.csv`](exports/index_columns.csv), [`exports/index_expressions.csv`](exports/index_expressions.csv), [`exports/constraints.csv`](exports/constraints.csv), [`exports/columns.csv`](exports/columns.csv), [`exports/tables.csv`](exports/tables.csv).

## Medidas no disponibles

**PENDIENTE DE VALIDAR:** tamaño en producción, crecimiento, filas máximas, actividad/latencia por rutina, concurrencia, frecuencia de cambios y ventanas de proceso. El fixture y sus estadísticas no permiten extrapolar esos datos. Para el sistema real se requieren catálogo autorizado, historial de ejecución aprobado y tamaños por ambiente.
