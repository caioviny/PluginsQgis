"""
MapToolSelectQuadra - Versão com Seleção Automática
Seleção de quadras com clique simples e retorno automático ao diálogo
"""
from qgis.PyQt.QtCore import Qt
from qgis.core import QgsFeatureRequest
from qgis.gui import QgsMapTool, QgsMapToolIdentify


class MapToolSelectQuadra(QgsMapTool):
    """Ferramenta de seleção de quadras com clique simples e retorno automático"""

    def __init__(self, canvas, layer, callback, parent):
        super().__init__(canvas)
        self.canvas = canvas
        self.layer = layer
        self.callback_atualizar = callback
        self.parent_plugin = parent
        self.setCursor(Qt.CrossCursor)
        self._mostrar_instrucoes_iniciais()

    def _mostrar_instrucoes_iniciais(self):
        """Mostra instruções na barra de mensagens"""
        self.parent_plugin.iface.messageBar().clearWidgets()
        self.parent_plugin.iface.messageBar().pushMessage(
            "Modo de Seleção",
            "🖱️ Clique na quadra para selecionar | ESC para cancelar",
            level=0,
            duration=0
        )

    def canvasPressEvent(self, event):
        """Evento de clique no canvas"""
        if event.button() == Qt.LeftButton:
            self.selecionar_quadra_e_confirmar(event)

    def selecionar_quadra_e_confirmar(self, event):
        """Seleciona a quadra clicada e retorna automaticamente ao diálogo"""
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
            
            # Limpa seleção anterior e seleciona nova quadra
            self.layer.removeSelection()
            self.layer.select(feature_id)
            
            # Mostra notificação de sucesso
            self.parent_plugin.iface.messageBar().clearWidgets()
            self.parent_plugin.iface.messageBar().pushMessage(
                "Quadra Selecionada",
                "✅ Quadra selecionada com sucesso!",
                level=3,  # Success
                duration=2
            )
            
            # Atualiza a interface e retorna automaticamente ao diálogo
            if self.callback_atualizar:
                self.callback_atualizar()
            
            # Desativa a ferramenta e reabre o diálogo AUTOMATICAMENTE
            self.canvas.unsetMapTool(self)
           
            
        else:
            # Clicou fora de qualquer quadra
            self.parent_plugin.iface.messageBar().pushMessage(
                "Nenhuma Quadra",
                "⚠️ Nenhuma quadra encontrada neste ponto. Clique sobre uma quadra.",
                level=1,  # Warning
                duration=2
            )

    
    def deactivate(self):
        """Desativa a ferramenta"""
        # Limpa a barra de mensagens
        if self.parent_plugin and self.parent_plugin.iface:
            self.parent_plugin.iface.messageBar().clearWidgets()
        
        super().deactivate()

    def activate(self):
        """Ativa a ferramenta"""
        super().activate()
        self._mostrar_instrucoes_iniciais()