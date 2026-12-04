from flask import Blueprint, current_app, jsonify, redirect, render_template, request, session, url_for
from pydantic import ValidationError

from controllers.produto_controller import (
    DadosProdutoEntrada,
    buscar_produto_por_id,
    cadastrar_produto,
    listar_produtos,
)
from extensions import limiter


produto_bp = Blueprint("produtos", __name__)

def exigir_login_json():
    if not session.get("usuario_id"):
        return jsonify({
            "erro": "Acesso não autorizado.",
            "mensagem": "Faça login para acessar os produtos."
        }), 401
    return None


@produto_bp.route("/produtos/pagina", methods=["GET"])
def pagina_produtos():
    if not session.get("usuario_id"):
        return redirect(url_for("usuarios.login"))
    return render_template("produtos.html")


@produto_bp.route("/produtos", methods=["GET"])
def obter_produtos():
    bloqueio = exigir_login_json()
    if bloqueio:
        return bloqueio
    try:
        return jsonify(listar_produtos()), 200
    except RuntimeError:
        current_app.logger.exception("Falha ao listar produtos.")
        return jsonify({"erro": "Não foi possível listar os produtos."}), 500


@produto_bp.route("/produtos/<int:produto_id>", methods=["GET"])
def obter_produto(produto_id):
    bloqueio = exigir_login_json()
    if bloqueio:
        return bloqueio
    try:
        produto = buscar_produto_por_id(produto_id)
        if not produto:
            return jsonify({"erro": "Produto não encontrado."}), 404
        return jsonify(produto), 200
    except RuntimeError:
        current_app.logger.exception("Falha ao consultar produto.")
        return jsonify({"erro": "Não foi possível consultar o produto."}), 500


@produto_bp.route("/produtos", methods=["POST"])
@limiter.limit("20 per minute")
def criar_produto():
    bloqueio = exigir_login_json()
    if bloqueio:
        return bloqueio
    usuario_id = session["usuario_id"]

    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados do produto em formato JSON."}), 400

    try:
        dados_produto = DadosProdutoEntrada.model_validate(dados)
    except ValidationError as erro:
        return jsonify({
            "erro": "Dados do produto inválidos.",
            "detalhes": erro.errors(include_url=False, include_input=False),
        }), 400

    try:
        produto = cadastrar_produto(usuario_id, dados_produto)
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    except RuntimeError:
        current_app.logger.exception("Falha ao cadastrar produto.")
        return jsonify({"erro": "Não foi possível cadastrar o produto."}), 500

    return jsonify(produto), 201