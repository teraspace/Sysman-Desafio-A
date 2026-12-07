# Sysman Oracle Modernization Assessment Lab

Laboratorio aislado para evaluar, con un fixture público y datos sintéticos, la extracción gradual de reglas PL/SQL a Java y la portabilidad posterior a PostgreSQL. No contiene código ni datos del ERP real de Sysman.

## Estado actual

- Discovery Oracle terminado; base `FREEPDB1`, esquema `SRC_OWNER`.
- La referencia está fijada por commit y hashes en [`fixtures/reference-manifest.json`](fixtures/reference-manifest.json); el checkout de carga se eliminó antes de Discovery.
- La seed quedó parcial porque `TRG_STOCK_ALERT_CHECK` no compila; no repetirla ni corregir el baseline como parte de Discovery.
- `DISCOVERY` fue verificado: solo `CREATE SESSION`, sin roles ni grants sobre `SRC_OWNER`; tiene lectura a vistas de catálogo filtradas y read-only.
- Ingeniería inversa estática terminada; reglas aún no aprobadas por negocio y cobertura de pruebas/uso desconocida.
- No se creó la aplicación Java ni se inició una instancia PostgreSQL para este piloto. `missions/PILOT.md` requiere aprobación específica.

## Entregables

- [Alineación con la prueba adjunta](assessment/BRIEF_ALIGNMENT.md)
- [Inventario](assessment/INVENTORY.md) · [Volumetría](assessment/VOLUMETRY.md)
- [Grafo de dependencias](assessment/DEPENDENCIES.md) · [Riesgos](assessment/RISK_ASSESSMENT.md)
- [Reglas recuperadas](assessment/BUSINESS_RULES.md) · [Cobertura](assessment/COVERAGE_REPORT.md)
- [Defectos legacy](assessment/LEGACY_DEFECTS.md) · [Plan de caracterización](assessment/CHARACTERIZATION_PLAN.md)
- [Clasificación de migración](assessment/MIGRATION_RECOMMENDATIONS.md)
- [Propuesta de piloto](assessment/PILOT_PROPOSAL.md) · [Costo de IA](assessment/COST_ESTIMATION.md)
- [Validación de IA](assessment/VALIDATION_REPORT.md) · [Registro de ejecución](assessment/EXECUTION_LOG.md)
- Exports deterministas CSV/JSON: [`assessment/exports/manifest.json`](assessment/exports/manifest.json)

## Requisitos y recursos

El entorno verificado usa Mac ARM64 con 8 GiB de RAM; Colima `sysman-lab` con 2 CPU, 4 GiB RAM y disco virtual de 32 GiB; Oracle Database Free `23.26.3.0-arm64` con digest fijado en [`lab/runtime.lock.json`](lab/runtime.lock.json). El contenedor limita Oracle a 2 CPU, 2.5 GiB y shm de 1 GiB, con `127.0.0.1:1521` y volumen persistente `sysman-oracle-discovery-data`.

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

El volumen nombrado contiene la seed parcial actual. Detener y volver a iniciar el contenedor conserva ese volumen; no restaura la base al inicio. **No hay un snapshot limpio/restaurable de la seed completa.** No ejecutes `01_schema.sql` sobre el esquema existente: contiene operaciones de limpieza. No borres volúmenes ni evidencia.

Antes del piloto hay que aprobar y preparar una base/esquema experimental limpio y un mecanismo de restauración verificable. El proceso manual de reconstrucción desde cero todavía no está automatizado; por tanto, este repositorio aún no promete una réplica de un clic.

## Gobernanza

Lee [`AGENTS.md`](AGENTS.md), `policies/` y la misión activa antes de ejecutar herramientas. Usa exclusivamente datos ficticios; mantén SQLcl MCP de Discovery en `-R 4`; nunca conectes esa cuenta a producción ni le concedas DML, DDL o `EXECUTE` de negocio. Una sugerencia de IA es hipótesis hasta pasar verificaciones deterministas. No instales dependencias, inicies una VM, descargues imágenes, empieces un piloto o elimines evidencia/volúmenes sin las aprobaciones requeridas.
