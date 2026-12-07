# Informe de validación de una sugerencia de IA

**Estado:** `NOT RUN`. No se seleccionó ni produjo conversión con IA, no existe código Java piloto y el usuario aún no aprobó el piloto. No se presenta una salida generada ni se afirma equivalencia.

## Regla candidata

`BR-003 — PKG_INVENTORY.FORECAST_REORDER_QTY`, recuperada de Oracle en `exports/source.csv`, líneas 91–129. Su código suma consumo absoluto `ISSUE` por día, aplica pesos lineales, consulta lead time del proveedor (fallback 7 si no encuentra fila) y retorna `CEIL(promedio_ponderado × lead_time × 1,2)`.

## Estado de evidencia

| Elemento requerido | Estado |
|---|---|
| Código original recuperado desde Oracle | **OBSERVADO**, exportado; no se ejecutó la función |
| Interpretación de la regla | **INFERIDA**, ver `BUSINESS_RULES.md`; revisión funcional pendiente |
| Conversión propuesta por IA | **NO GENERADA** |
| Fixtures y resultados esperados aprobados | **PENDIENTE** de confirmar pesos, días sin consumo y fecha límite |
| Comparación Oracle/Java | **NOT RUN** |
| Discrepancias/correcciones | **NOT RUN** |
| Aprobación de responsable funcional | **PENDIENTE**, no simulada |

## Matriz determinista propuesta

| Caso | Resultado de código a caracterizar | Resultado actual |
|---|---|---|
| Ningún movimiento `ISSUE` en ventana | `NVL(...,0)` apunta a 0 | **NOT RUN** |
| Un día con cantidad conocida y peso positivo | El promedio ponderado de un único grupo es esa cantidad; luego lead time × 1,2 y `CEIL` | **NOT RUN** |
| Días sin movimientos entre dos días con consumo | La consulta agrupa solo días que tienen filas `ISSUE`; validar contra la política acordada | **NOT RUN** |
| Proveedor no encontrado | `NO_DATA_FOUND` usa lead time 7 | **NOT RUN** |
| Lead time nulo | La rama no sustituye NULL si la fila sí existe | **NOT RUN**; requisito por confirmar |
| Fecha justo en el borde de lookback | El filtro usa `txn_time >= SYSDATE - p_lookback_days`; el peso usa `TRUNC` | **NOT RUN** |
| Redondeo y límites | La salida usa `CEIL`; revisar rango de persistencia `NUMBER(10,0)` | **NOT RUN** |
| Lookback 0/negativo, cantidad futura o timestamps límite | No hay validación explícita visible | **NOT RUN**; esperado funcional pendiente |

## Bloqueos de ejecución

1. La seed se interrumpió por el trigger inválido; no hay estado limpio/restaurable.
2. No existe una cuenta/esquema de pruebas separado en la evidencia actual.
3. `DISCOVERY` no tiene permiso `EXECUTE` y no debe invocar código de negocio.
4. El equipo aún no acordó el significado funcional de la ventana ponderada.
5. `missions/PILOT.md` requiere aprobación específica antes de crear dependencias o ejecutar la comparación.

Cuando se apruebe, conservar esta matriz, fijar fixtures/fecha, ejecutar referencia Oracle y Java con pruebas sin LLM y registrar cada salida. No cambiar expected values para hacer pasar la conversión.
