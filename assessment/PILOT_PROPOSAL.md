# Propuesta de piloto (no iniciado)

**Estado:** candidato para revisar después de caracterización. No se creó aplicación Java ni se ejecutaron pruebas Oracle/Java. `missions/PILOT.md` exige aprobación específica del proceso, alcance, dependencias y plan de prueba.

## Proceso candidato

**Evaluar stock bajo y registrar alerta**: al actualizar `PRODUCT_STOCK`, comparar la cantidad con `PRODUCTS.REORDER_MIN`; si corresponde y no hay alerta abierta para producto/bodega, calcular sugerido con `PKG_INVENTORY.FORECAST_REORDER_QTY` e insertar en `LOW_STOCK_ALERTS`.

El candidato se desprende de `TRG_STOCK_ALERT_CHECK` y `PKG_INVENTORY` en las exportaciones Oracle. Es más representativo que una función escalar porque cruza regla, tablas, trigger, forecast, deduplicación y escritura. Sigue siendo acotable a esa ruta, sin extraer pedidos, cancelación ni recepción.

**Condición de entrada:** caracterizar y corregir `LEGACY-001` en `CHAR_FIXED`; BA/responsable funcional confirma `RULE-CANDIDATE-001`, semántica de duplicados y límite transaccional. No mover esta lógica hasta esas decisiones.

## Alcance Java propuesto

- Caso de uso `EvaluateLowStock` sin dependencia de motor.
- Puertos para leer stock/mínimo, buscar alerta abierta, obtener forecast e insertar alerta.
- Adaptador Oracle como primer motor; mantener Oracle como persistencia inicial.
- Eliminar efecto oculto del trigger únicamente en el esquema experimental y solo si se aprueba la equivalencia. Discovery/`SRC_OWNER` nunca se toca.
- Contrato REST/OpenAPI solo si la demostración lo necesita; sería ficticio, ya que no hay API real en las exportaciones.
- PostgreSQL queda para una fase posterior y secuencial; no es requisito para probar extracción inicial.

## Criterios de aceptación por aprobar

1. La regla funcional y el comportamiento de alertas abiertas/resueltas están firmados por BA.
2. Pruebas deterministas cubren stock arriba, igual y debajo del mínimo; alerta existente; historial resuelto; cambios multi-row; rollback e idempotencia concurrente acordada.
3. Para cada fixture, las filas y errores Oracle de referencia coinciden con Java mediante aserciones; ninguna expectativa se genera desde la respuesta del modelo.
4. Dominio compila sin JDBC, Oracle, PostgreSQL ni Hibernate; cambiar adaptador no cambia la regla.
5. Se mide p50/p95 con datos sintéticos y umbral acordado antes de ejecutar; se registra cobertura PL/SQL de referencia.
6. Existe reversión simple: el camino original sigue intacto fuera del ambiente desechable y el demo puede apagarse sin borrar evidencia.

## Representatividad y límites

El camino toca la tabla de stock, productos/mínimo, alertas y una función de pronóstico; la fuente muestra una regla y escrituras. No hay estadísticas de llamadas ni tráfico en los exports, así que no se afirma frecuencia, criticidad, porcentaje cubierto o representatividad del ERP real. `RUN_REORDER_SCAN` también escribe alertas y aplica `GREATEST(pronóstico, reorder_min)`; el BA debe decidir si comparte o reemplaza la misma política antes de habilitar el piloto.

## Prerrequisitos y recursos

- Crear `CHAR_BASELINE` y `CHAR_FIXED` en una instancia/volumen de prueba, no en Discovery; no conceder permisos de prueba a `DISCOVERY`.
- Los exports no contienen las filas de seed originales. Usar el `seed-v2` sintético reproducible descrito en `CHARACTERIZATION_PLAN.md`, con `FIXED_DATE` para `SYSDATE` y regla explícita para `SYSTIMESTAMP`.
- La instancia actual de Discovery usa el presupuesto local; para respetar 8 GiB, ejecutar Oracle de caracterización secuencialmente después de parar Discovery limpiamente sin tocar su volumen, o usar otro host. La decisión sobre pausar Discovery requiere autorización.
- JDK 17 está instalado; framework, build y dependencias se aprueban con el plan. No desplegar.

## Reversión

Todo corre en la instancia y volumen de caracterización. Mantener el trigger original en `CHAR_BASELINE`; la corrección vive solo en `CHAR_FIXED`. La prueba Java se ejecuta en paralelo lógico con Oracle a través de fixtures, no con dos bases pesadas simultáneas. No eliminar volumen ni evidencia sin aprobación.
