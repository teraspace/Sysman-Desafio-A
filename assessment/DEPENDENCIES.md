# Dependencias y acoplamiento

**Corte:** 2026-12-07. El diagrama representa dependencias directas del diccionario Oracle, no llamadas dinámicas ni una medición de uso.

## Resultado calculado

- **OBSERVADO:** 37 filas `HARD` en `DBA_DEPENDENCIES` exportadas: 29 aristas internas a `SRC_OWNER` y 8 externas.
- Las 8 aristas externas apuntan a 3 destinos únicos: `PUBLIC.DUAL`, `SYS.DBMS_STANDARD` y `SYS.STANDARD`.
- El grafo de objetos `SRC_OWNER` contiene 17 nodos y **no presenta ciclos** según componentes fuertemente conexas calculadas sobre las aristas exportadas.
- `PRODUCTS`, `PRODUCT_STOCK`, `LOW_STOCK_ALERTS` y `STOCK_TXN_LOG` son tablas compartidas por rutinas, triggers y/o vistas. La distribución exacta se puede regenerar desde [`exports/dependencies.csv`](exports/dependencies.csv).

## Grafo directo de diccionario

```mermaid
flowchart LR
  P["PKG_INVENTORY · body"]
  PS["PKG_INVENTORY · spec"]
  TC["TRG_ORDER_CANCEL_RESTOCK"]
  TR["TRG_RESOLVE_ALERT_ON_RECEIPT"]
  TA["TRG_STOCK_ALERT_CHECK · INVALID"]
  VM["VW_MONTHLY_CONSUMPTION"]
  VO["VW_OPEN_REORDER_ALERTS"]
  VH["VW_STOCK_HEALTH"]
  VT["VW_TOP_MOVING_PRODUCTS"]
  ORDERS[("ORDERS")]
  ITEMS[("ORDER_ITEMS")]
  PRODUCTS[("PRODUCTS")]
  STOCK[("PRODUCT_STOCK")]
  ALERTS[("LOW_STOCK_ALERTS")]
  TXN[("STOCK_TXN_LOG")]
  SUPPLIERS[("SUPPLIERS")]
  WAREHOUSES[("WAREHOUSES")]
  DUAL["PUBLIC.DUAL"]
  DBMS["SYS.DBMS_STANDARD"]
  STANDARD["SYS.STANDARD"]

  P --> ORDERS
  P --> ITEMS
  P --> PRODUCTS
  P --> STOCK
  P --> ALERTS
  P --> TXN
  P --> SUPPLIERS
  P --> PS
  PS --> STANDARD
  P --> DUAL
  P --> DBMS
  P --> STANDARD
  TC --> ORDERS
  TC --> ITEMS
  TC --> STOCK
  TC --> TXN
  TC --> STANDARD
  TR --> ALERTS
  TR --> PRODUCTS
  TR --> STOCK
  TR --> STANDARD
  TA --> ALERTS
  TA --> STOCK
  TA --> PS
  TA --> DBMS
  TA --> STANDARD
  VM --> PRODUCTS
  VM --> TXN
  VO --> ALERTS
  VO --> PRODUCTS
  VO --> SUPPLIERS
  VO --> WAREHOUSES
  VH --> PRODUCTS
  VH --> STOCK
  VH --> WAREHOUSES
  VT --> PRODUCTS
  VT --> TXN
```

Los tipos de arista se omitieron del dibujo para facilitar su lectura: las filas son dependencias directas `HARD`. La tabla de datos estructurados sigue siendo la fuente completa, incluyendo owner, tipo y link.

## Cadenas de efectos inferidas del código

Estas rutas combinan las aristas del diccionario con lectura estática de [`exports/source.csv`](exports/source.csv); no se ejecutaron para observar el efecto:

1. **Pedido:** `PKG_INVENTORY.PLACE_ORDER` lee y bloquea una fila de `PRODUCT_STOCK`, registra `ORDERS` y `ORDER_ITEMS`, actualiza existencias, cambia estado y escribe `STOCK_TXN_LOG`. El cambio de existencias activa `TRG_STOCK_ALERT_CHECK`; ese trigger llama al pronóstico. La invocación falló en el seed porque el trigger es inválido.
2. **Cancelación:** actualización de `ORDERS` de `FULFILLED` a `CANCELLED` → trigger de cancelación → lectura de partidas → incremento de `PRODUCT_STOCK` → movimiento `ADJUSTMENT` en `STOCK_TXN_LOG`.
3. **Recepción:** incremento de `PRODUCT_STOCK` → trigger de resolución → lectura del mínimo en `PRODUCTS` → actualización de alertas abiertas.
4. **Reabastecimiento:** `RUN_REORDER_SCAN` consulta existencias/productos activos → llama `FORECAST_REORDER_QTY` → inserta filas en `LOW_STOCK_ALERTS`.

## Fronteras transaccionales y acoplamientos

- **OBSERVADO EN CÓDIGO:** `PLACE_ORDER` y `RECEIVE_STOCK` hacen `COMMIT`/`ROLLBACK`; el helper `LOG_TXN` usa transacción autónoma y commit propio. Dos triggers también son autónomos.
- **INFERIDO:** estas fronteras hacen difícil combinar las operaciones con una transacción externa y pueden permitir que auditoría o restock persistan aunque el cambio que los disparó no quede confirmado.
- **PENDIENTE DE VALIDAR:** comportamiento ante rollback del llamador, bloqueo concurrente de inventario, cancelaciones repetidas, dos escaneos concurrentes y excepciones dentro de los triggers.
- El diccionario no identifica por sí solo invocaciones dinámicas, reflexión desde Java, SQL dinámico, consumidores externos ni orden real de carga; esa cobertura queda desconocida.
