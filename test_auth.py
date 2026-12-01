import os
import time

from app import app
from database.conexao import obter_conexao


def limpar_usuario(email):
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """
            DELETE FROM produtos
            WHERE usuario_id IN (
                SELECT id FROM usuarios WHERE email = %s
            )
            """,
            (email,),
        )
        cursor.execute("DELETE FROM usuarios WHERE email = %s", (email,))
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        cursor.close()
        conexao.close()


def buscar_usuario(email):
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor(dictionary=True)
        cursor.execute("SELECT id, nome, email, senha FROM usuarios WHERE email = %s", (email,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conexao.close()


def testar_fluxo_autenticacao():
    email = f"login_teste_{time.time_ns()}@exemplo.com"
    app.config.update(TESTING=True)

    client = app.test_client()
    try:
        cadastro = client.post(
            "/cadastro",
            data={
                "nome": "Login Teste",
                "email": email,
                "senha": "senha123",
                "confirmar_senha": "senha123",
            },
            follow_redirects=False,
        )
        assert cadastro.status_code == 302
        assert cadastro.headers["Location"].endswith("/login")

        login_correto = client.post(
            "/login",
            data={"email": email, "senha": "senha123"},
            follow_redirects=False,
        )
        assert login_correto.status_code == 302

        pagina = client.get("/", follow_redirects=True)
        assert b"Bem-vindo, Login Teste" in pagina.data

        cliente_login_incorreto = app.test_client()
        login_incorreto = cliente_login_incorreto.post(
            "/login",
            data={"email": email, "senha": "senha-incorreta"},
            follow_redirects=False,
        )
        assert login_incorreto.status_code == 200

        logout = client.get("/logout", follow_redirects=False)
        assert logout.status_code == 302

        pagina_final = client.get("/", follow_redirects=True)
        assert b"GR Sports" in pagina_final.data
    finally:
        limpar_usuario(email)

    print("Cadastro: OK")
    print("Login correto: OK")
    print("Login incorreto: OK")
    print("Sessao: OK")
    print("Logout: OK")


def testar_seguranca_e_produtos():
    email = f"seguranca_teste_{time.time_ns()}@exemplo.com"
    app.config.update(TESTING=True)
    client = app.test_client()

    try:
        sem_login_produtos = client.post(
            "/produtos",
            json={"nome": "Produto proibido", "preco": "10.50"},
        )
        assert sem_login_produtos.status_code == 401
        assert sem_login_produtos.is_json
        assert "erro" in sem_login_produtos.get_json()

        sem_login_pagina = client.get("/produtos/pagina")
        assert sem_login_pagina.status_code == 302
        assert sem_login_pagina.headers["Location"].endswith("/login")

        cadastro = client.post(
            "/cadastro",
            data={
                "nome": "Seguranca Teste",
                "email": email,
                "senha": "senha-segura",
                "confirmar_senha": "senha-segura",
            },
        )
        assert cadastro.status_code == 302

        usuario = buscar_usuario(email)
        assert usuario is not None
        assert usuario["senha"] != "senha-segura"
        assert usuario["senha"].startswith(("scrypt:", "pbkdf2:", "argon2:"))

        login_api = client.post(
            "/api/login",
            json={"email": email, "senha": "senha-segura"},
        )
        assert login_api.status_code == 200
        assert login_api.is_json
        assert login_api.get_json()["usuario"]["email"] == email

        login_invalido_api = client.post(
            "/api/login",
            json={"email": email, "senha": "senha-errada"},
        )
        assert login_invalido_api.status_code == 401
        assert login_invalido_api.is_json
        assert "erro" in login_invalido_api.get_json()

        login_sem_dados_api = client.post("/api/login", json={"email": email})
        assert login_sem_dados_api.status_code == 400
        assert login_sem_dados_api.is_json

        dados_invalidos = client.post("/produtos", json={"nome": "", "preco": "-1"})
        assert dados_invalidos.status_code == 400
        assert dados_invalidos.is_json
        assert "erro" in dados_invalidos.get_json()

        sem_json = client.post("/produtos", data="nome=Produto", content_type="text/plain")
        assert sem_json.status_code == 400
        assert sem_json.is_json

        criacao = client.post(
            "/produtos",
            json={
                "nome": "Produto de teste",
                "descricao": "Descricao segura",
                "preco": "25.90",
                "estoque": 3,
            },
        )
        assert criacao.status_code == 201
        assert criacao.is_json
        produto = criacao.get_json()
        assert produto["titulo"] == "Produto de teste"
        assert produto["preco"] == "25.90"
        assert produto["estoque"] == 3
        assert produto["usuario_id"] == usuario["id"]

        listagem = client.get("/produtos")
        assert listagem.status_code == 200
        assert listagem.is_json
        assert any(item["id"] == produto["id"] for item in listagem.get_json())

        detalhe = client.get(f"/produtos/{produto['id']}")
        assert detalhe.status_code == 200
        assert detalhe.is_json
        assert detalhe.get_json()["titulo"] == "Produto de teste"
    finally:
        limpar_usuario(email)

    print("Acesso sem login: OK")
    print("Login API JSON: OK")
    print("Senha com hash: OK")
    print("Validacao de dados: OK")
    print("Insercao de produto: OK")
    print("Respostas JSON: OK")


if __name__ == "__main__":
    obrigatorias = ("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME", "DB_PORT")
    ausentes = [nome for nome in obrigatorias if not os.getenv(nome)]
    if ausentes:
        raise SystemExit(
            "Não foi possível executar os testes: configure as variáveis "
            "DB_HOST, DB_USER, DB_PASSWORD, DB_NAME e DB_PORT no arquivo .env."
        )

    testar_fluxo_autenticacao()
    testar_seguranca_e_produtos()
