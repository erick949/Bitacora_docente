"""
Módulo de gestión de base de datos SQLite.
Maneja la conexión, creación de tablas y operaciones CRUD.
"""

import sqlite3
import os
from datetime import datetime
from pathlib import Path


# Ruta base del proyecto
BASE_DIR = Path(__file__).parent.parent
DB_PATH = BASE_DIR / "database" / "bitacora.db"
EVIDENCIAS_DIR = BASE_DIR / "evidencias"


def get_connection() -> sqlite3.Connection:
    """Retorna una conexión a la base de datos SQLite."""
    EVIDENCIAS_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row  # Permite acceso por nombre de columna
    conn.execute("PRAGMA foreign_keys = ON")  # Activar claves foráneas
    return conn


def initialize_database():
    """
    Crea las tablas necesarias si no existen.
    Se llama al inicio de la aplicación.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Tabla principal de registros docentes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha       TEXT    NOT NULL,
            grupo       TEXT    NOT NULL,
            asignatura  TEXT    NOT NULL,
            tema        TEXT    NOT NULL,
            actividad   TEXT    NOT NULL,
            observaciones TEXT  DEFAULT '',
            seguimiento   TEXT  DEFAULT '',
            creado_en   TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
            actualizado_en TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )
    """)

    # Tabla de evidencias relacionada con registros (1:N)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidencias (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            registro_id  INTEGER NOT NULL,
            nombre_original TEXT NOT NULL,
            ruta_archivo TEXT NOT NULL,
            tipo_archivo TEXT NOT NULL,
            tamanio_bytes INTEGER DEFAULT 0,
            agregado_en  TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (registro_id) REFERENCES registros(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()
