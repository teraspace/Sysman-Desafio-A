# Plan ejecutado de caracterización de LEGACY-001

**Estado:** plan aprobado por el usuario el 2026-12-07 y ejecutado dentro del alcance aprobado. `SRC_OWNER` y `DISCOVERY_CATALOG` permanecen intactos; no se inició otra instancia Oracle, Java ni PostgreSQL.

## 1. Aislamiento y recursos

- Se usó la instancia existente `sysman-oracle-discovery`, PDB `FREEPDB1`, sin crear contenedor ni volumen. Se crearon únicamente los propietarios locales `CHAR_BASELINE` y `CHAR_CANDIDATE`.
- Cada usuario tiene cuota de 20 MB y grants directos `CREATE SESSION`, `CREATE TABLE`, `CREATE SEQUENCE`, `CREATE PROCEDURE`, `CREATE TRIGGER` y `CREATE VIEW`. No tiene roles, grants de objetos sobre otros esquemas, grants `ANY`, database links ni sinónimos cruzados.
- `isolation_snapshot.sql` compara objetos/estados, código fuente, vistas, dependencias, triggers y grants de Discovery antes/después. Las cuatro capturas tienen el mismo SHA-256 `7ea0b662109190884093057ad32434e201ec0a97ec2b5ac677eaaaf9f9e38311` (`assessment/evidence/isolation_before.txt`, `isolation_after_provision.txt`, `isolation_after_tests.txt`, `isolation_after_restore.txt`).
- Verificación posterior: cero dependencias cruzadas, grants cruzados, sinónimos cruzados y database links; cero triggers de base de datos; los 29 grants SELECT de Discovery siguen iguales. [`isolation_check_after_restore.txt`](evidence/isolation_check_after_restore.txt) conserva las filas.
- `FIXED_DATE` permaneció `NULL`. No se usó `ALTER SYSTEM` ni se modificaron parámetros globales. Cada seed registra el día ancla `2026-12-07`; la suite confirma que `TRUNC(SYSDATE)` no cruzó de día.
- La instancia Oracle existente está limitada a 2.5 GiB/2 CPU dentro de una VM de 4 GiB. `docker stats` midió 2.324 GiB antes de compilar y 2.435 GiB después; las ejecuciones fueron secuenciales. El servicio Homebrew PostgreSQL 17 ya estaba activo fuera del contenedor antes de esta caracterización; este trabajo no lo inició, detuvo ni utilizó. No se inició otra base ni el piloto PostgreSQL.

## 2. Fuente y reconstrucción

`build_characterization.py` reconstruye tablas, secuencias, constraints, vistas, paquete y triggers solo desde `assessment/exports/*.csv`, generados por Oracle. El checkout de referencia no se abrió. El DDL generado no contiene referencias a `SRC_OWNER` ni `DISCOVERY_CATALOG`.

La variante baseline conserva la fuente original. La variante candidate contiene la propuesta de [`AI_PROPOSAL_LEGACY-001.md`](AI_PROPOSAL_LEGACY-001.md): consultar `REORDER_MIN` con `SELECT INTO` en `AFTER EACH ROW`, mantener el comparador `<=` y la lógica posterior. La sugerencia fue creada en esta conversación; modelo exacto y tokens no están expuestos. La prueba determinista no requiere LLM.

## 3. Seed v2

Los exports no contienen filas completas de la seed inicial; `seed_v2.sql` es sintética y no se presenta como réplica de datos originales. Restaura valores lógicos con IDs estables y marcas temporales relativas a `SYSDATE`, sin fijar reloj global. Carga las ocho tablas:

| Tabla | Filas |
|---|---:|
| SUPPLIERS | 2 |
| WAREHOUSES | 2 |
| PRODUCTS | 5 |
| PRODUCT_STOCK | 6 |
| ORDERS | 1 |
| ORDER_ITEMS | 1 |
| LOW_STOCK_ALERTS | 2 |
| STOCK_TXN_LOG | 2 |

Los conteos se asertaron en baseline y candidate. El restaurador se ejecutó otra vez después de los tests y dejó ambos esquemas con seed completa; las tablas del profiler y sus runs se conservaron.

## 4. Resultados de las pruebas

- **Baseline:** `TRG_STOCK_ALERT_CHECK` compila `INVALID` con `PLS-00405`. `PLACE_ORDER` alcanza `ORA-04098`; el stock y la orden regresan al estado previo por el rollback del paquete. Pasaron 6/6 aserciones de caracterización y 8/8 conteos del seed.
- **Candidate:** trigger `VALID`, sin errores de compilación. Pasaron 19/19 aserciones del conjunto, 1/1 de compilación y 8/8 conteos del seed.
- El caso `C-06` observó que el trigger candidate conserva la alerta resuelta y crea una alerta abierta nueva. `C-16` observó que `RUN_REORDER_SCAN` duplica una alerta abierta y, en la misma fila `LAB-MULTI`, aplica piso 5 mientras el trigger guardó pronóstico 0. Son salidas del código actual en datos sintéticos; no resuelven la decisión funcional.
- Se cubrieron ruta exitosa/insuficiente de `PLACE_ORDER`, ramas matched/not matched de `RECEIVE_STOCK`, forecast ponderado y fallback, umbral, alertas, multi-row, rollback, cancelación, resolución y scan. Concurrencia, vistas y constraints negativos no se caracterizaron.
- No se simuló aprobación del BA. Ver [`COVERAGE_REPORT.md`](COVERAGE_REPORT.md), [`BUSINESS_RULES.md`](BUSINESS_RULES.md) y los logs de `assessment/evidence/`.

## 5. Cobertura PL/SQL

`DBMS_PROFILER` está válido y ejecutable en la instancia. Se crearon solo las tres tablas y secuencia estándar requeridas, en cada esquema nuevo; no se reinstala `proftab.sql` porque ese archivo borra los datos existentes. Los objetos se compilaron con `PLSQL_OPTIMIZE_LEVEL=1` en sesión.

- Baseline: último run 2, 69 líneas instrumentadas ejecutables para las unidades válidas del denominador comparable; 11 ejecutadas (15.94%). El trigger inválido se muestra N/A, no 0%.
- Candidate: último run 3, 87 líneas instrumentadas ejecutables; 84 ejecutadas (96.55%). Tres líneas sin ejecución son las ramas `WHEN OTHERS` de `RECEIVE_STOCK` (source lines 81–83).
- Para los dos triggers válidos no invocados en baseline, el denominador usa sus mismos fuentes instrumentados en candidate; esta regla queda explícita en la matriz. Los contadores por línea no miden ramas. Invocaciones se cuentan desde el harness/eventos DML, no desde telemetría de producción.

## 6. Restauración reproducible

Desde la raíz del repositorio, con el contenedor existente activo y las credenciales en macOS Keychain:

```sh
python3 lab/characterization/build_characterization.py
python3 lab/characterization/run_schema_script.py CHAR_BASELINE lab/characterization/generated/restore_baseline.sql
python3 lab/characterization/run_schema_script.py CHAR_CANDIDATE lab/characterization/generated/restore_candidate.sql
```

Cada restore verifica `USER` antes de borrar objetos de aplicación de su propio esquema, reconstruye DDL desde exports y ejecuta `seed_v2.sql`. No elimina usuarios, tablas `PLSQL_PROFILER_*`, otro esquema, volumen ni evidencia. Se verificó con `char_baseline_restore_final.log` y `char_candidate_restore_final.log`; el trigger conserva el estado esperado (baseline inválido, candidate válido), las ocho tablas quedan repobladas y los runs profiler siguen presentes.

## 7. Decisiones humanas pendientes y piloto

El BA/responsable funcional debe confirmar: alertar en todo update bajo o solo al cruzar el umbral; tratamiento de alertas resueltas; clave lógica y carrera concurrente; deduplicación y piso de cantidad del scan frente al trigger; pesos/ventana/lead time del forecast; y límite transaccional/commits autónomos.

El proceso representativo seleccionado para una futura propuesta de piloto es **stock bajo → alerta → pronóstico**. El piloto Java no se implementó ni ejecutó y PostgreSQL no se inició para esta misión. Requieren una aprobación específica conforme a `missions/PILOT.md` después de resolver las decisiones funcionales.
