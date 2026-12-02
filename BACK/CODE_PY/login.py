"""Rotas de login, cadastro e logout."""
from functools import wraps

from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from apiPonte import conectar

auth = Blueprint("auth", __name__)


def login_obrigatorio(funcao):
    """Bloqueia a rota para quem não está logado."""
    @wraps(funcao)
    def verificar(*args, **kwargs):
        if "usuario_id" not in session:
            if request.path.startswith("/api/"):
                return jsonify({"erro": "Faça login novamente."}), 401
            return redirect(url_for("auth.login"))
        return funcao(*args, **kwargs)
    return verificar


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    usuario = request.form.get("usuario", "").strip()
    senha = request.form.get("senha", "")

    conn = conectar()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, nome, senha_hash FROM usuarios WHERE usuario = %s", (usuario,))
        registro = cursor.fetchone()
    finally:
        conn.close()

    if not registro or not check_password_hash(registro["senha_hash"], senha):
        return render_template("login.html", erro="Usuário ou senha incorretos.", usuario=usuario)

    session.clear()
    session["usuario_id"] = registro["id"]
    session["nome"] = registro["nome"]
    return redirect(url_for("area"))


@auth.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "GET":
        return render_template("cadastro.html")

    dados = {campo: request.form.get(campo, "").strip() for campo in ("nome", "usuario", "email")}
    senha = request.form.get("senha", "")
    confirmar = request.form.get("confirmar_senha", "")

    erro = None
    if not all(dados.values()) or not senha:
        erro = "Preencha todos os campos."
    elif len(senha) < 4:
        erro = "A senha precisa ter pelo menos 4 caracteres."
    elif senha != confirmar:
        erro = "As senhas não conferem."

    if erro:
        return render_template("cadastro.html", erro=erro, **dados)

    conn = conectar()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT usuario, email FROM usuarios WHERE usuario = %s OR email = %s",
            (dados["usuario"], dados["email"]),
        )
        existente = cursor.fetchone()
        if existente:
            erro = "Esse usuário já existe." if existente[0] == dados["usuario"] else "Esse e-mail já está cadastrado."
            return render_template("cadastro.html", erro=erro, **dados)

        cursor.execute(
            "INSERT INTO usuarios (nome, usuario, email, senha_hash) VALUES (%s, %s, %s, %s)",
            (dados["nome"], dados["usuario"], dados["email"], generate_password_hash(senha)),
        )
        conn.commit()
        novo_id = cursor.lastrowid
    finally:
        conn.close()

    session.clear()
    session["usuario_id"] = novo_id
    session["nome"] = dados["nome"]
    return redirect(url_for("area"))


@auth.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
