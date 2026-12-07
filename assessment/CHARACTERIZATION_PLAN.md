# Plan de caracterización, corrección y piloto

**Estado:** solo plan. En esta etapa no se creó ningún esquema/objeto, no se modificó `SRC_OWNER`, no se cambió el ambiente Discovery y no se inició otra instancia Oracle o PostgreSQL.

## 1. Evidencia y reproducción de LEGACY-001

1. Congelar como entrada el `manifest.json` y los hashes de los exports Oracle usados; mantener `exports/source.csv`, `errors.csv`, `objects.csv`, `triggers.csv`, `dependencies.csv`, `columns.csv` y `constraints.csv` como evidencia inmutable.
2. Crear una instancia Oracle de caracterización con el mismo digest ya fijado y un volumen/nombre/contexto independientes. Dentro de ella crear `CHAR_BASELINE`, con solo las tablas/paquete mínimos requeridos reconstruidos desde exports; no usar el checkout.
3. Cargar la fuente original de `TRG_STOCK_ALERT_CHECK` desde `exports/source.csv` y compilarla sin cambios. Consultar su `USER_ERRORS`/`DBA_ERRORS` dentro de la instancia de prueba y comparar objeto, mensaje y posición con `exports/errors.csv`.
4. Con filas sintéticas mínimas válidas, intentar una actualización controlada de `QTY_ON_HAND`, capturar resultado SQL, error y estado de tabla en la transacción de prueba. Guardar before/after y logs con secretos redactados. No invocar el trigger en Discovery.

**Criterio de reproducción:** el trigger baseline conserva el error de compilación `PLS-00405` y el caso runtime queda registrado si se reproduce. Si el error no coincide, detener el avance y comparar versiones/source exportada; no ajustar el resultado esperado para forzar coincidencia.

## 2. Sugerencia de corrección mínima con IA

1. Preparar un prompt limitado a los fragmentos exportados de `TRG_STOCK_ALERT_CHECK`, el error de `exports/errors.csv`, dependencias y metadatos de columnas/constraints. Sin credenciales, filas reales, datos externos ni acceso MCP/DDL para el modelo.
2. Pedir una corrección mínima que mueva la lectura de `REORDER_MIN` a un `SELECT INTO` permitido para un compound trigger, y que no cambie deduplicación, fórmula de sugerido, timing, commit ni efectos de negocio.
3. Registrar proveedor/modelo/versión, fecha, prompt, tokens si están disponibles y respuesta completa. La salida se etiqueta **HIPÓTESIS DE IA**; no se aplica a la evidencia ni al baseline.
4. Revisión humana PL/SQL compara diff y errores nuevos. Aplicar solo en `CHAR_FIXED`, reconstruido desde la misma evidencia. No modificar `CHAR_BASELINE` después de congelar su reproducción.

La propuesta concreta más pequeña es la alternativa 1 descrita en [`LEGACY_DEFECTS.md`](LEGACY_DEFECTS.md): `SELECT ... INTO v_reorder_min` en `AFTER EACH ROW` y comparación escalar. No se ha generado por un proveedor ni ejecutado.

## 3. Regla afectada y decisiones del BA

Registrar la regla candidata como `RULE-CANDIDATE-001`, vinculada a `LEGACY-001`, fuente `exports/source.csv` líneas 11–44 y metadata `exports/dependencies.csv`. Texto provisional: al quedar una fila de stock ≤ mínimo, el trigger recoge la fila; después del statement crea una alerta solo si no hay una abierta, y obtiene sugerido con `FORECAST_REORDER_QTY`.

El BA/responsable funcional debe decidir antes de aprobar la corrección:

- ¿Se alerta ante todo `UPDATE` que deje stock ≤ mínimo o solo al cruzar de > mínimo a ≤ mínimo?
- ¿Una alerta `RESOLVED_FLAG='Y'` permanece como historial y permite una nueva alerta si el stock sigue bajo?
- ¿La unicidad lógica es una alerta abierta por producto/bodega? ¿Cómo se resuelve una carrera entre sesiones?
- ¿Debe coincidir el trigger con `RUN_REORDER_SCAN`, que tiene ruta separada y piso `GREATEST(pronóstico,reorder_min)`?
- ¿La cantidad sugerida y el forecast actual son correctos, incluidos los pesos/días sin consumo documentados en `BUSINESS_RULES.md`?
- ¿Los cambios de stock y las alertas deben compartir una sola transacción y revertirse juntos?

No se presume ni simula ninguna de estas aprobaciones.

## 4. Pruebas para preservar comportamiento esperado

Mantener tests Oracle deterministas independientes de un LLM. Los esperados finales se fijan después de la decisión funcional; hasta entonces son pruebas candidatas.

| Caso | Preparación/acción | Aserción candidata |
|---|---|---|
| T-01 Compilación baseline | Crear trigger original | Estado `INVALID` y error equivalente a `PLS-00405` |
| T-02 Compilación corregida | Aplicar la propuesta en `CHAR_FIXED` | Trigger `VALID`, cero errores para ese objeto |
| T-03 Bajo mínimo sin alerta abierta | Actualizar una fila a cantidad ≤ mínimo | Tras statement hay una alerta con producto/bodega/cantidad afectada y sugerido del forecast |
| T-04 Sobre mínimo | Actualizar/mantener cantidad > mínimo | No se crea alerta por este trigger |
| T-05 Alerta abierta existente | Repetir actualización baja | No se crea otra alerta abierta para la misma clave lógica |
| T-06 Solo hay alertas resueltas | Repetir actualización baja | Resultado se decide por BA; el fuente actual cuenta solo `N` |
| T-07 Multi-row update | Actualizar varias combinaciones producto/bodega en un statement | Las filas afectadas se procesan una vez cada una; ninguna se pierde |
| T-08 Rollback del statement | Forzar rollback después del update | Stock y alerta siguen el límite transaccional aprobado |
| T-09 Umbral exacto | `QTY_ON_HAND = REORDER_MIN` | Comprueba operador `<=` |
| T-10 Dos sesiones | Crear simultáneamente alerta para misma clave | Resultado idempotente o riesgo documentado; regla pendiente del BA |

Además comparar el conjunto de filas en `PRODUCT_STOCK`/`LOW_STOCK_ALERTS` antes/después, errores, cantidad de alertas y resultado del forecast. Separar prueba de compilación, ejecución y aserciones. Toda salida Oracle debe restaurarse al estado inicial antes del siguiente caso.

## 5. Seed completa y reproducible desde los exports

Los exports actuales contienen metadatos/fuente, no el contenido de las filas de seed ni un script de seed completo. Las estadísticas reflejan una seed parcial: 2 filas en `PRODUCTS`, `PRODUCT_STOCK`, `SUPPLIERS`, `WAREHOUSES` y 0 en las otras cuatro tablas. No se puede reconstruir la seed original exacta desde esos metadatos.

Producir un **nuevo fixture sintético versionado `seed-v2`**, sin llamarlo réplica de filas originales:

- reconstruir tablas, columnas, defaults, constraints, índices, package/triggers/views desde exports;
- generar filas deterministas para las ocho tablas y claves lógicas estables (SKU/bodega); dejar a Oracle generar IDs identidad y recuperar IDs por clave natural;
- incluir productos con y sin proveedor, bodegas separadas, stock sobre/en/bajo mínimo, alertas abiertas/resueltas, transacciones `ISSUE`, recepción y pedido/cancelación para los casos pertinentes;
- fijar `SYSDATE` en el PDB de prueba con `FIXED_DATE` y registrar el ancla. `SYSTIMESTAMP` no queda congelado por `FIXED_DATE`; cargar fecha explícita cuando el esquema lo permita o excluir esos campos temporales de igualdad exacta y documentar tolerancia;
- definir conteos esperados y checks de PK/FK/CHECK, ejecutar la seed una vez después de crear/restaurar `CHAR_FIXED`; una repetición parte de esquema limpio, nunca duplica filas.

El generador/SQL se crea dentro del alcance de prueba, se firma con SHA-256 y registra versión del fixture, ancla temporal, orden de inserción y conteos. No se ejecuta en `SRC_OWNER`.

## 6. Cobertura de artefactos PL/SQL

Opción preferida en la instancia aislada: comprobar si `DBMS_PROFILER` está disponible; crear sus tablas de resultados únicamente en esquema de caracterización; etiquetar cada suite con `runid`; iniciar y detener explícitamente el profiler por caso/suite y exportar conteo de ejecuciones por unidad/línea. El profiler de Oracle registra ejecución por línea y persiste datos en tablas al detenerse; la disponibilidad no está demostrada por los exports actuales. Si no está disponible, evaluar `DBMS_HPROF` para llamadas/subprogramas o aprobar utPLSQL/otra herramienta por separado.

Reportar por separado: (a) objeto invocado, (b) líneas ejecutadas/compiladas, (c) reglas cubiertas por aserciones y (d) ramas/casos no cubiertos. `DBMS_PROFILER` no sustituye las aserciones ni una medición de cobertura de ramas. Un trigger inválido se reporta `NO EJECUTABLE`, no como cobertura cero de un objeto válido.

## 7. Proceso representativo propuesto para piloto Java

**Candidato:** evaluación de stock bajo y creación idempotente de alerta (`PRODUCT_STOCK` → comparación con `PRODUCTS.REORDER_MIN` → alerta abierta en `LOW_STOCK_ALERTS` → sugerido de `PKG_INVENTORY.FORECAST_REORDER_QTY`). Incluiría un caso de uso Java pequeño con puerto de lectura/escritura y adaptador Oracle; movería la regla fuera del trigger solo después de que el BA defina su semántica.

Es representativo porque cruza regla, datos, trigger y escritura, pero está acotado a tres tablas y una regla de pronóstico. Es de riesgo medio/alto: hay otro camino `RUN_REORDER_SCAN`, reglas de duplicidad por acordar y el trigger actual no compila. No es un piloto aprobado ni implementado. Si el BA no confirma la política de alertas, reducir a `FORECAST_REORDER_QTY` como piloto de cálculo puro.

Medir después: equivalencia con fixtures Oracle; idempotencia y límites transaccionales; p50/p95 en carga sintética acordada; cambio de adaptador a PostgreSQL en una fase posterior; ruta de reversión sin cambiar producción.

## Memoria y secuencia operativa

- Host: Mac ARM64 con 8 GiB; perfil Colima actual asigna 4 GiB; contenedor Oracle, 2.5 GiB/2 CPU. No iniciar dos Oracle ni Oracle y PostgreSQL a la vez.
- La instancia independiente usaría imagen ya fijada y un volumen distinto. Antes de iniciarla, medir RAM libre/swap y disco.
- Opción local de menor presión: parada limpia temporal del contenedor Discovery, sin tocar su volumen ni esquema; ejecutar la instancia de caracterización y luego volver a iniciar Discovery. **Parar/reiniciar cambia la disponibilidad del ambiente original**, por lo que también requiere confirmación del usuario. Si el ambiente original debe permanecer corriendo, usar otro host aislado; no levantar una segunda Oracle en paralelo en este Mac.
- PostgreSQL no es necesario para estos pasos; posponerlo y probar ese adaptador en una etapa secuencial.

## Puertas de aprobación y salidas

Antes de cualquier objeto nuevo o arranque, solicitar aprobación de este plan, incluyendo la decisión de memoria (pausar Discovery o usar otro host). Con aprobación, ejecutar por orden: entorno aislado → reproducción baseline → regla/BA → sugerencia y revisión → corrección en `CHAR_FIXED` → seed v2 → tests → profiler → informe de cobertura → decisión final de piloto. Cada fallo/limitación se conserva; ningún paso se ejecuta contra `SRC_OWNER`.

Referencias técnicas para el plan, no usadas como evidencia del defecto: [Oracle DBMS_PROFILER](https://docs.oracle.com/en/database/oracle/oracle-database/26/arpls/DBMS_PROFILER.html) y [parámetro FIXED_DATE](https://docs.oracle.com/en/database/oracle/oracle-database/26/refrn/FIXED_DATE.html).
