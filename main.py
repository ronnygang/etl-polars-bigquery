"""
Main entry point para el pipeline ETL
"""
import sys
from src.etl.extractor import APIExtractor
from src.etl.transformer import DataTransformer
from src.etl.loader import BigQueryLoader
from src.config.settings import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

def main():
    """
    Función principal que ejecuta el pipeline ETL completo
    """
    try:
        logger.info("=" * 50)
        logger.info("Iniciando pipeline ETL")
        logger.info("=" * 50)
        
        # Validar configuración
        settings.validate()
        
        # ============ EXTRACTION ============
        logger.info("\n--- FASE 1: EXTRACTION ---")
        extractor = APIExtractor(
            api_url=settings.API_URL,
            api_key=settings.API_KEY,
            timeout=settings.REQUEST_TIMEOUT
        )
        
        # Extraer datos (cambiar a extract_paginated si la API usa paginación)
        raw_data = extractor.extract()
        
        if not raw_data:
            logger.warning("No se obtuvieron datos de la API")
            return
        
        logger.info(f"✓ Extracción completada: {len(raw_data)} registros")
        
        # ============ TRANSFORMATION ============
        logger.info("\n--- FASE 2: TRANSFORMATION ---")
        transformer = DataTransformer()
        
        # Transformar datos
        df = transformer.transform(
            data=raw_data,
            add_load_datetime=True,
            flatten=False
        )
        
        # Realizar chequeos de calidad
        quality_results = transformer.data_quality_checks(df)
        
        logger.info(f"✓ Transformación completada")
        logger.info(f"  - Registros: {quality_results['total_rows']}")
        logger.info(f"  - Columnas: {quality_results['total_columns']}")
        logger.info(f"  - Duplicados: {quality_results['duplicates']}")
        logger.info(f"  - Memoria: {quality_results['memory_usage_mb']:.2f} MB")
        
        # ============ LOADING ============
        logger.info("\n--- FASE 3: LOADING ---")
        loader = BigQueryLoader(
            project_id=settings.PROJECT_ID,
            dataset_id=settings.DATASET_ID
        )
        
        # Crear dataset si no existe
        loader.create_dataset_if_not_exists()
        
        # Cargar datos en BigQuery
        result = loader.load(
            df=df,
            table_id=settings.TABLE_ID,
            if_exists="append"
        )
        
        logger.info(f"✓ Carga completada: {result}")
        
        logger.info("\n" + "=" * 50)
        logger.info("✓ Pipeline ETL completado exitosamente")
        logger.info("=" * 50)
        
        return True
    
    except ValueError as e:
        logger.error(f"Error de configuración: {str(e)}")
        logger.info("\nVerifica que el archivo .env esté correctamente configurado")
        return False
    
    except Exception as e:
        logger.error(f"Error en el pipeline ETL: {str(e)}")
        logger.exception("Detalles completos del error:")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
