# Marketplace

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