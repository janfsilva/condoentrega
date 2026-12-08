"""Publicação acadêmica do CondoEntrega: somente dados fictícios."""
import os
import sqlite3
from pathlib import Path

from waitress import serve
from werkzeug.security import generate_password_hash

from condoentrega import create_app
from condoentrega.db import conectar

def criar_app_nuvem():
    senha = os.environ["CONDO_DEMO_PASSWORD"]
    if len(senha) < 12 or len(senha) > 256:
        raise RuntimeError("CONDO_DEMO_PASSWORD deve ter entre 12 e 256 caracteres.")
    banco = os.getenv("CONDO_DATABASE", str(Path("/tmp") / "condoentrega-demo.db"))
    app = create_app({"DATABASE": banco, "SESSION_COOKIE_SECURE": True})
    with conectar(banco) as conn:
        conn.execute("INSERT INTO usuario(login,senha_hash) VALUES(?,?) "
                     "ON CONFLICT(login) DO UPDATE SET senha_hash=excluded.senha_hash",
                     ("porteiro.demo", generate_password_hash(senha, method="scrypt")))
        conn.executemany("INSERT OR IGNORE INTO apartamento(numero) VALUES(?)",
                         [(n,) for n in ("101", "102", "201", "202")])

    @app.get("/health")
    def health():
        try:
            with conectar(app.config["DATABASE"]) as conn:
                conn.execute("SELECT id FROM encomenda LIMIT 1").fetchone()
        except sqlite3.Error:
            app.logger.exception("Falha na verificação do banco de demonstração")
            return {"status": "DOWN"}, 503
        return {"status": "UP"}, 200

    return app

if __name__ == "__main__":
    serve(criar_app_nuvem(), host="0.0.0.0", port=int(os.getenv("PORT", "10000")))
