-- ==========================================
-- BANCO DE DADOS - SISTEMA MERCADO
-- ==========================================

-- ==========================
-- TABELA DE USUÁRIOS
-- ==========================
CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha VARCHAR(255) NOT NULL
);

-- ==========================
-- TABELA DE PRODUTOS
-- ==========================
CREATE TABLE IF NOT EXISTS produtos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    preco DECIMAL(10,2) NOT NULL,
    quantidade INTEGER NOT NULL,
    imagem TEXT,
    promocao BOOLEAN DEFAULT FALSE,
    desconto_percentual DECIMAL(5,2) DEFAULT 0
);

-- ==========================
-- TABELA DE CUPONS
-- ==========================
CREATE TABLE IF NOT EXISTS cupons (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(50) NOT NULL UNIQUE,
    tipo VARCHAR(20) NOT NULL,
    valor DECIMAL(10,2) NOT NULL,
    valor_minimo DECIMAL(10,2) DEFAULT 0,
    validade DATE NOT NULL,
    uso_unico BOOLEAN DEFAULT FALSE,
    usado BOOLEAN DEFAULT FALSE
);

-- ==========================
-- TABELA DE COMPRAS
-- ==========================
CREATE TABLE IF NOT EXISTS compras (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER NOT NULL,
    cupom_id INTEGER,
    data TIMESTAMP NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL,
    desconto DECIMAL(10,2) DEFAULT 0,
    total DECIMAL(10,2) NOT NULL,

    CONSTRAINT fk_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id),

    CONSTRAINT fk_cupom
        FOREIGN KEY (cupom_id)
        REFERENCES cupons(id)
);

-- ==========================
-- TABELA DE ITENS DA COMPRA
-- ==========================
CREATE TABLE IF NOT EXISTS itens_compra (
    id SERIAL PRIMARY KEY,
    compra_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    preco_unitario DECIMAL(10,2) NOT NULL,

    CONSTRAINT fk_compra
        FOREIGN KEY (compra_id)
        REFERENCES compras(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_produto
        FOREIGN KEY (produto_id)
        REFERENCES produtos(id)
);