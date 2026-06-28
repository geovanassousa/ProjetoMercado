from database import conectar


def buscar_usuario(email):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            email,
            senha
        FROM usuarios
        WHERE email = %s
    """, (email,))

    usuario = cursor.fetchone()

    cursor.close()
    conexao.close()

    return usuario


def criar_usuario(email, senha):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO usuarios
        (email, senha)
        VALUES (%s, %s)
    """, (
        email,
        senha
    ))

    conexao.commit()

    cursor.close()
    conexao.close()


def autenticar_usuario(email, senha):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT id
        FROM usuarios
        WHERE email = %s
        AND senha = %s
    """, (
        email,
        senha
    ))

    usuario = cursor.fetchone()

    cursor.close()
    conexao.close()

    return usuario