from decimal import Decimal

from models.produto import Produto
from models.usuario import Usuario
from pydantic import BaseModel, Field, field_validator


class DadosProdutoEntrada(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    descricao: str | None = None
    preco: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    estoque: int = Field(default=0, ge=0)

    @field_validator("nome", mode="before")
    @classmethod
    def limpar_nome(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("descricao")
    @classmethod
    def validar_descricao(cls, valor):
        if valor is not None and len(valor.strip()) > 5000:
            raise ValueError("A descrição deve ter no máximo 5000 caracteres.")
        return valor

    @field_validator("preco", "estoque", mode="before")
    @classmethod
    def rejeitar_booleanos(cls, valor):
        if isinstance(valor, bool):
            raise ValueError("O valor não pode ser booleano.")
        return valor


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


def cadastrar_produto(usuario_id, dados: DadosProdutoEntrada):
    if not usuario_id:
        raise ValueError("O usuário é obrigatório.")

    usuario = Usuario.criar_por_id(usuario_id)
    if not usuario:
        raise ValueError("Usuário não encontrado.")

    produto = Produto.criar(
        usuario_id,
        dados.nome,
        dados.descricao,
        dados.preco,
        dados.estoque,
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