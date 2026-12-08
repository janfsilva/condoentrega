import pytest
from werkzeug.security import generate_password_hash
from condoentrega import create_app
from condoentrega.db import conectar
from condoentrega.services import cadastrar, consultar, retirar, resumir

@pytest.fixture
def app(tmp_path):
    app = create_app({"TESTING":True,"SECRET_KEY":"chave-exclusiva-de-teste","DATABASE":str(tmp_path/"teste.db")})
    with conectar(app.config["DATABASE"]) as conn:
        conn.execute("INSERT INTO usuario(login,senha_hash) VALUES(?,?)", ("teste",generate_password_hash("senha-ficticia-123",method="scrypt")))
        conn.execute("INSERT INTO apartamento(numero) VALUES('101')")
    return app

def post(client, url, data):
    with client.session_transaction() as sess:
        csrf = sess["csrf"]
    return client.post(url,data={**data,"csrf":csrf},follow_redirects=True)

def login(client):
    client.get("/")
    return post(client,"/",{"usuario":"teste","senha":"senha-ficticia-123"})

def test_regra_cadastro_invalido(app):
    with pytest.raises(ValueError):
        cadastrar(app.config["DATABASE"],"999","Pessoa fictícia","",1)

def test_regra_retirada_unica(app):
    db=app.config["DATABASE"]
    ident=cadastrar(db,"101","Pessoa fictícia","",1)
    assert len(consultar(db,"101","Pendente"))==1
    assert retirar(db,ident,1)
    assert not retirar(db,ident,1)
    assert len(consultar(db,"101","Retirada"))==1

def test_fluxo_integrado(app):
    client=app.test_client()
    assert client.get("/encomendas").status_code==302
    assert login(client).status_code==200
    resposta=post(client,"/cadastro",{"apartamento":"101","destinatario":"Pessoa fictícia","rastreio":"DEMO001"})
    assert "Encomenda cadastrada" in resposta.text
    assert "Pendente" in resposta.text
    resposta=post(client,"/retirada/1",{})
    assert "Retirada confirmada" in resposta.text
    assert "✓ Retirada" in resposta.text
    post(client,"/sair",{})
    assert client.get("/encomendas").status_code==302

def test_senha_invalida_csrf_e_escape(app):
    client=app.test_client()
    client.get("/")
    assert "Usuário ou senha incorretos" in post(client,"/",{"usuario":"teste","senha":"errada"}).text
    login(client)
    assert client.post("/cadastro",data={}).status_code==400
    resposta=post(client,"/cadastro",{"apartamento":"101","destinatario":"<script>alert(1)</script>","rastreio":""})
    assert "<script>alert(1)</script>" not in resposta.text
    assert "&lt;script&gt;" in resposta.text
    with conectar(app.config["DATABASE"]) as conn:
        assert conn.execute("SELECT senha_hash FROM usuario").fetchone()[0].startswith("scrypt:")


def test_resumo_atualizado_e_filtros(app):
    db = app.config["DATABASE"]
    assert resumir(db) == {"total": 0, "pendentes": 0, "retiradas": 0}
    with conectar(db) as conn:
        conn.execute("INSERT INTO apartamento(numero) VALUES('102')")
    primeiro = cadastrar(db, "101", "Pessoa fictícia", "", 1)
    cadastrar(db, "102", "Outro teste", "", 1)
    assert retirar(db, primeiro, 1)
    assert resumir(db) == {"total": 2, "pendentes": 1, "retiradas": 1}
    assert resumir(db, "101") == {"total": 1, "pendentes": 0, "retiradas": 1}
    client = app.test_client()
    login(client)
    resposta = client.get("/encomendas?apartamento=101&status=Pendente")
    assert resposta.status_code == 200
    assert 'id="total-pendentes">0</strong>' in resposta.text
    assert 'id="total-retiradas">1</strong>' in resposta.text
    assert "Nenhuma encomenda encontrada." in resposta.text
