# GR Sports — API Web Back-End

Projeto acadêmico de uma loja de artigos esportivos, desenvolvido com Flask e
MySQL. A aplicação oferece cadastro e login de usuários, gerenciamento de
produtos por uma API JSON e páginas simples para interação com essas
funcionalidades.

## Executar com Docker

Requisitos: Docker Desktop com o Compose habilitado.

Na raiz do projeto, execute:

```sh
docker compose up --build
```

A aplicação estará disponível em <http://localhost:5000>. O serviço MySQL
inicializa as tabelas automaticamente usando `banco.sql`; os dados ficam
persistidos no volume `mysql_data` mesmo após parar os containers.

Para encerrar:

```sh
docker compose down
```

Para apagar também os dados persistidos do banco:

```sh
docker compose down --volumes
```

As senhas padrão do Compose são apenas para desenvolvimento local. Configure
`MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD` e `SECRET_KEY` no ambiente antes de
usar fora da máquina local. O banco não publica uma porta no host; a aplicação
se conecta a ele pela rede interna do Compose.

## Funcionalidades

- Cadastro de usuários e autenticação por e-mail e senha.
- Senhas armazenadas com hash.
- Login pela interface web ou pela API JSON.
- Sessão autenticada usada para proteger as rotas de produtos.
- Consulta de produtos e cadastro de novos produtos.
- Validação de entradas e respostas JSON com códigos HTTP apropriados.
- Relacionamento entre produtos e seus usuários no MySQL.

## Tecnologias

- Python
- Flask
- MySQL
- `mysql-connector-python`

## Estrutura do projeto

```text
.
├── app.py
├── banco.sql
├── controllers/
│   ├── produto_controller.py
│   └── usuario_controller.py
├── database/
│   └── conexao.py
├── models/
│   ├── produto.py
│   └── usuario.py
├── routes/
│   ├── produto_routes.py
│   └── usuario_routes.py
├── static/
├── templates/
└── test_auth.py
```

O projeto segue uma organização MVC: as rotas recebem as requisições HTTP, os
controllers aplicam validações e regras de negócio, e os models acessam o
banco de dados.

## Rotas

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| `GET` | `/` | Público | Página inicial |
| `GET`, `POST` | `/cadastro` | Público | Formulário e cadastro de usuário |
| `GET`, `POST` | `/login` | Público | Formulário e login tradicional |
| `POST` | `/api/login` | Público | Login com requisição e resposta JSON |
| `GET` | `/logout` | Sessão | Encerra a sessão pela interface web |
| `GET` | `/produtos/pagina` | Sessão | Página web de produtos |
| `GET` | `/produtos` | Sessão | Lista produtos em JSON |
| `GET` | `/produtos/<id>` | Sessão | Consulta um produto em JSON |
| `POST` | `/produtos` | Sessão | Cadastra um produto usando JSON |

As rotas da API de produtos exigem uma sessão autenticada. O login cria essa
sessão e o navegador a mantém usando um cookie; não é usado token JWT.

## Exemplos da API JSON

### Login

Envie `POST /api/login` com `Content-Type: application/json`:

```json
{
  "email": "usuario@exemplo.com",
  "senha": "sua_senha"
}
```

Resposta de sucesso (`200`):

```json
{
  "mensagem": "Login realizado com sucesso.",
  "usuario": {
    "id": 1,
    "nome": "Nome do usuário",
    "email": "usuario@exemplo.com"
  }
}
```

O cookie de sessão retornado no login deve ser enviado nas próximas chamadas
que exigem autenticação. Credenciais inválidas retornam `401`; JSON inválido ou
campos ausentes retornam `400`.

### Cadastrar produto

Com uma sessão autenticada, envie `POST /produtos`:

```json
{
  "nome": "Camisa esportiva",
  "descricao": "Camisa para treino",
  "preco": "79.90",
  "estoque": 10
}
```

Uma inserção bem-sucedida retorna `201` e os dados do produto em JSON. O
`usuario_id` é obtido da sessão, não do corpo da requisição.

### Consultar produtos

- `GET /produtos` retorna uma lista JSON.
- `GET /produtos/1` retorna o produto com o identificador informado.

Requisições sem login retornam `401`. Campos inválidos retornam `400`; produto
inexistente retorna `404`.

## Testes

Com os containers em execução, execute os testes dentro do container da
aplicação:

```powershell
docker compose exec app python test_auth.py
```

Os testes de integração verificam cadastro, login correto e incorreto, hash da
senha, acesso sem login, validação de dados, login JSON, inserção e consulta de
produtos e formato das respostas. Eles criam dados temporários no banco e os
removem ao final.

## Segurança e configuração

- As credenciais padrão do Compose são apenas para desenvolvimento local.
- Use uma `SECRET_KEY` aleatória e privada fora do ambiente local.
- Não habilite debug ao publicar a aplicação.
- As senhas são armazenadas com hash, não em texto simples.
- O cadastro de produtos exige sessão autenticada e valida os campos recebidos.
