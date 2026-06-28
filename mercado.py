import sys
import os
from datetime import datetime, date
from functools import partial
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QPushButton, QVBoxLayout, 
    QWidget, QLabel, QLineEdit, QHBoxLayout, QTableWidget, 
    QTableWidgetItem, QMessageBox, QHeaderView, QComboBox,
    QSpinBox, QDoubleSpinBox, QDialog, QFormLayout,
    QDateEdit, QCheckBox, QGroupBox, QGridLayout
)
from models.produto import (
    buscar_produtos,
    adicionar_produto as salvar_produto,
    editar_produto,
    remover_produto,
    atualizar_estoque,
    criar_promocao
)

from models.usuario import (
    buscar_usuario,
    criar_usuario,
    autenticar_usuario
)

from models.cupom import (
    buscar_cupom,
    buscar_cupons,
    criar_cupom,
    remover_cupom,
    marcar_cupom_usado
)

from models.compra import (
    salvar_compra,
    salvar_item_compra,
    buscar_historico
)
# =============== JANELA DE EDIÇÃO DE PRODUTO ===============
class EditarProdutoDialog(QDialog):
    """Diálogo para editar um produto existente"""
    def __init__(self, produto, index, main_window):
        super().__init__()
        self.produto = produto
        self.index = index
        self.main_window = main_window
        self.setWindowTitle(f"Editar Produto: {produto['nome']}")
        self.setFixedSize(400, 350)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Título
        titulo = QLabel(f"Editando: {produto['nome']}")
        titulo.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(titulo)
        
        # Formulário
        form = QFormLayout()
        
        self.nome_input = QLineEdit(produto['nome'])
        form.addRow("Nome:", self.nome_input)
        
        self.preco_input = QDoubleSpinBox()
        self.preco_input.setRange(0.01, 999999.99)
        self.preco_input.setValue(produto['preco'])
        self.preco_input.setPrefix("R$ ")
        self.preco_input.setDecimals(2)
        form.addRow("Preço:", self.preco_input)
        
        self.quantidade_input = QSpinBox()
        self.quantidade_input.setRange(0, 999999)
        self.quantidade_input.setValue(produto['quantidade'])
        form.addRow("Estoque:", self.quantidade_input)
        
        self.imagem_input = QLineEdit(produto.get('imagem', ''))
        form.addRow("Imagem:", self.imagem_input)
        
        # Promoção
        self.promocao_check = QCheckBox("Aplicar promoção")
        self.promocao_check.setChecked(produto.get('promocao', False))
        form.addRow("", self.promocao_check)
        
        self.desconto_input = QDoubleSpinBox()
        self.desconto_input.setRange(0, 100)
        self.desconto_input.setValue(produto.get('desconto_percentual', 0))
        self.desconto_input.setSuffix("%")
        self.desconto_input.setEnabled(produto.get('promocao', False))
        form.addRow("Desconto:", self.desconto_input)
        
        self.promocao_check.toggled.connect(self.desconto_input.setEnabled)
        
        layout.addLayout(form)
        
        # Botões
        botoes = QHBoxLayout()
        salvar_btn = QPushButton("💾 Salvar Alterações")
        salvar_btn.clicked.connect(self.salvar)
        salvar_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        
        cancelar_btn = QPushButton("Cancelar")
        cancelar_btn.clicked.connect(self.reject)
        
        botoes.addWidget(salvar_btn)
        botoes.addWidget(cancelar_btn)
        layout.addLayout(botoes)
    
    def salvar(self):
     """Salva as alterações do produto"""
     nome = self.nome_input.text().strip()

     if not nome:
        QMessageBox.warning(self, "Erro", "Nome do produto é obrigatório.")
        return

     editar_produto(
        self.produto["id"],
        nome,
        self.preco_input.value(),
        self.quantidade_input.value(),
        self.imagem_input.text().strip(),
        self.promocao_check.isChecked(),
        self.desconto_input.value() if self.promocao_check.isChecked() else 0
    )

     self.main_window.products = buscar_produtos()
     self.main_window.atualizar_tabela_produtos()
 
     QMessageBox.information(
        self,
        "Sucesso",
        f"Produto '{nome}' atualizado com sucesso!"
    )

     self.accept()


# =============== JANELA DE CUPONS ===============
class CuponsDialog(QDialog):
    """Diálogo para gerenciar cupons de desconto"""
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setWindowTitle("🎫 Gerenciar Cupons")
        self.setFixedSize(600, 500)
        
        self.cupons = []

        dados = buscar_cupons()
        for cupom in dados:
            self.cupons.append({
             "id": cupom[0],
             "codigo": cupom[1],
             "tipo": cupom[2],
              "valor": float(cupom[3]),
              "valor_minimo": float(cupom[4]),
              "validade": str(cupom[5]),
              "uso_unico": cupom[6],
              "usado": cupom[7]
        })

        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Título
        titulo = QLabel("Gerenciamento de Cupons")
        titulo.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(titulo)
        
        # Formulário de criação
        grupo_criar = QGroupBox("Criar Novo Cupom")
        form_layout = QFormLayout()
        
        self.codigo_input = QLineEdit()
        self.codigo_input.setPlaceholderText("Ex: PROMO10")
        form_layout.addRow("Código:", self.codigo_input)
        
        self.tipo_combo = QComboBox()
        self.tipo_combo.addItems(["Porcentagem (%)", "Valor Fixo (R$)"])
        form_layout.addRow("Tipo:", self.tipo_combo)
        
        self.valor_input = QDoubleSpinBox()
        self.valor_input.setRange(0.01, 999999.99)
        self.valor_input.setDecimals(2)
        form_layout.addRow("Valor:", self.valor_input)
        
        self.valor_minimo_input = QDoubleSpinBox()
        self.valor_minimo_input.setRange(0, 999999.99)
        self.valor_minimo_input.setDecimals(2)
        self.valor_minimo_input.setPrefix("R$ ")
        self.valor_minimo_input.setValue(0)
        form_layout.addRow("Valor mínimo da compra:", self.valor_minimo_input)
        
        self.validade_input = QDateEdit()
        self.validade_input.setDate(date.today().replace(month=date.today().month + 1))
        self.validade_input.setMinimumDate(date.today())
        form_layout.addRow("Validade:", self.validade_input)
        
        self.uso_unico_check = QCheckBox("Uso único (não pode ser reutilizado)")
        form_layout.addRow("", self.uso_unico_check)
        
        grupo_criar.setLayout(form_layout)
        layout.addWidget(grupo_criar)
        
        # Botão criar
        criar_btn = QPushButton("✨ Criar Cupom")
        criar_btn.setStyleSheet("background-color: #2196F3; color: white; padding: 8px;")
        criar_btn.clicked.connect(self.criar_cupom)
        layout.addWidget(criar_btn)
        
        # Lista de cupons existentes
        layout.addWidget(QLabel("\nCupons Existentes:"))
        
        self.tabela_cupons = QTableWidget()
        self.tabela_cupons.setColumnCount(5)
        self.tabela_cupons.setHorizontalHeaderLabels(["Código", "Tipo", "Valor", "Validade", "Ação"])
        self.tabela_cupons.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        layout.addWidget(self.tabela_cupons)
        
        self.atualizar_tabela_cupons()
    
    def criar_cupom(self):
        """Cria um novo cupom de desconto"""
        codigo = self.codigo_input.text().strip().upper()
        if not codigo:
            QMessageBox.warning(self, "Erro", "Informe um código para o cupom.")
            return
        
        # Verificar se código já existe
        for cupom in self.cupons:
            if cupom['codigo'] == codigo:
                QMessageBox.warning(self, "Erro", f"Já existe um cupom com código '{codigo}'.")
                return
        
        tipo = "porcentagem" if self.tipo_combo.currentIndex() == 0 else "fixo"
        
        criar_cupom(
           codigo,
           tipo,
           self.valor_input.value(),
           self.valor_minimo_input.value(),
           self.validade_input.date().toString("yyyy-MM-dd"),
           self.uso_unico_check.isChecked()
        )

        self.cupons = []

        dados = buscar_cupons()

        for cupom in dados:
            self.cupons.append({
            "id": cupom[0],
            "codigo": cupom[1],
            "tipo": cupom[2],
            "valor": float(cupom[3]),
            "valor_minimo": float(cupom[4]),
            "validade": str(cupom[5]),
            "uso_unico": cupom[6],
            "usado": cupom[7]
        })
        
        QMessageBox.information(self, "Sucesso", f"Cupom '{codigo}' criado com sucesso!")
        
        # Limpar campos
        self.codigo_input.clear()
        self.valor_input.setValue(0)
        self.valor_minimo_input.setValue(0)
        self.atualizar_tabela_cupons()
    
    def atualizar_tabela_cupons(self):
        """Atualiza a tabela de cupons"""
        self.tabela_cupons.setRowCount(0)
        
        for cupom in self.cupons:
            row = self.tabela_cupons.rowCount()
            self.tabela_cupons.insertRow(row)
            
            self.tabela_cupons.setItem(row, 0, QTableWidgetItem(cupom['codigo']))
            
            tipo_texto = "%" if cupom['tipo'] == 'porcentagem' else "R$"
            self.tabela_cupons.setItem(row, 1, QTableWidgetItem(tipo_texto))
            
            valor_texto = f"{cupom['valor']}{'%' if cupom['tipo'] == 'porcentagem' else ''}"
            self.tabela_cupons.setItem(row, 2, QTableWidgetItem(valor_texto))
            
            self.tabela_cupons.setItem(row, 3, QTableWidgetItem(cupom['validade']))
            
            # Botão remover
            remover_btn = QPushButton("🗑️ Remover")
            remover_btn.clicked.connect(partial(self.remover_cupom, cupom['codigo']))
            self.tabela_cupons.setCellWidget(row, 4, remover_btn)
    
    def remover_cupom(self, codigo):
        """Remove um cupom"""
        resposta = QMessageBox.question(
            self, "Confirmar", 
            f"Deseja realmente remover o cupom '{codigo}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if resposta == QMessageBox.Yes:
            
            cupom = next((c for c in self.cupons if c["codigo"] == codigo), None)

            if cupom:
                remover_cupom(cupom["id"])

            self.cupons = []

            dados = buscar_cupons()

            for cupom in dados:
                self.cupons.append({
                     "id": cupom[0],
                     "codigo": cupom[1],
                      "tipo": cupom[2],
                     "valor": float(cupom[3]),
                     "valor_minimo": float(cupom[4]),
                     "validade": str(cupom[5]),
                     "uso_unico": cupom[6],
                     "usado": cupom[7]
                })


            self.atualizar_tabela_cupons()
            QMessageBox.information(self, "Removido", f"Cupom '{codigo}' removido.")


# =============== ADMIN WINDOW (ATUALIZADA) ===============
class AdminWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setWindowTitle("⚙️ Painel de Administração")
        self.setFixedSize(QSize(450, 450))

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # Login
        self.label = QLabel("Digite a senha para entrar:")
        self.label.setStyleSheet("font-size: 14px;")
        self.layout.addWidget(self.label)

        self.senha_input = QLineEdit()
        self.senha_input.setEchoMode(QLineEdit.Password)
        self.senha_input.setPlaceholderText("Senha: 12345678")
        self.layout.addWidget(self.senha_input)

        self.entrar_button = QPushButton("Entrar")
        self.entrar_button.clicked.connect(self.validar_senha)
        self.entrar_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        self.layout.addWidget(self.entrar_button)

        # Painel admin (oculto inicialmente)
        self.admin_panel = QWidget()
        self.admin_layout = QVBoxLayout()
        self.admin_panel.setLayout(self.admin_layout)
        self.admin_panel.hide()
        self.layout.addWidget(self.admin_panel)

        # Seção Produtos
        grupo_produtos = QGroupBox("📦 Gerenciar Produtos")
        produtos_layout = QVBoxLayout()
        
        self.nome_input = QLineEdit()
        self.nome_input.setPlaceholderText("Nome do produto")
        produtos_layout.addWidget(self.nome_input)

        self.preco_input = QDoubleSpinBox()
        self.preco_input.setRange(0.01, 999999.99)
        self.preco_input.setDecimals(2)
        self.preco_input.setPrefix("R$ ")
        self.preco_input.setValue(0)
        produtos_layout.addWidget(self.preco_input)

        self.quantidade_input = QSpinBox()
        self.quantidade_input.setRange(0, 999999)
        self.quantidade_input.setValue(0)
        self.quantidade_input.setPrefix("Estoque: ")
        produtos_layout.addWidget(self.quantidade_input)

        self.imagem_input = QLineEdit()
        self.imagem_input.setPlaceholderText("Caminho da imagem (opcional)")
        produtos_layout.addWidget(self.imagem_input)
        
        grupo_produtos.setLayout(produtos_layout)
        self.admin_layout.addWidget(grupo_produtos)

        # Botões de ação
        botoes_grid = QGridLayout()
        
        self.adicionar_button = QPushButton("➕ Adicionar Produto")
        self.adicionar_button.clicked.connect(self.adicionar_produto)
        self.adicionar_button.setStyleSheet("background-color: #2196F3; color: white; padding: 8px;")
        botoes_grid.addWidget(self.adicionar_button, 0, 0)
        
        self.editar_button = QPushButton("✏️ Editar Produto")
        self.editar_button.clicked.connect(self.editar_produto)
        self.editar_button.setStyleSheet("background-color: #FF9800; color: white; padding: 8px;")
        botoes_grid.addWidget(self.editar_button, 0, 1)
        
        self.remover_button = QPushButton("🗑️ Remover Produto")
        self.remover_button.clicked.connect(self.remover_produto)
        self.remover_button.setStyleSheet("background-color: #f44336; color: white; padding: 8px;")
        botoes_grid.addWidget(self.remover_button, 1, 0)
        
        self.promover_button = QPushButton("🏷️ Criar Promoção")
        self.promover_button.clicked.connect(self.criar_promocao)
        self.promover_button.setStyleSheet("background-color: #9C27B0; color: white; padding: 8px;")
        botoes_grid.addWidget(self.promover_button, 1, 1)
        
        self.admin_layout.addLayout(botoes_grid)
        
        # Cupons
        self.cupons_button = QPushButton("🎫 Gerenciar Cupons")
        self.cupons_button.clicked.connect(self.gerenciar_cupons)
        self.cupons_button.setStyleSheet("background-color: #FF5722; color: white; padding: 10px; font-weight: bold;")
        self.admin_layout.addWidget(self.cupons_button)

    def validar_senha(self):
        if self.senha_input.text() == "12345678":
            self.label.setText("✅ Painel de Administração")
            self.senha_input.hide()
            self.entrar_button.hide()
            self.admin_panel.show()
        else:
            QMessageBox.warning(self, "Senha incorreta", "Senha incorreta. Tente novamente.")

    def adicionar_produto(self):
        nome = self.nome_input.text().strip()
        preco = self.preco_input.value()
        quantidade = self.quantidade_input.value()
        imagem = self.imagem_input.text().strip()

        if not nome:
            QMessageBox.warning(self, "Erro", "Nome do produto é obrigatório.")
            return
        
        if preco <= 0:
            QMessageBox.warning(self, "Erro", "Preço deve ser maior que zero.")
            return

        self.main_window.adicionar_produto(nome, preco, quantidade, imagem)
        QMessageBox.information(self, "Sucesso", f"Produto '{nome}' adicionado!")
        
        # Limpar campos
        self.nome_input.clear()
        self.preco_input.setValue(0)
        self.quantidade_input.setValue(0)
        self.imagem_input.clear()

    def editar_produto(self):
        """Abre janela para selecionar e editar produto"""
        if not self.main_window.products:
            QMessageBox.warning(self, "Sem produtos", "Não há produtos cadastrados.")
            return
        
        # Criar diálogo de seleção
        dialog = QDialog(self)
        dialog.setWindowTitle("Selecionar Produto para Editar")
        dialog.setFixedSize(400, 300)
        
        layout = QVBoxLayout()
        dialog.setLayout(layout)
        
        layout.addWidget(QLabel("Selecione o produto:"))
        
        combo = QComboBox()
        for i, produto in enumerate(self.main_window.products):
            combo.addItem(f"{produto['nome']} - R$ {produto['preco']:.2f}", i)
        layout.addWidget(combo)
        
        botoes = QHBoxLayout()
        selecionar_btn = QPushButton("Selecionar")
        selecionar_btn.clicked.connect(dialog.accept)
        cancelar_btn = QPushButton("Cancelar")
        cancelar_btn.clicked.connect(dialog.reject)
        
        botoes.addWidget(selecionar_btn)
        botoes.addWidget(cancelar_btn)
        layout.addLayout(botoes)
        
        if dialog.exec() == QDialog.Accepted:
            index = combo.currentData()
            produto = self.main_window.products[index]
            editar_dialog = EditarProdutoDialog(produto, index, self.main_window)
            editar_dialog.exec()

    def remover_produto(self):
        """Remove um produto do sistema"""
        if not self.main_window.products:
            QMessageBox.warning(self, "Sem produtos", "Não há produtos cadastrados.")
            return
        
        # Diálogo de seleção
        dialog = QDialog(self)
        dialog.setWindowTitle("Selecionar Produto para Remover")
        dialog.setFixedSize(400, 300)
        
        layout = QVBoxLayout()
        dialog.setLayout(layout)
        
        layout.addWidget(QLabel("Selecione o produto a remover:"))
        
        combo = QComboBox()
        for i, produto in enumerate(self.main_window.products):
            combo.addItem(f"{produto['nome']} - R$ {produto['preco']:.2f}", i)
        layout.addWidget(combo)
        
        botoes = QHBoxLayout()
        remover_btn = QPushButton("🗑️ Remover")
        remover_btn.setStyleSheet("background-color: #f44336; color: white;")
        remover_btn.clicked.connect(dialog.accept)
        cancelar_btn = QPushButton("Cancelar")
        cancelar_btn.clicked.connect(dialog.reject)
        
        botoes.addWidget(remover_btn)
        botoes.addWidget(cancelar_btn)
        layout.addLayout(botoes)
        
        if dialog.exec() == QDialog.Accepted:
            index = combo.currentData()
            produto = self.main_window.products[index]
            
            # Confirmar remoção
            resposta = QMessageBox.question(
                self, "Confirmar Remoção",
                f"Deseja realmente remover o produto:\n'{produto['nome']}'?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if resposta == QMessageBox.Yes:

             remover_produto(produto["id"])

             if produto["nome"] in self.main_window.cart:
              del self.main_window.cart[produto["nome"]]

             self.main_window.products = buscar_produtos()
             self.main_window.atualizar_tabela_produtos()

             QMessageBox.information(self, "Removido", f"Produto '{produto['nome']}' removido com sucesso!")
            
    def criar_promocao(self):
        """Aplica desconto percentual em um produto"""
        if not self.main_window.products:
            QMessageBox.warning(self, "Sem produtos", "Não há produtos cadastrados.")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Criar Promoção")
        dialog.setFixedSize(400, 300)
        
        layout = QVBoxLayout()
        dialog.setLayout(layout)
        
        layout.addWidget(QLabel("Selecione o produto para promoção:"))
        
        combo = QComboBox()
        for i, produto in enumerate(self.main_window.products):
            promo_text = "🏷️ " if produto.get('promocao') else ""
            combo.addItem(f"{promo_text}{produto['nome']} - R$ {produto['preco']:.2f}", i)
        layout.addWidget(combo)
        
        layout.addWidget(QLabel("Desconto (%):"))
        desconto_spin = QDoubleSpinBox()
        desconto_spin.setRange(0, 100)
        desconto_spin.setValue(10)
        desconto_spin.setSuffix("%")
        desconto_spin.setDecimals(1)
        layout.addWidget(desconto_spin)
        
        botoes = QHBoxLayout()
        aplicar_btn = QPushButton("🏷️ Aplicar Promoção")
        aplicar_btn.setStyleSheet("background-color: #9C27B0; color: white;")
        aplicar_btn.clicked.connect(dialog.accept)
        cancelar_btn = QPushButton("Cancelar")
        cancelar_btn.clicked.connect(dialog.reject)
        
        botoes.addWidget(aplicar_btn)
        botoes.addWidget(cancelar_btn)
        layout.addLayout(botoes)
        
        if dialog.exec() == QDialog.Accepted:
            index = combo.currentData()
            desconto = desconto_spin.value()
            
            produto = self.main_window.products[index]

            criar_promocao(
            produto["id"],
            desconto
        ) 

        self.main_window.products = buscar_produtos()
        self.main_window.atualizar_tabela_produtos()

        QMessageBox.information( self, "Promoção Criada", f"Promoção de {desconto}% aplicada em:\n'{produto['nome']}'!")
    def gerenciar_cupons(self):
        """Abre o gerenciador de cupons"""
        dialog = CuponsDialog(self.main_window)
        dialog.exec()


# =============== CART WINDOW (ATUALIZADA COM CUPOM) ===============
class CartWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setWindowTitle("🛒 Carrinho de Compras")
        self.setFixedSize(QSize(750, 550))

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("Seu Carrinho:")
        self.label.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.layout.addWidget(self.label)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Produto", "Preço Unit.", "Quantidade", "Ação"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.layout.addWidget(self.table)

        # Área de cupom
        cupom_widget = QWidget()
        cupom_layout = QHBoxLayout()
        cupom_widget.setLayout(cupom_layout)
        
        self.cupom_input = QLineEdit()
        self.cupom_input.setPlaceholderText("Código do cupom...")
        cupom_layout.addWidget(self.cupom_input)
        
        self.aplicar_cupom_btn = QPushButton("🎫 Aplicar Cupom")
        self.aplicar_cupom_btn.clicked.connect(self.aplicar_cupom)
        self.aplicar_cupom_btn.setStyleSheet("background-color: #FF9800; color: white;")
        cupom_layout.addWidget(self.aplicar_cupom_btn)
        
        self.layout.addWidget(cupom_widget)
        
        # Labels de total
        self.subtotal_label = QLabel("Subtotal: R$ 0.00")
        self.layout.addWidget(self.subtotal_label)
        
        self.desconto_label = QLabel("Desconto: R$ 0.00")
        self.desconto_label.setStyleSheet("color: #4CAF50;")
        self.desconto_label.hide()
        self.layout.addWidget(self.desconto_label)
        
        self.total_label = QLabel("Total: R$ 0.00")
        self.total_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.layout.addWidget(self.total_label)

        self.finalizar_button = QPushButton("💳 Finalizar Compra")
        self.finalizar_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 12px; font-size: 14px;")
        self.finalizar_button.clicked.connect(self.finalizar_compra)
        self.layout.addWidget(self.finalizar_button)

        self.cupom_aplicado = None  # Armazena o cupom aplicado
        self.atualizar_carrinho()

    def calcular_total(self):
        """Calcula subtotal, desconto e total"""
        subtotal = sum(info["preco"] * info["quantidade"] for info in self.main_window.cart.values())
        
        desconto = 0
        
        # Aplicar desconto de cupom se existir
        if self.cupom_aplicado:
            if self.cupom_aplicado['tipo'] == 'porcentagem':
                desconto = subtotal * (self.cupom_aplicado['valor'] / 100)
            else:  # valor fixo
                desconto = min(self.cupom_aplicado['valor'], subtotal)
        
        # Aplicar descontos de promoções nos produtos
        for nome, info in self.main_window.cart.items():
            # Encontrar o produto original
            for produto in self.main_window.products:
                if produto['nome'] == nome and produto.get('promocao'):
                    desconto_produto = info['preco'] * (produto['desconto_percentual'] / 100) * info['quantidade']
                    desconto += desconto_produto
        
        total = max(0, subtotal - desconto)
        return subtotal, desconto, total

    def atualizar_carrinho(self):
        """Atualiza a exibição do carrinho"""
        self.table.setRowCount(0)
        
        for nome, info in self.main_window.cart.items():
            row = self.table.rowCount()
            self.table.insertRow(row)

            # Produto
            item = QTableWidgetItem(nome)
            if info.get("imagem") and os.path.isfile(info["imagem"]):
                pixmap = QPixmap(info["imagem"]).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                item.setIcon(QIcon(pixmap))
            self.table.setItem(row, 0, item)
            
            # Preço (com promoção se aplicável)
            preco_exibicao = info['preco']
            for produto in self.main_window.products:
                if produto['nome'] == nome and produto.get('promocao'):
                    preco_exibicao = produto['preco']
                    break
            
            self.table.setItem(row, 1, QTableWidgetItem(f"R$ {preco_exibicao:.2f}"))
            self.table.setItem(row, 2, QTableWidgetItem(str(info["quantidade"])))
            
            # Botão remover
            remover_button = QPushButton("🗑️ Remover")
            remover_button.clicked.connect(partial(self.remover_do_carrinho, nome))
            self.table.setCellWidget(row, 3, remover_button)
        
        # Atualizar totais
        subtotal, desconto, total = self.calcular_total()
        
        self.subtotal_label.setText(f"Subtotal: R$ {subtotal:.2f}")
        
        if desconto > 0:
            self.desconto_label.setText(f"Desconto: -R$ {desconto:.2f}")
            self.desconto_label.show()
        else:
            self.desconto_label.hide()
        
        self.total_label.setText(f"Total: R$ {total:.2f}")

    def aplicar_cupom(self):
        """Aplica um cupom de desconto ao carrinho"""
        codigo = self.cupom_input.text().strip().upper()
        
        if not codigo:
            QMessageBox.warning(self, "Erro", "Digite um código de cupom.")
            return
        
        if self.cupom_aplicado:
            QMessageBox.warning(self, "Cupom já aplicado", "Você já aplicou um cupom neste carrinho.")
            return
        
        cupom = buscar_cupom(codigo)

        if cupom:
            cupom_encontrado = {
            "id": cupom[0],
            "codigo": cupom[1],
            "tipo": cupom[2],
            "valor": float(cupom[3]),
            "valor_minimo": float(cupom[4]),
            "validade": str(cupom[5]),
            "uso_unico": cupom[6],
            "usado": cupom[7]
        }
        else:
           cupom_encontrado = None
    
        if not cupom_encontrado:
            QMessageBox.warning(self, "Cupom inválido", f"Cupom '{codigo}' não encontrado.")
            return
        
        # Verificar validade
        data_validade = datetime.strptime(cupom_encontrado['validade'], "%Y-%m-%d").date()
        if date.today() > data_validade:
            QMessageBox.warning(self, "Cupom expirado", f"O cupom '{codigo}' expirou em {cupom_encontrado['validade']}.")
            return
        
        # Verificar uso único
        if cupom_encontrado.get('uso_unico') and cupom_encontrado.get('usado'):
            QMessageBox.warning(self, "Cupom já usado", f"O cupom '{codigo}' já foi utilizado.")
            return
        
        # Verificar valor mínimo
        subtotal, _, _ = self.calcular_total()
        if subtotal < cupom_encontrado['valor_minimo']:
            QMessageBox.warning(
                self, "Valor mínimo não atingido",
                f"Valor mínimo para usar este cupom: R$ {cupom_encontrado['valor_minimo']:.2f}\n"
                f"Subtotal atual: R$ {subtotal:.2f}"
            )
            return
        
        # Aplicar cupom
        self.cupom_aplicado = cupom_encontrado
        
        if cupom_encontrado['tipo'] == 'porcentagem':
            msg = f"Cupom de {cupom_encontrado['valor']}% aplicado!"
        else:
            msg = f"Cupom de R$ {cupom_encontrado['valor']:.2f} aplicado!"
        
        QMessageBox.information(self, "Cupom Aplicado", msg)
        self.aplicar_cupom_btn.setEnabled(False)
        self.cupom_input.setEnabled(False)
        self.atualizar_carrinho()

    def remover_do_carrinho(self, nome):
        """Remove um item do carrinho"""
        if nome in self.main_window.cart:
            del self.main_window.cart[nome]
            self.main_window.atualizar_tabela_produtos()
        self.atualizar_carrinho()

    def finalizar_compra(self):
        """Finaliza a compra atual"""
        if not self.main_window.user_email:
            QMessageBox.warning(self, "Login necessário", "Faça login para finalizar a compra.")
            return

        if not self.main_window.cart:
            QMessageBox.warning(self, "Carrinho vazio", "Adicione produtos ao carrinho antes de finalizar.")
            return

        subtotal, desconto, total = self.calcular_total()
         
        usuario = buscar_usuario(self.main_window.user_email)
        usuario_id = usuario[0]
        cupom_id = None

        if self.cupom_aplicado:
            cupom_id = self.cupom_aplicado["id"]

        compra_id = salvar_compra(
            usuario_id,
            cupom_id,
            datetime.now(),
            subtotal,
            desconto,
             total
        )
        for nome, info in self.main_window.cart.items():

            produto = next(
                (p for p in self.main_window.products if p["nome"] == nome),
                None
            )

            if produto:

                salvar_item_compra(
                    compra_id,
                    produto["id"],
                    info["quantidade"],
                    info["preco"]
                )

                novo_estoque = produto["quantidade"] - info["quantidade"]

                atualizar_estoque(
                    produto["id"],
                    novo_estoque
                )

        if self.cupom_aplicado and self.cupom_aplicado.get("uso_unico"):
            marcar_cupom_usado(
                self.cupom_aplicado["id"]
            )

        self.main_window.products = buscar_produtos()

        QMessageBox.information(
            self, "✅ Compra Realizada",
            f"Compra finalizada com sucesso!\n\n"
            f"Subtotal: R$ {subtotal:.2f}\n"
            f"Desconto: R$ {desconto:.2f}\n"
            f"Total: R$ {total:.2f}"
        )
        
        # Limpar carrinho
        self.main_window.cart.clear()
        self.cupom_aplicado = None
        self.aplicar_cupom_btn.setEnabled(True)
        self.cupom_input.setEnabled(True)
        self.cupom_input.clear()
        self.atualizar_carrinho()
        self.main_window.atualizar_tabela_produtos()


# =============== MAIN WINDOW (ATUALIZADA) ===============
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("🏪 Mercado - Sistema de Vendas")
        self.setFixedSize(QSize(950, 700))

        self.products = buscar_produtos()
        self.cart = {}
        self.user_email = None
        
        # Widget central
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout()
        self.central_widget.setLayout(self.layout)
        
        # Barra de menu
        self.criar_menu_superior()
        
        # Área de busca
        self.criar_area_busca()
        
        # Tabela de produtos
        self.criar_tabela_produtos()
        
        # Status
        self.label_status = QLabel("🔒 Faça login para ver os produtos.")
        self.label_status.setStyleSheet("font-size: 16px; color: #666; margin: 20px;")
        self.layout.addWidget(self.label_status)
        
        # Iniciar com login
        self.abrir_login()

    def criar_menu_superior(self):
        menu_widget = QWidget()
        menu_layout = QHBoxLayout()
        menu_widget.setLayout(menu_layout)
        
        self.cart_button = QPushButton("🛒 Carrinho")
        self.cart_button.clicked.connect(self.abrir_carrinho)
        self.cart_button.setEnabled(False)
        menu_layout.addWidget(self.cart_button)
        
        self.login_button = QPushButton("🔐 Login")
        self.login_button.clicked.connect(self.abrir_login)
        menu_layout.addWidget(self.login_button)
        
        self.historico_button = QPushButton("📊 Histórico")
        self.historico_button.clicked.connect(self.abrir_historico)
        self.historico_button.setEnabled(False)
        menu_layout.addWidget(self.historico_button)
        
        self.admin_button = QPushButton("⚙️ Administração")
        self.admin_button.clicked.connect(self.abrir_menu_administracao)
        menu_layout.addWidget(self.admin_button)
        
        menu_layout.addStretch()
        self.layout.addWidget(menu_widget)

    def criar_area_busca(self):
        busca_widget = QWidget()
        busca_layout = QHBoxLayout()
        busca_widget.setLayout(busca_layout)
        
        self.barra_busca = QLineEdit()
        self.barra_busca.setPlaceholderText("🔍 Pesquisar produto por nome...")
        self.barra_busca.hide()
        busca_layout.addWidget(self.barra_busca)
        
        self.botao_pesquisar = QPushButton("Pesquisar")
        self.botao_pesquisar.clicked.connect(self.pesquisar_produto)
        self.botao_pesquisar.hide()
        busca_layout.addWidget(self.botao_pesquisar)
        
        self.layout.addWidget(busca_widget)

    def criar_tabela_produtos(self):
        self.tabela_produtos = QTableWidget()
        self.tabela_produtos.setColumnCount(5)
        self.tabela_produtos.setHorizontalHeaderLabels(["Produto", "Preço", "Estoque", "Promoção", "Ação"])
        self.tabela_produtos.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tabela_produtos.setColumnWidth(1, 100)
        self.tabela_produtos.setColumnWidth(2, 80)
        self.tabela_produtos.setColumnWidth(3, 80)
        self.tabela_produtos.setColumnWidth(4, 150)
        self.tabela_produtos.hide()
        self.layout.addWidget(self.tabela_produtos)

    def adicionar_produto(self, nome, preco, quantidade, imagem=""):
     salvar_produto(
        nome,
        preco,
        quantidade,
        imagem
    )

     self.products = buscar_produtos()
     self.atualizar_tabela_produtos()

    def atualizar_tabela_produtos(self):

        self.tabela_produtos.setRowCount(0)
        
        for i, produto in enumerate(self.products):
            row = self.tabela_produtos.rowCount()
            self.tabela_produtos.insertRow(row)

            # Nome
            item_nome = QTableWidgetItem(produto["nome"])
            if produto.get("imagem") and os.path.isfile(produto["imagem"]):
                pixmap = QPixmap(produto["imagem"]).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                item_nome.setIcon(QIcon(pixmap))
            self.tabela_produtos.setItem(row, 0, item_nome)
            
            # Preço
            preco_exibicao = produto['preco']
            if produto.get('promocao') and produto.get('desconto_percentual', 0) > 0:
                preco_exibicao = produto['preco'] * (1 - produto['desconto_percentual'] / 100)
            
            self.tabela_produtos.setItem(row, 1, QTableWidgetItem(f"R$ {preco_exibicao:.2f}"))
            
            # Estoque
            self.tabela_produtos.setItem(row, 2, QTableWidgetItem(str(produto["quantidade"])))
            
            # Promoção
            if produto.get('promocao') and produto.get('desconto_percentual', 0) > 0:
                promo_item = QTableWidgetItem(f"-{produto['desconto_percentual']}%")
                promo_item.setForeground(Qt.green)
                self.tabela_produtos.setItem(row, 3, promo_item)
            else:
                self.tabela_produtos.setItem(row, 3, QTableWidgetItem("-"))
            
            # Botão adicionar
            botao_adicionar = QPushButton("➕ Carrinho")
            if produto["quantidade"] <= 0:
                botao_adicionar.setEnabled(False)
                botao_adicionar.setText("❌ Esgotado")
            botao_adicionar.clicked.connect(partial(self.adicionar_ao_carrinho, row))
            self.tabela_produtos.setCellWidget(row, 4, botao_adicionar)

    def adicionar_ao_carrinho(self, row):
        if row >= len(self.products):
            return
            
        produto = self.products[row]
        
        if produto["quantidade"] <= 0:
            QMessageBox.warning(self, "Produto esgotado", "Este produto está esgotado.")
            return

        nome = produto["nome"]
        preco = produto["preco"]
        imagem = produto.get("imagem", "")

        
        if nome in self.cart:
            self.cart[nome]["quantidade"] += 1
        else:
            self.cart[nome] = {
                "preco": preco,
                "quantidade": 1,
                "imagem": imagem
            }

        self.atualizar_tabela_produtos()

    def pesquisar_produto(self):
        termo = self.barra_busca.text().strip().lower()
        
        if not termo:
            return
            
        for i in range(self.tabela_produtos.rowCount()):
            item = self.tabela_produtos.item(i, 0)
            if item and termo in item.text().lower():
                self.tabela_produtos.selectRow(i)
                self.tabela_produtos.scrollToItem(item)
                return
        
        QMessageBox.information(self, "Não encontrado", f"Produto '{termo}' não encontrado.")
    
    def logar_usuario(self, email):
        self.user_email = email
        self.label_status.setText(f"👤 Bem-vindo(a), {email}")

        self.barra_busca.show()
        self.botao_pesquisar.show()
        self.tabela_produtos.show()

        self.login_button.hide()
        self.cart_button.setEnabled(True)
        self.historico_button.setEnabled(True)

        self.atualizar_tabela_produtos()


    def abrir_carrinho(self):
        self.cart_window = CartWindow(self)
        self.cart_window.show()


    def abrir_login(self):
        self.login_window = LoginWindow(self)
        self.login_window.show()


    def abrir_historico(self):
        if not self.user_email:
            QMessageBox.warning(self, "Acesso negado", "Faça login para ver seu histórico.")
            return

        self.history_window = HistoryWindow(self)
        self.history_window.show()


    def abrir_menu_administracao(self):
        self.admin_window = AdminWindow(self)
        self.admin_window.show()


# =============== CLASSES DE APOIO (MANTIDAS) ===============
class LoginWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setWindowTitle("🔐 Login")
        self.setFixedSize(QSize(400, 250))

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("Entre ou crie uma nova conta:")
        self.label.setStyleSheet("font-size: 14px; margin-bottom: 10px;")
        self.layout.addWidget(self.label)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")
        self.layout.addWidget(self.email_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Senha")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.layout.addWidget(self.password_input)

        botoes_layout = QHBoxLayout()
        
        self.entrar_button = QPushButton("Entrar")
        self.entrar_button.clicked.connect(self.entrar)
        botoes_layout.addWidget(self.entrar_button)

        self.criar_button = QPushButton("Criar Conta")
        self.criar_button.clicked.connect(self.criar_conta)
        botoes_layout.addWidget(self.criar_button)
        
        self.layout.addLayout(botoes_layout)

    def entrar(self):
        email = self.email_input.text().strip()
        senha = self.password_input.text().strip()
        
        if not email or not senha:
            QMessageBox.warning(self, "Dados inválidos", "Informe email e senha.")
            return
        
        usuario = autenticar_usuario(email, senha)

        if usuario:
         self.main_window.logar_usuario(email)
         QMessageBox.information(self, "Login", "Login realizado com sucesso!")
         self.close()
        else:
         QMessageBox.warning(self, "Login inválido", "Email ou senha incorretos.")
        
    def criar_conta(self):
        email = self.email_input.text().strip()
        senha = self.password_input.text().strip()

        if not email or not senha:
            QMessageBox.warning(self, "Dados inválidos", "Informe email e senha.")
            return

        if "@" not in email or "." not in email:
            QMessageBox.warning(self, "Email inválido", "Informe um email válido.")
            return

        usuario = buscar_usuario(email)

        if usuario:
            QMessageBox.warning(
                 self,
                "Conta existente",
                "Já existe uma conta com esse email."
            )
            return

        criar_usuario(email, senha)

        self.main_window.logar_usuario(email)

        QMessageBox.information(
             self,
             "Conta criada",
             "Conta criada com sucesso!"
        )

        self.close()
    

class HistoryWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setWindowTitle("📊 Histórico de Compras")
        self.setFixedSize(QSize(850, 500))

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel(f"Histórico de: {main_window.user_email}")
        self.label.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.layout.addWidget(self.label)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Data", "Produto", "Preço", "Qtd", "Subtotal", "Cupom"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.layout.addWidget(self.table)

        self.atualizar_historico()

    def atualizar_historico(self):
        self.table.setRowCount(0)

        usuario = buscar_usuario(self.main_window.user_email)

        if not usuario:
            return

        usuario_id = usuario[0]

        historico = buscar_historico(usuario_id)

        for compra in historico:

            data = compra[0].strftime("%d/%m/%Y %H:%M:%S")
            produto = compra[1]
            preco = float(compra[2])
            quantidade = compra[3]
            cupom = compra[4] if compra[4] else "-"

            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(data))
            self.table.setItem(row, 1, QTableWidgetItem(produto))
            self.table.setItem(row, 2, QTableWidgetItem(f"R$ {preco:.2f}"))
            self.table.setItem(row, 3, QTableWidgetItem(str(quantidade)))
            self.table.setItem(row, 4, QTableWidgetItem(f"R$ {preco * quantidade:.2f}"))
            self.table.setItem(row, 5, QTableWidgetItem(cupom))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())