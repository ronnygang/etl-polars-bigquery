import requests
import json
from typing import Dict, List, Any
from src.utils.logger import get_logger
from src.config.settings import settings

logger = get_logger(__name__)

class APIExtractor:
    """
    Extrae datos de una API REST en formato JSON
    """
    
    def __init__(self, api_url: str, api_key: str = None, timeout: int = 30):
        """
        Inicializa el extractor de API
        
        Args:
            api_url: URL de la API
            api_key: Clave API (opcional)
            timeout: Timeout en segundos para las requests
        """
        self.api_url = api_url
        self.api_key = api_key or settings.API_KEY
        self.timeout = timeout
        self.headers = self._build_headers()
    
    def _build_headers(self) -> Dict[str, str]:
        """Construye los headers para la request"""
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "ETL-Pipeline/1.0"
        }
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        return headers
    
    def extract(self, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Extrae datos de la API
        
        Args:
            params: Parámetros para la query string
        
        Returns:
            Lista de diccionarios con los datos
            
        Raises:
            requests.exceptions.RequestException: Si hay error en la request
        """
        try:
            logger.info(f"Iniciando extracción de datos desde: {self.api_url}")
            
            response = requests.get(
                self.api_url,
                headers=self.headers,
                params=params,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            
            data = response.json()
            
            # Si la respuesta es un diccionario con una clave 'data' o similar
            if isinstance(data, dict):
                # Buscar claves comunes que contengan los datos
                for key in ['data', 'results', 'items', 'records']:
                    if key in data:
                        data = data[key]
                        break
            
            # Asegurar que es una lista
            if not isinstance(data, list):
                data = [data]
            
            logger.info(f"Extracción exitosa. Registros obtenidos: {len(data)}")
            return data
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error en la extracción de datos: {str(e)}")
            raise
    
    def extract_paginated(self, 
                         page_param: str = "page",
                         per_page_param: str = "per_page",
                         per_page: int = 100) -> List[Dict[str, Any]]:
        """
        Extrae datos de una API con paginación
        
        Args:
            page_param: Nombre del parámetro de página
            per_page_param: Nombre del parámetro de registros por página
            per_page: Cantidad de registros por página
        
        Returns:
            Lista consolidada de todos los datos
        """
        all_data = []
        page = 1
        
        logger.info(f"Iniciando extracción paginada (per_page={per_page})")
        
        while True:
            params = {
                page_param: page,
                per_page_param: per_page
            }
            
            try:
                data = self.extract(params=params)
                
                if not data:
                    logger.info(f"Fin de paginación en página {page}")
                    break
                
                all_data.extend(data)
                logger.info(f"Página {page}: {len(data)} registros obtenidos")
                page += 1
            
            except Exception as e:
                logger.error(f"Error en página {page}: {str(e)}")
                break
        
        logger.info(f"Extracción paginada completada. Total de registros: {len(all_data)}")
        return all_data
