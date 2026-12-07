#!/usr/bin/env python3
"""Build explicit line, rule, and assertion coverage from Oracle evidence."""

from __future__ import annotations

import csv
import json
import pathlib
import re
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "assessment" / "evidence"
RAW = EVIDENCE / "profiler_raw.txt"


def read_raw():
    objects = {}
    source_lines = {}
    data: dict[tuple[str, str, str, str], dict[int, int]] = defaultdict(dict)
    runs = {}
    for raw_line in RAW.read_text(encoding="utf-8").splitlines():
        fields = raw_line.split("|")
        if fields[0] == "OBJECT":
            _, owner, name, kind, status = fields
            objects[(owner, name, kind)] = status
        elif fields[0] == "SOURCE":
            _, owner, name, kind, count = fields
            source_lines[(owner, name, kind)] = int(count)
        elif fields[0] == "RUN":
            _, schema, runid, owner, comment = fields
            runs[schema] = {"run_id": int(runid), "owner": owner, "comment": comment}
        elif fields[0] == "DATA":
            _, schema, owner, kind, name, line, occurs = fields
            data[(schema, owner, kind, name)][int(line)] = int(occurs)
    return objects, source_lines, data, runs


def parse_passes(path: pathlib.Path, prefix: str) -> list[str]:
    text = path.read_text(encoding="utf-8")
    return re.findall(rf"{re.escape(prefix)}\|PASS\|([A-Z0-9_-]+)\|", text)


def write_csv(path: pathlib.Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    objects, source_lines, data, runs = read_raw()
    artifacts = [
        ("PKG_INVENTORY", "PACKAGE", "spec"),
        ("PKG_INVENTORY", "PACKAGE BODY", "body"),
        ("TRG_STOCK_ALERT_CHECK", "TRIGGER", "legacy"),
        ("TRG_RESOLVE_ALERT_ON_RECEIPT", "TRIGGER", "resolve"),
        ("TRG_ORDER_CANCEL_RESTOCK", "TRIGGER", "cancel"),
    ]
    test_map = {
        "spec": ("No se ejecuta una especificación de paquete.", "—", "—"),
        "body": (
            "C-01,C-02,C-10,C-11,C-12,C-13,C-15,C-16",
            "C-01,C-02,C-10,C-11,C-12,C-13,C-15,C-16",
            "PLACE_ORDER=2; RECEIVE_STOCK=3; FORECAST_REORDER_QTY=10; RUN_REORDER_SCAN=1; LOG_TXN=4",
        ),
        "legacy": (
            "C-03..C-09,C-11,C-12,C-14,C-15",
            "C-03-THRESHOLD-EQUAL; C-04-ABOVE-MINIMUM; C-05-OPEN-ALERT-DEDUP; C-06-RESOLVED-HISTORY; C-07-MULTI-ROW; C-08-ROLLBACK-IN-TRANSACTION; C-09-ROLLBACK-RESTORES; C-11-PLACE-ORDER-SUCCESS; C-12-RECEIVE-MATCHED; C-14-CANCEL-RESTOCK; C-15-RECEIPT-RESOLVES",
            "Candidate: 11 row events / 10 update statements",
        ),
        "resolve": (
            "C-03..C-09,C-11,C-12,C-14,C-15",
            "C-12,C-14,C-15 (body condition true: 3); other listed tests exercise false WHEN cases",
            "Candidate: 11 row events; WHEN true/body executions=3",
        ),
        "cancel": (
            "C-14",
            "C-14",
            "Candidate: 1 cancellation event",
        ),
    }

    matrix = []
    line_details = []
    for schema in ("CHAR_BASELINE", "CHAR_CANDIDATE"):
        variant = "baseline" if schema == "CHAR_BASELINE" else "candidate"
        for name, kind, role in artifacts:
            object_status = objects.get((schema, name, kind), "MISSING")
            source_count = source_lines.get((schema, name, kind), 0)
            own_key = (schema, schema, kind, name)
            own_lines = data.get(own_key, {})
            denominator_lines = own_lines
            basis = "DBMS_PROFILER line rows"
            if variant == "baseline" and role in {"body", "resolve", "cancel"}:
                candidate_key = ("CHAR_CANDIDATE", "CHAR_CANDIDATE", kind, name)
                denominator_lines = data.get(candidate_key, {})
                basis = "candidate profiler; source-identical valid unit"

            tests, assertions, invocations = test_map[role]
            if variant == "baseline" and role == "legacy":
                tests = assertions = "B-01,B-03,B-04,B-05,B-06"
                invocations = "1 invalid-trigger firing attempt through PLACE_ORDER; body did not enter"
            if role == "spec":
                executable = executed = percent = "N/A"
                unexecuted = "N/A"
            elif object_status == "INVALID":
                executable = executed = percent = "N/A"
                unexecuted = "N/A"
            else:
                executable = len(denominator_lines)
                executed = sum(1 for count in own_lines.values() if count > 0)
                percent = round(100 * executed / executable, 2) if executable else "N/A"
                unexecuted_nums = sorted(line for line in denominator_lines if own_lines.get(line, 0) == 0)
                unexecuted = ",".join(map(str, unexecuted_nums)) or "none"
            if variant == "baseline" and role == "body":
                tests, assertions, invocations = (
                    "B-02..B-06",
                    "B-02..B-06",
                    "PLACE_ORDER=1; nested LOG_TXN=0",
                )
            elif variant == "baseline" and role in {"resolve", "cancel"}:
                tests, assertions, invocations = "none", "none", "0"
            elif variant == "candidate" and role == "spec":
                tests, assertions, invocations = "none", "none", "not executable"
            matrix.append(
                {
                    "variant": variant,
                    "owner": schema,
                    "artifact": name,
                    "type": kind,
                    "compile_status": object_status,
                    "source_lines": source_count,
                    "executable_lines": executable,
                    "executed_lines": executed,
                    "line_coverage_pct": percent,
                    "denominator_basis": basis if role != "spec" else "not executable",
                    "unexecuted_profiler_lines": unexecuted,
                    "invocations_measured": invocations,
                    "tests_associated": tests,
                    "assertions_verifiable": assertions,
                }
            )
            if role != "spec":
                for line, occurs in sorted(own_lines.items()):
                    line_details.append(
                        {
                            "variant": variant,
                            "owner": schema,
                            "artifact": name,
                            "type": kind,
                            "line": line,
                            "executions": occurs,
                            "executed": occurs > 0,
                        }
                    )

    baseline_assertions = parse_passes(EVIDENCE / "char_baseline_legacy_001_test.log", "ASSERTION")
    candidate_assertions = parse_passes(EVIDENCE / "char_candidate_suite.log", "ASSERTION")
    compile_assertions = parse_passes(EVIDENCE / "char_candidate_compile_test.log", "COMPILE_ASSERT")
    seed_baseline = parse_passes(EVIDENCE / "char_baseline_restore_final.log", "SEED_ASSERT")
    seed_candidate = parse_passes(EVIDENCE / "char_candidate_restore_final.log", "SEED_ASSERT")
    if len(baseline_assertions) != 6 or len(candidate_assertions) != 19 or len(compile_assertions) != 1:
        raise RuntimeError("expected assertion counts do not match the saved SQL evidence")
    if len(seed_baseline) != 8 or len(seed_candidate) != 8:
        raise RuntimeError("seed-v2 did not verify all eight table counts in each owner")

    assertion_rules = {
        "B-01-INVALID": "BR-005 / LEGACY-001",
        "B-02-PROFILER-START": "Infrastructure",
        "B-03-ORA-04098": "BR-005 / LEGACY-001",
        "B-04-ROLLBACK-STOCK": "BR-001; BR-005 / LEGACY-001",
        "B-05-ROLLBACK-ORDER": "BR-001; BR-005 / LEGACY-001",
        "B-06-PROFILER-STOP": "Infrastructure",
        "C-00-PROFILER-START": "Infrastructure",
        "C-01-FORECAST-WEIGHTED": "BR-003",
        "C-02-FORECAST-FALLBACK": "BR-003",
        "C-03-THRESHOLD-EQUAL": "BR-005 / LEGACY-001",
        "C-04-ABOVE-MINIMUM": "BR-005 / LEGACY-001",
        "C-05-OPEN-ALERT-DEDUP": "BR-005 / LEGACY-001",
        "C-06-RESOLVED-HISTORY": "BR-005 / LEGACY-001",
        "C-07-MULTI-ROW": "BR-005 / LEGACY-001",
        "C-08-ROLLBACK-IN-TRANSACTION": "BR-005 / LEGACY-001",
        "C-09-ROLLBACK-RESTORES": "BR-005 / LEGACY-001",
        "C-10-INSUFFICIENT-STOCK": "BR-001",
        "C-11-PLACE-ORDER-SUCCESS": "BR-001; BR-005 / LEGACY-001",
        "C-12-RECEIVE-MATCHED": "BR-002",
        "C-13-RECEIVE-NOT-MATCHED": "BR-002",
        "C-14-CANCEL-RESTOCK": "BR-006; BR-005 / LEGACY-001",
        "C-15-RECEIPT-RESOLVES": "BR-002; BR-007",
        "C-16-SCAN-DUPLICATES": "BR-004; BR-005 / LEGACY-001",
        "C-17-TIME-ANCHOR": "Infrastructure",
        "C-18-PROFILER-STOP": "Infrastructure",
    }
    assertions = []
    for test_id in baseline_assertions:
        assertions.append({"variant": "baseline", "assertion_id": test_id, "outcome": "PASS", "rule_ids": assertion_rules[test_id], "evidence_file": "char_baseline_legacy_001_test.log", "ba_approval": "not applicable to observing code; no approval simulated"})
    for test_id in candidate_assertions:
        assertions.append({"variant": "candidate", "assertion_id": test_id, "outcome": "PASS", "rule_ids": assertion_rules[test_id], "evidence_file": "char_candidate_suite.log", "ba_approval": "not simulated; functional decisions remain pending"})
    assertions.append({"variant": "candidate", "assertion_id": "COMPILE-TRG_STOCK_ALERT_CHECK", "outcome": "PASS", "rule_ids": "LEGACY-001 compile check", "evidence_file": "char_candidate_compile_test.log", "ba_approval": "not applicable to compilation"})
    for variant, ids, filename in (
        ("baseline", seed_baseline, "char_baseline_restore_final.log"),
        ("candidate", seed_candidate, "char_candidate_restore_final.log"),
    ):
        for table in ids:
            assertions.append({"variant": variant, "assertion_id": f"SEED-{table}", "outcome": "PASS", "rule_ids": "Fixture completeness", "evidence_file": filename, "ba_approval": "not a functional approval"})

    rule_rows = [
        {"rule_id": "BR-001", "status": "ASSERTED IN CANDIDATE", "tests": "C-10,C-11", "assertions": "C-10-INSUFFICIENT-STOCK; C-11-PLACE-ORDER-SUCCESS", "ba_approval": "Not required for technical observation; functional policy pending"},
        {"rule_id": "BR-002", "status": "ASSERTED IN CANDIDATE", "tests": "C-12,C-13", "assertions": "C-12-RECEIVE-MATCHED; C-13-RECEIVE-NOT-MATCHED", "ba_approval": "Not required for technical observation; edge cases pending"},
        {"rule_id": "BR-003", "status": "ASSERTED IN CANDIDATE", "tests": "C-01,C-02", "assertions": "C-01-FORECAST-WEIGHTED; C-02-FORECAST-FALLBACK", "ba_approval": "Forecast policy still pending human validation"},
        {"rule_id": "BR-004", "status": "ASSERTED IN CANDIDATE", "tests": "C-16", "assertions": "C-16-SCAN-DUPLICATES", "ba_approval": "Duplicate and floor semantics pending BA"},
        {"rule_id": "BR-005 / LEGACY-001", "status": "ASSERTED AGAINST CANDIDATE; SEMANTICS PROVISIONAL", "tests": "B-01,B-03,C-03..C-09", "assertions": "B-01-INVALID; B-03-ORA-04098; C-03..C-09", "ba_approval": "No BA approval simulated; threshold, resolved history, concurrency pending"},
        {"rule_id": "BR-006", "status": "ASSERTED IN CANDIDATE", "tests": "C-14", "assertions": "C-14-CANCEL-RESTOCK", "ba_approval": "Autonomous transaction and rollback policy pending"},
        {"rule_id": "BR-007", "status": "ASSERTED IN CANDIDATE", "tests": "C-15", "assertions": "C-15-RECEIPT-RESOLVES", "ba_approval": "Resolution condition confirmed only as observed code behavior"},
        {"rule_id": "BR-008", "status": "NOT TESTED", "tests": "none", "assertions": "none", "ba_approval": "View acceptance and date/tie semantics pending"},
        {"rule_id": "BR-009", "status": "FIXTURE INSERTS VALIDATED; NEGATIVE CONSTRAINTS NOT TESTED", "tests": "seed-v2", "assertions": "8 exact table counts per schema; valid FK/PK/CHECK inserts", "ba_approval": "No functional approval simulated"},
    ]

    write_csv(EVIDENCE / "coverage_matrix.csv", matrix, list(matrix[0]))
    write_csv(EVIDENCE / "profiler_line_details.csv", line_details, list(line_details[0]))
    write_csv(EVIDENCE / "business_rule_coverage.csv", rule_rows, list(rule_rows[0]))
    write_csv(EVIDENCE / "assertion_matrix.csv", assertions, list(assertions[0]))

    totals = {}
    for variant in ("baseline", "candidate"):
        executable = sum(int(row["executable_lines"]) for row in matrix if row["variant"] == variant and isinstance(row["executable_lines"], int))
        executed = sum(int(row["executed_lines"]) for row in matrix if row["variant"] == variant and isinstance(row["executed_lines"], int))
        totals[variant] = {
            "executable_instrumented_lines": executable,
            "executed_instrumented_lines": executed,
            "line_coverage_pct": round(100 * executed / executable, 2) if executable else None,
            "assertions_passed": len(baseline_assertions) if variant == "baseline" else len(candidate_assertions),
            "assertions_expected": len(baseline_assertions) if variant == "baseline" else len(candidate_assertions),
            "seed_count_assertions_passed": len(seed_baseline) if variant == "baseline" else len(seed_candidate),
        }

    summary = {
        "profiler": "DBMS_PROFILER",
        "plsql_optimize_level": 1,
        "runs": runs,
        "line_coverage_definition": "distinct DBMS_PROFILER line rows; hit when TOTAL_OCCUR > 0",
        "coverage_totals": totals,
        "candidate_compile_assertions": {"passed": len(compile_assertions), "expected": 1},
        "business_rules_with_runtime_assertions": 7,
        "business_rules_in_inventory": 9,
        "branch_coverage": "not measured",
        "ba_approval": "not simulated; functional decisions remain pending",
        "date_anchor": "SYSDATE day captured at start and checked at end; FIXED_DATE remained NULL",
    }
    (EVIDENCE / "coverage_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    report = f"""# Cobertura y resultados de caracterización

**Estado:** ejecutado en `CHAR_BASELINE` y `CHAR_CANDIDATE` dentro de `FREEPDB1`. Todos los datos son sintéticos. La suite no usó LLM en tiempo de ejecución.

## Resultado de línea

| Variante | Líneas ejecutables instrumentadas | Líneas ejecutadas | Cobertura de línea |
|---|---:|---:|---:|
| Baseline válido | {totals['baseline']['executable_instrumented_lines']} | {totals['baseline']['executed_instrumented_lines']} | {totals['baseline']['line_coverage_pct']}% |
| Candidate corregido | {totals['candidate']['executable_instrumented_lines']} | {totals['candidate']['executed_instrumented_lines']} | {totals['candidate']['line_coverage_pct']}% |

La matriz por artefacto, líneas no ejecutadas y denominadores están en [`evidence/coverage_matrix.csv`](evidence/coverage_matrix.csv), [`evidence/profiler_line_details.csv`](evidence/profiler_line_details.csv) y [`evidence/profiler_raw.txt`](evidence/profiler_raw.txt). El registro de cada aserción y su regla está en [`evidence/assertion_matrix.csv`](evidence/assertion_matrix.csv); la cobertura de reglas está en [`evidence/business_rule_coverage.csv`](evidence/business_rule_coverage.csv). El denominador es el número de líneas que `DBMS_PROFILER` instrumentó en el artefacto. Para triggers válidos no ejecutados en baseline se usó la instrumentación del mismo fuente en candidate; `TRG_STOCK_ALERT_CHECK` inválido no tiene denominador ejecutable. La especificación del paquete no es ejecutable. Los números de líneas de fuente se muestran aparte en la matriz.

Esto es cobertura por línea, no cobertura de ramas ni de condiciones. El profiler también registró bloques anónimos de la harness; están excluidos de la cobertura de artefactos del producto.

## Cobertura de reglas

Las reglas BR-001 a BR-007 tuvieron al menos una aserción de ejecución en candidate; BR-005/LEGACY-001 sigue siendo una regla candidata, no una política funcional aprobada. BR-008 (vistas) no se probó. En BR-009 se validaron inserciones sintéticas compatibles con las restricciones, pero no pruebas negativas exhaustivas. El detalle está en [`evidence/business_rule_coverage.csv`](evidence/business_rule_coverage.csv).

## Cobertura por aserciones

- Seed v2: 8/8 conteos exactos pasaron en cada esquema; las ocho tablas contienen filas ficticias.
- Baseline: 6/6 aserciones pasaron, incluida compilación inválida esperada, error runtime ORA-04098 y rollback de stock/orden.
- Candidate: compilación 1/1 y suite 19/19 aserciones pasaron.
- El estado PASS demuestra la salida observada de este fixture; no constituye aprobación del BA ni valida todas las decisiones de negocio.

## Comportamiento observado y discrepancias

- **Baseline:** el trigger se compiló `INVALID` con `PLS-00405`; al llamar `PLACE_ORDER`, el update terminó en `ORA-04098`. La cantidad y las filas de orden quedaron iguales al estado previo por el rollback del paquete.
- **Candidate:** `TRG_STOCK_ALERT_CHECK` compiló `VALID`; stock igual al mínimo crea una alerta; sobre el mínimo no; alerta abierta evita duplicado secuencial; historial solo resuelto permite insertar una nueva alerta; un update de dos filas creó ambas alertas.
- **Discrepancia confirmada en el fixture:** `RUN_REORDER_SCAN` insertó otra alerta aun existiendo una abierta y aplicó `GREATEST(pronóstico, reorder_min)`. El trigger candidate evita la duplicación secuencial y guarda el pronóstico sin ese piso. La prueba constata comportamiento del fuente; BA debe decidir si es divergencia intencional.
- **Límites transaccionales:** el rollback explícito revirtió el update y preservó la alerta previa. Los procedimientos que hacen `COMMIT` y los triggers/transacciones autónomas produjeron los efectos afirmados por las aserciones; no se midió concurrencia.
- Las invocaciones se cuentan desde el harness y los eventos DML conocidos, no desde telemetría histórica. El detalle está en `coverage_matrix.csv`.

## Decisiones funcionales pendientes

1. Alertar ante cualquier update que deje stock bajo o solo al cruzar el umbral.
2. Mantener una alerta resuelta y crear otra cuando el stock vuelve a quedar bajo.
3. Definir unicidad lógica y comportamiento de dos sesiones concurrentes.
4. Alinear o diferenciar la deduplicación y cantidad sugerida de `RUN_REORDER_SCAN`.
5. Confirmar pesos/días del forecast y el tratamiento de proveedor/lead time/lookback.
6. Aprobar el límite de commit y las transacciones autónomas de orden, recepción, cancelación y log.

No se registró aprobación de BA. No se inició Java ni PostgreSQL.
"""
    (ROOT / "assessment" / "COVERAGE_REPORT.md").write_text(report, encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
