import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS apartamento (
    id INTEGER PRIMARY KEY,
    numero TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS usuario (
    id INTEGER PRIMARY KEY,
    login TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    sessao TEXT
);
CREATE TABLE IF NOT EXISTS encomenda (
    id INTEGER PRIMARY KEY,
    apartamento_id INTEGER NOT NULL REFERENCES apartamento(id),
    destinatario TEXT NOT NULL,
    rastreio TEXT,
    recebido_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    recebido_por INTEGER NOT NULL REFERENCES usuario(id),
    status TEXT NOT NULL DEFAULT 'Pendente' CHECK(status IN ('Pendente','Retirada')),
    retirado_em TEXT,
    retirado_por INTEGER REFERENCES usuario(id),
    CHECK ((status='Pendente' AND retirado_em IS NULL AND retirado_por IS NULL)
        OR (status='Retirada' AND retirado_em IS NOT NULL AND retirado_por IS NOT NULL))
);
CREATE INDEX IF NOT EXISTS idx_encomenda_apto ON encomenda(apartamento_id,status);
CREATE TABLE IF NOT EXISTS tentativa_login (
    origem TEXT PRIMARY KEY, quantidade INTEGER NOT NULL, inicio INTEGER NOT NULL
);
"""

@contextmanager
def conectar(caminho):
    conn = sqlite3.connect(caminho)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def inicializar(caminho):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    with conectar(caminho) as conn:
        conn.executescript(SCHEMA)
