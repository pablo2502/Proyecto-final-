#!/usr/bin/env python3
"""
RNF5 / ISO 27001: genera un volcado SQL completo (estructura + datos) de la base SQLite.

Uso (desde esta carpeta):
  python export_backup.py
  python export_backup.py ruta\\personalizada.sql

Salida por defecto: backups/gimnasio_respaldo_completo.sql
"""

from __future__ import annotations

import os
import sys

import sqlite3

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "database.db")
DEFAULT_OUT = os.path.join(APP_DIR, "backups", "gimnasio_respaldo_completo.sql")

DUMP_HEADER = "-- Respaldo completo generado por export_backup.py (RNF5)\n"


def dump_sql_text(db_path: str) -> str:
    """Volcado SQL completo (estructura + datos) para copia de seguridad RNF5."""
    conn = sqlite3.connect(db_path)
    try:
        chunks = [DUMP_HEADER]
        for line in conn.iterdump():
            chunks.append(line)
            chunks.append("\n")
        return "".join(chunks)
    finally:
        conn.close()


def main() -> None:
    out_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    if not os.path.isfile(DB_PATH):
        print(f"No existe la base de datos: {DB_PATH}")
        sys.exit(1)

    sql_text = dump_sql_text(DB_PATH)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(sql_text)

    print(f"Respaldo escrito en: {out_path}")


if __name__ == "__main__":
    main()
