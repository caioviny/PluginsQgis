# -*- coding: utf-8 -*-
"""
Interface Premium para o plugin Organizador de Lotes
Estrutura moderna com janela flutuante - Versão Compacta
Tema: Embasa
"""

from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
    QPushButton, QLineEdit, QFrame, QGraphicsDropShadowEffect, QSizePolicy
)
from qgis.PyQt.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty
from qgis.PyQt.QtGui import QColor, QFont, QPainter, QPainterPath, QLinearGradient, QPixmap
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
    def __init__(self, text, primary=False, parent=None):
        super().__init__(text, parent)
        self.primary = primary
        self.setMouseTracking(True)
        self._hover = False
        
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
        path.addRoundedRect(rect.x(), rect.y(), rect.width(), rect.height(), 6, 6)
        
        if self.primary:
            gradient = QLinearGradient(0, 0, 0, rect.height())
            if self.isDown():
                gradient.setColorAt(0, QColor("#002d5c"))
                gradient.setColorAt(1, QColor("#003d7a"))
            elif self._hover:
                gradient.setColorAt(0, QColor("#0056a8"))
                gradient.setColorAt(1, QColor("#4fa3d1"))
            else:
                gradient.setColorAt(0, QColor("#003d7a"))
                gradient.setColorAt(1, QColor("#4fa3d1"))
            painter.fillPath(path, gradient)
        else:
            if self.isDown():
                painter.fillPath(path, QColor("#dee2e6"))
            elif self._hover:
                painter.fillPath(path, QColor("#e9ecef"))
            else:
                painter.fillPath(path, QColor("#f8f9fa"))
        
        # Texto
        painter.setPen(QColor("white") if self.primary else QColor("#495057"))
        font = QFont("Segoe UI", 9, QFont.DemiBold)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, self.text())


class CloseButton(QPushButton):
    """Botão de fechar customizado (área clicável ampliada)"""
    def __init__(self, parent=None):
        super().__init__("✕", parent)
        # Aumenta a área clicável (sem mudar o visual)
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
        center = rect.center()

        # Desenha o círculo do mesmo tamanho de antes
        radius = 13  # mantém o tamanho visual pequeno
        circle_rect = rect.adjusted(
            (rect.width() - 2*radius) // 2,
            (rect.height() - 2*radius) // 2,
            -(rect.width() - 2*radius) // 2,
            -(rect.height() - 2*radius) // 2
        )

        # Fundo circular
        if self.isDown():
            painter.setBrush(QColor("#c62828"))
        elif self._hover:
            painter.setBrush(QColor("#e53935"))
        else:
            painter.setBrush(QColor("#f5f5f5"))
        
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(circle_rect)
        
        # Desenha o "X" no centro
        painter.setPen(QColor("white") if self._hover or self.isDown() else QColor("#666666"))
        font = QFont("Arial", 10, QFont.Bold)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, "✕")



class OrganizadorDeLotesDialog2(QDialog):
    """Interface Premium do Organizador de Lotes - Versão Compacta"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Organizador de Lotes")
        self.setFixedSize(360, 440)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.setup_ui()
        self.apply_styles()
        self.load_embasa_logo()
        
    def setup_ui(self):
        """Configura a interface do usuário"""
        # Container principal com sombra
        main_container = QFrame(self)
        main_container.setObjectName("mainContainer")
        main_container.setGeometry(8, 8, 344, 424)
        
        # Sombra
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 35))
        main_container.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(main_container)
        layout.setSpacing(10)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Botão de fechar
        self.btnClose = CloseButton(main_container)
        self.btnClose.setObjectName("btnClose")
        self.btnClose.move(main_container.width() - 36, 8)
        self.btnClose.clicked.connect(self.close)
        self.btnClose.raise_()
        
        # Logo
        self.logo_label = QLabel(main_container)
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setMaximumHeight(40)
        self.logo_label.setStyleSheet("background: transparent;")
        layout.addWidget(self.logo_label)
        
        # Header com ícone
        header_layout = QHBoxLayout()
        
        icon_label = QLabel("📋")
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
        
        # Separador
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setObjectName("separator")
        layout.addWidget(separator)
        
        # Label da conexão
        conn_label = QLabel("🔌 Conexão PostgreSQL")
        conn_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        conn_label.setStyleSheet("color: #37474f; margin-top: 3px;")
        layout.addWidget(conn_label)
        
        # ComboBox de conexão
        self.cmbConexao = ModernComboBox()
        self.cmbConexao.setObjectName("cmbConexao")
        self.cmbConexao.setFont(QFont("Segoe UI", 8))
        self.cmbConexao.setMinimumHeight(32)
        layout.addWidget(self.cmbConexao)
        
        # Label ordem inicial
        ordem_label = QLabel("🔢 Nova Ordem Inicial")
        ordem_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        ordem_label.setStyleSheet("color: #37474f; margin-top: 2px;")
        layout.addWidget(ordem_label)
        
        # Input ordem
        self.lineOrdemPrimeira = QLineEdit()
        self.lineOrdemPrimeira.setObjectName("lineOrdemPrimeira")
        self.lineOrdemPrimeira.setPlaceholderText("0")
        self.lineOrdemPrimeira.setFont(QFont("Segoe UI", 8))
        self.lineOrdemPrimeira.setMinimumHeight(32)
        self.lineOrdemPrimeira.setText("0")
        self.lineOrdemPrimeira.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lineOrdemPrimeira)
        
        # Label quadra
        quadra_label = QLabel("📍 Quadra Selecionada")
        quadra_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        quadra_label.setStyleSheet("color: #37474f; margin-top: 2px;")
        layout.addWidget(quadra_label)
        
        # Input quadra
        self.lineInsQuadra = QLineEdit()
        self.lineInsQuadra.setObjectName("lineInsQuadra")
        self.lineInsQuadra.setPlaceholderText("Nenhuma quadra selecionada")
        self.lineInsQuadra.setFont(QFont("Segoe UI", 8))
        self.lineInsQuadra.setMinimumHeight(32)
        self.lineInsQuadra.setReadOnly(True)
        self.lineInsQuadra.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lineInsQuadra)
        
        layout.addSpacing(3)
        
        # Botão selecionar quadra (destaque)
        self.btnSelecionarQuadra = ModernButton("🗺️ Selecionar Quadra no Mapa", primary=True)
        self.btnSelecionarQuadra.setObjectName("btnSelecionarQuadra")
        self.btnSelecionarQuadra.setCursor(Qt.PointingHandCursor)
        self.btnSelecionarQuadra.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        self.btnSelecionarQuadra.setFixedHeight(36)
        layout.addWidget(self.btnSelecionarQuadra)
        
        layout.addStretch()
        
        # Botões de ação
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)
        
        self.btnExcluirNovaOrdem = ModernButton("↩️ Restaurar Original")
        self.btnExcluirNovaOrdem.setObjectName("btnExcluirNovaOrdem")
        self.btnExcluirNovaOrdem.setCursor(Qt.PointingHandCursor)
        self.btnExcluirNovaOrdem.setFixedHeight(34)
        
        self.btnExecutar = ModernButton("✅ Organizar Lotes", primary=True)
        self.btnExecutar.setObjectName("btnExecutar")
        self.btnExecutar.setCursor(Qt.PointingHandCursor)
        self.btnExecutar.setFixedHeight(34)
        
        buttons_layout.addWidget(self.btnExcluirNovaOrdem)
        buttons_layout.addWidget(self.btnExecutar)
        
        layout.addLayout(buttons_layout)
    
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
                background-color: #eceff1;
                max-height: 1px;
                border: none;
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
                color: #adb5bd;
            }
        """)
    
    def load_embasa_logo(self):
        """Carrega logo"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            image_path = os.path.join(current_dir, "logo.png")
            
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