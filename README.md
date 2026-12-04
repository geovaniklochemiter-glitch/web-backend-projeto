# GR Sports

Aplicação web acadêmica de uma loja de artigos esportivos, desenvolvida em
Python com Flask e MySQL. O projeto possui cadastro e autenticação de usuários,
sessão por cookie e uma interface para consultar e cadastrar produtos.

## Tecnologias

- Python 3.12
- Flask
- Flask-Limiter
- Pydantic 2
- email-validator
- MySQL 8.4
- mysql-connector-python
- Docker e Docker Compose

## Funcionalidades

- Cadastro de usuários com validação de nome, email e senha.
- Armazenamento seguro da senha por meio de hash.
- Login pela interface web e pela API JSON.
- Sessão autenticada para acessar a área de produtos.
- Cadastro, listagem e consulta de produtos.
- Validação de preço e estoque.
- Validação de URL HTTP(S) de imagem enviada pela API.
- Associação de cada produto ao usuário que realizou o cadastro.
- Respostas JSON e mensagens apropriadas para erros HTTP.
- Limitação de tentativas de login, cadastro e criação de produtos.

## Estrutura do projeto

```text
.
├── app.py                    # Configuração da aplicação Flask
├── banco.sql                 # Criação do banco e das tabelas
├── docker-compose.yml        # Serviços da aplicação e do MySQL
├── Dockerfile                # Ambiente da aplicação
├── requirements.txt          # Dependências Python
├── controllers/              # Regras de negócio e validações
├── database/                 # Conexão com o banco MySQL
├── models/                   # Operações de dados
├── routes/                   # Rotas web e API
├── static/
│   ├── css/
│   └── js/
└── templates/                # Páginas HTML
```

O projeto usa uma organização próxima ao MVC: as rotas recebem as requisições,
os controllers aplicam as regras e os models executam as operações no MySQL.

## Executar com Docker

### Pré-requisitos

- Docker Desktop com Docker Compose habilitado.

Na raiz do projeto, execute:

```powershell
docker compose up --build
```

A aplicação ficará disponível em <http://localhost:5000>.

Na primeira inicialização, o MySQL usa `banco.sql` para criar o banco
`marketplace_db` e as tabelas `usuarios` e `produtos`. Os dados são preservados
no volume `mysql_data`.

Para encerrar os containers:

```powershell
docker compose down
```

Para encerrar e apagar também os dados persistidos:

```powershell
docker compose down --volumes
```

## Executar localmente

É necessário ter Python 3.12 e uma instância MySQL disponíveis.

1. Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

2. Configure as variáveis de ambiente no PowerShell:

```powershell
$env:DB_HOST="localhost"
$env:DB_PORT="3306"
$env:DB_NAME="marketplace_db"
$env:DB_USER="marketplace"
$env:DB_PASSWORD="marketplace_local"
$env:SECRET_KEY="uma-chave-local-segura"
```

3. Execute o conteúdo de `banco.sql` no MySQL e inicie o servidor:

```powershell
python app.py
```

## Variáveis de ambiente

| Variável | Uso | Valor padrão no Compose |
|---|---|---|
| `DB_HOST` | Host do banco | `db` |
| `DB_PORT` | Porta do banco | `3306` |
| `DB_NAME` | Nome do banco | `marketplace_db` |
| `DB_USER` | Usuário do banco | `marketplace` |
| `DB_PASSWORD` | Senha do banco | `marketplace_local` |
| `SECRET_KEY` | Assinatura da sessão Flask | Fallback local de desenvolvimento |
| `APP_ENV` | Ambiente da aplicação; use `production` em produção | `development` |
| `FLASK_DEBUG` | Habilita o modo debug | `0` |
| `SESSION_COOKIE_SECURE` | Envia o cookie de sessão somente por HTTPS quando `1` | `0` |
| `RATELIMIT_STORAGE_URI` | Armazenamento compartilhado para limites de requisições | `memory://` |

No Docker Compose, `MYSQL_PASSWORD` substitui a senha padrão usada pelo
aplicativo e pelo usuário MySQL. `MYSQL_ROOT_PASSWORD` define a senha
administrativa do MySQL.

As senhas padrão destinam-se apenas ao desenvolvimento local. Use valores
fortes e únicos ao publicar a aplicação.

## Rotas

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| `GET` | `/` | Público | Página inicial |
| `GET` | `/cadastro` | Público | Página de cadastro |
| `GET` | `/login` | Público | Página de login |
| `POST` | `/usuarios` | Público | Cadastrar usuário por JSON |
| `POST` | `/session` | Público | Criar sessão por JSON |
| `DELETE` | `/session` | Sessão | Encerrar sessão |
| `GET` | `/produtos/pagina` | Sessão | Página web de produtos |
| `GET` | `/produtos` | Sessão | Listar produtos em JSON |
| `GET` | `/produtos/<id>` | Sessão | Consultar um produto em JSON |
| `POST` | `/produtos` | Sessão | Cadastrar um produto por JSON |

As páginas HTML são apenas a interface. O cadastro e a autenticação usam a API
JSON; `POST /session` cria a sessão e `DELETE /session` a encerra. A sessão do
Flask é mantida por cookie no navegador, sem token JWT.

## Exemplos da API

### Cadastrar usuário

```powershell
curl.exe -i -H "Content-Type: application/json" `
  -d '{\"nome\":\"Nome do usuário\",\"email\":\"usuario@exemplo.com\",\"senha\":\"senha123\"}' `
  http://localhost:5000/usuarios
```

Resposta de sucesso, `201 Created`:

```json
{
  "mensagem": "Usuário cadastrado com sucesso.",
  "usuario": {
    "id": 1,
    "nome": "Nome do usuário",
    "email": "usuario@exemplo.com"
  }
}
```

JSON inválido ou campos inválidos retornam `400 Bad Request`.

### Criar sessão (login)

```powershell
curl.exe -i -c cookies.txt -H "Content-Type: application/json" `
  -d '{\"email\":\"usuario@exemplo.com\",\"senha\":\"senha123\"}' `
  http://localhost:5000/session
```

Uma autenticação bem-sucedida retorna `200 OK` e define o cookie de sessão.
Credenciais inválidas retornam `401 Unauthorized`; dados inválidos retornam
`400 Bad Request`.

Para encerrar a sessão:

```powershell
curl.exe -i -b cookies.txt -X DELETE http://localhost:5000/session
```

A resposta de encerramento é JSON com status `200 OK`.

### Cadastrar produto

O cookie retornado pelo login deve ser enviado nas próximas requisições:

```powershell
curl.exe -i -b cookies.txt -H "Content-Type: application/json" `
  -d '{\"nome\":\"Camisa esportiva\",\"descricao\":\"Camisa para treino\",\"preco\":\"79.90\",\"estoque\":10,\"imagem_url\":\"https://exemplo.com/camisa.jpg\"}' `
  http://localhost:5000/produtos
```

`imagem_url` é opcional na API. Se enviado, precisa ser HTTP(S) e ter até 255
caracteres. O formulário web também oferece esse campo.

Resposta de sucesso, `201 Created`:

```json
{
  "id": 1,
  "codigo": "PROD-ABC123",
  "usuario_id": 1,
  "titulo": "Camisa esportiva",
  "descricao": "Camisa para treino",
  "preco": "79.90",
  "estoque": 10,
  "categoria": null,
  "estado": "SP",
  "imagem_url": "https://exemplo.com/camisa.jpg",
  "cor_principal": "#0b7a3b",
  "cor_secundaria": "#ffffff",
  "padrao": "v"
}
```

O campo enviado no cadastro é `nome`; a resposta JSON representa esse valor no
campo `titulo`. O `usuario_id` é obtido da sessão.

### Consultar produtos

```powershell
curl.exe -i -b cookies.txt http://localhost:5000/produtos
curl.exe -i -b cookies.txt http://localhost:5000/produtos/1
```

- `GET /produtos` retorna um array de produtos.
- `GET /produtos/1` retorna o produto solicitado.
- Sem login, as rotas JSON retornam `401`.
- Dados inválidos no cadastro retornam `400`.
- Um produto inexistente retorna `404`.

## Segurança

- Não utilize as credenciais padrão fora de ambiente local.
- Configure uma `SECRET_KEY` aleatória em produção.
- Defina `APP_ENV=production` em produção. A aplicação então exige `SECRET_KEY`,
  `SESSION_COOKIE_SECURE=1` e um armazenamento compartilhado para o limitador,
  como Redis via `RATELIMIT_STORAGE_URI`.
- Não habilite `FLASK_DEBUG` em produção.
- As senhas são armazenadas com hash.
- A área de produtos exige autenticação.
- Dados exibidos em HTML são escapados pelo Jinja e inseridos no navegador como
  texto, não como HTML.
- As respostas incluem cabeçalhos básicos contra conteúdo ativo e clickjacking.
- Login, cadastro e criação de produtos têm limites por endereço IP: 5 logins
  por minuto, 5 cadastros por hora e 20 produtos por minuto.
- O preço deve ser não negativo e possuir no máximo duas casas decimais.
- O estoque deve ser um número inteiro maior ou igual a zero.
