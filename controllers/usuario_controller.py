from werkzeug.security import generate_password_hash, check_password_hash
from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator

from models.usuario import Usuario


class DadosEmailUsuario(BaseModel):
    email: EmailStr = Field(max_length=100)

    @field_validator("email", mode="before")
    @classmethod
    def normalizar_email(cls, valor):
        return valor.strip().lower() if isinstance(valor, str) else valor


class DadosCredenciaisUsuario(BaseModel):
    email: EmailStr = Field(max_length=100)
    senha: str = Field(strict=True, min_length=6, max_length=128)

    @field_validator("email", mode="before")
    @classmethod
    def normalizar_email(cls, valor):
        return valor.strip().lower() if isinstance(valor, str) else valor

    @field_validator("senha", mode="before")
    @classmethod
    def rejeitar_senha_vazia(cls, valor):
        if isinstance(valor, str) and not valor.strip():
            raise ValueError("A senha é obrigatória.")
        return valor


class DadosCadastroUsuario(DadosCredenciaisUsuario):
    nome: str = Field(strict=True, min_length=2, max_length=100)

    @field_validator("nome", mode="before")
    @classmethod
    def limpar_nome(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor


def cadastrar_usuario(dados: DadosCadastroUsuario):
    email = str(dados.email)
    if Usuario.buscar_por_email(email):
        raise ValueError("Já existe um usuário com este email.")

    senha_hash = generate_password_hash(dados.senha)
    return Usuario.criar(dados.nome, email, senha_hash)


def listar_usuarios():
    return Usuario.listar()


def buscar_usuario_por_email(email):
    try:
        email_validado = DadosEmailUsuario(email=email).email
    except ValidationError as erro:
        raise ValueError("Informe um email válido.") from erro
    return Usuario.buscar_por_email(str(email_validado).lower())


def autenticar_usuario(dados: DadosCredenciaisUsuario):
    usuario = buscar_usuario_por_email(dados.email)
    if not usuario or not check_password_hash(usuario.senha or "", dados.senha):
        return None
    return usuario