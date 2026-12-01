import os

from dotenv import load_dotenv
import mysql.connector


load_dotenv()


def obter_conexao():
    configuracao = {
        "DB_HOST": os.getenv("DB_HOST"),
        "DB_USER": os.getenv("DB_USER"),
        "DB_PASSWORD": os.getenv("DB_PASSWORD"),
        "DB_NAME": os.getenv("DB_NAME"),
        "DB_PORT": os.getenv("DB_PORT"),
    }
    ausentes = [nome for nome, valor in configuracao.items() if valor is None]
    if ausentes:
        raise RuntimeError(
            "Variáveis de ambiente não definidas: " + ", ".join(ausentes)
        )

    return mysql.connector.connect(
        host=configuracao["DB_HOST"],
        port=int(configuracao["DB_PORT"]),
        user=configuracao["DB_USER"],
        password=configuracao["DB_PASSWORD"],
        database=configuracao["DB_NAME"],
    )


def testar_conexao():
    conexao = obter_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT DATABASE(), 1")
        banco, resultado = cursor.fetchone()
        cursor.close()
        return banco, resultado
    finally:
        conexao.close()