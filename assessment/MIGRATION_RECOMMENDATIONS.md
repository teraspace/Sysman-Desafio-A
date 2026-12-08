# Clasificación y recomendaciones de modernización

**Clasificación provisional** para el fixture; requiere revisión funcional. `D` significa retirar únicamente con aprobación. Ningún objeto se clasifica como obsoleto por ausencia de ejecución.

| Componente | Clase | Recomendación y fundamento | Riesgo / condición |
|---|:---:|---|---|
| `PKG_INVENTORY.FORECAST_REORDER_QTY` | **A** | Extraer cálculo a servicio de dominio Java independiente de persistencia; es una regla interna del candidato de piloto stock-bajo-a-alerta. | No aprobar fórmula hasta validar pesos, días sin consumo, fechas y lead time. |
| `PKG_INVENTORY.PLACE_ORDER` | **A** | Orquestación de pedido, validación de stock y transición de estado pertenecen a un caso de uso explícito si negocio lo confirma. | Alto acoplamiento transaccional y trigger inválido; no elegir como primer piloto. |
| `PKG_INVENTORY.RECEIVE_STOCK` | **A** | Llevar política de recepción a caso de uso y dejar persistencia en adaptador; `MERGE` puede quedar como SQL de persistencia. | Caracterizar concurrencia, trigger de alertas, audit y rollback. |
| `PKG_INVENTORY.RUN_REORDER_SCAN` | **C** | Evaluar reemplazar su bucle por selección/operación set-based y comandos declarativos; separar el cálculo A y la decisión de alerta. | Actualmente crea posibles duplicados y difiere en el piso de cantidad frente al trigger. |
| `PKG_INVENTORY.LOG_TXN` | **E** | Investigar si el log es auditoría contable, técnico o auxiliar; preservar semántica y retención antes de elegir Java, tabla/evento o función SQL. | La transacción autónoma y commits son parte del comportamiento actual. |
| `TRG_ORDER_CANCEL_RESTOCK` | **A** | Convertir el efecto de cancelar pedido en operación explícita del caso de uso, con reposición y auditoría dentro de un límite acordado. | Probar atomicidad y stock ausente; eliminar trigger solo tras equivalencia y plan reversible. |
| `TRG_RESOLVE_ALERT_ON_RECEIPT` | **A** | Hacer la resolución de alerta explícita junto con la recepción de stock si la regla se confirma. | El trigger responde a cualquier aumento de existencia, no solo a `RECEIPT`. |
| `TRG_STOCK_ALERT_CHECK` | **E** | Mantener fuera de cualquier conversión hasta que BA confirme la regla. Existe parche mínimo probado solo en `CHAR_CANDIDATE`; si se confirma, extraer como comportamiento explícito A. | `CHAR_BASELINE` reproduce `PLS-00405`/`ORA-04098`; `CHAR_CANDIDATE` pasa la suite sintética. No se cambió `SRC_OWNER`. |
| Cuatro vistas (`VW_*`) | **C** | Tratar como consultas/read models declarativos. Evaluar si conservar vistas portables o mover consulta al adaptador según contrato y rendimiento medido. | `ROWNUM`, `SYSDATE`, agregación y límites requieren equivalencia en PostgreSQL. |
| Ocho tablas, PK/FK/CHECK/UNIQUE | **B** | Conservar Oracle durante extracción inicial; luego certificar esquema equivalente en PostgreSQL. | Resolver integridad de alertas y log, tipos/cantidades, identidad y claves. |
| Nueve índices y siete secuencias de identidad | **B** | Llevar solo los índices respaldados por consulta/plan; mapear identidad de forma portable y conservar semillas sin colisiones. | No existe carga representativa ni planes de ejecución. |
| Sinónimos, DB links, tipos, jobs, índices de expresión, columnas virtuales, vistas materializadas | **Sin candidato** | Discovery consultó las vistas específicas y devolvió cero en el fixture. | No usar ausencia en este fixture para descartar componentes del ERP real. |

**D = ninguno** por ahora. No hay aprobación funcional ni evidencia de uso que permita retirar elementos. Las clases no indican que la conversión ya haya ocurrido.

El candidato de proceso para piloto seleccionado es **evaluar stock bajo y generar alerta** (trigger + forecast). La caracterización técnica está completa; el piloto sigue condicionado a las decisiones de BA y aprobación específica. Alcance y límites en [`PILOT_PROPOSAL.md`](PILOT_PROPOSAL.md).

## Arquitectura incremental sugerida

1. Mantener Oracle como persistencia inicial y exponer el caso de uso desde un adaptador de entrada independiente.
2. Modelar el cálculo en dominio Java 17 sin importar JDBC, Oracle, PostgreSQL ni Hibernate.
3. Definir puertos de consulta para movimientos `ISSUE` y lead time; implementar adaptador Oracle primero.
4. Mantener consultas convencionales por JDBC/JPA según medición; no añadir Spring Boot o ArchUnit hasta aprobar y justificar dependencias.
5. Abrir una etapa posterior de adaptador PostgreSQL y comparar los mismos fixtures/contratos sin cambiar el dominio.

No existe contrato REST recuperado del ERP ni frontend/backend Java en el fixture. Cualquier OpenAPI para una demo debe etiquetarse **ficticio**.

\n## Enlace a la estrategia de transición

La secuencia reversible, los límites del rollback y las compuertas de autorización productiva están en [TRANSITION_STRATEGY.md](TRANSITION_STRATEGY.md). El índice de evidencia y la separación entre resultados experimentales y propuestas está en [FINAL_HANDOFF.md](FINAL_HANDOFF.md). Ninguna etapa de Java, PostgreSQL o producción se ejecutó.
