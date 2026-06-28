import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def conectar():
    """
    Cria e retorna uma conexão com o PostgreSQL.
    """
    return psycopg2.connect(
        os.getenv("DATABASE_URL")
    )


if __name__ == "__main__":

    try:
        conexao = conectar()

        print("===================================")
        print("Conectado ao PostgreSQL com sucesso!")
        print("===================================")

        conexao.close()

    except Exception as erro:

        print("Erro na conexão:")
        print(erro)