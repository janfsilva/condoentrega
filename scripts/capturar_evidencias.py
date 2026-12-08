"""Capturas reais do MVP, com banco temporário e dados exclusivamente fictícios."""
import tempfile
import threading
import secrets
from pathlib import Path
from werkzeug.serving import make_server
from werkzeug.security import generate_password_hash
from playwright.sync_api import sync_playwright, expect
from condoentrega import create_app
from condoentrega.db import conectar

def main():
    destino = Path("evidencias")
    destino.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as pasta:
        banco = str(Path(pasta) / "demo.db")
        senha = secrets.token_urlsafe(24)
        app = create_app({"DATABASE": banco, "SECRET_KEY": secrets.token_hex(32),
                          "SESSION_COOKIE_SECURE": False})
        with conectar(banco) as conn:
            conn.execute("INSERT INTO usuario(login,senha_hash) VALUES(?,?)",
                         ("porteiro.demo", generate_password_hash(senha)))
            conn.executemany("INSERT INTO apartamento(numero) VALUES(?)", [("101",), ("102",)])
        servidor = make_server("127.0.0.1", 0, app)
        thread = threading.Thread(target=servidor.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{servidor.server_port}"
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="chrome", headless=True)
                page = browser.new_page(viewport={"width": 1280, "height": 900},
                                        locale="pt-BR", device_scale_factor=1)
                page.goto(url)
                page.locator("#usuario").fill("porteiro.demo")
                page.locator("#senha").fill(senha)
                page.get_by_role("button", name="Entrar").click()
                expect(page.get_by_role("heading", name="Consulta e retirada de encomendas")).to_be_visible()
                def registrar(apto, nome, codigo):
                    page.goto(url + "/cadastro")
                    page.locator("#apartamento").select_option(apto)
                    page.locator("#destinatario").fill(nome)
                    page.locator("#rastreio").fill(codigo)
                    page.get_by_role("button", name="Salvar encomenda").click()
                    expect(page.get_by_text("Encomenda cadastrada com sucesso.")).to_be_visible()
                registrar("101", "Morador Teste", "TESTE001")
                expect(page.locator(".situacao.pendente")).to_have_text("◷ Pendente")
                page.screenshot(path=destino / "01_cadastro_confirmado.png")
                page.locator("#apartamento").fill("101")
                page.get_by_role("button", name="Pesquisar").click()
                page.once("dialog", lambda dialog: dialog.accept())
                page.get_by_role("button", name="Confirmar retirada #1").click()
                expect(page.get_by_text("Retirada confirmada com sucesso.")).to_be_visible()
                expect(page.locator(".situacao.retirada")).to_have_text("✓ Retirada")
                page.screenshot(path=destino / "02_retirada_confirmada.png")
                registrar("102", "Pessoa Fictícia", "TESTE002")
                page.goto(url + "/encomendas")
                expect(page.locator(".situacao.pendente")).to_have_text("◷ Pendente")
                expect(page.locator(".situacao.retirada")).to_have_text("✓ Retirada")
                page.keyboard.press("Tab")
                expect(page.get_by_role("link", name="Ir para o conteúdo")).to_be_focused()
                page.screenshot(path=destino / "03_acessibilidade_teclado.png")
                browser.close()
        finally:
            servidor.shutdown()
            thread.join()
        with conectar(banco) as conn:
            linhas = conn.execute("SELECT status FROM encomenda ORDER BY id").fetchall()
            assert [linha["status"] for linha in linhas] == ["Retirada", "Pendente"]
    print("Três capturas reais geradas; cadastro, retirada, persistência e foco de teclado verificados.")

if __name__ == "__main__":
    main()
