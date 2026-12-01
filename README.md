# web-backend-projeto

## Configuração do banco de dados

As credenciais de conexão MySQL são lidas do arquivo `.env` na raiz do projeto.
Edite esse arquivo e informe os dados do seu banco:

```env
DB_HOST=localhost
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
DB_NAME=marketplace_db
DB_PORT=3306
SECRET_KEY=gere_uma_chave_secreta_aleatoria
```

O banco padrão definido em `banco.sql` é `marketplace_db`. Não compartilhe nem
envie o arquivo `.env` ao Git. Gere um valor aleatório para `SECRET_KEY`; por
exemplo, execute `python -c "import secrets; print(secrets.token_urlsafe(48))"`
e copie o resultado para essa variável.

Instale as dependências e, se ainda não inicializou o banco, execute o script
SQL pelo Prompt de Comando do Windows:

```powershell
pip install -r requirements.txt
cmd /c "mysql -u root -p < banco.sql"
```

Com o servidor MySQL em execução e o `.env` preenchido, teste a conexão com:

```powershell
python -c "from database.conexao import testar_conexao; print(testar_conexao())"
```

Se a conexão funcionar, o comando imprime o nome do banco e `1`. Erros de
credenciais, banco inexistente ou servidor indisponível serão exibidos pelo
conector MySQL.

## Testes

Com o MySQL conectado e o banco `marketplace_db` inicializado, execute:

```powershell
python test_auth.py
```

Os testes verificam cadastro e login, hash da senha, acesso sem autenticação,
validações da API, inserção/listagem de produtos e formatos JSON das respostas.

## Login pela API JSON

Envie `POST /api/login` com `Content-Type: application/json`:

```json
{
  "email": "usuario@exemplo.com",
  "senha": "sua_senha"
}
```

Em caso de sucesso, a resposta JSON contém os dados públicos do usuário e a
sessão autenticada é mantida pelo cookie da aplicação. Credenciais inválidas
retornam HTTP 401; dados ausentes ou JSON inválido retornam HTTP 400.