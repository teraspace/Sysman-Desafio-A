# Registro de ejecución

## 2026-12-07 — Inspección y preparación

- Host observado: MacBook Air, ARM64, 8 GiB de RAM, macOS 27.2.1; 53.9 GB libres al inicio.
- Repositorio de referencia: `itshussainsprojects/smart-inventory-plsql`, commit `9e5c042c7fb0d35b6921d6e869c780b6e2dbe761`, licencia MIT. El checkout temporal está fuera del proyecto, reservado al cargador y se eliminará antes de Discovery.
- Revisión estática inicial previa a la carga: una búsqueda de indicadores de red, comandos de host y database links no encontró coincidencias en los cinco scripts fijados por SHA-256; no sustituye una revisión funcional. `01_schema.sql` contiene una limpieza de tablas; se ejecutará solo al crear un esquema vacío. Las dos direcciones de correo del seed terminan en el dominio reservado `.example`.
- JDK instalado de forma local para el laboratorio: Eclipse Temurin 17.0.21.1+2, macOS aarch64. SHA-256 del archivo verificado contra el release. SQLcl 26.3.2.0, build 26.3.2.330.1443; el archivo se verificó por SHA-256 local.
- Homebrew: se inició `brew install openjdk@17`, pero se canceló antes de instalar Java. El auto-update reinstaló `pkgconf` 3.0.11; la versión anterior 2.5.1 sigue en Cellar. `postgresql@12` sigue instalado (12.22_1 y 12.22_2); su servicio figura detenido. PostgreSQL 17, Redis y Tor figuraban activos y no fueron modificados. No se continuará usando Homebrew para este laboratorio.
- Colima: perfil `sysman-lab` en VZ, ARM64, 2 CPU, 4 GiB de RAM y disco de datos virtual de 32 GiB. El contexto `colima-sysman-lab` se creó sin cambiar el contexto Docker predeterminado (`colima`). El disco de datos del guest reportó 32 GiB, con 30 GiB libres durante la descarga. El árbol de la VM ocupaba aproximadamente 1.1 GB reales en el host.
- Al provisionar Colima se registró `cd: /Users/charly/Documents/ChatGPT/Sysman: Operation not permitted`; el daemon sí quedó disponible. Los comandos SSH de Colima funcionan al iniciarlos desde `/tmp`. No se montará el workspace en la VM; Oracle usará un volumen Docker aislado.
- Imagen Oracle Free 26ai ARM64: pull en progreso del tag `23.26.3.0-arm64`, manifest `sha256:844b2cdb95c4cc120f549ff3b2aa36c191c8c9244bf90e6082971aaa6355f6d8`. Se completó una capa de 440 MB. Aún no se creó contenedor, volumen Oracle ni usuario de base de datos.

## 2026-12-07 — Reanudación del pull

- Después de la cancelación del turno, la sesión del comando terminó. La VM aparecía activa, pero SSH se reseteaba y el apagado normal agotó el tiempo. `limactl stop --force` detuvo hostagent/VZ y `colima start --profile sysman-lab` reabrió el mismo disco; no se eliminó ni recreó el perfil.
- La caché parcial de containerd sobrevivió al reinicio: ocho capas estaban completas y la capa pendiente conservaba ~1,24 GB. Docker no tenía imagen registrada, contenedores ni volúmenes.
- Colima inició de nuevo el daemon Docker. Hubo un aviso de binding del puerto 53 ya ocupado; el perfil y el daemon quedaron listos. El pull se reanudó y reportó las capas existentes como `Already exists`.
- Estado al reanudar: imagen aún incompleta; guest `sysman-lab` con 26 GiB libres. Aún no se creó contenedor Oracle, volumen Oracle ni cuenta de base de datos.
- La imagen terminó de descargarse y Docker confirmó el digest `sha256:844b2cdb95c4cc120f549ff3b2aa36c191c8c9244bf90e6082971aaa6355f6d8`, arquitectura `linux/arm64`, tamaño de imagen 3,527,751,518 bytes y tamaño expandido reportado por Docker de 13.08 GB. La VM reportó 18 GiB disponibles de su disco de datos de 32 GiB; el host reportó 35 GiB libres. Todavía no se ha iniciado el contenedor.
- Memoria observada antes del inicio: la VM tenía 3.5 GiB disponibles; en el host `memory_pressure` reportó 33% libre y `vm.swapusage` 4.64 GiB usados. Se limitará el contenedor a 2.5 GiB y 2 CPU y se vigilará la presión durante el arranque.

## 2026-12-07 — Oracle aislado y Discovery

- Imagen descargada y verificada: `container-registry.oracle.com/database/free:23.26.3.0-arm64`, digest `sha256:844b2cdb95c4cc120f549ff3b2aa36c191c8c9244bf90e6082971aaa6355f6d8`, `linux/arm64`, tamaño del artefacto 3,527,751,518 bytes y tamaño expandido Docker reportado 13.08 GB.
- Contenedor `sysman-oracle-discovery` en estado `running`, health `healthy`; Oracle `23.26.3.0.0`, PDB `FREEPDB1`. Port binding limitado a `127.0.0.1:1521`; volumen nombrado `sysman-oracle-discovery-data`; límite 2 CPU, 2.5 GiB RAM y shm 1 GiB; driver local con rotación 10 MB × 2 archivos. No se eliminó ni recreó el volumen.
- El `ORACLE_PWD` y las claves aleatorias de laboratorio se guardaron en Keychain de macOS; no se escribieron contraseñas en este log, exports ni código.
- Los cinco scripts canónicos del fixture coincidieron con los SHA-256 de [`../fixtures/reference-manifest.json`](../fixtures/reference-manifest.json). Se ejecutaron como `SRC_OWNER` sobre un esquema recién creado. La especificación/cuerpo de paquete, tablas, constraints, índices, secuencias, vistas y triggers quedaron instalados.
- La seed falló al invocar `PKG_INVENTORY.PLACE_ORDER`: `ORA-04098` en `TRG_STOCK_ALERT_CHECK`. `DBA_ERRORS` devolvió `PLS-00405: subquery not allowed in this context` en la línea 11 del código recuperado. El trigger aparece habilitado en metadata, pero su objeto está `INVALID`. No se repitió la seed ni se reparó el objeto; sus DML previos dejaron estado parcial.
- `DBMS_STATS.GATHER_SCHEMA_STATS` se ejecutó con muestra del 100%. El corte reportó 2 filas en `PRODUCTS`, `PRODUCT_STOCK`, `SUPPLIERS`, `WAREHOUSES`, y 0 en las otras cuatro tablas. Estos valores se publican como estadísticas puntuales, no como volumen de un ERP ni como validación funcional.
- Se amplió el catálogo con vistas filtradas para `DBA_MVIEWS`, `DBA_IND_EXPRESSIONS` y `DBA_TAB_COLS` (columnas virtuales/ocultas). El primer intento falló con `ORA-00904` porque `VIRTUAL_COLUMN` no está en `DBA_TAB_COLUMNS` en esta imagen; la vista se cambió a `DBA_TAB_COLS` y la instalación completa se repitió correctamente. El fallo solo afectó la creación parcial de vistas del catálogo; no alteró objetos de `SRC_OWNER`.
- Verificación administrativa final en `FREEPDB1`: `DISCOVERY` solo tiene `CREATE SESSION`, 0 roles, 29 grants `SELECT` a `DISCOVERY_CATALOG`, 0 grants directos sobre `SRC_OWNER`; las 29 vistas del catálogo están `VALID` y `READ_ONLY=Y`. `DISCOVERY` devolvió resultados mediante SQLcl MCP `-R 4`; el export solo llama `connect`, `sql_run`, `disconnect` y consulta las vistas filtradas.
- Exportación final: 29 consultas en [`exports/manifest.json`](exports/manifest.json); 33 objetos, 63 columnas de usuario, 265 líneas PL/SQL, 37 dependencias, 50 constraints, 13 segmentos. Nuevas consultas: 0 vistas materializadas, 0 expresiones de índice y 0 columnas virtuales. También se exportaron indicadores de columnas ocultas/sistema: 0/0.
- Se eliminó el checkout temporal del repositorio de referencia antes del análisis; el agente usó únicamente los CSV/JSON que devolvió Oracle. No se abrió de nuevo durante Discovery.
- Discovery quedó documentado en `INVENTORY.md`, `VOLUMETRY.md`, `DEPENDENCIES.md` y `RISK_ASSESSMENT.md`. La ingeniería inversa estática continúa con esas exportaciones. No empezó el piloto Java, no se inició una instancia PostgreSQL para el laboratorio y no se instaló utPLSQL.

## Límites al cierre de esta etapa

- No existe snapshot limpio y restaurable de una seed completa; la seed actual es parcial. El piloto requiere un estado de prueba independiente y restaurable.
- No hay evidencia de pruebas existentes, aserciones, trazas de ejecución ni telemetría de uso. Cobertura y frecuencia real permanecen desconocidas.
- No se invocaron procedimientos de negocio desde la cuenta `DISCOVERY`; el comportamiento funcional descrito se deriva de fuente recuperada por Oracle y sigue sin caracterización ejecutada.
- El catálogo y exportador sí cubren materialized views, columnas virtuales/ocultas e índices por expresión; las consultas devolvieron cero filas en este fixture.
- No empezó el piloto Java/PostgreSQL. Requiere aprobación específica del proceso, el alcance, dependencias y plan de pruebas según `missions/PILOT.md`.

## 2026-12-07 — Registro LEGACY-001 y plan (documentación únicamente)

- Se continuó la ingeniería inversa usando exclusivamente `assessment/exports/*.csv` y `manifest.json` producidos por Oracle. No se consultó el checkout de referencia ni se usó el log de seed como evidencia del defecto.
- Se registró `LEGACY-001`: objeto `TRG_STOCK_ALERT_CHECK` `INVALID`, metadata del trigger `ENABLED`, error `PLS-00405` en `errors.csv`, fuente con subconsulta escalar en condición `IF`, y dependencias directas de `dependencies.csv`. La exportación no contiene telemetría de ejecución; impacto runtime se mantiene inferido/pendiente.
- Se preparó [`CHARACTERIZATION_PLAN.md`](CHARACTERIZATION_PLAN.md) y se seleccionó provisionalmente el flujo stock-bajo-a-alerta para el piloto. Incluye reconstrucción baseline/corregida, `seed-v2` sintético, pruebas, cobertura y compuerta BA.
- No se creó esquema, no se modificó `SRC_OWNER`, no se alteró el ambiente original Discovery, y no se inició ninguna instancia Oracle/PostgreSQL. Este plan se presenta para revisión antes de solicitar autorización de ejecución.
