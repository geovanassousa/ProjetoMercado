from database import conectar


def criar_tabelas():

    conexao = conectar()
    cursor = conexao.cursor()

    with open("schema.sql", "r", encoding="utf-8") as arquivo:
        sql = arquivo.read()

    cursor.execute(sql)

    conexao.commit()

    cursor.close()
    conexao.close()

    print("====================================")
    print("Banco criado com sucesso!")
    print("====================================")


if __name__ == "__main__":
    criar_tabelas()