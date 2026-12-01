from decimal import Decimal, InvalidOperation

from models.produto import Produto
from models.usuario import Usuario


def produto_para_dict(produto):
    return {
        "id": produto.id,
        "codigo": produto.codigo,
        "usuario_id": produto.usuario_id,
        "titulo": produto.titulo,
        "descricao": produto.descricao,
        "preco": str(produto.preco),
        "estoque": produto.estoque,
        "categoria": produto.categoria,
        "estado": produto.estado,
        "imagem_url": produto.imagem_url,
        "cor_principal": produto.cor_principal,
        "cor_secundaria": produto.cor_secundaria,
        "padrao": produto.padrao,
    }


def cadastrar_produto(usuario_id, nome, descricao, preco, estoque=0):
    if not usuario_id:
        raise ValueError("O usuário é obrigatório.")
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("O nome do produto é obrigatório.")
    if len(nome.strip()) > 150:
        raise ValueError("O nome do produto deve ter no máximo 150 caracteres.")
    if descricao is not None and not isinstance(descricao, str):
        raise ValueError("A descrição deve ser um texto.")
    if descricao is not None and len(descricao.strip()) > 5000:
        raise ValueError("A descrição deve ter no máximo 5000 caracteres.")

    usuario = Usuario.criar_por_id(usuario_id)
    if not usuario:
        raise ValueError("Usuário não encontrado.")

    if preco is None or preco == "":
        raise ValueError("O preço do produto é obrigatório.")
    if isinstance(preco, bool):
        raise ValueError("Preço inválido.")

    try:
        preco = Decimal(str(preco))
    except (InvalidOperation, ValueError, TypeError) as erro:
        raise ValueError("Preço inválido.") from erro

    if not preco.is_finite():
        raise ValueError("Preço inválido.")
    if preco < 0:
        raise ValueError("O preço não pode ser negativo.")
    if preco.as_tuple().exponent < -2:
        raise ValueError("O preço deve ter no máximo duas casas decimais.")

    if isinstance(estoque, bool):
        raise ValueError("O estoque deve ser um número inteiro igual ou maior que zero.")
    try:
        estoque_decimal = Decimal(str(estoque))
    except (InvalidOperation, ValueError, TypeError) as erro:
        raise ValueError(
            "O estoque deve ser um número inteiro igual ou maior que zero."
        ) from erro

    if (
        not estoque_decimal.is_finite()
        or estoque_decimal < 0
        or estoque_decimal != estoque_decimal.to_integral_value()
    ):
        raise ValueError("O estoque deve ser um número inteiro igual ou maior que zero.")

    produto = Produto.criar(
        usuario_id,
        nome.strip(),
        descricao,
        preco,
        int(estoque_decimal),
    )
    return produto_para_dict(produto)


def listar_produtos():
    produtos = Produto.listar()
    produtos_em_dict = []
    for produto in produtos:
        produtos_em_dict.append(produto_para_dict(produto))
    return produtos_em_dict


def buscar_produto_por_id(produto_id):
    produto = Produto.buscar_por_id(produto_id)
    if not produto:
        return None
    return produto_para_dict(produto)


def listar_produtos_do_usuario(usuario_id):
    return Produto.listar_por_usuario(usuario_id)