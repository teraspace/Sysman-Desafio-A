# Propuesta de piloto (no iniciado)

**Estado:** propuesta para revisión. Ningún código Java ni PostgreSQL se creó o ejecutó. `missions/PILOT.md` exige aprobación específica del proceso, alcance, dependencias y plan de pruebas.

## Proceso candidato

Extraer el cálculo `PKG_INVENTORY.FORECAST_REORDER_QTY` (fuente Oracle: `exports/source.csv`, líneas 91–129) a un servicio de dominio Java 17. Mantener Oracle como persistencia inicial.

**Por qué este candidato:** es un único cálculo con entrada acotada, usa movimientos históricos y lead time, y su salida es una cantidad entera. Su cuerpo no escribe filas ni contiene commit; resulta menos riesgoso que `PLACE_ORDER`, `RECEIVE_STOCK` o los triggers. El paquete lo usa desde el scan y el trigger, así que permite demostrar extracción sin fingir que cubre todo el módulo.

## Alcance y fronteras

- Dominio: servicio puro que calcula sugerido a partir de consumo diario, ventana, lead time y fecha de referencia.
- Puertos: consulta de movimientos `ISSUE` por producto/bodega/fecha; consulta de lead time de proveedor.
- Adaptador inicial: Oracle, dentro de un ambiente de prueba aislado.
- Interfaz de demo: solo si se requiere para la sustentación; OpenAPI y ejemplos serían ficticios, no una recuperación del contrato Sysman.
- Fuera de alcance: cambiar el paquete o triggers del baseline, desplegar a producción, cambiar base de datos en el mismo piloto, usar datos reales o agregar IA en operación.

## Criterios de caracterización y aceptación propuestos

1. Acordar con Business Analyst si la regla promedia solo días con movimientos o todos los días calendario; resolver la discrepancia peso/comentario.
2. Preparar fixtures versionados con fechas relativas a un ancla controlada, cantidades y lead times conocidos; capturar fecha/hora Oracle usada por `SYSDATE`.
3. Para cada fixture, comparar resultado Oracle de referencia y Java con una aserción reproducible. El esperado se deriva de fórmula aprobada, no de una respuesta de IA.
4. Incluir: sin movimientos; un día con consumo; varios días con huecos; primer y último día del lookback; proveedor encontrado/ausente; lead time nulo; lookback límite; redondeo `CEIL`; resultados cero y cantidad grande.
5. Reportar latencia p50/p95 en una carga sintética definida, además de resultados funcionales. No se fija un umbral hasta medir la referencia y aprobar el SLA del piloto.
6. Verificar arquitectura: el dominio compila sin dependencia de motor; reemplazar adaptador Oracle por uno PostgreSQL en una etapa separada mantiene fixtures y contrato.

## Dependencias y prerrequisitos

- Usuario y esquema de pruebas distintos de `DISCOVERY`; el usuario `DISCOVERY` no invoca negocio.
- Datos ficticios limpios y mecanismo restaurable. El volumen actual contiene seed parcial y no tiene snapshot limpio.
- Para comparar al comportamiento existente, una referencia Oracle autorizada en la copia de prueba. No conceder `EXECUTE` amplio a Discovery; limitar el acceso de la prueba a un artefacto aislado.
- JDK 17 ya está instalado localmente; Maven/Gradle, framework y librerías se decidirán y aprobarán como parte del plan.
- PostgreSQL no se inicia en la misma sesión pesada que Oracle en el Mac de 8 GB; ejecutar certificación en etapas secuenciales.

## Reversión

No modificar el esquema del baseline ni reemplazar el flujo existente. Probar en un esquema/volumen aparte; mantener Oracle como camino único. Revertir significa detener el demo aislado y retirar su ruta de prueba tras conservar evidencia; no borrar volumen ni evidencia sin autorización.

## Medición de representatividad y límites

Este piloto cubriría 1 de 4 operaciones públicas de `PKG_INVENTORY`, una regla temporal y dos fuentes de datos. Eso mide amplitud del piloto en este fixture, no porcentaje de un ERP real. No cubre DML, commits internos, trigger, REST ni carga municipal.
