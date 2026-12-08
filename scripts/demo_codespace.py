"""Inicia uma demonstração privada com dados fictícios e banco temporário."""
import os
import secrets
import tempfile
from pathlib import Path

from waitress import serve
from werkzeug.security import generate_password_hash

from condoentrega import create_app
from condoentrega.db import conectar

def main():
    nome = os.getenv("CODESPACE_NAME")
    dominio = os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    senha = secrets.token_urlsafe(18)
    with tempfile.TemporaryDirectory(prefix="condo-demo-") as pasta:
        banco = str(Path(pasta) / "demo.db")
        app = create_app({
            "DATABASE": banco,
            "SECRET_KEY": secrets.token_hex(32),
            "SESSION_COOKIE_SECURE": bool(nome),
        })
        with conectar(banco) as conn:
            conn.execute("INSERT INTO usuario(login,senha_hash) VALUES(?,?)",
                         ("porteiro.demo", generate_password_hash(senha, method="scrypt")))
            conn.executemany("INSERT INTO apartamento(numero) VALUES(?)",
                             [(n,) for n in ("101", "102", "201", "202")])
        endereco = f"https://{nome}-8000.{dominio}" if nome else "http://127.0.0.1:8000"
        print("\nCondoEntrega — demonstração com dados fictícios", flush=True)
        print(f"Endereço: {endereco}", flush=True)
        print("Usuário: porteiro.demo", flush=True)
        print(f"Senha temporária: {senha}", flush=True)
        print("Mantenha a porta privada. Os dados serão descartados ao encerrar a execução.\n", flush=True)
        serve(app, host="0.0.0.0" if nome else "127.0.0.1", port=8000)

if __name__ == "__main__":
    main()
