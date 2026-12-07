#!/usr/bin/env python3
"""Provision only the two local characterization owners in FREEPDB1.

Passwords are generated and stored in macOS Keychain, then passed to SQL*Plus
over stdin. This script does not print or write credentials and does not touch
SRC_OWNER, DISCOVERY_CATALOG, instance parameters, or volumes.
"""

from __future__ import annotations

import secrets
import string
import subprocess
import sys

SERVICE = "sysman-oracle-lab"
ACCOUNTS = {
    "CHAR_BASELINE": "sysman-char-baseline",
    "CHAR_CANDIDATE": "sysman-char-candidate",
}
DOCKER = ["docker", "--context", "colima-sysman-lab", "exec", "-i", "sysman-oracle-discovery"]


def sqlplus(sql: str) -> str:
    result = subprocess.run(
        DOCKER + ["sqlplus", "-s", "/ as sysdba"],
        input=sql,
        text=True,
        capture_output=True,
        check=False,
    )
    output = result.stdout + result.stderr
    if result.returncode != 0 or "ORA-" in output or "SP2-" in output:
        raise RuntimeError("SQL*Plus failed; output was suppressed to avoid exposing session data")
    return result.stdout


def keychain_read(account: str) -> str | None:
    result = subprocess.run(
        ["security", "find-generic-password", "-w", "-s", SERVICE, "-a", account],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    return result.stdout.rstrip("\r\n")


def keychain_write(account: str, password: str) -> None:
    result = subprocess.run(
        ["security", "add-generic-password", "-U", "-s", SERVICE, "-a", account, "-w", password],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("Could not store the generated credential in macOS Keychain")


def new_password() -> str:
    alphabet = string.ascii_letters + string.digits + "!#%+-_.@"
    while True:
        value = "".join(secrets.choice(alphabet) for _ in range(40))
        if (
            any(c.islower() for c in value)
            and any(c.isupper() for c in value)
            and any(c.isdigit() for c in value)
            and any(c in "!#%+-_.@" for c in value)
        ):
            return value


def main() -> int:
    inventory = sqlplus(
        "SET PAGESIZE 0 FEEDBACK OFF HEADING OFF VERIFY OFF ECHO OFF\n"
        "ALTER SESSION SET CONTAINER=FREEPDB1;\n"
        "SELECT username FROM dba_users WHERE username IN ('CHAR_BASELINE','CHAR_CANDIDATE') ORDER BY username;\n"
        "EXIT\n"
    )
    existing = {line.strip() for line in inventory.splitlines() if line.strip() in ACCOUNTS}
    passwords: dict[str, str] = {}
    for schema, account in ACCOUNTS.items():
        password = keychain_read(account)
        if schema in existing and password is None:
            raise RuntimeError(f"{schema} already exists but its credential is absent from Keychain; no changes made")
        if password is None:
            password = new_password()
            keychain_write(account, password)
        passwords[schema] = password

    statements = [
        "SET DEFINE OFF",
        "SET ECHO OFF",
        "WHENEVER SQLERROR EXIT SQL.SQLCODE",
        "ALTER SESSION SET CONTAINER=FREEPDB1;",
    ]
    for schema, password in passwords.items():
        if schema not in existing:
            statements.append(
                f'CREATE USER {schema} IDENTIFIED BY "{password}" '
                "DEFAULT TABLESPACE USERS TEMPORARY TABLESPACE TEMP QUOTA 20M ON USERS;"
            )
        statements.extend(
            [
                f"GRANT CREATE SESSION, CREATE TABLE, CREATE SEQUENCE, CREATE PROCEDURE, CREATE TRIGGER, CREATE VIEW TO {schema};",
                f"ALTER USER {schema} QUOTA 20M ON USERS;",
            ]
        )
    statements.extend(
        [
            "SET PAGESIZE 100 LINESIZE 180 FEEDBACK OFF VERIFY OFF",
            "SELECT username || '|' || account_status FROM dba_users WHERE username IN ('CHAR_BASELINE','CHAR_CANDIDATE') ORDER BY username;",
            "SELECT grantee || '|' || privilege FROM dba_sys_privs WHERE grantee IN ('CHAR_BASELINE','CHAR_CANDIDATE') ORDER BY grantee, privilege;",
            "SELECT grantee || '|' || owner || '|' || table_name || '|' || privilege FROM dba_tab_privs WHERE grantee IN ('CHAR_BASELINE','CHAR_CANDIDATE') ORDER BY grantee, owner, table_name, privilege;",
            "EXIT",
        ]
    )
    print(sqlplus("\n".join(statements) + "\n"))
    print("Credentials reside only in macOS Keychain; no password was emitted.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Provisioning stopped: {exc}", file=sys.stderr)
        raise SystemExit(1)
