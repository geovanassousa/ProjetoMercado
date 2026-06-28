from database import conectar


def buscar_produtos():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            nome,
            preco,
            quantidade,
            imagem,
            promocao,
            desconto_percentual
        FROM produtos
        ORDER BY id
    """)

    dados = cursor.fetchall()

    produtos = []

    for produto in dados:

        produtos.append({
            "id": produto[0],
            "nome": produto[1],
            "preco": float(produto[2]),
            "quantidade": produto[3],
            "imagem": produto[4],
            "promocao": produto[5],
            "desconto_percentual": float(produto[6])
        })

    cursor.close()
    conexao.close()

    return produtos

def adicionar_produto(nome, preco, quantidade, imagem="", promocao=False, desconto_percentual=0):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO produtos
        (nome, preco, quantidade, imagem, promocao, desconto_percentual)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        nome,
        preco,
        quantidade,
        imagem,
        promocao,
        desconto_percentual
    ))

    conexao.commit()

    cursor.close()
    conexao.close()
    
def editar_produto(id, nome, preco, quantidade, imagem,
                   promocao=False, desconto_percentual=0):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE produtos
        SET
            nome = %s,
            preco = %s,
            quantidade = %s,
            imagem = %s,
            promocao = %s,
            desconto_percentual = %s
        WHERE id = %s
    """, (
        nome,
        preco,
        quantidade,
        imagem,
        promocao,
        desconto_percentual,
        id
    ))

    conexao.commit()

    cursor.close()
    conexao.close()

def remover_produto(id):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        DELETE FROM produtos
        WHERE id = %s
    """, (id,))

    conexao.commit()

    cursor.close()
    conexao.close()

def atualizar_estoque(id, quantidade):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE produtos
        SET quantidade = %s
        WHERE id = %s
    """, (
        quantidade,
        id
    ))

    conexao.commit()

    cursor.close()
    conexao.close()

def criar_promocao(id, desconto_percentual):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE produtos
        SET
            promocao = TRUE,
            desconto_percentual = %s
        WHERE id = %s
    """, (
        desconto_percentual,
        id
    ))

    conexao.commit()

    cursor.close()
    conexao.close()

