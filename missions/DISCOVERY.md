# Misión Discovery

## Objetivo

Crear un inventario verificable del esquema de laboratorio y sus volúmenes, dependencias y riesgos sin cambiar el sistema ni leer el checkout original desde el contexto del agente.

## Herramientas autorizadas

- Consultas deterministas contra vistas de diccionario Oracle aprobadas.
- SQLcl MCP con nivel `-R 4`, cuenta Discovery limitada y herramientas seleccionadas. `run-sql` solo contra las vistas autorizadas.
- Scripts locales de exportación/validación de JSON, CSV y grafo; no deben abrir el checkout de referencia.

## Restricciones

- Sin DML, DDL, llamadas a paquetes/procedimientos de negocio, comandos de host ni scripts SQL arbitrarios.
- Sin `COUNT(*)` indiscriminado. Preferir estadísticas Oracle y etiquetarlas como estimadas.
- No inferir que una rutina es obsoleta porque no fue observada.
- Verificar grants directos, roles habilitados y privilegios efectivos antes de permitir acceso del agente.

## Entradas

- Base Oracle Free aislada, esquema sintético instalado y snapshot restaurable.
- Catálogo de vistas que se expondrá y commit/licencia fijados por el cargador.
- Configuración de SQLcl MCP y evidencia de privilegios.

## Salidas

- `assessment/INVENTORY.md`
- `assessment/VOLUMETRY.md`
- `assessment/DEPENDENCIES.md`
- `assessment/RISK_ASSESSMENT.md`
- Exportaciones JSON/CSV con tablas, columnas, PL/SQL, triggers, vistas, índices, constraints, secuencias, sinónimos, enlaces, tipos, jobs y dependencias.
- Grafo visual y `assessment/EXECUTION_LOG.md` con límites del análisis.

## Criterios de aceptación

- Inventario cubre cada tipo de objeto solicitado o explica qué vista/permisos impidieron recuperarlo.
- Dependencias directas e indirectas, ciclos, acoplamiento, tablas compartidas y triggers se generan de datos estructurados.
- Cada medida está etiquetada como exacta o estimada y enlaza a consulta/evidencia.
- El agente no tuvo acceso al checkout de código y la cuenta no tenía permisos para modificar datos, DDL o ejecutar negocio.
