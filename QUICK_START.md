# ETL Pipeline - Referencia Rápida

## ⚡ Inicio Rápido (5 minutos)

```bash
# 1. Activar ambiente virtual
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate      # macOS/Linux

# 2. Configurar credenciales
cp .env.example .env
# Editar .env y reemplazar valores

# 3. Ejecutar el ETL
python main.py
```

## 📚 API Reference

### APIExtractor

```python
from src.etl.extractor import APIExtractor

# Inicializar
extractor = APIExtractor(
    api_url="https://api.example.com/data",
    api_key="your-api-key",  # Opcional
    timeout=30
)

# Métodos principales
data = extractor.extract()  # Extracción simple
data = extractor.extract_paginated(
    page_param="page",
    per_page_param="per_page",
    per_page=100
)
```

### DataTransformer

```python
from src.etl.transformer import DataTransformer

transformer = DataTransformer()

# Transformar JSON a DataFrame
df = transformer.transform(
    data=raw_data,
    add_load_datetime=True,
    flatten=False
)

# Validar esquema
transformer.validate_schema(df, ['id', 'name', 'email'])

# Chequeos de calidad
results = transformer.data_quality_checks(df)
```

### BigQueryLoader

```python
from src.etl.loader import BigQueryLoader

loader = BigQueryLoader(
    project_id="my-gcp-project",
    dataset_id="my_dataset"
)

# Cargar datos
result = loader.load(
    df=df,
    table_id="my_table",
    if_exists="append"
)
```
