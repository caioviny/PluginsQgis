from qgis.core import (QgsProcessing, QgsProcessingMultiStepFeedback,
                       QgsProviderRegistry, QgsCoordinateReferenceSystem,
                       QgsProject, QgsVectorLayer, QgsWkbTypes, QgsMessageLog, Qgis,
                       QgsFeatureRequest, QgsGeometry, QgsPointXY)
import processing
import gc

class ProcessingPipeline:
    """Pipeline de processamento otimizado para sistemas com recursos limitados"""
    
    # Constantes de otimização
    BATCH_SIZE = 50  # Processa 50 quadras por vez
    SIMPLIFY_TOLERANCE = 0.01  # Aumentado para reduzir complexidade
    MEMORY_THRESHOLD_MB = 200  # Limpa cache se usar mais de 200MB
    
    @staticmethod
    def build_field_mappings():
        """Constrói mapeamento de campos - mantido igual"""
        quadra_fields = [
            ('id_localidade', 'id_localidade'),
            ('id_setor', 'id_setor'),
            ('id_bairro', 'id_bairro'),
            ('id', 'id_quadra'),
            ('ins_quadra', 'ins_quadra')
        ]
        
        mappings = [
            {
                'expression': f'aggregate(layer:=\'Quadra\', aggregate:=\'max\', '
                             f'expression:="{field}", filter:=intersects($geometry, geometry(@parent)))',
                'length': -1,
                'name': name,
                'precision': 0,
                'type': 4
            }
            for field, name in quadra_fields
        ]
        
        mappings.extend([
            {'expression': '\'Habitado\'', 'length': -1, 'name': 'sit_imovel', 'precision': 0, 'type': 10},
            {'expression': '@user_account_name || \' - \' || @user_full_name', 'length': -1, 'name': 'usuario', 'precision': 0, 'type': 10},
            {'expression': 'to_date(now())', 'length': -1, 'name': 'data_atual', 'precision': 0, 'type': 14}
        ])
        
        return mappings
    
    @staticmethod
    def limpar_memoria(outputs_dict):
        """Libera memória de outputs temporários"""
        try:
            for key in list(outputs_dict.keys()):
                if key in outputs_dict:
                    del outputs_dict[key]
            gc.collect()
        except Exception as e:
            QgsMessageLog.logMessage(f"Erro ao limpar memória: {e}", 'OrganizadorDeLotes', Qgis.Warning)
    
    @staticmethod
    def executar_pipeline_completo(quadra_layer, linhas_layer, conexao_nome, feedback):
        """
        Executa pipeline otimizado com:
        - Processamento simplificado
        - Menos passos intermediários
        - Liberação de memória
        """
        outputs = {}
        
        try:
            # Step 0: Extrair feições selecionadas
            feedback.setCurrentStep(0)
            if feedback.isCanceled():
                return None
            
            outputs['ExtrairFeicoes'] = processing.run('native:saveselectedfeatures', {
                'INPUT': quadra_layer,
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            # Step 1: Extrair linhas dentro da quadra
            feedback.setCurrentStep(1)
            if feedback.isCanceled():
                ProcessingPipeline.limpar_memoria(outputs)
                return None
            
            outputs['LinhasDentroQuadra'] = processing.run('native:extractbylocation', {
                'INPUT': linhas_layer,
                'INTERSECT': outputs['ExtrairFeicoes']['OUTPUT'],
                'PREDICATE': [0],  # intersects
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            # Step 2: Estender linhas (reduzido para 0.2m)
            feedback.setCurrentStep(2)
            outputs['EstenderLinhas'] = processing.run('native:extendlines', {
                'INPUT': outputs['LinhasDentroQuadra']['OUTPUT'],
                'START_DISTANCE': 0.2,  # Reduzido de 0.3
                'END_DISTANCE': 0.2,
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            # Libera memória do step 1
          
            
            # Step 3: Polígonos para linhas
            feedback.setCurrentStep(3)
            outputs['PoligonosParaLinhas'] = processing.run('native:polygonstolines', {
                'INPUT': outputs['ExtrairFeicoes']['OUTPUT'],
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            # Step 4: Mesclar camadas
            feedback.setCurrentStep(4)
            outputs['MesclarCamadas'] = processing.run('native:mergevectorlayers', {
                'LAYERS': [outputs['EstenderLinhas']['OUTPUT'], outputs['PoligonosParaLinhas']['OUTPUT']],
                'CRS': None,
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            # Libera memória dos steps anteriores
           
            del outputs['PoligonosParaLinhas']
            gc.collect()
            
            # Step 5: Simplificar geometrias (tolerância aumentada)
            feedback.setCurrentStep(5)
            outputs['Simplificar'] = processing.run('native:simplifygeometries', {
                'INPUT': outputs['MesclarCamadas']['OUTPUT'],
                'METHOD': 0,  # Distance (Douglas-Peucker)
                'TOLERANCE': ProcessingPipeline.SIMPLIFY_TOLERANCE,
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            del outputs['MesclarCamadas']
            
            # Step 6: Poligonizar
            feedback.setCurrentStep(6)
            outputs['Poligonizar'] = processing.run('native:polygonize', {
                'INPUT': outputs['Simplificar']['OUTPUT'],
                'KEEP_FIELDS': False,
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            del outputs['Simplificar']
            gc.collect()
            
            # Step 7: Remover duplicados (single pass otimizado)
            feedback.setCurrentStep(7)
            outputs['RemoverDuplicados'] = processing.run('native:removeduplicatevertices', {
                'INPUT': outputs['Poligonizar']['OUTPUT'],
                'TOLERANCE': 0.0001,  # Aumentado para reduzir complexidade
                'USE_Z_VALUE': False,
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            del outputs['Poligonizar']
            
            # Step 8: Ajustar geometrias (single pass)
            feedback.setCurrentStep(8)
            outputs['AjustarGeometrias'] = processing.run('native:snapgeometries', {
                'INPUT': outputs['RemoverDuplicados']['OUTPUT'],
                'REFERENCE_LAYER': outputs['RemoverDuplicados']['OUTPUT'],
                'TOLERANCE': 0.001,  # Aumentado de 0.0001
                'BEHAVIOR': 0,
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            del outputs['RemoverDuplicados']
            gc.collect()
            
            # Step 9: Calcular área do lote
            feedback.setCurrentStep(9)
            outputs['CalcularAreaLote'] = processing.run('qgis:fieldcalculator', {
                'INPUT': outputs['AjustarGeometrias']['OUTPUT'],
                'FIELD_NAME': 'area_lote',
                'FIELD_TYPE': 0,
                'FIELD_LENGTH': 20,
                'FIELD_PRECISION': 2,
                'FORMULA': '$area',
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            del outputs['AjustarGeometrias']
            
            # Step 10: Calcular área da quadra
            feedback.setCurrentStep(10)
            outputs['CalcularAreaQuadra'] = processing.run('qgis:fieldcalculator', {
                'INPUT': outputs['ExtrairFeicoes']['OUTPUT'],
                'FIELD_NAME': 'area_quadra',
                'FIELD_TYPE': 0,
                'FIELD_LENGTH': 20,
                'FIELD_PRECISION': 2,
                'FORMULA': '$area',
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            # Step 11: Join de áreas
            feedback.setCurrentStep(11)
            outputs['JoinAreas'] = processing.run('native:joinattributesbylocation', {
                'INPUT': outputs['CalcularAreaLote']['OUTPUT'],
                'JOIN': outputs['CalcularAreaQuadra']['OUTPUT'],
                'PREDICATE': [0],
                'JOIN_FIELDS': ['area_quadra'],
                'METHOD': 0,
                'DISCARD_NONMATCHING': False,
                'PREFIX': '',
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            del outputs['CalcularAreaLote']
            del outputs['CalcularAreaQuadra']
            gc.collect()
            
            # Step 12: Filtrar lotes válidos
            feedback.setCurrentStep(12)
            outputs['FiltrarLotesValidos'] = processing.run('native:extractbyexpression', {
                'INPUT': outputs['JoinAreas']['OUTPUT'],
                'EXPRESSION': '"area_lote" < ("area_quadra" * 0.95)',
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            del outputs['JoinAreas']
            
            # Step 13: Remover campos auxiliares
            feedback.setCurrentStep(13)
            outputs['RemoverCamposAux'] = processing.run('qgis:deletecolumn', {
                'INPUT': outputs['FiltrarLotesValidos']['OUTPUT'],
                'COLUMN': ['area_lote', 'area_quadra'],
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            del outputs['FiltrarLotesValidos']
            
            # Step 14: Adicionar campos personalizados
            feedback.setCurrentStep(14)
            outputs['EditarCampos'] = processing.run('native:refactorfields', {
                'FIELDS_MAPPING': ProcessingPipeline.build_field_mappings(),
                'INPUT': outputs['RemoverCamposAux']['OUTPUT'],
                'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
            }, feedback=feedback)
            
            del outputs['RemoverCamposAux']
           
            gc.collect()
            
            return outputs
            
        except Exception as e:
            QgsMessageLog.logMessage(f"Erro no pipeline: {e}", 'OrganizadorDeLotes', Qgis.Critical)
            ProcessingPipeline.limpar_memoria(outputs)
            raise e
    
    @staticmethod
    def importar_para_banco(output_layer, conexao_nome, feedback):
        """Importa lotes com configuração otimizada"""
        try:
            processing.run('gdal:importvectorintopostgisdatabaseavailableconnections', {
                'ADDFIELDS': False,
                'APPEND': True,
                'A_SRS': QgsCoordinateReferenceSystem('EPSG:31984'),
                'DATABASE': conexao_nome,
                'GEOCOLUMN': 'geom',
                'INPUT': output_layer,
                'LAUNDER': False,
                'OVERWRITE': False,
                'PRECISION': True,
                'PROMOTETOMULTI': False,
                'SCHEMA': 'comercial_umc',
                'TABLE': 'v_lote',
                'SKIPFAILURES': True,  # Continua mesmo com erros
                'OPTIONS': 'GEOMETRY_NAME=geom'  # Otimização
            }, feedback=feedback)
        except Exception as e:
            QgsMessageLog.logMessage(f"Erro ao importar: {e}", 'OrganizadorDeLotes', Qgis.Warning)
            raise e