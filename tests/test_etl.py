"""
Tests unitarios para el pipeline ETL
"""
import pytest
import polars as pl
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock

from src.etl.extractor import APIExtractor
from src.etl.transformer import DataTransformer
from src.etl.loader import BigQueryLoader

# ============ TESTS DE EXTRACTOR ============

class TestAPIExtractor:
    """Tests para APIExtractor"""
    
    @pytest.fixture
    def extractor(self):
        return APIExtractor(api_url="https://api.example.com/data")
    
    def test_extractor_initialization(self, extractor):
        """Verifica la inicialización del extractor"""
        assert extractor.api_url == "https://api.example.com/data"
        assert extractor.timeout == 30
        assert "Content-Type" in extractor.headers
    
    @patch('requests.get')
    def test_extract_success(self, mock_get, extractor):
        """Verifica extracción exitosa"""
        mock_response = Mock()
        mock_response.json.return_value = [
            {"id": 1, "name": "Test 1"},
            {"id": 2, "name": "Test 2"}
        ]
        mock_get.return_value = mock_response
        
        result = extractor.extract()
        
        assert len(result) == 2
        assert result[0]["id"] == 1


class TestDataTransformer:
    """Tests para DataTransformer"""
    
    @pytest.fixture
    def transformer(self):
        return DataTransformer()
    
    @pytest.fixture
    def sample_data(self):
        return [
            {"id": 1, "name": "Alice", "age": 30},
            {"id": 2, "name": "Bob", "age": 25},
            {"id": 3, "name": "Charlie", "age": 35}
        ]
    
    def test_transform_basic(self, transformer, sample_data):
        """Verifica transformación básica"""
        df = transformer.transform(sample_data, add_load_datetime=False)
        
        assert df.height == 3
        assert df.width == 3
        assert "id" in df.columns
        assert "name" in df.columns
        assert "age" in df.columns
    
    def test_transform_adds_load_datetime(self, transformer, sample_data):
        """Verifica que se agrega columna load_datetime"""
        df = transformer.transform(sample_data, add_load_datetime=True)
        
        assert "load_datetime" in df.columns
        assert df.height == 3
    
    def test_validate_schema_success(self, transformer, sample_data):
        """Verifica validación de schema exitosa"""
        df = transformer.transform(sample_data, add_load_datetime=False)
        
        assert transformer.validate_schema(df, ["id", "name", "age"])
    
    def test_validate_schema_missing_columns(self, transformer, sample_data):
        """Verifica error cuando faltan columnas"""
        df = transformer.transform(sample_data, add_load_datetime=False)
        
        with pytest.raises(ValueError):
            transformer.validate_schema(df, ["id", "name", "missing_column"])
    
    def test_data_quality_checks(self, transformer, sample_data):
        """Verifica chequeos de calidad de datos"""
        df = transformer.transform(sample_data, add_load_datetime=False)
        
        results = transformer.data_quality_checks(df)
        
        assert results["total_rows"] == 3
        assert results["total_columns"] == 3
        assert results["duplicates"] == 0
        assert "null_counts" in results
        assert "memory_usage_mb" in results


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=src"])
