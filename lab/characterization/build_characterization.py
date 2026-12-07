#!/usr/bin/env python3
"""Generate isolated characterization DDL only from Oracle exports."""

from __future__ import annotations

import csv
import pathlib
import re
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXPORTS = ROOT / "assessment" / "exports"
OUT = pathlib.Path(__file__).resolve().parent / "generated"
SCHEMAS = {"baseline": "CHAR_BASELINE", "candidate": "CHAR_CANDIDATE"}
TABLE_ORDER = [
    "SUPPLIERS",
    "WAREHOUSES",
    "PRODUCTS",
    "PRODUCT_STOCK",
    "ORDERS",
    "ORDER_ITEMS",
    "LOW_STOCK_ALERTS",
    "STOCK_TXN_LOG",
]


def rows(name: str) -> list[dict[str, str]]:
    with (EXPORTS / f"{name}.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_source() -> dict[tuple[str, str], list[str]]:
    groups: dict[tuple[str, str], list[tuple[int, str]]] = defaultdict(list)
    for row in rows("source"):
        groups[(row["NAME"], row["TYPE"])].append((int(row["LINE"]), row["TEXT"].rstrip("\r\n")))
    return {key: [line for _, line in sorted(value)] for key, value in groups.items()}


def column_type(row: dict[str, str]) -> str:
    kind = row["DATA_TYPE"].upper()
    if kind in {"VARCHAR2", "CHAR", "NVARCHAR2", "NCHAR"}:
        length = row["CHAR_LENGTH"] if row["CHAR_USED"] == "C" else row["DATA_LENGTH"]
        semantics = "CHAR" if row["CHAR_USED"] == "C" else "BYTE"
        return f"{kind}({int(length)} {semantics})"
    if kind == "NUMBER":
        if row["DATA_PRECISION"]:
            scale = row["DATA_SCALE"] or "0"
            return f"NUMBER({row['DATA_PRECISION']},{scale})"
        return "NUMBER"
    if kind.startswith("TIMESTAMP"):
        return f"TIMESTAMP({row['DATA_SCALE'] or '6'})"
    return kind


def column_default(row: dict[str, str]) -> str:
    value = row["DATA_DEFAULT_VC"].strip()
    if not value:
        return ""
    value = re.sub(
        r'"SRC_OWNER"\."([A-Z0-9_$#]+)"\.(NEXTVAL|CURRVAL)',
        r'\1.\2',
        value,
        flags=re.I,
    )
    if "SRC_OWNER" in value.upper() or "DISCOVERY_CATALOG" in value.upper():
        raise ValueError(f"Cross-schema default requires explicit review: {row['TABLE_NAME']}.{row['COLUMN_NAME']}")
    return f" DEFAULT {value}"


def constraint_columns() -> dict[str, list[str]]:
    grouped: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for row in rows("constraint_columns"):
        position = int(row["POSITION"] or "0")
        grouped[row["CONSTRAINT_NAME"]].append((position, row["COLUMN_NAME"]))
    return {name: [column for _, column in sorted(items)] for name, items in grouped.items()}


def table_constraint_sql(
    table_name: str,
    constraints: list[dict[str, str]],
    columns_by_constraint: dict[str, list[str]],
    parent_by_name: dict[str, dict[str, str]],
) -> list[str]:
    statements: list[str] = []
    for row in constraints:
        kind = row["CONSTRAINT_TYPE"]
        name = row["CONSTRAINT_NAME"]
        generated = name.startswith("SYS_")
        label = "" if generated else f"CONSTRAINT {name} "
        if kind == "C":
            expression = row["SEARCH_CONDITION_VC"].strip()
            if re.search(r'"[A-Z0-9_$#]+"\s+IS\s+NOT\s+NULL\s*$', expression, re.I):
                continue
            statements.append(f"{label}CHECK ({expression})")
        elif kind in {"P", "U"}:
            clause = "PRIMARY KEY" if kind == "P" else "UNIQUE"
            cols = ", ".join(columns_by_constraint[name])
            statements.append(f"{label}{clause} ({cols})")
        elif kind == "R":
            parent = parent_by_name[row["R_CONSTRAINT_NAME"]]
            child_cols = ", ".join(columns_by_constraint[name])
            parent_cols = ", ".join(columns_by_constraint[parent["CONSTRAINT_NAME"]])
            statement = f"{label}FOREIGN KEY ({child_cols}) REFERENCES {parent['TABLE_NAME']} ({parent_cols})"
            if row["DELETE_RULE"] not in {"", "NO ACTION"}:
                statement += f" ON DELETE {row['DELETE_RULE']}"
            statements.append(statement)
    return statements


def sql_for_schema(schema: str, variant: str, source: dict[tuple[str, str], list[str]]) -> str:
    table_rows = rows("tables")
    table_names = {row["TABLE_NAME"] for row in table_rows}
    columns = rows("columns")
    constraints = rows("constraints")
    by_constraint_cols = constraint_columns()
    parent_by_name = {row["CONSTRAINT_NAME"]: row for row in constraints}
    out = [
        "-- Generated only from assessment/exports produced by Oracle.",
        f"-- Target owner: {schema}; variant: {variant}.",
        "SET DEFINE OFF",
        "SET SERVEROUTPUT ON",
        "WHENEVER SQLERROR EXIT SQL.SQLCODE",
        f"DECLARE BEGIN IF USER <> '{schema}' THEN RAISE_APPLICATION_ERROR(-20991, 'Wrong schema for install'); END IF; END;",
        "/",
        "ALTER SESSION SET PLSQL_OPTIMIZE_LEVEL=1;",
        "",
    ]

    for sequence in sorted(rows("sequences"), key=lambda r: r["SEQUENCE_NAME"]):
        name = sequence["SEQUENCE_NAME"]
        out.append(
            f"CREATE SEQUENCE {name} MINVALUE {sequence['MIN_VALUE']} MAXVALUE {sequence['MAX_VALUE']} "
            f"INCREMENT BY {sequence['INCREMENT_BY']} {'CYCLE' if sequence['CYCLE_FLAG']=='Y' else 'NOCYCLE'} "
            f"{'CACHE '+sequence['CACHE_SIZE'] if int(sequence['CACHE_SIZE'])>0 else 'NOCACHE'};"
        )
    out.append("")

    constraints_by_table: dict[str, list[dict[str, str]]] = defaultdict(list)
    for constraint in constraints:
        constraints_by_table[constraint["TABLE_NAME"]].append(constraint)

    for table_name in TABLE_ORDER:
        if table_name not in table_names:
            raise ValueError(f"Expected table missing from Oracle exports: {table_name}")
        table_columns = [row for row in columns if row["TABLE_NAME"] == table_name]
        definitions = []
        for row in sorted(table_columns, key=lambda item: int(item["COLUMN_ID"])):
            definition = f"  {row['COLUMN_NAME']} {column_type(row)}{column_default(row)}"
            if row["NULLABLE"] == "N":
                definition += " NOT NULL"
            definitions.append(definition)
        definitions.extend(
            f"  {item}"
            for item in table_constraint_sql(
                table_name,
                constraints_by_table[table_name],
                by_constraint_cols,
                parent_by_name,
            )
        )
        out.append(f"CREATE TABLE {table_name} (\n" + ",\n".join(definitions) + "\n);")
        out.append("")

    for view in sorted(rows("views"), key=lambda r: r["VIEW_NAME"]):
        out.append(f"CREATE OR REPLACE VIEW {view['VIEW_NAME']} AS\n{view['TEXT_VC'].rstrip().rstrip(';')};")
        out.append("")

    for kind in ("PACKAGE", "PACKAGE BODY"):
        lines = source[("PKG_INVENTORY", kind)]
        out.append("CREATE OR REPLACE " + "\n".join(lines))
        out.append("/")
        out.append("")

    triggers = sorted(name for name, kind in source if kind == "TRIGGER")
    for name in triggers:
        lines = list(source[(name, "TRIGGER")])
        if variant == "candidate" and name == "TRG_STOCK_ALERT_CHECK":
            declaration = "    v_cnt  PLS_INTEGER := 0;"
            condition = "        IF :NEW.qty_on_hand <= (SELECT reorder_min FROM products WHERE product_id = :NEW.product_id) THEN"
            if declaration not in lines or condition not in lines:
                raise ValueError("Expected exported LEGACY-001 source was not found; refusing candidate patch")
            lines.insert(lines.index(declaration) + 1, "    v_reorder_min NUMBER;")
            index = lines.index(condition)
            lines[index : index + 1] = [
                "        SELECT reorder_min INTO v_reorder_min",
                "        FROM products WHERE product_id = :NEW.product_id;",
                "        IF :NEW.qty_on_hand <= v_reorder_min THEN",
            ]
        out.append("CREATE OR REPLACE " + "\n".join(lines))
        out.append("/")
        out.append(f"SHOW ERRORS TRIGGER {name}")
        out.append("")

    generated = "\n".join(out)
    if "SRC_OWNER." in generated.upper() or "DISCOVERY_CATALOG." in generated.upper():
        raise ValueError(f"Cross-schema reference found in generated SQL for {schema}")
    return generated


def restore_sql(schema: str, variant: str) -> str:
    app_drop = [
        "DROP TRIGGER TRG_STOCK_ALERT_CHECK",
        "DROP TRIGGER TRG_RESOLVE_ALERT_ON_RECEIPT",
        "DROP TRIGGER TRG_ORDER_CANCEL_RESTOCK",
        "DROP VIEW VW_TOP_MOVING_PRODUCTS",
        "DROP VIEW VW_MONTHLY_CONSUMPTION",
        "DROP VIEW VW_OPEN_REORDER_ALERTS",
        "DROP VIEW VW_STOCK_HEALTH",
        "DROP PACKAGE PKG_INVENTORY",
        "DROP TABLE ORDER_ITEMS CASCADE CONSTRAINTS PURGE",
        "DROP TABLE ORDERS CASCADE CONSTRAINTS PURGE",
        "DROP TABLE LOW_STOCK_ALERTS CASCADE CONSTRAINTS PURGE",
        "DROP TABLE STOCK_TXN_LOG CASCADE CONSTRAINTS PURGE",
        "DROP TABLE PRODUCT_STOCK CASCADE CONSTRAINTS PURGE",
        "DROP TABLE PRODUCTS CASCADE CONSTRAINTS PURGE",
        "DROP TABLE WAREHOUSES CASCADE CONSTRAINTS PURGE",
        "DROP TABLE SUPPLIERS CASCADE CONSTRAINTS PURGE",
    ]
    sequence_drops = [f"DROP SEQUENCE {r['SEQUENCE_NAME']}" for r in sorted(rows("sequences"), key=lambda x: x["SEQUENCE_NAME"])]
    drop_block = [
        "DECLARE",
        "  PROCEDURE drop_if_present(p_ddl VARCHAR2) IS",
        "  BEGIN",
        "    EXECUTE IMMEDIATE p_ddl;",
        "  EXCEPTION",
        "    WHEN OTHERS THEN",
        "      IF SQLCODE NOT IN (-942, -2289, -4043, -4080) THEN RAISE; END IF;",
        "  END;",
        "BEGIN",
        "  IF USER <> '" + schema + "' THEN RAISE_APPLICATION_ERROR(-20991, 'Wrong schema for restore'); END IF;",
        *[f"  drop_if_present('{statement}');" for statement in app_drop + sequence_drops],
        "END;",
        "/",
    ]
    return "\n".join(
        [
            "-- DESTRUCTIVE only within the named characterization owner.",
            "-- Preserves PLSQL_PROFILER_* tables and all other schemas.",
            "SET DEFINE OFF",
            "WHENEVER SQLERROR EXIT SQL.SQLCODE",
            *drop_block,
            f"@@schema_objects_{variant}.sql",
            "@@../seed_v2.sql",
            "EXIT",
            "",
        ]
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    source = read_source()
    for variant, schema in SCHEMAS.items():
        (OUT / f"schema_objects_{variant}.sql").write_text(
            sql_for_schema(schema, variant, source), encoding="utf-8"
        )
        (OUT / f"restore_{variant}.sql").write_text(restore_sql(schema, variant), encoding="utf-8")
    print(f"Generated baseline and candidate DDL from {len(rows('source'))} Oracle source rows")


if __name__ == "__main__":
    main()
