# -*- coding: utf-8 -*-
"""
QuadraManager - Gerenciador otimizado de operações com quadras
Otimizado para PCs com recursos limitados
"""

from qgis.core import (QgsFeatureRequest, QgsGeometry, QgsMessageLog, Qgis,
                       QgsExpression, QgsFeature, QgsRectangle)
import weakref
import gc
from typing import List, Dict, Optional, Generator


class QuadraManager:
    """Gerenciador de operações com quadras"""
    
    def __init__(self, layer_manager):
        self.layer_manager = layer_manager
        self.quadra_layer = None
    
    def get_quadra_layer(self):
        """Obtém camada de quadras"""
        if not self.quadra_layer or not self.quadra_layer.isValid():
            self.quadra_layer = self.layer_manager.get_layer_by_name('Quadra')
        return self.quadra_layer
    
    def get_selected_count(self):
        """Retorna quantidade de quadras selecionadas"""
        layer = self.get_quadra_layer()
        return layer.selectedFeatureCount() if layer else 0
    
    def get_selected_features(self):
        """Retorna features selecionadas"""
        layer = self.get_quadra_layer()
        return layer.getSelectedFeatures() if layer else []
    
    def clear_selection(self):
        """Limpa seleção de quadras"""
        layer = self.get_quadra_layer()
        if layer:
            layer.removeSelection()
    
    def get_quadra_info(self, feature):
        """Extrai informações da quadra"""
        fields = feature.fields().names()
        return {
            'inscricao': feature['ins_quadra'] if 'ins_quadra' in fields else f"ID {feature.id()}",
            'id': feature['id'] if 'id' in fields else feature.id(),
            'geometry': feature.geometry()
        }

