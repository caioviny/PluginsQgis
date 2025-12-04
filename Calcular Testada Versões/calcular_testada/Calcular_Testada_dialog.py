"""
Dialog UI Moderna para Calcular Testada - Versão Compacta
Interface criada com PyQt5 para QGIS
"""
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QComboBox, QPushButton, QFrame, QGraphicsDropShadowEffect,
                             QSizePolicy, QStyledItemDelegate, QListView, QApplication,
                             QScrollArea, QTextEdit, QWidget, QGroupBox)
from PyQt5.QtCore import Qt, QSize, QTimer, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QColor, QFont, QPainter, QPainterPath, QPixmap, QPen, QBrush, QLinearGradient, QPalette, QIcon
import os
import sys

class SelecionarSitLigacaoDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Situação da Ligação")
        self.setFixedSize(300, 120)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Container principal
        container = QFrame(self)
        container.setObjectName("container")
        container.setGeometry(10, 10, 280, 100)
        container.setStyleSheet("""
            QFrame#container {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #e0e0e0;
            }
        """)

        # Layout do container
        layout = QVBoxLayout(container)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        # Label
        label = QLabel("Defina a situação da ligação:")
        label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)

        # Botões
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        self.btn_potencial = ModernButton("Potencial", custom_color="#4CAF50")
        self.btn_potencial.setMinimumHeight(35)
        self.btn_potencial.clicked.connect(self.on_potencial)

        self.btn_factivel = ModernButton("Factível", custom_color="#2196F3")
        self.btn_factivel.setMinimumHeight(35)
        self.btn_factivel.clicked.connect(self.on_factivel)

        button_layout.addWidget(self.btn_potencial)
        button_layout.addWidget(self.btn_factivel)

        layout.addLayout(button_layout)

        # Sombra
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setXOffset(3)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 30))
        container.setGraphicsEffect(shadow)

    def on_potencial(self):
        self.sit_ligacao = "Potencial"
        self.accept()

    def on_factivel(self):
        self.sit_ligacao = "Factível"
        self.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_position)
            event.accept()

class ModernComboBox(QComboBox):
    """ComboBox customizado com estilo moderno"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(35)
        self.setMaxVisibleItems(6)
        self.setFont(QFont("Segoe UI", 8))
        view = QListView(self)
        view.setFont(QFont("Segoe UI", 8))
        self.setView(view)
        self.setStyleSheet("""
            QComboBox {
                background-color: #f8f9fa;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                padding: 6px 10px;
                padding-right: 28px;
                color: #000000;
                font-size: 8pt;
                font-family: "Segoe UI";
            }
            QComboBox:hover { background-color: #ffffff; border: 2px solid #2196f3; }
            QComboBox:focus { border: 2px solid #2196f3; }
            QComboBox::drop-down { border: none; width: 28px; }
            QComboBox::down-arrow {
                image: none; width: 0; height: 0;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #78909c;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                padding: 4px;
                color: #000000;
                font-size: 8pt;
                outline: none;
            }
            QComboBox QAbstractItemView::item { min-height: 26px; padding-left: 8px; }
            QComboBox QAbstractItemView::item:hover { background-color: #e3f2fd; color: #1976d2; }
            QComboBox QAbstractItemView::item:selected { background-color: #2196f3; color: white; }
        """)

class ModernButton(QPushButton):
    """Botão customizado com efeitos"""
    def __init__(self, text, primary=False, custom_color=None, parent=None):
        super().__init__(text, parent)
        self.primary = primary
        self.custom_color = custom_color
        self.setMouseTracking(True)
        self._hover = False
        self.setFont(QFont("Segoe UI", 8, QFont.DemiBold))

    def enterEvent(self, event):
        self._hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hover = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()
        path = QPainterPath()
        path.addRoundedRect(rect.x(), rect.y(), rect.width(), rect.height(), 8, 8)
        if self.custom_color:
            base_color = QColor(self.custom_color)
            if self.isDown():
                painter.fillPath(path, base_color.darker(130))
            elif self._hover:
                painter.fillPath(path, base_color.darker(110))
            else:
                painter.fillPath(path, base_color)
            painter.setPen(QColor(255, 255, 255))
        elif self.primary:
            if self.isDown():
                painter.fillPath(path, QColor("#0056b3"))
            elif self._hover:
                painter.fillPath(path, QColor("#0066cc"))
            else:
                painter.fillPath(path, QColor("#0073e6"))
            painter.setPen(QColor(255, 255, 255))
        else:
            if self.isDown():
                painter.fillPath(path, QColor(222, 226, 230))
            elif self._hover:
                painter.fillPath(path, QColor(233, 236, 239))
            else:
                painter.fillPath(path, QColor(200, 200, 200))
            painter.setPen(QColor(73, 80, 87))
        font = QFont("Segoe UI", 8, QFont.DemiBold)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, self.text())

class CalcularTestadaDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setupUi()
        self.carregar_conexoes()

    def setupUi(self):
        """Configura a interface moderna"""
        # Obtém o tamanho da tela
        screen = QApplication.desktop().screenGeometry()
        screen_width = screen.width()
        screen_height = screen.height()
        # Define o tamanho do dialog como porcentagem da tela (REDUZIDO)
        dialog_width = int(screen_width * 0.18)
        dialog_height = int(screen_height * 0.48)  # Reduzido de 0.55 para 0.48
        # Define tamanhos mínimos e máximos (REDUZIDO)
        dialog_width = max(360, min(dialog_width, 500))
        dialog_height = max(420, min(dialog_height, 650))
        # Configurações do dialog principal (sem borda)
        self.setFixedSize(dialog_width, dialog_height)
        self.setWindowTitle("Calcular Testada - UMC GEO")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        # Calcula tamanhos proporcionais
        btn_selecionar_height = int(dialog_height * 0.08)
        btn_actions_height = int(dialog_height * 0.07)
        btn_tipo_lote_height = int(dialog_height * 0.06)  # Botões de tipo de lote
        combo_height = int(dialog_height * 0.06)
        # Container principal com bordas arredondadas
        main_container = QFrame(self)
        main_container.setObjectName("mainContainer")
        main_container.setGeometry(10, 10, dialog_width - 20, dialog_height - 20)
        # Adiciona sombra ao container
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(3)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 40))
        main_container.setGraphicsEffect(shadow)
        # Layout do container
        main_layout = QVBoxLayout(main_container)
        main_layout.setSpacing(6)  # Reduzido de 8 para 6
        main_layout.setContentsMargins(18, 18, 18, 18)  # Reduzido de 20 para 18
        # Logo
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setMaximumHeight(25)  # Reduzido de 30 para 25
        self.logo_label.setStyleSheet("background: transparent;")
        main_layout.addWidget(self.logo_label)
        self.load_logo()
        # Header - Título
        header_layout = QVBoxLayout()
        header_layout.setSpacing(2)
        title_label = QLabel("Calcular Testada")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Segoe UI", 11, QFont.Bold))  # Reduzido de 12 para 11
        header_layout.addWidget(title_label)
        subtitle_label = QLabel("Configure e selecione a quadra desejada")
        subtitle_label.setObjectName("subtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setFont(QFont("Segoe UI", 7))
        header_layout.addWidget(subtitle_label)
        main_layout.addLayout(header_layout)
        # Linha separadora
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setObjectName("separator")
        main_layout.addWidget(separator)
        
        # Label para os botões de tipo de lote
        tipo_lote_label = QLabel("Definir Tipo de Lote")
        tipo_lote_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        tipo_lote_label.setStyleSheet("color: #37474f; margin-top: 4px;")
        main_layout.addWidget(tipo_lote_label)
        
        # Botões para definir lotes clandestinos, transversais e terrenos
        self.btnDefinirClandestinos = ModernButton("🏠 Clandestinos", custom_color="#9333EA")
        self.btnDefinirClandestinos.setMinimumHeight(btn_tipo_lote_height)
        
        self.btnDefinirTransversais = ModernButton("↔️ Transversais", custom_color="#FBBf70")
        self.btnDefinirTransversais.setMinimumHeight(btn_tipo_lote_height)
        
        self.btnDefinirTerrenos = ModernButton("📍 Terrenos", custom_color="#10B981")
        self.btnDefinirTerrenos.setMinimumHeight(btn_tipo_lote_height)
        
        # Layout para os botões de definição de lotes (3 botões em linha)
        botoes_lotes_layout = QHBoxLayout()
        botoes_lotes_layout.setSpacing(6)
        botoes_lotes_layout.addWidget(self.btnDefinirClandestinos)
        botoes_lotes_layout.addWidget(self.btnDefinirTransversais)
        botoes_lotes_layout.addWidget(self.btnDefinirTerrenos)
        main_layout.addLayout(botoes_lotes_layout)
        
        main_layout.addSpacing(3)  # Reduzido de 4 para 3
        
        # Label Conexão
        conn_label = QLabel("Conexão com Banco de Dados")
        conn_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        conn_label.setStyleSheet("color: #37474f; margin-top: 4px;")
        main_layout.addWidget(conn_label)
        # ComboBox Conexão
        self.comboConexao = ModernComboBox()
        self.comboConexao.setMinimumHeight(combo_height)
        main_layout.addWidget(self.comboConexao)
        main_layout.addSpacing(3)  # Reduzido de 4 para 3
        # Label Ponto Cardeal
        cardeal_label = QLabel("Ponto Cardeal de Referência")
        cardeal_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        cardeal_label.setStyleSheet("color: #37474f;")
        main_layout.addWidget(cardeal_label)
        # ComboBox Ponto Cardeal
        self.comboPontoCardeal = ModernComboBox()
        self.comboPontoCardeal.setMinimumHeight(combo_height)
        self.comboPontoCardeal.addItems([
            "Norte", "Nordeste", "Leste", "Sudeste",
            "Sul", "Sudoeste", "Oeste", "Noroeste"
        ])
        self.comboPontoCardeal.setCurrentIndex(3)
        main_layout.addWidget(self.comboPontoCardeal)
        main_layout.addSpacing(3)  # Reduzido de 4 para 3
        # Label Quadra Selecionada
        quadra_label = QLabel("Quadra Selecionada")
        quadra_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        quadra_label.setStyleSheet("color: #37474f;")
        quadra_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(quadra_label)
        # Status da seleção
        self.lblStatus = QLabel("Nenhuma quadra selecionada")
        self.lblStatus.setObjectName("lblStatus")
        self.lblStatus.setAlignment(Qt.AlignCenter)
        self.lblStatus.setFont(QFont("Segoe UI", 9))
        main_layout.addWidget(self.lblStatus)
        main_layout.addSpacing(3)  # Reduzido de 4 para 3
        # Botão Selecionar Quadra
        self.btnSelecionar = ModernButton("Selecionar Quadra no Mapa", custom_color="#4CAF50")
        self.btnSelecionar.setMinimumHeight(btn_selecionar_height)
        self.btnSelecionar.setMaximumHeight(btn_selecionar_height)
        self.btnSelecionar.setCursor(Qt.PointingHandCursor)
        main_layout.addWidget(self.btnSelecionar)
        # Espaçador
        main_layout.addStretch()
        # Botões de Ação
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)
        self.btnCancelar = ModernButton("Cancelar", primary=False)
        self.btnCancelar.setMinimumHeight(btn_actions_height)
        self.btnCancelar.setCursor(Qt.PointingHandCursor)
        self.btnCancelar.clicked.connect(self.reject)
        buttons_layout.addWidget(self.btnCancelar)
        self.btnExecutar = ModernButton("Executar", primary=True)
        self.btnExecutar.setMinimumHeight(btn_actions_height)
        self.btnExecutar.setCursor(Qt.PointingHandCursor)
        self.btnExecutar.setEnabled(False)
        buttons_layout.addWidget(self.btnExecutar)
        main_layout.addLayout(buttons_layout)
        main_layout.addSpacing(6)  # Reduzido de 8 para 6
        # Label de autores
        authors_label = QLabel("Desenvolvido por Lucas, Tavares e Caio")
        authors_label.setAlignment(Qt.AlignCenter)
        authors_label.setFont(QFont("Segoe UI", 6))
        authors_label.setStyleSheet("color: #000000; margin-top: 2px;")
        main_layout.addWidget(authors_label)
        # Aplica estilos
        self.apply_styles()
        # Centraliza a janela
        self.centralizar_janela()

    def abrir_dialog_sit_ligacao(self):
        dialog = SelecionarSitLigacaoDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            return dialog.sit_ligacao
        return None

    def apply_styles(self):
        """Aplica stylesheet ao dialog"""
        self.setStyleSheet("""
            QFrame#mainContainer {
                background-color: white;
                border-radius: 12px;
            }
            QLabel#title {
                color: #1414b8;
            }
            QLabel#subtitle {
                color: #5f5f5f;
            }
            QFrame#separator {
                max-height: 1px; min-height: 1px; border: none;
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(20,20,184,0),
                    stop:0.15 rgba(20,20,184,1),
                    stop:0.85 rgba(20,20,184,1),
                    stop:1 rgba(20,20,184,0)
                )
            }
            QLabel#lblStatus {
                background-color: #f0f7ff;
                border: 1px solid #bbdefb;
                border-radius: 6px;
                padding: 8px;
                color: #1976d2;
            }
        """)

    def load_logo(self):
        """Carrega logo (se existir)"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            image_path = os.path.join(current_dir, "geotecnologia_azul.png")
            if os.path.exists(image_path):
                pixmap = QPixmap(image_path)
                if not pixmap.isNull():
                    scaled_pixmap = pixmap.scaled(70, 26, Qt.KeepAspectRatio, Qt.SmoothTransformation)  # Reduzido de 80x30 para 70x26
                    self.logo_label.setPixmap(scaled_pixmap)
            else:
                self.logo_label.hide()
        except Exception as e:
            print(f"Erro ao carregar logo: {e}")
            self.logo_label.hide()

    def mousePressEvent(self, event):
        """Permite arrastar a janela"""
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        """Move a janela ao arrastar"""
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_position)
            event.accept()

    def centralizar_janela(self):
        """Centraliza a janela na tela"""
        frame_geometry = self.frameGeometry()
        screen_center = QApplication.desktop().screenGeometry().center()
        frame_geometry.moveCenter(screen_center)
        self.move(frame_geometry.topLeft())

    def carregar_conexoes(self):
        """Carrega as conexões disponíveis do PostgreSQL"""
        try:
            from qgis.core import QgsProviderRegistry
            md = QgsProviderRegistry.instance().providerMetadata('postgres')
            if md:
                conexoes = md.connections()
                if conexoes:
                    for nome_conexao in conexoes.keys():
                        self.comboConexao.addItem(nome_conexao)
                else:
                    self.comboConexao.addItem("Nenhuma conexão disponível")
            else:
                self.comboConexao.addItem("Erro ao acessar conexões")
        except Exception as e:
            self.comboConexao.addItem(f"Erro: {str(e)}")

    def atualizar_status_selecao(self, num_quadras):
        """Atualiza o label de status com o número de quadras selecionadas"""
        if num_quadras > 0:
            self.lblStatus.setText(f"Quadra {num_quadras} Selecionada")
            self.lblStatus.setStyleSheet("""
                background-color: #E8F5E9;
                border: 1px solid #81C784;
                border-radius: 6px;
                padding: 8px;
                color: #2E7D32;
                font-weight: bold;
            """)
            self.btnExecutar.setEnabled(True)
        else:
            self.lblStatus.setText("Nenhuma quadra selecionada")
            self.lblStatus.setStyleSheet("""
                background-color: #FFF3E0;
                border: 1px solid #FFB74D;
                border-radius: 6px;
                padding: 8px;
                color: #E65100;
                font-weight: bold;
            """)
            self.btnExecutar.setEnabled(False)