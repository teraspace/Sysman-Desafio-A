# Sysman Oracle Modernization Assessment Lab

Laboratorio aislado para evaluar, con un fixture público y datos sintéticos, la extracción gradual de reglas PL/SQL a Java y la portabilidad posterior a PostgreSQL. No contiene código ni datos del ERP real de Sysman.

## Estado actual

- Discovery Oracle terminado; base `FREEPDB1`, esquema `SRC_OWNER`.
- La referencia está fijada por commit y hashes en [`fixtures/reference-manifest.json`](fixtures/reference-manifest.json); el checkout de carga se eliminó antes de Discovery.
- La seed original de `SRC_OWNER` quedó parcial por `ORA-04098`; no se repitió ni corrigió. Se conservó evidencia del error de instalación.
- `DISCOVERY` fue verificado: solo `CREATE SESSION`, sin roles ni grants sobre `SRC_OWNER`; tiene lectura a vistas de catálogo filtradas y read-only.
- La caracterización autorizada se ejecutó en `CHAR_BASELINE` y `CHAR_CANDIDATE`, dentro de la instancia existente. Las capturas antes/después confirman `SRC_OWNER`, `DISCOVERY_CATALOG`, grants de Discovery y `FIXED_DATE` intactos.
- Baseline reprodujo `PLS-00405`/`ORA-04098`; candidate compiló y pasó las aserciones sintéticas. La cobertura PL/SQL y las discrepancias están en [`assessment/COVERAGE_REPORT.md`](assessment/COVERAGE_REPORT.md). No hay aprobación funcional del BA.
- No se creó la aplicación Java ni se inició/consultó una base PostgreSQL para el laboratorio. `missions/PILOT.md` requiere aprobación específica.

## Cierre del Desafío A

La implementación experimental de caracterización quedó cerrada. El resultado medido y el índice de sustentación están en [assessment/FINAL_HANDOFF.md](assessment/FINAL_HANDOFF.md). La selección y evaluación del piloto está en [assessment/PILOT_PROPOSAL.md](assessment/PILOT_PROPOSAL.md); el presupuesto estratégico de IA en [assessment/COST_ESTIMATION.md](assessment/COST_ESTIMATION.md); y la reversión/compuerta de producción en [assessment/TRANSITION_STRATEGY.md](assessment/TRANSITION_STRATEGY.md).

Los resultados del laboratorio están marcados como observados; las extrapolaciones y acciones futuras como propuestas o pendientes. No se implementó Java, no se inició ni consultó PostgreSQL de laboratorio y no se autorizó producción.

## Entregables

- [Alineación con la prueba adjunta](assessment/BRIEF_ALIGNMENT.md)
- [Inventario](assessment/INVENTORY.md) · [Volumetría](assessment/VOLUMETRY.md)
- [Grafo de dependencias](assessment/DEPENDENCIES.md) · [Riesgos](assessment/RISK_ASSESSMENT.md)
- [Reglas recuperadas](assessment/BUSINESS_RULES.md) · [Cobertura](assessment/COVERAGE_REPORT.md)
- [Defectos legacy](assessment/LEGACY_DEFECTS.md) · [Plan de caracterización](assessment/CHARACTERIZATION_PLAN.md)
- [Propuesta IA para LEGACY-001](assessment/AI_PROPOSAL_LEGACY-001.md)
- [Clasificación de migración](assessment/MIGRATION_RECOMMENDATIONS.md)
- [Propuesta de piloto](assessment/PILOT_PROPOSAL.md) · [Costo de IA](assessment/COST_ESTIMATION.md)
- [Validación de IA](assessment/VALIDATION_REPORT.md) · [Registro de ejecución](assessment/EXECUTION_LOG.md)
- Exports deterministas CSV/JSON: [`assessment/exports/manifest.json`](assessment/exports/manifest.json)

## Requisitos y recursos

El entorno verificado usa Mac ARM64 con 8 GiB de RAM; Colima `sysman-lab` con 2 CPU, 4 GiB RAM y disco virtual de 32 GiB; Oracle Database Free `23.26.3.0-arm64` con digest fijado en [`lab/runtime.lock.json`](lab/runtime.lock.json). El contenedor limita Oracle a 2 CPU, 2.5 GiB y shm de 1 GiB, con `127.0.0.1:1521` y volumen persistente `sysman-oracle-discovery-data`. `docker stats` llegó a 2.435/2.5 GiB durante las pruebas. Un servicio Homebrew PostgreSQL 17 ya estaba activo en el host; no se usó ni cambió.

JDK 17 y SQLcl están instalados fuera del repositorio en el equipo donde se preparó el laboratorio. Sus versiones/rutas constan en el lock. Las contraseñas se almacenan en Keychain; no se incluyen comandos con secretos ni `.env`.

## Repetir la exportación de Discovery

La VM, el contenedor y la conexión SQLcl guardada deben existir previamente. Desde el Mac:

```bash
colima start --profile sysman-lab
docker --context colima-sysman-lab start sysman-oracle-discovery
python3 lab/discovery_export.py
```

El exportador inicia SQLcl MCP en `-R 4`, conecta como `DISCOVERY` usando la conexión guardada `sysman-discovery` y llama únicamente `connect`, `sql_run` y `disconnect`. Sus consultas están fijadas en `lab/discovery_export.py`; solo seleccionan vistas `DISCOVERY_CATALOG` filtradas al owner `SRC_OWNER` y declaradas `WITH READ ONLY`.

Para revisar el resultado, compara conteos y consultas del `manifest.json` con sus CSV. El exportador no abre el checkout de referencia.

## Estado y restauración

El volumen sigue conteniendo el estado original de Discovery y la seed parcial de `SRC_OWNER`; no se creó snapshot ni se ejecutó `01_schema.sql` sobre ese esquema. No borres volúmenes ni evidencia.

Los esquemas `CHAR_BASELINE` y `CHAR_CANDIDATE` tienen un restore reproducible verificado: [instrucciones](assessment/CHARACTERIZATION_PLAN.md), generador y seed en `lab/characterization/`. El restore borra/recrea solo objetos de aplicación dentro del owner autorizado, conserva las tablas de `DBMS_PROFILER` y no altera el volumen ni otros schemas.

## Gobernanza

Lee [`AGENTS.md`](AGENTS.md), `policies/` y la misión activa antes de ejecutar herramientas. Usa exclusivamente datos ficticios; mantén SQLcl MCP de Discovery en `-R 4`; nunca conectes esa cuenta a producción ni le concedas DML, DDL o `EXECUTE` de negocio. Una sugerencia de IA es hipótesis hasta pasar verificaciones deterministas. No instales dependencias, inicies una VM, descargues imágenes, empieces un piloto o elimines evidencia/volúmenes sin las aprobaciones requeridas.
