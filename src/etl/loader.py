import polars as pl
from google.cloud import bigquery
from google.oauth2 import service_account
from typing import Optional
from src.utils.logger import get_logger
from src.config.settings import settings

logger = get_logger(__name__)

class BigQueryLoader:
    """
    Carga datos en BigQuery desde DataFrames de Polars
    """
    
    def __init__(self,
                 project_id: str = None,
                 dataset_id: str = None,
                 credentials_path: str = None):
        """
        Inicializa el loader de BigQuery
        
        Args:
            project_id: ID del proyecto GCP
            dataset_id: ID del dataset en BigQuery
            credentials_path: Ruta al archivo de credenciales JSON
        """
        self.project_id = project_id or settings.PROJECT_ID
        self.dataset_id = dataset_id or settings.DATASET_ID
        self.credentials_path = credentials_path or settings.GOOGLE_APPLICATION_CREDENTIALS
        
        self.client = self._create_client()
    
    def _create_client(self) -> bigquery.Client:
        """
        Crea un cliente de BigQuery autenticado
        
        Returns:
            bigquery.Client: Cliente autenticado
        """
        try:
            logger.info(f"Creando cliente BigQuery para proyecto: {self.project_id}")
            
            if self.credentials_path and self.credentials_path != "./credentials.json":
                # Usar credenciales desde archivo
                credentials = service_account.Credentials.from_service_account_file(
                    self.credentials_path
                )
                client = bigquery.Client(
                    project=self.project_id,
                    credentials=credentials
                )
                logger.info("Cliente BigQuery creado con credenciales desde archivo")
            else:
                # Usar credenciales por defecto (GOOGLE_APPLICATION_CREDENTIALS env var)
                client = bigquery.Client(project=self.project_id)
                logger.info("Cliente BigQuery creado con credenciales por defecto")
            
            return client
        
        except Exception as e:
            logger.error(f"Error creando cliente BigQuery: {str(e)}")
            raise
    
    def load(self,
             df: pl.DataFrame,
             table_id: str,
             if_exists: str = "append",
             chunksize: int = 10000) -> str:
        """
        Carga un DataFrame de Polars en BigQuery
        
        Args:
            df: DataFrame de Polars a cargar
            table_id: ID de la tabla destino
            if_exists: Acción si la tabla existe ('append', 'replace', 'fail')
            chunksize: Tamaño de lotes para la carga
        
        Returns:
            str: Resultado del job de carga
        """
        try:
            # Construir ID completo de la tabla
            full_table_id = f"{self.project_id}.{self.dataset_id}.{table_id}"
            
            logger.info(f"Iniciando carga de datos en tabla: {full_table_id}")
            logger.info(f"Registros a cargar: {df.height}, Columnas: {df.width}")
            
            # Convertir DataFrame de Polars a Pandas para BigQuery
            pandas_df = df.to_pandas()
            
            # Configurar el job de carga
            job_config = bigquery.LoadJobConfig(
                write_disposition=self._get_write_disposition(if_exists),
                autodetect=True,  # Detectar esquema automáticamente
            )
            
            # Ejecutar el job de carga
            load_job = self.client.load_table_from_dataframe(
                pandas_df,
                full_table_id,
                job_config=job_config
            )
            
            # Esperar a que se complete
            load_job.result()
            
            logger.info(
                f"Carga completada exitosamente. "
                f"Registros insertados: {load_job.output_rows}"
            )
            
            return f"SUCCESS: {load_job.output_rows} registros insertados"
        
        except Exception as e:
            logger.error(f"Error durante la carga en BigQuery: {str(e)}")
            raise
    
    def load_batch(self,
                   df: pl.DataFrame,
                   table_id: str,
                   chunksize: int = 10000,
                   if_exists: str = "append"):
        """
        Carga un DataFrame en lotes para manejar DataFrames grandes
        
        Args:
            df: DataFrame de Polars a cargar
            table_id: ID de la tabla destino
            chunksize: Tamaño de cada lote
            if_exists: Acción si la tabla existe
        """
        try:
            total_rows = df.height
            full_table_id = f"{self.project_id}.{self.dataset_id}.{table_id}"
            
            logger.info(
                f"Iniciando carga en lotes de {chunksize} registros "
                f"(Total: {total_rows})"
            )
            
            rows_loaded = 0
            
            for i in range(0, total_rows, chunksize):
                batch = df[i:i + chunksize]
                
                # En el primer lote usar if_exists, en los demás usar append
                write_disposition = (
                    self._get_write_disposition(if_exists) if i == 0
                    else bigquery.WriteDisposition.WRITE_APPEND
                )
                
                job_config = bigquery.LoadJobConfig(
                    write_disposition=write_disposition,
                    autodetect=True,
                )
                
                pandas_batch = batch.to_pandas()
                load_job = self.client.load_table_from_dataframe(
                    pandas_batch,
                    full_table_id,
                    job_config=job_config
                )
                
                load_job.result()
                rows_loaded += load_job.output_rows
                
                logger.info(
                    f"Lote {i // chunksize + 1}: "
                    f"{load_job.output_rows} registros insertados "
                    f"(Total acumulado: {rows_loaded})"
                )
            
            logger.info(
                f"Carga en lotes completada. Total insertado: {rows_loaded}"
            )
        
        except Exception as e:
            logger.error(f"Error durante carga en lotes: {str(e)}")
            raise
    
    @staticmethod
    def _get_write_disposition(if_exists: str) -> str:
        """
        Convierte parámetro if_exists a WriteDisposition de BigQuery
        
        Args:
            if_exists: 'append', 'replace', o 'fail'
        
        Returns:
            str: WriteDisposition de BigQuery
        """
        dispositions = {
            'append': bigquery.WriteDisposition.WRITE_APPEND,
            'replace': bigquery.WriteDisposition.WRITE_TRUNCATE,
            'fail': bigquery.WriteDisposition.WRITE_EMPTY,
        }
        
        disposition = dispositions.get(
            if_exists.lower(),
            bigquery.WriteDisposition.WRITE_APPEND
        )
        
        return disposition
    
    def create_dataset_if_not_exists(self) -> bool:
        """
        Crea el dataset en BigQuery si no existe
        
        Returns:
            bool: True si el dataset existe o fue creado
        """
        try:
            dataset_id = f"{self.project_id}.{self.dataset_id}"
            
            try:
                self.client.get_dataset(dataset_id)
                logger.info(f"Dataset ya existe: {dataset_id}")
                return True
            
            except Exception:
                logger.info(f"Creando dataset: {dataset_id}")
                
                dataset = bigquery.Dataset(dataset_id)
                dataset = self.client.create_dataset(dataset)
                
                logger.info(f"Dataset creado exitosamente: {dataset_id}")
                return True
        
        except Exception as e:
            logger.error(f"Error creando dataset: {str(e)}")
            return False
    
    def get_table_schema(self, table_id: str) -> Optional[list]:
        """
        Obtiene el esquema de una tabla existente
        
        Args:
            table_id: ID de la tabla
        
        Returns:
            Lista de SchemaField o None si la tabla no existe
        """
        try:
            full_table_id = f"{self.project_id}.{self.dataset_id}.{table_id}"
            table = self.client.get_table(full_table_id)
            
            logger.info(f"Esquema de tabla {table_id}:")
            for field in table.schema:
                logger.debug(f"  - {field.name}: {field.field_type}")
            
            return table.schema
        
        except Exception as e:
            logger.debug(f"No se pudo obtener esquema: {str(e)}")
            return None
