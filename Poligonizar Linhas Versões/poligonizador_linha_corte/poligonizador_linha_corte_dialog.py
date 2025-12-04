"""
Diálogo do Poligonizador de Linha de Corte - VERSÃO COMPLETA
Inclui: PoligonizadorDialog, ReportDialog e funções de relatório
"""
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QComboBox, QPushButton, QFrame, QGraphicsDropShadowEffect,
                             QSizePolicy, QStyledItemDelegate, QListView, QApplication,
                             QScrollArea, QTextEdit, QWidget)
from PyQt5.QtCore import Qt, QSize, QTimer, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import (QColor, QFont, QPainter, QPainterPath, QPixmap, QPen, 
                         QBrush, QLinearGradient, QPalette, QIcon)
import os
import sys


# ==================== COMBOBOX MODERNO ====================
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

    def showPopup(self):
        super().showPopup()
        popup = self.view()
        if popup:
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(15)
            shadow.setXOffset(0)
            shadow.setYOffset(0)
            shadow.setColor(QColor(0, 0, 0, 100))
            popup.setGraphicsEffect(shadow)


# ==================== BOTÃO MODERNO ====================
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
            painter.setPen(QColor(0, 0, 0))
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


# ==================== DIÁLOGO DE RELATÓRIO ====================

class ReportDialog(QDialog):
    """Diálogo moderno e responsivo para exibição de relatórios"""
    def __init__(self, titulo, mensagem, tipo="info", detalhes=None, parent=None):
        """
        Args:
            titulo (str): Título do relatório
            mensagem (str): Mensagem principal
            tipo (str): Tipo do relatório ('success', 'warning', 'error', 'info', 'partial')
            detalhes (dict): Dicionário com detalhes estruturados (opcional)
            parent: Widget pai
        """
        super().__init__(parent)
        self.tipo = tipo
        self.detalhes = detalhes
        self.setWindowTitle("Poligonizador de Linha de Corte")
        
        # 🎯 Remove a barra de título e define como modal
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)
        
        # 🔧 Calcula tamanhos responsivos baseado na tela
        self._calcular_tamanhos_responsivos()
        self._setup_ui(titulo, mensagem)
        self._aplicar_estilo()
        self._adicionar_sombra()
        self._animar_entrada()

    def _calcular_tamanhos_responsivos(self):
        """Calcula todos os tamanhos baseados em porcentagens da tela"""
        # Obtém o tamanho da tela
        screen = QApplication.desktop().screenGeometry()
        screen_width = screen.width()
        screen_height = screen.height()
        
        # 📐 Dialog principal (25% largura, 40% altura)
        dialog_width = int(screen_width * 0.25)
        dialog_height = int(screen_height * 0.40)
        
        # Define limites mínimos e máximos
        self.dialog_width = max(500, min(dialog_width, 600))
        self.dialog_height = max(500, min(dialog_height, 500))
        
        self.setMinimumSize(self.dialog_width, self.dialog_height)
        self.setMaximumSize(self.dialog_width, self.dialog_height)
        
        # 📐 Border radius principal (proporcional à largura)
        self.border_radius = int(self.dialog_width * 0.025)  # 2.5% da largura
        
        # 📐 Tamanhos proporcionais dos componentes
        self.icone_size = int(self.dialog_height * 0.08)  # 8% da altura
        self.header_padding = int(self.dialog_width * 0.04)  # 4% da largura
        self.content_padding = int(self.dialog_width * 0.04)  # 4% da largura
        self.section_padding = int(self.dialog_width * 0.03)  # 3% da largura
        self.item_padding = int(self.dialog_width * 0.025)  # 2.5% da largura
        
        # Fontes proporcionais
        base_font_size = int(self.dialog_height * 0.03)  # 3% da altura
        self.font_titulo = max(14, min(base_font_size, 18))
        self.font_mensagem = max(12, min(int(base_font_size * 0.75), 15))
        self.font_secao = max(12, min(int(base_font_size * 0.85), 14))
        self.font_item = max(10, min(int(base_font_size * 0.7), 12))
        self.font_stat_valor = max(16, min(int(base_font_size * 1.2), 20))
        self.font_stat_titulo = max(9, min(int(base_font_size * 0.6), 11))
        
        # Botão footer
        self.btn_width = int(self.dialog_width * 0.25)  # 25% da largura
        self.btn_height = int(self.dialog_height * 0.08)  # 8% da altura
        
        # Spacing
        self.spacing_sections = int(self.dialog_height * 0.025)  # 2.5% da altura
        self.spacing_items = int(self.dialog_height * 0.015)  # 1.5% da altura

    def _setup_ui(self, titulo, mensagem):
        """Configura a interface do diálogo"""
        
        # Container principal com bordas arredondadas
        self.container_principal = QFrame()
        self.container_principal.setObjectName("containerPrincipal")
        
        layout_principal = QVBoxLayout(self.container_principal)
        layout_principal.setSpacing(0)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        
        # Header responsivo (agora pode ser usado para arrastar)
        header = self._criar_header(titulo)
        layout_principal.addWidget(header)
        
        # Conteúdo
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        conteudo_widget = QWidget()
        conteudo_layout = QVBoxLayout(conteudo_widget)
        conteudo_layout.setContentsMargins(
            self.content_padding, 
            self.content_padding, 
            self.content_padding, 
            self.content_padding
        )
        conteudo_layout.setSpacing(self.spacing_sections)
        
        # Mensagem principal
        msg_label = QLabel(mensagem)
        msg_label.setWordWrap(True)
        msg_label.setObjectName("mensagemPrincipal")
        conteudo_layout.addWidget(msg_label)
        
        # Detalhes estruturados
        if self.detalhes:
            detalhes_widget = self._criar_detalhes_widget()
            conteudo_layout.addWidget(detalhes_widget)
        
        conteudo_layout.addStretch()
        scroll.setWidget(conteudo_widget)
        layout_principal.addWidget(scroll, 1)
        
        # Footer responsivo
        footer = self._criar_footer()
        layout_principal.addWidget(footer)
        
        # Layout externo para o container
        layout_externo = QVBoxLayout()
        layout_externo.setContentsMargins(0, 0, 0, 0)
        layout_externo.addWidget(self.container_principal)
        
        self.setLayout(layout_externo)

    def _criar_header(self, titulo):
        """Cria o header colorido e responsivo do diálogo"""
        self.header_widget = QFrame()
        self.header_widget.setObjectName("headerFrame")
        header_layout = QHBoxLayout(self.header_widget)
        header_layout.setContentsMargins(
            self.header_padding,
            self.header_padding,
            self.header_padding,
            self.header_padding
        )
        header_layout.setSpacing(int(self.header_padding * 0.6))
        
        # Ícone responsivo
        icone_label = QLabel()
        icone_label.setFixedSize(self.icone_size, self.icone_size)
        icone_label.setScaledContents(True)
        icone_label.setPixmap(self._get_icone_pixmap())
        header_layout.addWidget(icone_label)
        
        # Título
        titulo_label = QLabel(titulo)
        titulo_label.setObjectName("tituloLabel")
        titulo_label.setWordWrap(True)
        header_layout.addWidget(titulo_label, 1)
        
        return self.header_widget

    def _criar_detalhes_widget(self):
        """Cria widget com detalhes estruturados"""
        container = QFrame()
        container.setObjectName("detalhesContainer")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(self.spacing_sections)
        
        # Processadas
        if self.detalhes.get('processadas'):
            processadas_frame = self._criar_secao_processadas()
            layout.addWidget(processadas_frame)
        
        # Ignoradas
        if self.detalhes.get('ignoradas'):
            ignoradas_frame = self._criar_secao_ignoradas()
            layout.addWidget(ignoradas_frame)
        
        # Resumo
        resumo_frame = self._criar_secao_resumo()
        layout.addWidget(resumo_frame)
        
        return container

    def _criar_secao_processadas(self):
        """Cria seção responsiva de quadras/lotes processados"""
        frame = QFrame()
        frame.setObjectName("secaoProcessadas")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(
            self.section_padding,
            self.section_padding,
            self.section_padding,
            self.section_padding
        )
        layout.setSpacing(self.spacing_items)
        
        # Título da seção
        titulo = QLabel(f"✅ {len(self.detalhes['processadas'])} Processada(s)")
        titulo.setObjectName("tituloSecao")
        layout.addWidget(titulo)
        
        # Lista de itens (máximo 3 visíveis)
        max_items = 3
        for item in self.detalhes['processadas'][:max_items]:
            item_widget = self._criar_item_processado(item)
            layout.addWidget(item_widget)
        
        # Indicador se houver mais itens
        if len(self.detalhes['processadas']) > max_items:
            mais_label = QLabel(f"... e mais {len(self.detalhes['processadas']) - max_items} item(ns)")
            mais_label.setObjectName("maisLabel")
            layout.addWidget(mais_label)
        
        return frame

    def _criar_secao_ignoradas(self):
        """Cria seção responsiva de quadras/lotes ignorados"""
        frame = QFrame()
        frame.setObjectName("secaoIgnoradas")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(
            self.section_padding,
            self.section_padding,
            self.section_padding,
            self.section_padding
        )
        layout.setSpacing(self.spacing_items)
        
        # Título da seção
        titulo = QLabel(f"❌ {len(self.detalhes['ignoradas'])} Ignorada(s)")
        titulo.setObjectName("tituloSecao")
        layout.addWidget(titulo)
        
        # Lista de itens (máximo 3 visíveis)
        max_items = 3
        for item in self.detalhes['ignoradas'][:max_items]:
            item_widget = self._criar_item_ignorado(item)
            layout.addWidget(item_widget)
        
        # Indicador se houver mais itens
        if len(self.detalhes['ignoradas']) > max_items:
            mais_label = QLabel(f"... e mais {len(self.detalhes['ignoradas']) - max_items} item(ns)")
            mais_label.setObjectName("maisLabel")
            layout.addWidget(mais_label)
        
        return frame

    def _criar_secao_resumo(self):
        """Cria seção responsiva de resumo com estatísticas"""
        frame = QFrame()
        frame.setObjectName("secaoResumo")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(
            self.section_padding,
            self.section_padding,
            self.section_padding,
            self.section_padding
        )
        layout.setSpacing(self.spacing_items)
        
        titulo = QLabel("📊 Resumo")
        titulo.setObjectName("tituloSecao")
        layout.addWidget(titulo)
        
        # Estatísticas em grid responsivo
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(self.spacing_items)
        
        # Total de quadras
        total_quadras = len(self.detalhes.get('processadas', [])) + len(self.detalhes.get('ignoradas', []))
        stats_layout.addWidget(self._criar_stat_card("Total", str(total_quadras), "#5f6368"))
        
        # Total de lotes
        if 'total_lotes' in self.detalhes:
            stats_layout.addWidget(self._criar_stat_card("Gerados", str(self.detalhes['total_lotes']), "#1a73e8"))
        
        # Total removidos
        if 'total_removidos' in self.detalhes:
            stats_layout.addWidget(self._criar_stat_card("Removidos", str(self.detalhes['total_removidos']), "#ea4335"))
        
        stats_layout.addStretch()
        layout.addLayout(stats_layout)
        
        return frame

    def _criar_item_processado(self, item):
        """Cria widget responsivo para item processado"""
        widget = QFrame()
        widget.setObjectName("itemProcessado")
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(
            self.item_padding,
            int(self.item_padding * 0.6),
            self.item_padding,
            int(self.item_padding * 0.6)
        )
        layout.setSpacing(int(self.item_padding * 0.8))
        
        # Inscrição
        inscricao_label = QLabel(f"<b>Insc:</b> {item['inscricao']}")
        inscricao_label.setObjectName("itemLabel")
        layout.addWidget(inscricao_label)
        
        layout.addStretch()
        
        # Resultado
        if 'lotes' in item:
            resultado_label = QLabel(f"<b>{item['lotes']}</b> lote(s)")
        elif 'lotes_removidos' in item:
            resultado_label = QLabel(f"<b>{item['lotes_removidos']}</b> removido(s)")
        else:
            resultado_label = QLabel("✓")
        
        resultado_label.setObjectName("resultadoLabel")
        layout.addWidget(resultado_label)
        
        return widget

    def _criar_item_ignorado(self, item):
        """Cria widget responsivo para item ignorado"""
        widget = QFrame()
        widget.setObjectName("itemIgnorado")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(
            self.item_padding,
            int(self.item_padding * 0.6),
            self.item_padding,
            int(self.item_padding * 0.6)
        )
        layout.setSpacing(int(self.item_padding * 0.3))
        
        # Inscrição
        inscricao_label = QLabel(f"<b>{item['inscricao']}</b>")
        inscricao_label.setObjectName("itemLabel")
        layout.addWidget(inscricao_label)
        
        # Motivo (truncado se muito longo)
        motivo = item['motivo']
        if len(motivo) > 50:
            motivo = motivo[:50] + "..."
        motivo_label = QLabel(f"<i>{motivo}</i>")
        motivo_label.setObjectName("motivoLabel")
        motivo_label.setWordWrap(True)
        layout.addWidget(motivo_label)
        
        return widget

    def _criar_stat_card(self, titulo, valor, cor):
        """Cria card responsivo de estatística"""
        card = QFrame()
        card.setObjectName("statCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(
            self.item_padding,
            int(self.item_padding * 0.8),
            self.item_padding,
            int(self.item_padding * 0.8)
        )
        layout.setSpacing(int(self.item_padding * 0.2))
        
        valor_label = QLabel(valor)
        valor_label.setObjectName("statValor")
        valor_label.setStyleSheet(
            f"color: {cor}; font-size: {self.font_stat_valor}px; font-weight: 700;"
        )
        layout.addWidget(valor_label)
        
        titulo_label = QLabel(titulo)
        titulo_label.setObjectName("statTitulo")
        titulo_label.setStyleSheet(
            f"color: #5f6368; font-size: {self.font_stat_titulo}px;"
        )
        layout.addWidget(titulo_label)
        
        return card

    def _criar_footer(self):
        """Cria footer responsivo com botões"""
        footer_widget = QFrame()
        footer_widget.setObjectName("footerFrame")
        footer_layout = QHBoxLayout(footer_widget)
        footer_layout.setContentsMargins(
            self.content_padding,
            int(self.content_padding * 0.6),
            self.content_padding,
            int(self.content_padding * 0.6)
        )
        footer_layout.setSpacing(self.spacing_items)
        
        footer_layout.addStretch()
        
        # Botão OK responsivo
        btn_ok = QPushButton("OK")
        btn_ok.setObjectName("btnOk")
        btn_ok.setMinimumWidth(self.btn_width)
        btn_ok.setMinimumHeight(self.btn_height)
        btn_ok.setCursor(Qt.PointingHandCursor)
        btn_ok.clicked.connect(self.accept)
        footer_layout.addWidget(btn_ok)
        
        return footer_widget

    def _get_icone_pixmap(self):
        """Retorna ícone baseado no tipo"""
        size = self.icone_size
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        cores = {
            'success': QColor('#34a853'),
            'warning': QColor('#fbbc04'),
            'error': QColor('#ea4335'),
            'info': QColor('#1a73e8'),
            'partial': QColor('#ff6d00')
        }
        
        cor = cores.get(self.tipo, QColor('#1a73e8'))
        
        painter.setBrush(cor)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(int(size * 0.08), int(size * 0.08), 
                        int(size * 0.84), int(size * 0.84))
        
        painter.setPen(QColor('#ffffff'))
        font_size = int(size * 0.45)
        font = QFont('Arial', font_size, QFont.Bold)
        painter.setFont(font)
        
        icones = {
            'success': '✓',
            'warning': '!',
            'error': '✕',
            'info': 'i',
            'partial': '≈'
        }
        
        icone = icones.get(self.tipo, 'i')
        painter.drawText(pixmap.rect(), Qt.AlignCenter, icone)
        
        painter.end()
        return pixmap

    def _aplicar_estilo(self):
        """Aplica stylesheet responsivo ao diálogo com bordas arredondadas"""
        cores_header = {
            'success': '#e6f4ea',
            'warning': '#fef7e0',
            'error': '#fce8e6',
            'info': '#e8f0fe',
            'partial': '#fff3e0'
        }
        
        cores_border = {
            'success': '#34a853',
            'warning': '#fbbc04',
            'error': '#ea4335',
            'info': '#1a73e8',
            'partial': '#ff6d00'
        }
        
        header_bg = cores_header.get(self.tipo, '#e8f0fe')
        border_color = cores_border.get(self.tipo, '#1a73e8')
        
        # Calcula border radius dos elementos internos
        inner_radius = int(self.border_radius * 0.6)
        
        stylesheet = f"""
            QDialog {{ 
                background-color: transparent; 
            }}
            #containerPrincipal {{
                background-color: #ffffff;
                border-radius: {self.border_radius}px;
            }}
            #headerFrame {{ 
                background-color: {header_bg}; 
                border-top-left-radius: {self.border_radius}px;
                border-top-right-radius: {self.border_radius}px;
                border-bottom: 2px solid {border_color};
            }}
            #tituloLabel {{ 
                font-size: {self.font_titulo}px; 
                font-weight: 700; 
                color: #202124;
                background-color: transparent;
            }}
            #mensagemPrincipal {{ 
                font-size: {self.font_mensagem}px; 
                color: #3c4043; 
                line-height: 1.5;
                background-color: transparent;
            }}
            #secaoProcessadas, #secaoIgnoradas, #secaoResumo {{
                background-color: #f8f9fa; 
                border: 1px solid #e1e4e8; 
                border-radius: {inner_radius}px;
            }}
            #tituloSecao {{ 
                font-size: {self.font_secao}px; 
                font-weight: 600; 
                color: #202124;
                background-color: transparent;
            }}
            #itemProcessado {{
                background-color: #ffffff; 
                border: 1px solid #d1f4dd;
                border-left: 3px solid #34a853; 
                border-radius: {int(inner_radius * 0.8)}px;
            }}
            #itemIgnorado {{
                background-color: #ffffff; 
                border: 1px solid #f9d6d2;
                border-left: 3px solid #ea4335; 
                border-radius: {int(inner_radius * 0.8)}px;
            }}
            #itemLabel {{ 
                font-size: {self.font_item}px; 
                color: #202124;
                background-color: transparent;
            }}
            #resultadoLabel {{ 
                font-size: {self.font_item}px; 
                color: #34a853; 
                font-weight: 600;
                background-color: transparent;
            }}
            #motivoLabel {{ 
                font-size: {int(self.font_item * 0.9)}px; 
                color: #5f6368;
                background-color: transparent;
            }}
            #maisLabel {{ 
                font-size: {int(self.font_item * 0.9)}px; 
                color: #5f6368; 
                font-style: italic; 
                padding-left: {self.item_padding}px;
                background-color: transparent;
            }}
            #statCard {{
                background-color: #ffffff; 
                border: 1px solid #e1e4e8;
                border-radius: {inner_radius}px; 
                min-width: {int(self.dialog_width * 0.15)}px;
            }}
            #footerFrame {{ 
                background-color: #f8f9fa; 
                border-bottom-left-radius: {self.border_radius}px;
                border-bottom-right-radius: {self.border_radius}px;
                border-top: 1px solid #e1e4e8;
            }}
            #btnOk {{
                background-color: {border_color}; 
                color: #ffffff; 
                border: none;
                border-radius: {inner_radius}px; 
                font-size: {self.font_mensagem}px; 
                font-weight: 600; 
                padding: {int(self.btn_height * 0.2)}px {int(self.btn_width * 0.2)}px;
            }}
            #btnOk:hover {{ 
                background-color: {self._escurecer_cor(border_color)}; 
            }}
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: #f1f3f4; 
                width: 8px; 
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background-color: #c5c9cd; 
                border-radius: 4px; 
                min-height: 20px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """
    
        self.setStyleSheet(stylesheet)

    def _escurecer_cor(self, cor_hex, fator=0.15):
        """Escurece uma cor hexadecimal"""
        cor = QColor(cor_hex)
        h, s, v, a = cor.getHsv()
        v = max(0, int(v * (1 - fator)))
        cor.setHsv(h, s, v, a)
        return cor.name()

    def _animar_entrada(self):
        """Anima a entrada do diálogo"""
        self.setWindowOpacity(0.0)
        animation = QPropertyAnimation(self, b"windowOpacity")
        animation.setDuration(200)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        animation.start()
        self._animation = animation

    def _adicionar_sombra(self):
        """Adiciona sombra preta ao container principal"""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 160))  # Preto com 160 de opacidade
        self.container_principal.setGraphicsEffect(shadow)

    def mousePressEvent(self, event):
        """Captura o clique do mouse no header"""
        if event.button() == Qt.LeftButton:
            # Verifica se o clique foi no header
            header_geometry = self.header_widget.geometry()
            if header_geometry.contains(event.pos()):
                self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
                event.accept()

    def mouseMoveEvent(self, event):
        """Move a janela quando arrastar o header"""
        if event.buttons() == Qt.LeftButton and hasattr(self, 'drag_position'):
            self.move(event.globalPos() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        """Limpa a posição de arrasto"""
        if hasattr(self, 'drag_position'):
            delattr(self, 'drag_position')
            
# ==================== FUNÇÕES DE RELATÓRIO ====================
def exibir_relatorio_processamento(relatorio, parent=None):
    """Exibe relatório de processamento de poligonização"""
    if not relatorio['processadas']:
        tipo = 'warning'
        titulo = '⚠️  Nenhuma Quadra Processada'
        mensagem = 'Não foi possível processar nenhuma quadra. Verifique os detalhes abaixo.'
    elif relatorio['ignoradas']:
        tipo = 'partial'
        titulo = '📊 Processamento Parcial'
        mensagem = f"{len(relatorio['processadas'])} quadra(s) processada(s) com sucesso, mas {len(relatorio['ignoradas'])} foram ignoradas."
    else:
        tipo = 'success'
        titulo = '✅ Processamento Concluído'
        mensagem = f"Todas as {len(relatorio['processadas'])} quadra(s) foram processadas com sucesso!"
    
    dialog = ReportDialog(titulo, mensagem, tipo, relatorio, parent)
    return dialog.exec_()


def exibir_relatorio_remocao(relatorio, parent=None):
    """Exibe relatório de remoção de lotes"""
    if not relatorio['processadas']:
        tipo = 'warning'
        titulo = '⚠️  Nenhum Lote Removido'
        mensagem = 'Não foi possível remover lotes. Verifique os detalhes abaixo.'
    elif relatorio['ignoradas']:
        tipo = 'partial'
        titulo = '📊 Remoção Parcial'
        mensagem = f"{relatorio['total_removidos']} lote(s) removido(s) de {len(relatorio['processadas'])} quadra(s), mas {len(relatorio['ignoradas'])} apresentaram problemas."
    else:
        tipo = 'success'
        titulo = '✅ Remoção Concluída'
        mensagem = f"Todos os {relatorio['total_removidos']} lote(s) foram removidos com sucesso de {len(relatorio['processadas'])} quadra(s)!"
    
    dialog = ReportDialog(titulo, mensagem, tipo, relatorio, parent)
    return dialog.exec_()


# ==================== DIÁLOGO PRINCIPAL ====================
class PoligonizadorDialog(QDialog):
    """Diálogo principal do Poligonizador"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Poligonizador de Linha de Corte")
        self.setFixedSize(360, 420)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setup_ui()
        self.load_embasa_logo()

    def setup_ui(self):
        main_container = QFrame(self)
        main_container.setObjectName("mainContainer")
        main_container.setGeometry(10, 10, 340, 400)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 40))
        main_container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(main_container)
        layout.setSpacing(6)
        layout.setContentsMargins(16, 16, 16, 16)


        header_layout = QVBoxLayout()
        header_layout.setSpacing(2)
        
        # Logo
        self.logo_label = QLabel(main_container)
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setMaximumHeight(24)
        self.logo_label.setStyleSheet("background: transparent;")
        layout.addWidget(self.logo_label)
        
        title_label = QLabel("Poligonizador Testada")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        header_layout.addWidget(title_label)
        
        subtitle_label = QLabel("Configure a conexão e selecione a área")
        subtitle_label.setObjectName("subtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setFont(QFont("Segoe UI", 7))
        header_layout.addWidget(subtitle_label)
        
        layout.addLayout(header_layout)

        
        # Header - Centralizado (sem espaçamento)
        # title = QLabel("Poligonizador")
        # title.setObjectName("title")
        # title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        # title.setAlignment(Qt.AlignCenter)
        # title.setContentsMargins(0, 0, 0, 0)  # Remove margens
        # layout.addWidget(title)

        # subtitle = QLabel("Configure a conexão e selecione a área")
        # subtitle.setObjectName("subtitle")
        # subtitle.setFont(QFont("Segoe UI", 7))
        # subtitle.setAlignment(Qt.AlignCenter)
        # subtitle.setContentsMargins(0, 0, 0, 0)  # Remove margens
        # layout.addWidget(subtitle)
        
        layout.setSpacing(0)  # Remove espaçamento temporariamente

        # Separador (restaura espaçamento após o header)
        layout.setSpacing(6)  # Restaura o espaçamento normal
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setObjectName("separator")
        layout.addWidget(separator)

        # Label conexão
        conn_label = QLabel("Conexão PostgreSQL")
        conn_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        conn_label.setStyleSheet("color: #37474f; margin-top: 2px;")
        layout.addWidget(conn_label)

        # ComboBox
        self.combo_conexao = ModernComboBox()
        self.combo_conexao.setObjectName("comboBox_conexao")
        layout.addWidget(self.combo_conexao)

        layout.addSpacing(4)

        # Label quadra
        info_label = QLabel("Quadra Selecionada")
        info_label.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        info_label.setStyleSheet("color: #37474f; margin-top: 2px;")
        info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(info_label)

        # Info quadra
        self.lblQuadraSelecionada = QLabel("Nenhuma quadra selecionada")
        self.lblQuadraSelecionada.setObjectName("lblQuadra")
        self.lblQuadraSelecionada.setFont(QFont("Segoe UI", 9))
        self.lblQuadraSelecionada.setStyleSheet("""
            background-color: #f0f7ff;
            border: 1px solid #bbdefb;
            border-radius: 6px;
            padding: 6px 8px;
            color: #1976d2;
        """)
        self.lblQuadraSelecionada.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lblQuadraSelecionada)

        layout.addSpacing(4)

        # Botão selecionar
        self.btn_selecionar = ModernButton("Selecionar Quadra", primary=True)
        self.btn_selecionar.setObjectName("btnSelecionar")
        self.btn_selecionar.setCursor(Qt.PointingHandCursor)
        self.btn_selecionar.setFixedHeight(30)
        layout.addWidget(self.btn_selecionar)

        # Botões ação (Cancelar e Poligonizar)
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(2)

        self.btn_cancelar = ModernButton("Cancelar")
        self.btn_cancelar.setObjectName("btnCancelar")
        self.btn_cancelar.setCursor(Qt.PointingHandCursor)
        self.btn_cancelar.setFixedHeight(28)
        self.btn_cancelar.clicked.connect(self.reject)

        self.btn_ok = ModernButton("Poligonizar", primary=True)
        self.btn_ok.setObjectName("btnOk")
        self.btn_ok.setCursor(Qt.PointingHandCursor)
        self.btn_ok.setFixedHeight(28)

        buttons_layout.addWidget(self.btn_cancelar)
        buttons_layout.addWidget(self.btn_ok)
        layout.addLayout(buttons_layout)

        layout.addSpacing(5)

        # Botão deletar lotes
        self.btn_remover_lotes = ModernButton("Deletar Lotes", primary=False, custom_color="#ffc107")
        self.btn_remover_lotes.setObjectName("btn_remover_lotes")
        self.btn_remover_lotes.setCursor(Qt.PointingHandCursor)
        self.btn_remover_lotes.setFixedHeight(28)
        layout.addWidget(self.btn_remover_lotes)

        layout.addSpacing(3)

        # Label de autores
        authors_label = QLabel("Desenvolvido por Lucas, Tavares e Caio")
        authors_label.setAlignment(Qt.AlignCenter)
        authors_label.setFont(QFont("Segoe UI", 6))
        authors_label.setStyleSheet("color: #000000; margin-top: 2px;")
        layout.addWidget(authors_label)

        self.apply_styles()

    def apply_styles(self):
        self.setStyleSheet("""
            QFrame#mainContainer {
                background-color: white;
                border-radius: 12px;
            }
            QLabel#title { color: #1414b8; }
            QLabel#subtitle { color: #5f5f5f; }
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
        """)

    def load_embasa_logo(self):
        """Carrega logo"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            image_path = os.path.join(current_dir, "geotecnologia_azul.png")
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(80, 30, Qt.KeepAspectRatio, Qt.SmoothTransformation)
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


# ==================== EXPORTS ====================
__all__ = [
    'PoligonizadorDialog',
    'ReportDialog',
    'exibir_relatorio_processamento',
    'exibir_relatorio_remocao',
    'ModernComboBox',
    'ModernButton'
]