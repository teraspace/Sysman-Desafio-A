#!/usr/bin/env python3
"""Export a fixed, read-only Oracle metadata catalog through SQLcl MCP.

The script never opens the reference checkout. It launches SQLcl MCP at R4,
connects through a password-saved SQLcl connection, and invokes only connect,
sql_run, and disconnect. Every SQL statement is a SELECT from a filtered,
read-only DISCOVERY_CATALOG view.
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import json
import os
import pathlib
import re
import select
import subprocess
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "assessment" / "exports"
SQLCL = pathlib.Path(
    os.environ.get(
        "SYSMAN_SQLCL",
        "/Users/charly/Library/Application Support/Sysman-Oracle-Lab/tools/sqlcl/bin/sql",
    )
)
JAVA_HOME = pathlib.Path(
    os.environ.get(
        "JAVA_HOME",
        "/Users/charly/Library/Application Support/Sysman-Oracle-Lab/tools/jdk-17.0.21.1+2/Contents/Home",
    )
)
SQLCL_HOME = pathlib.Path(
    os.environ.get(
        "SYSMAN_SQLCL_HOME",
        "/Users/charly/Library/Application Support/Sysman-Oracle-Lab/sqlcl-home",
    )
)
CONNECTION_NAME = "sysman-discovery"

QUERIES: dict[str, str] = {
    "objects": "SELECT owner, object_name, subobject_name, object_id, data_object_id, object_type, created, last_ddl_time, status, temporary, generated, secondary FROM DISCOVERY_CATALOG.V_OBJECTS ORDER BY object_type, object_name, subobject_name",
    "tables": "SELECT owner, table_name, tablespace_name, cluster_name, iot_type, temporary, partitioned, nested, status, num_rows, blocks, empty_blocks, avg_row_len, last_analyzed, logging FROM DISCOVERY_CATALOG.V_TABLES ORDER BY table_name",
    "columns": "SELECT owner, table_name, column_name, data_type, data_length, data_precision, data_scale, nullable, column_id, char_length, char_used, default_length, data_default_vc, virtual_column, hidden_column, user_generated FROM DISCOVERY_CATALOG.V_COLUMNS ORDER BY table_name, column_id",
    "source": "SELECT owner, name, type, line, text FROM DISCOVERY_CATALOG.V_SOURCE ORDER BY name, type, line",
    "procedures": "SELECT owner, object_name, procedure_name, object_type, subprogram_id, overload, authid FROM DISCOVERY_CATALOG.V_PROCEDURES ORDER BY object_name, subprogram_id",
    "triggers": "SELECT owner, trigger_name, trigger_type, triggering_event, table_owner, table_name, status, base_object_type, action_type, when_clause, description FROM DISCOVERY_CATALOG.V_TRIGGERS ORDER BY trigger_name",
    "errors": "SELECT owner, name, type, sequence, line, position, text FROM DISCOVERY_CATALOG.V_ERRORS ORDER BY name, type, sequence",
    "views": "SELECT owner, view_name, text_length, text_vc, read_only FROM DISCOVERY_CATALOG.V_VIEWS ORDER BY view_name",
    "indexes": "SELECT owner, index_name, index_type, table_owner, table_name, uniqueness, compression, status, visibility, partitioned, tablespace_name, leaf_blocks, distinct_keys, blevel, last_analyzed FROM DISCOVERY_CATALOG.V_INDEXES ORDER BY table_name, index_name",
    "index_columns": "SELECT owner, index_name, table_owner, table_name, column_name, column_position, column_length, char_length, descend FROM DISCOVERY_CATALOG.V_INDEX_COLUMNS ORDER BY table_name, index_name, column_position",
    "index_expressions": "SELECT owner, index_name, table_owner, table_name, column_expression, column_position FROM DISCOVERY_CATALOG.V_INDEX_EXPRESSIONS ORDER BY table_name, index_name, column_position",
    "materialized_views": "SELECT owner, mview_name, container_name, refresh_mode, refresh_method, build_mode, fast_refreshable, last_refresh_type, last_refresh_date, staleness, rewrite_enabled FROM DISCOVERY_CATALOG.V_MATERIALIZED_VIEWS ORDER BY mview_name",
    "constraints": "SELECT owner, constraint_name, constraint_type, table_name, search_condition_vc, r_owner, r_constraint_name, delete_rule, status, deferrable, deferred, validated, generated FROM DISCOVERY_CATALOG.V_CONSTRAINTS ORDER BY table_name, constraint_type, constraint_name",
    "constraint_columns": "SELECT owner, constraint_name, table_name, column_name, position FROM DISCOVERY_CATALOG.V_CONS_COLUMNS ORDER BY table_name, constraint_name, position",
    "sequences": "SELECT owner, sequence_name, min_value, max_value, increment_by, cycle_flag, order_flag, cache_size, last_number FROM DISCOVERY_CATALOG.V_SEQUENCES ORDER BY sequence_name",
    "synonyms": "SELECT owner, synonym_name, table_owner, table_name, db_link FROM DISCOVERY_CATALOG.V_SYNONYMS ORDER BY owner, synonym_name",
    "database_links": "SELECT owner, db_link, username, host, created FROM DISCOVERY_CATALOG.V_DB_LINKS ORDER BY owner, db_link",
    "types": "SELECT owner, type_name, typecode, attributes, methods, predefined, incomplete, final, instantiable, supertype_owner, supertype_name FROM DISCOVERY_CATALOG.V_TYPES ORDER BY type_name",
    "type_attributes": "SELECT owner, type_name, attr_name, attr_type_mod, attr_type_owner, attr_type_name, attr_no, length, precision, scale FROM DISCOVERY_CATALOG.V_TYPE_ATTRS ORDER BY type_name, attr_no",
    "scheduler_jobs": "SELECT owner, job_name, enabled, state, job_type, job_action, program_name, schedule_type, repeat_interval, start_date, last_start_date, next_run_date, run_count, failure_count FROM DISCOVERY_CATALOG.V_SCHEDULER_JOBS ORDER BY job_name",
    "jobs": "SELECT owner, job, log_user, priv_user, last_date, next_date, interval, broken, failures, what FROM DISCOVERY_CATALOG.V_JOBS ORDER BY job",
    "dependencies": "SELECT owner, name, type, referenced_owner, referenced_name, referenced_type, referenced_link_name, dependency_type FROM DISCOVERY_CATALOG.V_DEPENDENCIES ORDER BY owner, name, referenced_owner, referenced_name",
    "table_statistics": "SELECT owner, table_name, partition_name, subpartition_name, object_type, num_rows, blocks, empty_blocks, avg_row_len, last_analyzed, global_stats, user_stats, sample_size FROM DISCOVERY_CATALOG.V_TAB_STATISTICS ORDER BY table_name, partition_name, subpartition_name",
    "segments": "SELECT owner, segment_name, partition_name, segment_type, tablespace_name, bytes, blocks, extents FROM DISCOVERY_CATALOG.V_SEGMENTS ORDER BY segment_type, segment_name, partition_name",
    "object_privileges": "SELECT grantee, owner, table_name, privilege, grantable, hierarchy FROM DISCOVERY_CATALOG.V_OBJECT_PRIVILEGES ORDER BY owner, table_name, grantee, privilege",
    "system_privileges": "SELECT grantee, privilege, admin_option FROM DISCOVERY_CATALOG.V_SYSTEM_PRIVILEGES ORDER BY grantee, privilege",
    "role_grants": "SELECT grantee, granted_role, admin_option, default_role FROM DISCOVERY_CATALOG.V_ROLE_GRANTS ORDER BY grantee, granted_role",
    "table_comments": "SELECT owner, table_name, table_type, comments FROM DISCOVERY_CATALOG.V_TABLE_COMMENTS ORDER BY table_name",
    "column_comments": "SELECT owner, table_name, column_name, comments FROM DISCOVERY_CATALOG.V_COLUMN_COMMENTS ORDER BY table_name, column_name",
}


def validate_query(query: str) -> None:
    normalized = query.strip()
    if not normalized.upper().startswith("SELECT ") or ";" in normalized:
        raise ValueError("Only a single SELECT without a terminator is allowed")
    if re.search(r"\b(INSERT|UPDATE|DELETE|MERGE|CREATE|ALTER|DROP|GRANT|REVOKE|EXEC|CALL|BEGIN|COMMIT|ROLLBACK)\b", normalized, re.I):
        raise ValueError("Non-read-only SQL token found")
    views = re.findall(r"DISCOVERY_CATALOG\.(V_[A-Z_]+)", normalized, re.I)
    if not views or any(not view.upper().startswith("V_") for view in views):
        raise ValueError("Query must use a DISCOVERY_CATALOG view")
    if re.search(r"\b(SYS|SRC_OWNER)\.", normalized, re.I):
        raise ValueError("Direct SYS or SRC_OWNER access is prohibited")


def rpc_send(process: subprocess.Popen[str], message: dict[str, Any]) -> None:
    assert process.stdin is not None
    process.stdin.write(json.dumps(message, separators=(",", ":")) + "\n")
    process.stdin.flush()


def rpc_receive(process: subprocess.Popen[str], request_id: int, timeout: int = 60) -> dict[str, Any]:
    assert process.stdout is not None
    while True:
        ready, _, _ = select.select([process.stdout], [], [], timeout)
        if not ready:
            raise TimeoutError(f"SQLcl MCP request {request_id} timed out")
        line = process.stdout.readline()
        if not line:
            stderr = process.stderr.read() if process.stderr else ""
            raise RuntimeError(f"SQLcl MCP closed stdout: {stderr[-2000:]}")
        message = json.loads(line)
        if message.get("id") == request_id:
            return message


def tool_call(process: subprocess.Popen[str], request_id: int, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name not in {"connect", "sql_run", "disconnect"}:
        raise ValueError(f"MCP tool is not allowed: {name}")
    rpc_send(
        process,
        {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        },
    )
    response = rpc_receive(process, request_id)
    if "error" in response or response.get("result", {}).get("isError"):
        raise RuntimeError(json.dumps(response.get("error") or response["result"], ensure_ascii=False))
    return response["result"]


def parse_csv_result(result: dict[str, Any]) -> list[dict[str, str]]:
    text = "\n".join(block.get("text", "") for block in result.get("content", []) if block.get("type") == "text")
    rows = list(csv.reader(io.StringIO(text)))
    rows = [row for row in rows if row and any(cell.strip() for cell in row)]
    if not rows:
        return []
    header = [cell.strip() for cell in rows[0]]
    data: list[dict[str, str]] = []
    for row in rows[1:]:
        if len(row) == 1 and re.fullmatch(r"(?:no rows selected|\d+ rows? selected)\.?", row[0].strip(), re.I):
            break
        if len(row) != len(header):
            raise ValueError(f"Unexpected SQLcl CSV row width: {len(row)} (expected {len(header)})")
        data.append(dict(zip(header, row)))
    return data


def query_columns(query: str) -> list[str]:
    """Derive CSV headings for SELECTs that return no rows."""
    select_list = query.strip()[len("SELECT ") :].split(" FROM ", 1)[0]
    columns: list[str] = []
    for expression in select_list.split(","):
        alias = re.search(r"\bAS\s+([A-Z][A-Z0-9_$#]*)\s*$", expression, re.I)
        label = alias.group(1) if alias else expression.strip().split(".")[-1]
        columns.append(label.strip().strip('"').upper())
    return columns


def main() -> None:
    for query in QUERIES.values():
        validate_query(query)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    environment["JAVA_HOME"] = str(JAVA_HOME)
    environment["PATH"] = str(JAVA_HOME / "bin") + os.pathsep + environment.get("PATH", "")
    process = subprocess.Popen(
        [str(SQLCL), "-home", str(SQLCL_HOME), "-mcp", "-R", "4", "-S", "-noupdates", "-nohistory"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=environment,
        bufsize=1,
    )
    manifest: dict[str, Any] = {
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "database_user": "DISCOVERY",
        "scope": "SRC_OWNER through filtered, read-only DISCOVERY_CATALOG views",
        "sqlcl_restrict_level": 4,
        "mcp_tools_used": ["connect", "sql_run", "disconnect"],
        "exports": {},
    }
    connected = False
    try:
        rpc_send(
            process,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "sysman-discovery-export", "version": "1.0"},
                },
            },
        )
        initialized = rpc_receive(process, 1)
        if "error" in initialized:
            raise RuntimeError(json.dumps(initialized["error"], ensure_ascii=False))
        rpc_send(process, {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
        connected_result = tool_call(process, 2, "connect", {"connection_name": CONNECTION_NAME})
        connected = True
        for index, (name, query) in enumerate(QUERIES.items(), start=3):
            validate_query(query)
            result = tool_call(
                process,
                index,
                "sql_run",
                {"sql": query, "execution_type": "SYNCHRONOUS"},
            )
            records = parse_csv_result(result)
            with (OUTPUT_DIR / f"{name}.csv").open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=list(records[0]) if records else query_columns(query),
                    lineterminator="\n",
                )
                writer.writeheader()
                if records:
                    writer.writerows(records)
            (OUTPUT_DIR / f"{name}.json").write_text(
                json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            manifest["exports"][name] = {"rows": len(records), "query": query}
            print(f"{name}: {len(records)} rows")
        manifest["database_version"] = "23.26.3.0.0"
        manifest["connect_context"] = connected_result.get("content", [])[:2]
        (OUTPUT_DIR / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    finally:
        if connected:
            try:
                tool_call(process, 1000, "disconnect", {})
            except Exception:
                pass
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


if __name__ == "__main__":
    main()
