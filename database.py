import hashlib
import os
import sqlite3
import time

# Banco SQLite local, salvo na pasta do projeto.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'controle_os.db')

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    cpf TEXT,
    phone TEXT,
    address TEXT,
    email TEXT
);

CREATE TABLE IF NOT EXISTS equipments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_client INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    brand TEXT,
    model TEXT,
    serial TEXT,
    defect_for_repair TEXT,
    price REAL DEFAULT 0,
    obs TEXT,
    description TEXT,
    autorizado INTEGER DEFAULT 0,
    devolucao INTEGER DEFAULT 0,
    pronto INTEGER DEFAULT 0,
    entregue INTEGER DEFAULT 0,
    garantia INTEGER DEFAULT 0,
    departure_warranty INTEGER DEFAULT 0,
    -- datas em milissegundos desde epoch (mesmo formato que a API usava)
    entry_date INTEGER,
    departure_date INTEGER,
    entry_equipment_warranty INTEGER,
    departure_equipment_warranty INTEGER
);
"""

DEFAULT_LOGIN = 'admin'
DEFAULT_PASSWORD = 'admin'


def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def now_millis():
    return int(time.time() * 1000)


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)
        has_user = conn.execute('SELECT 1 FROM users LIMIT 1').fetchone()
        if has_user is None:
            conn.execute(
                'INSERT INTO users (login, password) VALUES (?, ?)',
                (DEFAULT_LOGIN, hash_password(DEFAULT_PASSWORD)),
            )


init_db()
