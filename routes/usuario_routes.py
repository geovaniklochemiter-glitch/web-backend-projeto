from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for

from controllers.usuario_controller import (
    autenticar_usuario,
    cadastrar_usuario,
)


usuario_bp = Blueprint("usuarios", __name__)


def iniciar_sessao(usuario):
    session.clear()
    session["usuario_id"] = usuario.id
    session["usuario_nome"] = usuario.nome
    session["usuario_email"] = usuario.email


@usuario_bp.route("/")
def index():
    return render_template("index.html")


@usuario_bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form.get("nome", "")
        email = request.form.get("email", "")
        senha = request.form.get("senha", "")
        confirmar_senha = request.form.get("confirmar_senha", "")

        if senha != confirmar_senha:
            flash("As senhas não coincidem.", "erro")
            return render_template("cadastro.html")

        try:
            cadastrar_usuario(nome, email, senha)
        except (ValueError, RuntimeError) as erro:
            flash(str(erro), "erro")
            return render_template("cadastro.html")

        flash("Cadastro realizado com sucesso.", "sucesso")
        return redirect(url_for("usuarios.login"))

    return render_template("cadastro.html")


@usuario_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        senha = request.form.get("senha", "")

        try:
            usuario = autenticar_usuario(email, senha)
        except ValueError as erro:
            flash(str(erro), "erro")
            return render_template("login.html")

        if not usuario:
            flash("E-mail ou senha inválidos.", "erro")
            return render_template("login.html")

        iniciar_sessao(usuario)
        flash("Login realizado com sucesso.", "sucesso")
        return redirect(url_for("usuarios.index"))

    return render_template("login.html")


@usuario_bp.route("/api/login", methods=["POST"])
def login_api():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Envie email e senha em formato JSON."}), 400

    email = dados.get("email")
    senha = dados.get("senha")
    if not isinstance(email, str) or not email.strip():
        return jsonify({"erro": "O email é obrigatório."}), 400
    if not isinstance(senha, str) or not senha:
        return jsonify({"erro": "A senha é obrigatória."}), 400

    try:
        usuario = autenticar_usuario(email, senha)
    except RuntimeError:
        return jsonify({"erro": "Não foi possível realizar o login."}), 500

    if not usuario:
        return jsonify({"erro": "E-mail ou senha inválidos."}), 401

    iniciar_sessao(usuario)
    return jsonify({
        "mensagem": "Login realizado com sucesso.",
        "usuario": {
            "id": usuario.id,
            "nome": usuario.nome,
            "email": usuario.email,
        },
    }), 200


@usuario_bp.route("/logout")
def logout():
    session.clear()
    flash("Logout realizado com sucesso.", "sucesso")
    return redirect(url_for("usuarios.login"))