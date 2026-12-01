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
```

O banco padrão definido em `banco.sql` é `marketplace_db`. Não compartilhe nem
envie o arquivo `.env` ao Git.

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