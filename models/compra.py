from database import conectar


def salvar_compra(
    usuario_id,
    cupom_id,
    data,
    subtotal,
    desconto,
    total
):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO compras
        (
            usuario_id,
            cupom_id,
            data,
            subtotal,
            desconto,
            total
        )
        VALUES (%s,%s,%s,%s,%s,%s)
        RETURNING id
    """, (
        usuario_id,
        cupom_id,
        data,
        subtotal,
        desconto,
        total
    ))

    compra_id = cursor.fetchone()[0]

    conexao.commit()

    cursor.close()
    conexao.close()

    return compra_id


def salvar_item_compra(
    compra_id,
    produto_id,
    quantidade,
    preco_unitario
):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO itens_compra
        (
            compra_id,
            produto_id,
            quantidade,
            preco_unitario
        )
        VALUES (%s,%s,%s,%s)
    """, (
        compra_id,
        produto_id,
        quantidade,
        preco_unitario
    ))

    conexao.commit()

    cursor.close()
    conexao.close()

def buscar_historico(usuario_id):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            c.data,
            p.nome,
            ic.preco_unitario,
            ic.quantidade,
            cu.codigo
        FROM compras c

        JOIN itens_compra ic
            ON c.id = ic.compra_id

        JOIN produtos p
            ON ic.produto_id = p.id

        LEFT JOIN cupons cu
            ON c.cupom_id = cu.id

        WHERE c.usuario_id = %s

        ORDER BY c.data DESC
    """, (usuario_id,))

    historico = cursor.fetchall()

    cursor.close()
    conexao.close()

    return historico