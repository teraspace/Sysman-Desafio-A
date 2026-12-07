# Informe de cobertura disponible

**Estado:** `NOT VERIFIED`. No hay resultados de pruebas con aserciones, instrumentación de cobertura ni telemetría de uso en el paquete de evidencia exportado. No se ejecutaron rutinas de negocio desde `DISCOVERY`.

## Resumen por categoría

| Categoría | Cantidad/evidencia | Estado |
|---|---|---|
| Objetos inventariados | 33 (32 `VALID`, 1 `INVALID`) | **OBSERVADO** en `exports/objects.csv` |
| Objetos ejecutados con prueba de aceptación | No se recuperó suite ni resultados | **NOT VERIFIED** |
| Objetos cubiertos por aserciones | Ninguna evidencia de aserción | **NOT VERIFIED**, no reportar como 0% medido |
| Objetos no observados en una suite | No existe suite de la que derivar esta categoría | **NOT VERIFIED** |
| Uso real/desconocido | Sin trazas ni contadores de llamadas | **DESCONOCIDO**; no significa sin uso |

El script demo `05_seed_data_and_demo.sql` no constituye una suite de pruebas: la ejecución parcial alcanzó `PKG_INVENTORY.PLACE_ORDER` y se interrumpió con `ORA-04098` al actualizar stock por el trigger inválido. No se guardaron resultados de aserciones. No se instaló utPLSQL ni otra dependencia.

## Evidencia por componente

| Componente | Evidencia disponible | Cobertura funcional |
|---|---|---|
| `PKG_INVENTORY.PLACE_ORDER` | Invocación desde seed alcanzó fallo al disparar `TRG_STOCK_ALERT_CHECK` | Éxito, stock insuficiente, concurrencia y rollback: **NOT VERIFIED** |
| `RECEIVE_STOCK` | Fuente y dependencias recuperadas | **NOT VERIFIED** |
| `FORECAST_REORDER_QTY` | Fuente recuperada; no fue ejecutada separadamente | **NOT VERIFIED** |
| `RUN_REORDER_SCAN` | Fuente recuperada | **NOT VERIFIED** |
| `TRG_STOCK_ALERT_CHECK` | Error de compilación y fallo `ORA-04098` observados | Resultado de negocio no disponible; trigger inválido |
| `TRG_ORDER_CANCEL_RESTOCK` | Fuente y dependencias recuperadas | **NOT VERIFIED** |
| `TRG_RESOLVE_ALERT_ON_RECEIPT` | Fuente y dependencias recuperadas | **NOT VERIFIED** |
| Cuatro vistas | Definiciones recuperadas; no hay capturas de consulta ni aserciones | **NOT VERIFIED** |

No asignar cobertura por línea ni etiquetar objetos como obsoletos a partir de esta evidencia.

## Caracterización propuesta para la siguiente etapa

Solo después de crear una copia limpia y una cuenta de pruebas separada: definir fixtures sintéticos versionados y comparar salidas mediante aserciones deterministas. Casos prioritarios: stock exacto/insuficiente y concurrencia; rollback después de logging autónomo; recepción repetida; cancelación y rollback; alertas duplicadas por doble scan; pronóstico con días vacíos, límite del lookback, proveedor ausente/nulo y cantidades fraccionarias. Capturar llamadas y cobertura dinámica con una herramienta compatible, no inferirla del estado `VALID`.

**Dependencia pendiente:** la seed dejó el volumen en estado parcial y no se creó una restauración limpia. El plan propone perfilado por línea con `DBMS_PROFILER` en una instancia/esquema independiente, sujeto a comprobar disponibilidad; no comenzarlo en Discovery. Ver [`CHARACTERIZATION_PLAN.md`](CHARACTERIZATION_PLAN.md). No iniciar el piloto hasta resolver prerrequisitos y recibir aprobación específica.
