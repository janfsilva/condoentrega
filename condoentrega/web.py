import hmac
import os
import secrets
import time
from functools import wraps

import click
from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .db import conectar, inicializar
from .services import cadastrar, consultar, retirar, resumir

def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.update(
        DATABASE=os.getenv("CONDO_DATABASE", os.path.join(app.instance_path, "condo.db")),
        SECRET_KEY=os.getenv("CONDO_SECRET_KEY"),
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("CONDO_HTTPS") == "1",
        PERMANENT_SESSION_LIFETIME=1800,
        MAX_CONTENT_LENGTH=16384
    )
    if config:
        app.config.update(config)
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Configure CONDO_SECRET_KEY com uma chave aleatória.")
    inicializar(app.config["DATABASE"])
    def db():
        return conectar(app.config["DATABASE"])

    @app.cli.command("iniciar")
    @click.option("--usuario", prompt=True)
    @click.password_option()
    def iniciar(usuario, password):
        if len(password) < 12:
            raise click.ClickException("Use pelo menos 12 caracteres.")
        with db() as conn:
            conn.execute("INSERT INTO usuario(login,senha_hash) VALUES(?,?)",
                         (usuario, generate_password_hash(password, method="scrypt")))
            conn.executemany("INSERT OR IGNORE INTO apartamento(numero) VALUES(?)",
                             [(n,) for n in ("101", "102", "201", "202")])
        click.echo("Usuário criado e apartamentos fictícios cadastrados.")

    @app.before_request
    def verificar():
        g.usuario = None
        if session.get("uid"):
            with db() as conn:
                user = conn.execute("SELECT * FROM usuario WHERE id=?", (session["uid"],)).fetchone()
            if user and user["sessao"] and hmac.compare_digest(user["sessao"], session.get("token", "")):
                g.usuario = user
            else:
                session.clear()
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)
        if request.method == "POST" and not hmac.compare_digest(session["csrf"], request.form.get("csrf","")):
            abort(400)

    @app.after_request
    def proteger(response):
        response.headers["Content-Security-Policy"] = "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        return response

    def autenticado(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if g.usuario is None:
                return redirect(url_for("login"))
            return func(*args, **kwargs)
        return wrapper

    @app.route("/", methods=["GET","POST"])
    def login():
        if g.usuario:
            return redirect(url_for("lista"))
        if request.method == "POST":
            origem = request.remote_addr or "local"
            agora = int(time.time())
            with db() as conn:
                registro = conn.execute("SELECT * FROM tentativa_login WHERE origem=?", (origem,)).fetchone()
                if registro and agora-registro["inicio"] < 300 and registro["quantidade"] >= 5:
                    flash("Muitas tentativas. Aguarde cinco minutos.", "erro")
                    return render_template("login.html"), 429
                user = conn.execute("SELECT * FROM usuario WHERE login=?", (request.form.get("usuario",""),)).fetchone()
                senha = request.form.get("senha","")
                if user and len(senha) <= 256 and check_password_hash(user["senha_hash"], senha):
                    token = secrets.token_urlsafe(32)
                    conn.execute("UPDATE usuario SET sessao=? WHERE id=?", (token,user["id"]))
                    conn.execute("DELETE FROM tentativa_login WHERE origem=?", (origem,))
                    session.clear()
                    session.update(uid=user["id"],token=token,csrf=secrets.token_urlsafe(32))
                    session.permanent = True
                    return redirect(url_for("lista"))
                if registro and agora-registro["inicio"] < 300:
                    conn.execute("UPDATE tentativa_login SET quantidade=quantidade+1 WHERE origem=?", (origem,))
                else:
                    conn.execute("INSERT OR REPLACE INTO tentativa_login VALUES(?,1,?)", (origem,agora))
            flash("Usuário ou senha incorretos.", "erro")
        return render_template("login.html")

    @app.post("/sair")
    @autenticado
    def sair():
        with db() as conn:
            conn.execute("UPDATE usuario SET sessao=NULL WHERE id=?", (g.usuario["id"],))
        session.clear()
        return redirect(url_for("login"))

    @app.route("/cadastro", methods=["GET","POST"])
    @autenticado
    def cadastro():
        if request.method == "POST":
            try:
                cadastrar(app.config["DATABASE"], request.form.get("apartamento",""),
                          request.form.get("destinatario",""),request.form.get("rastreio",""),g.usuario["id"])
            except ValueError as erro:
                flash(str(erro),"erro")
            else:
                flash("Encomenda cadastrada com sucesso.","sucesso")
                return redirect(url_for("lista"))
        with db() as conn:
            apartamentos = conn.execute("SELECT numero FROM apartamento ORDER BY numero").fetchall()
        return render_template("cadastro.html", apartamentos=apartamentos)

    @app.get("/encomendas")
    @autenticado
    def lista():
        apartamento=request.args.get("apartamento","").strip()
        status=request.args.get("status","")
        try:
            itens=consultar(app.config["DATABASE"],apartamento,status)
        except ValueError:
            abort(400)
        resumo = resumir(app.config["DATABASE"], apartamento)
        return render_template("lista.html", itens=itens, apartamento=apartamento,status=status, resumo=resumo)

    @app.post("/retirada/<int:id_encomenda>")
    @autenticado
    def retirada(id_encomenda):
        if retirar(app.config["DATABASE"],id_encomenda,g.usuario["id"]):
            flash("Retirada confirmada com sucesso.","sucesso")
        else:
            flash("Encomenda não encontrada ou já retirada.","erro")
        return redirect(url_for("lista"))

    @app.errorhandler(400)
    def erro400(erro):
        return render_template("erro.html", mensagem="Solicitação inválida. Volte e tente novamente."),400

    return app
