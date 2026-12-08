from scripts.deploy_render import criar_app_nuvem
from condoentrega.db import conectar
from werkzeug.security import check_password_hash

def test_nuvem_health_e_dados_demo(monkeypatch, tmp_path):
    banco = str(tmp_path / "demo.db")
    monkeypatch.setenv("CONDO_DATABASE", banco)
    monkeypatch.setenv("CONDO_SECRET_KEY", "chave-apenas-para-teste")
    monkeypatch.setenv("CONDO_DEMO_PASSWORD", "senha-ficticia-de-teste")
    app = criar_app_nuvem()
    assert app.config["SESSION_COOKIE_SECURE"]
    cliente = app.test_client()
    resposta = cliente.get("/health")
    assert resposta.status_code == 200
    assert resposta.json == {"status": "UP"}
    with conectar(banco) as conn:
        user = conn.execute("SELECT senha_hash FROM usuario WHERE login='porteiro.demo'").fetchone()
        assert check_password_hash(user["senha_hash"], "senha-ficticia-de-teste")
        assert conn.execute("SELECT COUNT(*) FROM apartamento").fetchone()[0] == 4
        conn.execute("DROP TABLE encomenda")
    resposta = cliente.get("/health")
    assert resposta.status_code == 503
    assert resposta.json == {"status": "DOWN"}
