from werkzeug.security import generate_password_hash, check_password_hash
from pydantic import BaseModel, EmailStr, Field, ValidationError

from models.usuario import Usuario


class DadosEmailUsuario(BaseModel):
    email: EmailStr = Field(max_length=100)


def validar_senha(senha):
    if not isinstance(senha, str) or not senha.strip():
        raise ValueError("A senha é obrigatória.")
    if len(senha) < 6:
        raise ValueError("A senha deve ter pelo menos 6 caracteres.")
    if len(senha) > 128:
        raise ValueError("A senha deve ter no máximo 128 caracteres.")
    return senha


def cadastrar_usuario(nome, email, senha):
    if (
        not isinstance(nome, str)
        or not nome.strip()
        or not isinstance(email, str)
        or not email.strip()
    ):
        raise ValueError("Nome, email e senha são obrigatórios.")

    nome = nome.strip()
    email = email.strip().lower()
    senha = validar_senha(senha)

    if len(nome) < 2:
        raise ValueError("O nome deve ter pelo menos 2 caracteres.")
    if len(nome) > 100:
        raise ValueError("O nome deve ter no máximo 100 caracteres.")
    try:
        email = DadosEmailUsuario(email=email).email
    except ValidationError as erro:
        raise ValueError("Informe um email válido.") from erro

    if Usuario.buscar_por_email(email):
        raise ValueError("Já existe um usuário com este email.")

    senha_hash = generate_password_hash(senha)
    return Usuario.criar(nome, email, senha_hash)


def listar_usuarios():
    return Usuario.listar()


def buscar_usuario_por_email(email):
    if not isinstance(email, str) or not email.strip():
        raise ValueError("O email é obrigatório.")
    try:
        email_validado = DadosEmailUsuario(email=email.strip()).email
    except ValidationError as erro:
        raise ValueError("Informe um email válido.") from erro
    return Usuario.buscar_por_email(str(email_validado).lower())


def autenticar_usuario(email, senha):
    senha = validar_senha(senha)
    usuario = buscar_usuario_por_email(email)
    if not usuario or not check_password_hash(usuario.senha or "", senha):
        return None
    return usuario