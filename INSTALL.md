# Guía de Instalación y Configuración del Proyecto ETL

## Requisitos Previos

- Python 3.10 o superior
- pip (gestor de paquetes de Python)
- Git (opcional)
- Cuenta de Google Cloud con BigQuery habilitado

## Paso 1: Preparar el Ambiente

### Crear un ambiente virtual

```bash
# En Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# En macOS/Linux
python -m venv venv
source venv/bin/activate
```

### Instalar dependencias

```bash
pip install -r requirements.txt
```

## Paso 2: Configurar Variables de Entorno

1. Copiar el archivo `.env.example` a `.env`:
```bash
cp .env.example .env
```

2. Editar el archivo `.env` con tus credenciales:

```env
# Google Cloud Configuration
GOOGLE_APPLICATION_CREDENTIALS=./credentials.json
PROJECT_ID=tu-proyecto-gcp
DATASET_ID=tu_dataset
TABLE_ID=tu_tabla

# API Configuration
API_URL=https://tu-api.com/data
API_KEY=tu-api-key
REQUEST_TIMEOUT=30

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/etl.log
```

## Paso 3: Configurar Google Cloud Credentials

### Obtener archivo de credenciales

1. Ir a [Google Cloud Console](https://console.cloud.google.com/)
2. Crear o seleccionar un proyecto
3. Habilitar la API de BigQuery
4. Crear una cuenta de servicio (IAM & Admin > Service Accounts)
5. Crear una clave JSON y descargarla
6. Guardar el archivo como `credentials.json` en la raíz del proyecto

## Paso 4: Ejecutar el Pipeline

### Opción 1: Ejecutar desde terminal

```bash
python main.py
```

### Opción 2: Ver los ejemplos

```bash
python examples.py
```

## Paso 5: Ejecutar Tests

```bash
# Ejecutar todos los tests
pytest tests/test_etl.py -v

# Ejecutar con cobertura
pytest tests/test_etl.py -v --cov=src
```
