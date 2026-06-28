from database import conectar


def buscar_cupom(codigo):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            codigo,
            tipo,
            valor,
            valor_minimo,
            validade,
            uso_unico,
            usado
        FROM cupons
        WHERE codigo = %s
    """, (codigo,))

    cupom = cursor.fetchone()

    cursor.close()
    conexao.close()

    return cupom


def buscar_cupons():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            codigo,
            tipo,
            valor,
            valor_minimo,
            validade,
            uso_unico,
            usado
        FROM cupons
        ORDER BY codigo
    """)

    cupons = cursor.fetchall()

    cursor.close()
    conexao.close()

    return cupons


def criar_cupom(
    codigo,
    tipo,
    valor,
    valor_minimo,
    validade,
    uso_unico
):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO cupons
        (
            codigo,
            tipo,
            valor,
            valor_minimo,
            validade,
            uso_unico,
            usado
        )
        VALUES
        (%s,%s,%s,%s,%s,%s,FALSE)
    """, (
        codigo,
        tipo,
        valor,
        valor_minimo,
        validade,
        uso_unico
    ))

    conexao.commit()

    cursor.close()
    conexao.close()


def remover_cupom(id):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        DELETE FROM cupons
        WHERE id = %s
    """, (id,))

    conexao.commit()

    cursor.close()
    conexao.close()


def marcar_cupom_usado(id):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE cupons
        SET usado = TRUE
        WHERE id = %s
    """, (id,))

    conexao.commit()

    cursor.close()
    conexao.close()