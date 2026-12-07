# Misión de piloto de desacoplamiento

## Objetivo

Extraer una unidad pequeña pero representativa a Java 17, conservar Oracle inicialmente y demostrar la opción de cambiar el adaptador a PostgreSQL sin modificar dominio ni contrato API.

## Herramientas autorizadas

- JDK 17, Maven/Gradle y framework mínimo aprobado; Oracle Free de laboratorio y PostgreSQL en pruebas secuenciales.
- ArchUnit u otra prueba de límites si se aprueba la dependencia.
- Datos, scripts y pruebas del laboratorio; nunca datos productivos.

## Restricciones y aprobación

- No comenzar hasta que el usuario apruebe por separado el proceso, el alcance, las dependencias y el plan de prueba.
- No modificar el sistema legado ni extenderse a migración completa.
- No mover lógica transaccional o efectos laterales sin capturar su semántica y plan reversible.

## Entradas

- `assessment/PILOT_PROPOSAL.md`, reglas revisadas, grafo, pruebas de caracterización y decisión aprobada.

## Salidas

- Código Java mínimo con dominio independiente de motor, adaptador Oracle y, si cabe en recursos, adaptador PostgreSQL.
- OpenAPI y colección Postman ficticias si el proyecto carece de contrato real.
- Comparación de resultados, instrucciones reproducibles y `assessment/EXECUTION_LOG.md`.

## Criterios de aceptación

- Pruebas automáticas reproducen comportamiento normal, límites, errores, concurrencia/efectos laterales relevantes.
- Los resultados Oracle y Java se comparan con aserciones; las pruebas no usan LLM.
- El dominio y contrato permanecen iguales al cambiar de motor, o cada excepción queda justificada.
- Existe una ruta de reversión y evidencia de rendimiento bajo una carga de laboratorio definida.
