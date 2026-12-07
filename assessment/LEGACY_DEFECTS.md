# Defectos del fixture recuperados de Oracle

El análisis estático de este registro usa exclusivamente las exportaciones CSV/JSON bajo [`exports/`](exports/) generadas por Oracle. Las observaciones runtime se identifican aparte y enlazan a los logs de instalación/prueba; no se presentan como análisis estático.

## LEGACY-001 — Trigger de alerta de stock no compila

| Campo | Registro |
|---|---|
| Estado | `SRC_OWNER`: **OBSERVADO EN METADATOS/FUENTE**. Runtime inicial y reproducción local **OBSERVADOS**. Corrección candidate **probada técnicamente, pendiente de BA**. |
| Objeto | `SRC_OWNER.TRG_STOCK_ALERT_CHECK`, trigger compuesto sobre `SRC_OWNER.PRODUCT_STOCK` |
| Evento | `UPDATE OF QTY_ON_HAND`; `TRIGGERS.STATUS=ENABLED`, pero `OBJECTS.STATUS=INVALID` |
| Error | `DBA_ERRORS` exportado: `PLS-00405: subquery not allowed in this context`, línea 9 posición 32; también `PL/SQL: Statement ignored`, línea 9 posición 9 |
| Fuente asociada | [`exports/source.csv`](exports/source.csv), objeto `TRG_STOCK_ALERT_CHECK`, líneas 1–48; la línea 11 coloca un `SELECT reorder_min ...` escalar dentro de la condición `IF` de `AFTER EACH ROW` |

### Impacto

- **Impacto observado desde las exportaciones:** el objeto existe, Oracle lo marca `INVALID`, y `DBA_ERRORS` registra el error de compilación. Aunque `DBA_TRIGGERS` lo marca `ENABLED`, no hay código compilado válido que permita considerar disponible esta ruta.
- **Impacto funcional inferido:** una actualización de `PRODUCT_STOCK.QTY_ON_HAND` está configurada para activar el trigger. Por ello, `PLACE_ORDER`, `RECEIVE_STOCK` y la reposición por cancelación —que modifican esa columna según `exports/source.csv`— pueden alcanzar una ruta defectuosa. La respuesta runtime exacta no aparece en las exportaciones y se debe reproducir solo en el esquema de prueba.
- **No observado:** las exportaciones no miden invocaciones, transacciones fallidas, filas afectadas ni usuarios consumidores. No cuantifican impacto de negocio ni permiten extrapolar a Sysman real.

### Evidencia runtime separada del análisis estático

1. **Instalación inicial en Discovery (`SRC_OWNER`):** [`EXECUTION_LOG.md`](EXECUTION_LOG.md) registra que la seed inicial falló al ejecutar `PKG_INVENTORY.PLACE_ORDER` con `ORA-04098` en `TRG_STOCK_ALERT_CHECK`; el estado de `SRC_OWNER` quedó parcial. Ese evento fue observado durante la instalación, no se obtuvo de `exports/*.csv`, y no se repitió ni reparó en `SRC_OWNER`.
2. **Reproducción aislada en `CHAR_BASELINE`:** [`evidence/char_baseline_legacy_001_test.log`](evidence/char_baseline_legacy_001_test.log) registra `PLS-00405`, intento runtime `ORA-04098`, y aserciones que verifican rollback de cantidad y orden. El esquema se reconstruyó desde las exportaciones Oracle; no comparte objetos ni grants con Discovery.

La reproducción confirma el efecto en el fixture sintético. No mide frecuencia/impacto en usuarios ni convierte los datos ficticios en evidencia de producción.

### Dependencias

**Aristas directas `HARD` recuperadas de `exports/dependencies.csv`:**

- `TRG_STOCK_ALERT_CHECK` → `SRC_OWNER.PRODUCT_STOCK` (tabla base del evento).
- `TRG_STOCK_ALERT_CHECK` → `SRC_OWNER.LOW_STOCK_ALERTS` (consulta/inserción en la fuente).
- `TRG_STOCK_ALERT_CHECK` → `SRC_OWNER.PKG_INVENTORY` (llamada al pronóstico).
- `TRG_STOCK_ALERT_CHECK` → `SYS.DBMS_STANDARD` y `SYS.STANDARD`.

**Referencia adicional visible en fuente exportada:** la línea 11 consulta `SRC_OWNER.PRODUCTS.REORDER_MIN`, pero esta arista no aparece en `exports/dependencies.csv`. Dado que el objeto está inválido, se trata como catálogo de dependencias potencialmente incompleto; la ausencia no demuestra que no exista referencia.

**Rutas de activación inferidas al combinar exportaciones:** `PKG_INVENTORY.PLACE_ORDER` actualiza stock (fuente líneas 46–48); `RECEIVE_STOCK` hace un `MERGE` sobre stock (68–75); `TRG_ORDER_CANCEL_RESTOCK` incrementa stock (trigger líneas 8–11). Las tres rutas comparten `PRODUCT_STOCK`, sobre la que dispara `LEGACY-001`. `TRG_RESOLVE_ALERT_ON_RECEIPT` también escucha aumentos en esa tabla. El diccionario no exporta la cadena runtime DML→trigger; esta relación se infiere de tabla/evento/fuente.

### Regla candidata afectada — requiere validación humana

La fuente sugiere: **después de actualizar stock, si la cantidad queda en o por debajo del mínimo, reunir las filas afectadas; tras el statement, crear una alerta para producto/bodega si no hay una alerta abierta, con cantidad sugerida calculada por `PKG_INVENTORY.FORECAST_REORDER_QTY`.**

Es una interpretación del código, no una regla aprobada. El BA/responsable funcional debe confirmar si la alerta se crea por cualquier actualización baja o solo al cruzar el umbral, qué significa una alerta resuelta cuando el stock sigue bajo, cómo evitar duplicados concurrentes y si el scan y el trigger deben usar la misma cantidad sugerida.

### Alternativas de corrección (propuestas; cambio aislado solo en candidate)

1. **Cambio mínimo probado en `CHAR_CANDIDATE`:** declarar `v_reorder_min` en la sección declarativa compartida del compound trigger; en `AFTER EACH ROW`, hacer `SELECT reorder_min INTO v_reorder_min FROM products WHERE product_id = :NEW.product_id;` y luego comparar `:NEW.qty_on_hand <= v_reorder_min`. Es coherente con la estructura actual y evita la subconsulta dentro de `IF`. Debe revisarse el manejo de `NO_DATA_FOUND` y su costo por fila. Nunca se aplicó en `SRC_OWNER`.
2. **Resolver el umbral en `AFTER STATEMENT`:** recopilar claves/cantidades y consultar `PRODUCTS` en la fase posterior al statement; permite una implementación set-based o reducir consultas por fila, a cambio de más cambios y más casos de cardinalidad.
3. **Hacer explícita la regla fuera del trigger:** trasladar evaluación/creación de alerta a un caso de uso o procedimiento invocado deliberadamente; reduce efectos ocultos, pero cambia contrato, orden transaccional e idempotencia. Requiere decisión del BA y pruebas de equivalencia.

La alternativa 1 se registró como propuesta asistida por IA en [`AI_PROPOSAL_LEGACY-001.md`](AI_PROPOSAL_LEGACY-001.md) y se aplicó solo a `CHAR_CANDIDATE`. Compiló y pasó la suite sintética; no se modificó `SRC_OWNER`. Sigue siendo una **hipótesis técnica**, no aprobación funcional ni permiso para iniciar el piloto. El BA debe validar, entre otras cosas, `NO_DATA_FOUND`, alerta por actualización repetida y concurrencia.
