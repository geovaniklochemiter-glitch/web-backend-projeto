from decimal import Decimal

from pydantic import BaseModel, Field, HttpUrl, field_validator

from models.produto import Produto
from models.usuario import Usuario


class DadosProdutoEntrada(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    descricao: str | None = Field(default=None, max_length=5000)
    preco: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    estoque: int = Field(default=0, ge=0)
    imagem_url: HttpUrl | None = None

    @field_validator("nome", mode="before")
    @classmethod
    def limpar_nome(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("descricao", mode="before")
    @classmethod
    def limpar_descricao(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("imagem_url", mode="before")
    @classmethod
    def limpar_imagem_url(cls, valor):
        if isinstance(valor, str):
            valor = valor.strip()
            if valor and not valor.lower().startswith(("http://", "https://")):
                raise ValueError("A URL da imagem deve usar HTTP ou HTTPS.")
            return valor or None
        return valor

    @field_validator("imagem_url")
    @classmethod
    def validar_tamanho_imagem_url(cls, valor):
        if valor is not None and len(str(valor)) > 255:
            raise ValueError("A URL da imagem deve ter no máximo 255 caracteres.")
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
        str(dados.imagem_url) if dados.imagem_url else None,
    )
    return produto_para_dict(produto)


def listar_produtos(titulo=None):
    produtos = Produto.listar()
    if titulo:
        termo = titulo.strip().casefold()
        produtos = [
            produto
            for produto in produtos
            if termo in (produto.titulo or "").casefold()
        ]
    return [produto_para_dict(produto) for produto in produtos]


def buscar_produto_por_id(produto_id):
    produto = Produto.buscar_por_id(produto_id)
    if not produto:
        return None
    return produto_para_dict(produto)


def listar_produtos_do_usuario(usuario_id):
    produtos = Produto.listar_por_usuario(usuario_id)
    return [produto_para_dict(produto) for produto in produtos]
