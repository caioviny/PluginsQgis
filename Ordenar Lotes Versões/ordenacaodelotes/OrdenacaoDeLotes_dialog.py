# -*- coding: utf-8 -*-
"""
OrganizadorDeLotes

Desenvolvido pelo Setor de Desenvolvimento pertencente à Geotecnologia na UMC.
Autores:
    - Caio Tavares
    - Lucas Bispo
    - Caio Victor
"""
from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QLineEdit, QFrame, QGraphicsDropShadowEffect, QSizePolicy
)
from qgis.PyQt.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, QTimer
from qgis.PyQt.QtGui import QColor, QFont, QPainter, QPainterPath, QLinearGradient, QPixmap, QPalette
from qgis.core import QgsProject  # Import necessário para acessar as camadas do projeto
import os

class ModernComboBox(QComboBox):
    """ComboBox customizado com animação"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._border_color = QColor("#e0e0e0")

    def get_border_color(self):
        return self._border_color

    def set_border_color(self, color):
        self._border_color = color
        self.update()

    border_color = pyqtProperty(QColor, get_border_color, set_border_color)

    def enterEvent(self, event):
        self.animate_border(QColor("#4fa3d1"))
        super().enterEvent(event)

    def leaveEvent(self, event):
        if not self.hasFocus():
            self.animate_border(QColor("#e0e0e0"))
        super().leaveEvent(event)

    def animate_border(self, color):
        anim = QPropertyAnimation(self, b"border_color")
        anim.setDuration(200)
        anim.setStartValue(self._border_color)
        anim.setEndValue(color)
        anim.setEasingCurve(QEasingCurve.InOutQuad)
        anim.start()

class ModernButton(QPushButton):
    """Botão customizado com efeitos"""
    def __init__(self, text, primary=False, restore=False, parent=None):
        super().__init__(text, parent)
        self.primary = primary
        self.restore = restore
        self.setMouseTracking(True)
        self._hover = False
        self._enabled = True

    def setEnabled(self, enabled):
        super().setEnabled(enabled)
        self._enabled = enabled
        self.update()

    def enterEvent(self, event):
        if self.isEnabled():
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
        path.addRoundedRect(rect.x(), rect.y(), rect.width(), rect.height(), 6, 6)

        if not self._enabled:
            painter.fillPath(path, QColor("#e0e0e0"))
            painter.setPen(QColor("#a0a0a0"))
        elif self.primary:
            if self.isDown():
                painter.fillPath(path, QColor("#0056b3"))
            elif self._hover:
                painter.fillPath(path, QColor("#0066cc"))
            else:
                painter.fillPath(path, QColor("#0073e6"))
            painter.setPen(QColor("white"))
        elif self.restore:
            if self.isDown():
                painter.fillPath(path, QColor("#8b5a2b"))
            elif self._hover:
                painter.fillPath(path, QColor("#a0522d"))
            else:
                painter.fillPath(path, QColor("#cd853f"))
            painter.setPen(QColor("white"))
        else:
            if self.isDown():
                painter.fillPath(path, QColor("#5a6268"))
            elif self._hover:
                painter.fillPath(path, QColor("#6c757d"))
            else:
                painter.fillPath(path, QColor("#7a8288"))
            painter.setPen(QColor("white"))

        font = QFont("Segoe UI", 9, QFont.DemiBold)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, self.text())

class CloseButton(QPushButton):
    """Botão de fechar customizado (área clicável ampliada)"""
    def __init__(self, parent=None):
        super().__init__("✕", parent)
        self.setFixedSize(40, 40)
        self.setCursor(Qt.PointingHandCursor)
        self._hover = False
        self.setMouseTracking(True)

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
        radius = 13
        circle_rect = rect.adjusted(
            (rect.width() - 2*radius) // 2,
            (rect.height() - 2*radius) // 2,
            -(rect.width() - 2*radius) // 2,
            -(rect.height() - 2*radius) // 2
        )
        if self.isDown():
            painter.setBrush(QColor("#c62828"))
        elif self._hover:
            painter.setBrush(QColor("#e53935"))
        else:
            painter.setBrush(QColor("#f5f5f5"))

        painter.setPen(Qt.NoPen)
        painter.drawEllipse(circle_rect)

        painter.setPen(QColor("white") if self._hover or self.isDown() else QColor("#666666"))
        font = QFont("Arial", 10, QFont.Bold)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, "✕")

class OrganizadorDeLotesDialog(QDialog):
    """Interface Premium do Organizador de Lotes - Versão Compacta"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Organizador de Lotes")
        self.setFixedSize(360, 380)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.setup_ui()
        self.apply_styles()
        self.load_embasa_logo()

        # Conectar o slot para atualizar o estado dos botões
        self.lineInsQuadra.textChanged.connect(self.atualizar_estado_botoes)

    def limpar_quadra_selecionada(self):
        """Limpa a quadra selecionada ao clicar em Cancelar"""
        self.lineInsQuadra.clear()
        self.lineInsQuadra.setPlaceholderText("Nenhuma quadra")

        # Remove a seleção da quadra no mapa
        quadra_layer = None
        for layer in QgsProject.instance().mapLayers().values():
            if layer.name() == "Quadra":
                quadra_layer = layer
                break

        if quadra_layer:
            quadra_layer.removeSelection()

    def closeEvent(self, event):
        """Remove a seleção da quadra ao fechar o diálogo"""
        quadra_layer = None
        for layer in QgsProject.instance().mapLayers().values():
            if layer.name() == "Quadra":
                quadra_layer = layer
                break

        if quadra_layer:
            quadra_layer.removeSelection()

        event.accept()

    def setup_ui(self):
        """Configura a interface do usuário"""
        main_container = QFrame(self)
        main_container.setObjectName("mainContainer")
        main_container.setGeometry(8, 8, 344, 364)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 35))
        main_container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(main_container)
        layout.setSpacing(8)
        layout.setContentsMargins(16, 16, 16, 16)

        self.logo_label = QLabel(main_container)
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setMaximumHeight(35)
        self.logo_label.setStyleSheet("background: transparent;")
        layout.addWidget(self.logo_label)

        header_layout = QHBoxLayout()
        icon_label = QLabel("")
        icon_label.setStyleSheet("font-size: 18px;")

        title_container = QVBoxLayout()
        title_container.setSpacing(1)

        title = QLabel("Organizador de Lotes")
        title.setObjectName("title")
        title.setFont(QFont("Segoe UI", 10, QFont.Bold))

        subtitle = QLabel("Gerenciamento de ordem de lotes")
        subtitle.setObjectName("subtitle")
        subtitle.setFont(QFont("Segoe UI", 7))

        title_container.addWidget(title)
        title_container.addWidget(subtitle)

        header_layout.addWidget(icon_label)
        header_layout.addLayout(title_container)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setObjectName("separator")
        layout.addWidget(separator)

        conn_label = QLabel("Conexão")
        conn_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        conn_label.setStyleSheet("color: #37474f; margin-top: 2px;")
        layout.addWidget(conn_label)

        self.cmbConexao = ModernComboBox()
        self.cmbConexao.setObjectName("cmbConexao")
        self.cmbConexao.setFont(QFont("Segoe UI", 8))
        self.cmbConexao.setMinimumHeight(32)
        layout.addWidget(self.cmbConexao)

        quadra_layout = QHBoxLayout()
        quadra_layout.setSpacing(8)

        self.btnSelecionarQuadra = ModernButton("Selecionar Quadra", primary=True)
        self.btnSelecionarQuadra.setObjectName("btnSelecionarQuadra")
        self.btnSelecionarQuadra.setCursor(Qt.PointingHandCursor)
        self.btnSelecionarQuadra.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        self.btnSelecionarQuadra.setFixedHeight(34)
        self.btnSelecionarQuadra.setFixedWidth(150)

        self.lineInsQuadra = QLineEdit()
        self.lineInsQuadra.setObjectName("lineInsQuadra")
        self.lineInsQuadra.setPlaceholderText("Nenhuma quadra")
        self.lineInsQuadra.setFont(QFont("Segoe UI", 8))
        self.lineInsQuadra.setMinimumHeight(34)
        self.lineInsQuadra.setReadOnly(True)
        self.lineInsQuadra.setAlignment(Qt.AlignCenter)

        quadra_layout.addWidget(self.btnSelecionarQuadra)
        quadra_layout.addWidget(self.lineInsQuadra)

        layout.addLayout(quadra_layout)

        ordem_label = QLabel("Nova Ordem Inicial")
        ordem_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        ordem_label.setStyleSheet("color: #37474f; margin-top: 2px;")
        layout.addWidget(ordem_label)

        ordem_layout = QHBoxLayout()
        ordem_layout.setSpacing(8)

        self.lineOrdemPrimeira = QLineEdit()
        self.lineOrdemPrimeira.setObjectName("lineOrdemPrimeira")
        self.lineOrdemPrimeira.setPlaceholderText("0")
        self.lineOrdemPrimeira.setFont(QFont("Segoe UI", 8))
        self.lineOrdemPrimeira.setMinimumHeight(34)
        self.lineOrdemPrimeira.setText("0")
        self.lineOrdemPrimeira.setAlignment(Qt.AlignCenter)
        self.lineOrdemPrimeira.setFixedWidth(100)

        self.btnExecutar = ModernButton("Organizar Lotes", primary=True)
        self.btnExecutar.setObjectName("btnExecutar")
        self.btnExecutar.setCursor(Qt.PointingHandCursor)
        self.btnExecutar.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        self.btnExecutar.setFixedHeight(34)
        self.btnExecutar.setEnabled(False)

        ordem_layout.addWidget(self.lineOrdemPrimeira)
        ordem_layout.addWidget(self.btnExecutar)

        layout.addLayout(ordem_layout)

        layout.addSpacing(5)
        layout.addStretch()

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)

        self.btnCancelar = ModernButton("Cancelar", primary=False)
        self.btnCancelar.setObjectName("btnCancelar")
        self.btnCancelar.setCursor(Qt.PointingHandCursor)
        self.btnCancelar.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        self.btnCancelar.setFixedHeight(34)
        self.btnCancelar.setFixedWidth(120)
        self.btnCancelar.clicked.connect(self.limpar_quadra_selecionada)
        self.btnCancelar.clicked.connect(self.close)

        self.btnExcluirNovaOrdem = ModernButton("Restaurar Ordem Original", primary=False, restore=True)
        self.btnExcluirNovaOrdem.setObjectName("btnExcluirNovaOrdem")
        self.btnExcluirNovaOrdem.setCursor(Qt.PointingHandCursor)
        self.btnExcluirNovaOrdem.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        self.btnExcluirNovaOrdem.setFixedHeight(34)
        self.btnExcluirNovaOrdem.setFixedWidth(182)
        self.btnExcluirNovaOrdem.setEnabled(False)

        buttons_layout.addWidget(self.btnCancelar)
        buttons_layout.addWidget(self.btnExcluirNovaOrdem)

        layout.addLayout(buttons_layout)

        authors_label = QLabel("Desenvolvido por Geotecnologia")
        authors_label.setAlignment(Qt.AlignCenter)
        authors_label.setFont(QFont("Segoe UI", 7))
        authors_label.setStyleSheet("color: #000000; margin-top: 6px;")
        layout.addWidget(authors_label)

    def atualizar_estado_botoes(self):
        """Atualiza o estado dos botões com base na seleção da quadra"""
        quadra_selecionada = self.lineInsQuadra.text().strip()
        estado = bool(quadra_selecionada and quadra_selecionada != "Nenhuma quadra" and quadra_selecionada.isdigit())
        self.btnExecutar.setEnabled(estado)
        self.btnExcluirNovaOrdem.setEnabled(estado)

    def apply_styles(self):
        """Aplica estilos CSS"""
        self.setStyleSheet("""
            QFrame#mainContainer {
                background-color: white;
                border-radius: 12px;
            }
            QLabel#title {
                color: #003d7a;
            }
            QLabel#subtitle {
                color: #78909c;
            }
            QFrame#separator {
                max-height: 1px;
                min-height: 1px;
                border: none;
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(20,20,184,0),
                    stop:0.15 rgba(20,20,184,1),
                    stop:0.85 rgba(20,20,184,1),
                    stop:1 rgba(20,20,184,0)
                );
            }
            QComboBox#cmbConexao {
                background-color: #f5f7fa;
                border: 2px solid #e0e0e0;
                border-radius: 7px;
                padding: 8px 12px;
                color: #37474f;
            }
            QComboBox#cmbConexao:focus {
                border: 2px solid #4fa3d1;
                background-color: white;
            }
            QComboBox#cmbConexao::drop-down {
                border: none;
                width: 24px;
            }
            QComboBox#cmbConexao::down-arrow {
                image: none;
                border-left: 3px solid transparent;
                border-right: 3px solid transparent;
                border-top: 5px solid #78909c;
                margin-right: 6px;
            }
            QComboBox#cmbConexao QAbstractItemView {
                background-color: white;
                border: 2px solid #e0e0e0;
                border-radius: 7px;
                selection-background-color: #e3f2fd;
                selection-color: #003d7a;
                padding: 3px;
                outline: none;
            }
            QComboBox#cmbConexao QAbstractItemView::item {
                padding: 6px 12px;
                border-radius: 4px;
            }
            QComboBox#cmbConexao QAbstractItemView::item:hover {
                background-color: #f0f7ff;
            }
            QLineEdit#lineOrdemPrimeira, QLineEdit#lineInsQuadra {
                background-color: #f5f7fa;
                border: 2px solid #e0e0e0;
                border-radius: 7px;
                padding: 8px 12px;
                color: #37474f;
            }
            QLineEdit#lineOrdemPrimeira:focus {
                border: 2px solid #4fa3d1;
                background-color: white;
            }
            QLineEdit#lineInsQuadra:read-only {
                background-color: #f8f9fa;
                border: 2px solid #dee2e6;
                color: #000000;
            }
        """)

    def load_embasa_logo(self):
        """Carrega logo"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            image_path = os.path.join(current_dir, "geotecnologia_azul.png")
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(80, 35, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.logo_label.setPixmap(scaled_pixmap)
        except Exception as e:
            print(f"Erro ao carregar logo: {e}")

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_position)
            event.accept()
