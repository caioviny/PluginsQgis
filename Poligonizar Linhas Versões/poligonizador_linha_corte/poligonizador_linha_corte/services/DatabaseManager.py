from qgis.core import (QgsProcessing, QgsProcessingMultiStepFeedback,
                       QgsProviderRegistry, QgsCoordinateReferenceSystem,
                       QgsProject, QgsVectorLayer, QgsWkbTypes, QgsMessageLog, Qgis,
                       QgsFeatureRequest, QgsGeometry, QgsPointXY)
import weakref
import gc


class DatabaseManager:
    """Gerenciador centralizado de operações com banco de dados"""
    
    def __init__(self):
        self.metadata = QgsProviderRegistry.instance().providerMetadata('postgres')
        self._cached_connections = {}
    
    def get_connection_names(self):
        """Retorna lista de nomes de conexões disponíveis"""
        if not self.metadata:
            return []
        return list(self.metadata.connections().keys())
    
    def get_connection(self, connection_name):
        """Obtém conexão do PostgreSQL (com cache)"""
        if connection_name in self._cached_connections:
            return self._cached_connections[connection_name]
        
        if not self.metadata:
            raise Exception("Metadata PostgreSQL não disponível")
        
        connections = self.metadata.connections()
        if connection_name not in connections:
            raise Exception(f"Conexão '{connection_name}' não encontrada")
        
        conn = connections[connection_name]
        self._cached_connections[connection_name] = conn
        return conn
    
    def get_connection_config(self, connection_name):
        """Obtém configuração de uma conexão"""
        conn = self.get_connection(connection_name)
        return conn.configuration()
    
    def execute_sql(self, connection_name, query):
        """Executa query SQL"""
        conn = self.get_connection(connection_name)
        return conn.executeSql(query)
    
    def build_postgres_uri(self, connection_name, table_schema, table_name, geometry_column='geom'):
        """Constrói URI para camada PostgreSQL"""
        config = self.get_connection_config(connection_name)
        password_part = f"password='{config['password']}' " if config.get('password') else ''
        
        return (
            f"dbname='{config['database']}' "
            f"host='{config['host']}' "
            f"port='{config['port']}' "
            f"user='{config['username']}' "
            f"{password_part}"
            f"sslmode=disable key='id' srid=31984 type=Polygon "
            f"checkPrimaryKeyUnicity='1' "
            f'table="{table_schema}"."{table_name}" ({geometry_column})'
        )


        _db_manager_instance.clear_cache()
        _db_manager_instance = None
        gc.collect()