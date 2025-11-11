"""
Ejemplo de uso del pipeline ETL
Este archivo muestra cómo usar los componentes del ETL de forma individual
"""

from src.etl.extractor import APIExtractor
from src.etl.transformer import DataTransformer
from src.etl.loader import BigQueryLoader
from src.utils.logger import get_logger

logger = get_logger(__name__)

# ============ EJEMPLO 1: Extracción Simple ============
def example_extract():
    """Ejemplo: Extraer datos de una API"""
    
    extractor = APIExtractor(
        api_url="https://jsonplaceholder.typicode.com/posts",
        timeout=30
    )
    
    # Extraer datos
    data = extractor.extract()
    
    print(f"✓ Se extrajeron {len(data)} registros")
    print(f"  Primeros registros: {data[:2]}")
    
    return data


# ============ EJEMPLO 2: Transformación ============
def example_transform(data):
    """Ejemplo: Transformar datos a DataFrame con Polars"""
    
    transformer = DataTransformer()
    
    # Transformar a DataFrame y agregar load_datetime
    df = transformer.transform(
        data=data,
        add_load_datetime=True,
        flatten=False
    )
    
    print(f"✓ Datos transformados")
    print(f"  Shape: {df.shape}")
    print(f"  Columnas: {df.columns}")
    print(f"\n  Primeras filas:")
    print(df.head(3))
    
    return df


# ============ EJEMPLO 3: Validación de Calidad ============
def example_quality_checks(df):
    """Ejemplo: Realizar chequeos de calidad de datos"""
    
    transformer = DataTransformer()
    
    results = transformer.data_quality_checks(df)
    
    print(f"✓ Chequeos de Calidad:")
    print(f"  - Total de filas: {results['total_rows']}")
    print(f"  - Total de columnas: {results['total_columns']}")
    print(f"  - Registros duplicados: {results['duplicates']}")
    print(f"  - Memoria utilizada: {results['memory_usage_mb']:.2f} MB")
    
    return results


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("EJEMPLOS DE USO DEL PIPELINE ETL")
    print("=" * 60)
    
    print("\n[1/3] Extrayendo datos...")
    try:
        data = example_extract()
    except Exception as e:
        print(f"✗ Error: {e}")
        exit(1)
    
    print("\n[2/3] Transformando datos...")
    df = example_transform(data)
    
    print("\n[3/3] Chequeos de calidad...")
    results = example_quality_checks(df)
    
    print("\n" + "=" * 60)
    print("✓ Ejemplos completados")
    print("=" * 60 + "\n")
