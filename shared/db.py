"""
Database connection factory.
Supports: fabric, sqlserver
Stubs for: snowflake, postgres, redshift, bigquery
"""
from __future__ import annotations
import struct
import pyodbc
from typing import Any

ODBC_DRIVER = "ODBC Driver 18 for SQL Server"


def connect_from_config(db_cfg: dict[str, Any]) -> pyodbc.Connection:
    db_type = db_cfg.get("type", "").lower()
    if db_type == "fabric":
        return connect_fabric(db_cfg)
    if db_type == "sqlserver":
        return connect_sqlserver(db_cfg)
    raise ValueError(f"Unsupported database type: {db_type!r}")


def connect_fabric(cfg: dict[str, Any]) -> pyodbc.Connection:
    _check_az_login()
    from azure.identity import AzureCliCredential
    credential = AzureCliCredential()
    token = credential.get_token("https://database.windows.net/.default")
    token_bytes = token.token.encode("utf-16-le")
    token_struct = struct.pack(f"<I{len(token_bytes)}s", len(token_bytes), token_bytes)
    conn_str = (
        f"Driver={{{ODBC_DRIVER}}};"
        f"Server={cfg['server']};"
        f"Database={cfg['name']};"
        "Encrypt=yes;TrustServerCertificate=no;"
    )
    conn = pyodbc.connect(conn_str, attrs_before={1256: token_struct}, timeout=30)
    return conn


def connect_sqlserver(cfg: dict[str, Any]) -> pyodbc.Connection:
    encrypt = cfg.get("encrypt", True)
    trust_cert = cfg.get("trust_server_certificate", False)
    conn_str = (
        f"Driver={{{ODBC_DRIVER}}};"
        f"Server={cfg['server']};"
        f"Database={cfg['name']};"
        f"Trusted_Connection=yes;"
        f"Encrypt={'yes' if encrypt else 'no'};"
        f"TrustServerCertificate={'yes' if trust_cert else 'no'};"
    )
    return pyodbc.connect(conn_str, timeout=30)


def _check_az_login() -> None:
    """Verify Azure CLI session is active before attempting Fabric connection."""
    import subprocess
    result = subprocess.run(
        ["az", "account", "show"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(
            "Azure CLI session has expired or is not logged in.\n"
            "Run: az login\n"
            "Then retry."
        )
