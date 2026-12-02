from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for

from controllers.produto_controller import (
    buscar_produto_por_id,
    cadastrar_produto,
    listar_produtos,
)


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
    except RuntimeError as erro:
        return jsonify({"erro": str(erro)}), 500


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
    except RuntimeError as erro:
        return jsonify({"erro": str(erro)}), 500


@produto_bp.route("/produtos", methods=["POST"])
def criar_produto():
    bloqueio = exigir_login_json()
    if bloqueio:
        return bloqueio
    usuario_id = session["usuario_id"]

    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados do produto em formato JSON."}), 400

    nome = dados.get("nome")
    preco = dados.get("preco")

    if not isinstance(nome, str) or not nome.strip():
        return jsonify({"erro": "O nome do produto é obrigatório."}), 400
    if preco is None or preco == "":
        return jsonify({"erro": "O preço do produto é obrigatório."}), 400

    try:
        produto = cadastrar_produto(
            usuario_id,
            nome,
            dados.get("descricao"),
            preco,
            dados.get("estoque", 0),
        )
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    except RuntimeError as erro:
        return jsonify({"erro": str(erro)}), 500

    return jsonify(produto), 201