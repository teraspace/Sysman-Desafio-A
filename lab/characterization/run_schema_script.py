#!/usr/bin/env python3
"""Run a checked-in SQL*Plus script as one CHAR_* owner without exposing secrets."""

from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SERVICE = "sysman-oracle-lab"
SCHEMAS = {"CHAR_BASELINE": "sysman-char-baseline", "CHAR_CANDIDATE": "sysman-char-candidate"}
DOCKER = ["docker", "--context", "colima-sysman-lab", "exec", "-i", "sysman-oracle-discovery"]
INCLUDE = re.compile(r"^(\s*)@@([^\s]+)\s*$")


def keychain_password(account: str) -> str:
    result = subprocess.run(
        ["security", "find-generic-password", "-w", "-s", SERVICE, "-a", account],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("credential not found in macOS Keychain")
    return result.stdout.rstrip("\r\n")


def expand(path: pathlib.Path, stack: tuple[pathlib.Path, ...] = ()) -> str:
    path = path.resolve()
    if ROOT not in path.parents:
        raise RuntimeError("SQL script path must stay inside this repository")
    if path in stack:
        raise RuntimeError("recursive SQL*Plus include detected")
    lines: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = INCLUDE.match(line)
        if match:
            included = (path.parent / match.group(2)).resolve()
            lines.append(expand(included, stack + (path,)))
        else:
            lines.append(line)
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("schema", choices=sorted(SCHEMAS))
    parser.add_argument("script", type=pathlib.Path)
    parser.add_argument("--output", type=pathlib.Path)
    args = parser.parse_args()
    if not args.script.is_absolute():
        args.script = ROOT / args.script
    password = keychain_password(SCHEMAS[args.schema])
    sql = (
        "SET ECHO OFF\nSET DEFINE OFF\nWHENEVER SQLERROR EXIT SQL.SQLCODE\n"
        f'CONNECT {args.schema}/"{password}"@//127.0.0.1:1521/FREEPDB1\n'
        "SET ECHO OFF\n"
        + expand(args.script)
    )
    result = subprocess.run(
        DOCKER + ["sqlplus", "-s", "/nolog"],
        input=sql,
        text=True,
        capture_output=True,
        check=False,
    )
    output = result.stdout + result.stderr
    if args.output:
        target = args.output if args.output.is_absolute() else ROOT / args.output
        if ROOT not in target.resolve().parents:
            raise RuntimeError("output path must stay inside this repository")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(output, encoding="utf-8")
    print(output, end="")
    if result.returncode != 0 or re.search(r"SP2-|ORA-(?:01017|01045|12154|12514)", output):
        return result.returncode or 1
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"SQL runner stopped: {exc}", file=sys.stderr)
        raise SystemExit(1)
