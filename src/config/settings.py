import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class Settings:
    """Configuración centralizada del proyecto"""
    
    # Google Cloud Configuration
    GOOGLE_APPLICATION_CREDENTIALS = os.getenv(
        "GOOGLE_APPLICATION_CREDENTIALS",
        "./credentials.json"
    )
    PROJECT_ID = os.getenv("PROJECT_ID", "your-gcp-project-id")
    DATASET_ID = os.getenv("DATASET_ID", "your_dataset_id")
    TABLE_ID = os.getenv("TABLE_ID", "your_table_id")
    
    # API Configuration
    API_URL = os.getenv("API_URL", "https://api.example.com/data")
    API_KEY = os.getenv("API_KEY", "")
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
    
    # Logging Configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/etl.log")
    
    @classmethod
    def validate(cls):
        """Valida que las configuraciones necesarias estén presentes"""
        required_fields = ["PROJECT_ID", "DATASET_ID", "TABLE_ID", "API_URL"]
        for field in required_fields:
            value = getattr(cls, field)
            if value == "your-gcp-project-id" or not value:
                raise ValueError(f"Variable {field} no está configurada correctamente en .env")

settings = Settings()
