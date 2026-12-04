from flask import Blueprint, current_app, jsonify, render_template, request, session
from pydantic import ValidationError

from controllers.usuario_controller import (
    DadosCadastroUsuario,
    DadosCredenciaisUsuario,
    autenticar_usuario,
    cadastrar_usuario,
)
from extensions import limiter


usuario_bp = Blueprint("usuarios", __name__)


def iniciar_sessao(usuario):
    session.clear()
    session["usuario_id"] = usuario.id
    session["usuario_nome"] = usuario.nome
    session["usuario_email"] = usuario.email


@usuario_bp.route("/")
def index():
    return render_template("index.html")


@usuario_bp.route("/cadastro", methods=["GET"])
def cadastro():
    return render_template("cadastro.html")


@usuario_bp.route("/login", methods=["GET"])
def login():
    return render_template("login.html")


@usuario_bp.route("/usuarios", methods=["POST"])
@limiter.limit("5 per hour")
def criar_usuario():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados do usuário em formato JSON."}), 400

    try:
        dados_usuario = DadosCadastroUsuario.model_validate(dados)
    except ValidationError as erro:
        return jsonify({
            "erro": "Dados do usuário inválidos.",
            "detalhes": erro.errors(include_url=False, include_input=False),
        }), 400

    try:
        usuario = cadastrar_usuario(dados_usuario)
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    except RuntimeError:
        current_app.logger.exception("Falha ao cadastrar usuário pela API.")
        return jsonify({"erro": "Não foi possível cadastrar o usuário."}), 500

    return jsonify({
        "mensagem": "Usuário cadastrado com sucesso.",
        "usuario": {
            "id": usuario.id,
            "nome": usuario.nome,
            "email": usuario.email,
        },
    }), 201


@usuario_bp.route("/session", methods=["POST", "DELETE"])
@limiter.limit("5 per minute", methods=["POST"], scope="login")
def session_api():
    if request.method == "DELETE":
        session.clear()
        return jsonify({"mensagem": "Sessão encerrada."}), 200

    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Envie email e senha em formato JSON."}), 400

    try:
        credenciais = DadosCredenciaisUsuario.model_validate(dados)
    except ValidationError as erro:
        return jsonify({
            "erro": "Dados de login inválidos.",
            "detalhes": erro.errors(include_url=False, include_input=False),
        }), 400

    try:
        usuario = autenticar_usuario(credenciais)
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    except RuntimeError:
        current_app.logger.exception("Falha ao criar sessão do usuário.")
        return jsonify({"erro": "Não foi possível criar a sessão."}), 500

    if not usuario:
        return jsonify({"erro": "E-mail ou senha inválidos."}), 401

    iniciar_sessao(usuario)
    return jsonify({
        "mensagem": "Sessão criada com sucesso.",
        "usuario": {
            "id": usuario.id,
            "nome": usuario.nome,
            "email": usuario.email,
        },
    }), 200