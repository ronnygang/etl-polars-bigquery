# ETL con Polars y BigQuery

Proyecto de Data Engineering que construye un pipeline ETL completo para:
- Extraer datos de una API en formato JSON
- Transformar los datos usando Polars
- Cargar los datos en BigQuery

## Requisitos

- Python 3.10+
- Credenciales de Google Cloud (para BigQuery)

## Instalación

1. Clonar el repositorio
```bash
git clone https://github.com/ronnygang/etl-polars-bigquery.git
cd etl-polars-bigquery
```

2. Crear un ambiente virtual
```bash
python -m venv venv
source venv/Scripts/activate  # En Windows
```

3. Instalar dependencias
```bash
pip install -r requirements.txt
```

4. Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con tus credenciales de Google Cloud
```

## Estructura del Proyecto

```
etl-polars-bigquery/
├── src/
│   ├── etl/
│   │   ├── __init__.py
│   │   ├── extractor.py      # Extrae datos de la API
│   │   ├── transformer.py    # Transforma datos con Polars
│   │   └── loader.py         # Carga datos en BigQuery
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py       # Configuración del proyecto
│   └── utils/
│       ├── __init__.py
│       └── logger.py         # Logging
├── tests/
│   └── test_etl.py           # Tests unitarios
├── main.py                   # Punto de entrada
├── examples.py               # Ejemplos de uso
├── requirements.txt          # Dependencias
├── .env.example              # Variables de entorno ejemplo
└── README.md                 # Este archivo
```

## Uso

```bash
python main.py
```

## Características

- ✅ Extracción de datos desde API REST
- ✅ Transformación de datos JSON a DataFrame con Polars
- ✅ Adición automática del campo `load_datetime`
- ✅ Carga de datos en BigQuery
- ✅ Manejo de errores robusto
- ✅ Logging detallado
- ✅ Tests unitarios

## Configuración de BigQuery

1. Crear un proyecto en Google Cloud Console
2. Habilitar BigQuery API
3. Crear una cuenta de servicio y descargar el JSON de credenciales
4. Guardar el archivo en la carpeta del proyecto
5. Actualizar `.env` con la ruta del archivo

## Ejemplo de Uso

```python
from src.etl.extractor import APIExtractor
from src.etl.transformer import DataTransformer
from src.etl.loader import BigQueryLoader

# Extraer datos
extractor = APIExtractor(api_url="https://api.example.com/data")
raw_data = extractor.extract()

# Transformar datos
transformer = DataTransformer()
df = transformer.transform(raw_data)

# Cargar en BigQuery
loader = BigQueryLoader(project_id="my-project", dataset_id="my_dataset")
loader.load(df, table_id="my_table")
```

## Licencia

MIT
