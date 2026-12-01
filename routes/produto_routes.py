from flask import Blueprint, jsonify, render_template, request, session

from controllers.produto_controller import (
    buscar_produto_por_id,
    cadastrar_produto,
    listar_produtos,
)


produto_bp = Blueprint("produtos", __name__)


@produto_bp.route("/produtos/pagina", methods=["GET"])
def pagina_produtos():
    return render_template("produtos.html")


@produto_bp.route("/produtos", methods=["GET"])
def obter_produtos():
    return jsonify(listar_produtos()), 200


@produto_bp.route("/produtos/<int:produto_id>", methods=["GET"])
def obter_produto(produto_id):
    produto = buscar_produto_por_id(produto_id)
    if not produto:
        return jsonify({"erro": "Produto não encontrado."}), 404
    return jsonify(produto), 200


@produto_bp.route("/produtos", methods=["POST"])
def criar_produto():
    usuario_id = session.get("usuario_id")
    if not usuario_id:
        return jsonify({"erro": "Acesso não autorizado. Faça login para cadastrar produtos."}), 401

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

    return jsonify(produto), 201