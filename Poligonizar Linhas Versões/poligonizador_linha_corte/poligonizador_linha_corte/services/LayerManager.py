# -*- coding: utf-8 -*-
"""
LayerManager - Gerenciador otimizado de camadas QGIS
Otimizado para PCs com recursos limitados
"""

from qgis.core import (QgsProcessing, QgsProcessingMultiStepFeedback,
                       QgsProviderRegistry, QgsCoordinateReferenceSystem,
                       QgsProject, QgsVectorLayer, QgsWkbTypes, QgsMessageLog, Qgis,
                       QgsFeatureRequest, QgsGeometry, QgsPointXY)
import weakref
import gc
from typing import Optional, List

class LayerManager:
    """Gerenciador centralizado de camadas do QGIS"""
    
    @staticmethod
    def get_layer_by_name(layer_name):
        """Obtém camada pelo nome"""
        layers = QgsProject.instance().mapLayersByName(layer_name)
        return layers[0] if layers else None
    
    @staticmethod
    def remove_layer_by_name(layer_name):
        """Remove camada pelo nome"""
        layers = QgsProject.instance().mapLayersByName(layer_name)
        for layer in layers:
            QgsProject.instance().removeMapLayer(layer.id())
    
    @staticmethod
    def add_temporary_layer(output_path, layer_name, layername="output"):
        """Adiciona camada temporária ao projeto"""
        LayerManager.remove_layer_by_name(layer_name)
        temp_layer = QgsVectorLayer(f"{output_path}|layername={layername}", layer_name, "ogr")
        if temp_layer.isValid():
            QgsProject.instance().addMapLayer(temp_layer)
            return temp_layer
        return None
    
    @staticmethod
    def reload_layer(layer_name):
        """Recarrega camada existente"""
        layer = LayerManager.get_layer_by_name(layer_name)
        if layer:
            layer.reload()
            return True
        return False
    
    @staticmethod
    def create_postgres_layer(uri, layer_name):
        """Cria e adiciona camada PostgreSQL"""
        layer = QgsVectorLayer(uri, layer_name, "postgres")
        if layer.isValid():
            QgsProject.instance().addMapLayer(layer)
            return layer
        return None
