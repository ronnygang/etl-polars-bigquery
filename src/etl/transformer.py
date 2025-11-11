import polars as pl
from datetime import datetime
from typing import List, Dict, Any, Optional
from src.utils.logger import get_logger

logger = get_logger(__name__)

class DataTransformer:
    """
    Transforma datos JSON a DataFrames de Polars
    """
    
    def __init__(self):
        """Inicializa el transformador"""
        pass
    
    def transform(self, 
                  data: List[Dict[str, Any]],
                  add_load_datetime: bool = True,
                  flatten: bool = False) -> pl.DataFrame:
        """
        Transforma una lista de diccionarios en un DataFrame de Polars
        
        Args:
            data: Lista de diccionarios (datos JSON)
            add_load_datetime: Si se debe agregar columna load_datetime
            flatten: Si se debe aplanar estructuras anidadas
        
        Returns:
            pl.DataFrame: DataFrame transformado
        """
        try:
            logger.info(f"Iniciando transformación de {len(data)} registros")
            
            # Crear DataFrame desde los datos
            df = pl.DataFrame(data)
            
            # Aplanar estructuras anidadas si es necesario
            if flatten:
                df = self._flatten_nested(df)
            
            # Agregar columna de load_datetime
            if add_load_datetime:
                df = df.with_columns(
                    pl.lit(datetime.now()).alias("load_datetime")
                )
            
            logger.info(f"Transformación completada. Shape: {df.shape}")
            logger.debug(f"Columnas: {df.columns}")
            
            return df
        
        except Exception as e:
            logger.error(f"Error en la transformación: {str(e)}")
            raise
    
    def _flatten_nested(self, df: pl.DataFrame) -> pl.DataFrame:
        """
        Aplana estructuras anidadas en el DataFrame
        
        Args:
            df: DataFrame con posibles estructuras anidadas
        
        Returns:
            pl.DataFrame: DataFrame aplanado
        """
        try:
            logger.info("Aplanando estructuras anidadas")
            
            # Obtener columnas con estructuras anidadas
            nested_cols = [
                col for col in df.columns
                if df[col].dtype in [pl.List, pl.Struct]
            ]
            
            # Explotar listas si es necesario
            for col in nested_cols:
                if df[col].dtype == pl.List:
                    logger.debug(f"Explotando columna lista: {col}")
                    df = df.explode(col)
            
            logger.info(f"Estructuras anidadas aplanadas. Nuevo shape: {df.shape}")
            return df
        
        except Exception as e:
            logger.error(f"Error aplanando estructuras: {str(e)}")
            raise
    
    def validate_schema(self, 
                       df: pl.DataFrame,
                       required_columns: List[str]) -> bool:
        """
        Valida que el DataFrame tenga las columnas requeridas
        
        Args:
            df: DataFrame a validar
            required_columns: Lista de columnas requeridas
        
        Returns:
            bool: True si todas las columnas están presentes
        
        Raises:
            ValueError: Si faltan columnas requeridas
        """
        missing_columns = set(required_columns) - set(df.columns)
        
        if missing_columns:
            error_msg = f"Columnas faltantes: {missing_columns}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.info("Validación de schema exitosa")
        return True
    
    def data_quality_checks(self, df: pl.DataFrame) -> Dict[str, Any]:
        """
        Realiza chequeos de calidad de datos
        
        Args:
            df: DataFrame a chequear
        
        Returns:
            Dict con resultados de los chequeos
        """
        results = {
            "total_rows": df.height,
            "total_columns": df.width,
            "null_counts": {},
            "duplicates": 0,
            "memory_usage_mb": df.estimated_size() / (1024 ** 2)
        }
        
        try:
            # Contar nulos por columna
            for col in df.columns:
                null_count = df[col].null_count()
                results["null_counts"][col] = null_count
                
                if null_count > 0:
                    null_percentage = (null_count / df.height) * 100
                    logger.warning(
                        f"Columna '{col}' tiene {null_count} valores nulos "
                        f"({null_percentage:.2f}%)"
                    )
            
            # Detectar duplicados
            duplicates = df.height - df.unique().height
            results["duplicates"] = duplicates
            
            if duplicates > 0:
                logger.warning(f"Se detectaron {duplicates} registros duplicados")
            
            logger.info(f"Chequeos de calidad completados: {results}")
            return results
        
        except Exception as e:
            logger.error(f"Error en chequeos de calidad: {str(e)}")
            return results
    
    def apply_transformations(self,
                             df: pl.DataFrame,
                             transformations: Dict[str, callable]) -> pl.DataFrame:
        """
        Aplica transformaciones personalizadas a columnas específicas
        
        Args:
            df: DataFrame a transformar
            transformations: Diccionario {nombre_columna: función_transformación}
        
        Returns:
            pl.DataFrame: DataFrame con transformaciones aplicadas
        """
        try:
            logger.info(f"Aplicando {len(transformations)} transformaciones personalizadas")
            
            for col_name, transform_func in transformations.items():
                if col_name in df.columns:
                    df = df.with_columns(
                        df[col_name].map_elements(
                            transform_func,
                            return_dtype=pl.Utf8
                        ).alias(col_name)
                    )
                    logger.debug(f"Transformación aplicada a columna: {col_name}")
            
            return df
        
        except Exception as e:
            logger.error(f"Error aplicando transformaciones: {str(e)}")
            raise
