"""
MapToolSelectLote - Versão com Substituição de Situação
Permite substituir situação existente ao invés de apenas desmarcar
"""
from qgis.PyQt.QtCore import Qt
from qgis.core import QgsFeatureRequest
from qgis.gui import QgsMapTool, QgsMapToolIdentify


class MapToolSelectLote(QgsMapTool):
    """Ferramenta de seleção de lotes com clique simples"""

    def __init__(self, canvas, layer, callback, campo, plugin_instance=None):
        super().__init__(canvas)
        self.canvas = canvas
        self.layer = layer
        self.callback = callback
        self.campo = campo  # "clandestina", "transversal" ou "sit_imovel"
        self.plugin_instance = plugin_instance
        
        # Histórico de ações para desfazer (undo)
        self.historico_acoes = []  # Lista com {feature_id, action, old_value, new_value}
        
        self.setCursor(Qt.CrossCursor)
        self._mostrar_instrucoes()

    def _mostrar_instrucoes(self):
        """Mostra instruções na barra de mensagens"""
        if self.plugin_instance and self.plugin_instance.iface:
            self.plugin_instance.iface.messageBar().clearWidgets()
            
            # Personaliza mensagem conforme o tipo de seleção
            if self.campo == "clandestina":
                msg = "🖱️ Clique no lote CLANDESTINO | ESC para desfazer última ação | ENTER para confirmar | Ctrl+Z para desfazer"
            elif self.campo == "transversal":
                msg = "🖱️ Clique no lote TRANSVERSAL | ESC para desfazer última ação | ENTER para confirmar | Ctrl+Z para desfazer"
            elif self.campo == "sit_imovel":
                msg = "🖱️ Clique no TERRENO | ESC para desfazer última ação | ENTER para confirmar | Ctrl+Z para desfazer"
            else:
                msg = "🖱️ Clique no lote | ESC para desfazer | ENTER para confirmar | Ctrl+Z para desfazer"
            
            self.plugin_instance.iface.messageBar().pushMessage(
                "Modo de Seleção de Lotes",
                msg,
                level=0,
                duration=0
            )

    def canvasPressEvent(self, event):
        """Evento de clique no canvas"""
        if event.button() == Qt.LeftButton:
            self.selecionar_lote(event)

    def selecionar_lote(self, event):
        """Seleciona ou marca o lote clicado (permite substituição)"""
        # Identifica a feição no ponto clicado
        results = QgsMapToolIdentify(self.canvas).identify(
            event.x(), 
            event.y(), 
            [self.layer], 
            QgsMapToolIdentify.TopDownStopAtFirst
        )
        
        if results:
            feature = results[0].mFeature
            feature_id = feature.id()
            
            # Obtém o valor atual do campo antes de modificar
            valor_anterior = feature[self.campo]
            
            # SEMPRE MARCA o lote (permite substituir valor existente)
            self.layer.startEditing()
            
            if self.campo == "sit_imovel":
                feature[self.campo] = 'Terreno'
                valor_novo = 'Terreno'
            else:
                feature[self.campo] = 'true'
                valor_novo = 'true'
            
            self.layer.updateFeature(feature)
            self.layer.commitChanges()
            
            # Adiciona ao histórico
            self.historico_acoes.append({
                'feature_id': feature_id,
                'action': 'mark',
                'old_value': valor_anterior,
                'new_value': valor_novo
            })
            
            # Notifica
            if self.plugin_instance and self.plugin_instance.iface:
                if valor_anterior in ['true', 'Terreno']:
                    msg = f"🔄 Lote re-marcado! ({len(self.historico_acoes)} ações no histórico)"
                else:
                    msg = f"✅ Lote marcado! ({len(self.historico_acoes)} ações no histórico)"
                
                self.plugin_instance.iface.messageBar().pushMessage(
                    "Lote Marcado",
                    msg,
                    level=3,
                    duration=1
                )
            
            # Remove SEMPRE a seleção visual (não mantém lotes selecionados visualmente)
            self.layer.removeSelection()
            
            # Aplica o estilo automaticamente
            if self.plugin_instance:
                self.plugin_instance.aplicar_estilo_lotes_completo()
            
            # Atualiza o canvas
            self.canvas.refresh()
            
        else:
            # Clicou fora de qualquer lote
            if self.plugin_instance and self.plugin_instance.iface:
                self.plugin_instance.iface.messageBar().pushMessage(
                    "Nenhum Lote",
                    "⚠️ Nenhum lote encontrado neste ponto. Clique sobre um lote.",
                    level=1,
                    duration=2
                )

    def desfazer_ultima_acao(self):
        """Desfaz a última ação realizada"""
        if not self.historico_acoes:
            if self.plugin_instance and self.plugin_instance.iface:
                self.plugin_instance.iface.messageBar().pushMessage(
                    "Nada para Desfazer",
                    "⚠️ Não há ações para desfazer!",
                    level=1,
                    duration=2
                )
            return
        
        # Remove a última ação do histórico
        ultima_acao = self.historico_acoes.pop()
        
        feature_id = ultima_acao['feature_id']
        valor_anterior = ultima_acao['old_value']
        
        # Obtém a feature
        feature = self.layer.getFeature(feature_id)
        if not feature.isValid():
            if self.plugin_instance and self.plugin_instance.iface:
                self.plugin_instance.iface.messageBar().pushMessage(
                    "Erro",
                    "❌ Feature não encontrada!",
                    level=2,
                    duration=2
                )
            return
        
        # Restaura o valor anterior
        self.layer.startEditing()
        feature[self.campo] = valor_anterior
        self.layer.updateFeature(feature)
        self.layer.commitChanges()
        
        # Remove qualquer seleção visual (não mantém seleções visuais)
        self.layer.removeSelection()
        
        # Aplica o estilo
        if self.plugin_instance:
            self.plugin_instance.aplicar_estilo_lotes_completo()
        
        # Atualiza o canvas
        self.canvas.refresh()
        
        # Notifica
        if self.plugin_instance and self.plugin_instance.iface:
            self.plugin_instance.iface.messageBar().pushMessage(
                "Ação Desfeita",
                f"↩️ Última ação desfeita! ({len(self.historico_acoes)} ações no histórico)",
                level=3,
                duration=2
            )

    def keyPressEvent(self, event):
        """Evento de tecla pressionada"""
        # Ctrl+Z ou ESC: Desfaz última ação
        if (event.key() == Qt.Key_Z and event.modifiers() == Qt.ControlModifier) or event.key() == Qt.Key_Escape:
            self.desfazer_ultima_acao()
                
        elif event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            # ENTER: Confirma seleção
            if self.plugin_instance and self.plugin_instance.iface:
                self.plugin_instance.iface.messageBar().clearWidgets()
                self.plugin_instance.iface.messageBar().pushMessage(
                    "Confirmado",
                    "✅ Seleção confirmada!",
                    level=3,
                    duration=2
                )
            
            # Desativa a ferramenta
            self.canvas.unsetMapTool(self)
            
            # Chama o callback para atualizar interface
            if self.callback:
                self.callback()
        else:
            event.ignore()

    def deactivate(self):
        """Desativa a ferramenta"""
        # Limpa a barra de mensagens
        if self.plugin_instance and self.plugin_instance.iface:
            self.plugin_instance.iface.messageBar().clearWidgets()
        
        super().deactivate()

    def activate(self):
        """Ativa a ferramenta"""
        super().activate()
        self._mostrar_instrucoes()