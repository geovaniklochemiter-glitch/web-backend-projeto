# GR Sports — API Web Back-End

Projeto acadêmico de uma loja de artigos esportivos, desenvolvido com Flask e
MySQL. A aplicação oferece cadastro e login de usuários, gerenciamento de
produtos por uma API JSON e páginas simples para interação com essas
funcionalidades.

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
- `python-dotenv`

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

## Requisitos

- Python instalado.
- MySQL em execução.
- Cliente de linha de comando `mysql` disponível no terminal.

## Instalação e configuração

Abra o PowerShell na pasta do projeto e crie um ambiente virtual:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Crie o arquivo local de configuração a partir do exemplo:

```powershell
Copy-Item .env.example .env
```

Edite `.env` com as credenciais do seu MySQL. Gere uma chave aleatória para
`SECRET_KEY` com:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copie o valor gerado para `SECRET_KEY` no `.env`. Não compartilhe esse arquivo
nem o envie ao Git; ele contém credenciais e uma chave privada da aplicação.

Exemplo da configuração esperada:

```env
DB_HOST=localhost
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
DB_NAME=marketplace_db
DB_PORT=3306
SECRET_KEY=cole_aqui_a_chave_aleatoria
```

Inicialize o banco e as tabelas:

```powershell
cmd /c "mysql -u root -p < banco.sql"
```

O script cria o banco `marketplace_db`, a tabela `usuarios`, a tabela
`produtos` e a chave estrangeira que associa cada produto ao seu usuário.

Teste a conexão:

```powershell
python -c "from database.conexao import testar_conexao; print(testar_conexao())"
```

Quando a conexão funcionar, o comando deverá imprimir o nome do banco e o
valor `1`.

## Executar a aplicação

```powershell
python app.py
```

Abra <http://127.0.0.1:5000/> no navegador. A página inicial permite acessar o
cadastro e o login. Depois de entrar, acesse a página de produtos para consultar
ou cadastrar itens.

O modo de execução configurado em `app.py` é destinado ao desenvolvimento
local; não use o servidor de desenvolvimento do Flask nem o modo debug para
publicar a aplicação.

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

Com o MySQL configurado e o banco inicializado, execute:

```powershell
python test_auth.py
```

Os testes de integração verificam cadastro, login correto e incorreto, hash da
senha, acesso sem login, validação de dados, login JSON, inserção e consulta de
produtos e formato das respostas. Eles criam dados temporários no banco e os
removem ao final.

## Segurança e configuração

- O arquivo `.env` não deve ser enviado ao Git; `.gitignore` já o exclui.
- Use uma `SECRET_KEY` aleatória e privada, especialmente fora do ambiente
  local.
- Não habilite debug ao publicar a aplicação.
- As senhas são armazenadas com hash, não em texto simples.
- O cadastro de produtos exige sessão autenticada e valida os campos recebidos.

Confira com o professor se as bibliotecas listadas em `requirements.txt` estão
aprovadas para o projeto.
