# tests/test_enricher.py
import pandas as pd
import numpy as np
import pytest
from core.enricher import enrich_hardware_data


class TestEnricher:
    # tests/test_enricher.py
    def test_enrich_with_valid_and_invalid_mac(self, mock_vendor_db, sample_dataframe):
        # Вызов
        result = enrich_hardware_data(sample_dataframe.copy(), mock_vendor_db)

        # Проверки
        assert "mac_valid" in result.columns
        assert "vendor" in result.columns

        # Первая строка: валидный MAC → vendor = "TestVendor"
        assert bool(result.loc[0, "mac_valid"]) is True
        assert result.loc[0, "vendor"] == "TestVendor"

        # Вторая строка: невалидный MAC → vendor = "unknown"
        assert not result.loc[1, "mac_valid"]
        assert result.loc[1, "vendor"] == "unknown"

        # Пустой MAC
        assert not result.loc[2, "mac_valid"]
        assert result.loc[2, "vendor"] == "unknown"

    def test_enrich_without_mac_column(self, mock_vendor_db):
        df = pd.DataFrame(
            {"name": ["router1", "switch1"], "ip": ["1.1.1.1", "2.2.2.2"]}
        )
        result = enrich_hardware_data(df, mock_vendor_db)

        # Никаких колонок vendor/mac_valid не добавлено
        assert "vendor" not in result.columns
        assert "mac_valid" not in result.columns
        assert list(result.columns) != ["name", "ip"]

    def test_enrich_with_ip_validation(self, mock_vendor_db):
        """Тестируем валидацию IP при наличии двух строк."""
        df = pd.DataFrame(
            {
                "mac": ["00:1e:4a:00:00:01", "b8:27:eb:01:02:03"],
                "ip": ["192.168.1.1", "999.999.999.999"],
            }
        )

        result = enrich_hardware_data(df, mock_vendor_db)

        assert "ip_valid" in result.columns
        assert result.loc[0, "ip_valid"]
        assert not result.loc[1, "ip_valid"]

    def test_empty_dataframe(self, mock_vendor_db):
        df = pd.DataFrame()
        result = enrich_hardware_data(df, mock_vendor_db)
        assert result.empty

    def test_nan_values_handled(self, mock_vendor_db):
        df = pd.DataFrame({"mac": [None, "00:1e:4a:00:00:01"], "ip": [None, "1.1.1.1"]})
        result = enrich_hardware_data(df, mock_vendor_db)
        assert not result.loc[0, "mac_valid"]
        assert result.loc[0, "vendor"] == "unknown"
        assert pd.isna(result.loc[0, "ip"])  # осталось как есть
