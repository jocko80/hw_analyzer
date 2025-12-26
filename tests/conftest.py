# tests/conftest.py
import pytest
import pandas as pd
from unittest.mock import Mock, patch
from core.vendor_db import VendorDB


# Фикстура: поддельный VendorDB
@pytest.fixture
def mock_vendor_db():
    db = Mock(spec=VendorDB)
    db.lookup = Mock()
    db.lookup.lookup.return_value = "TestVendor"
    return db


# Фикстура: тестовый DataFrame
@pytest.fixture
def sample_dataframe():
    return pd.DataFrame(
        {
            "mac": ["00:1e:4a:00:00:01", "invalid_mac", "", "b8:27:eb:01:02:03"],
            "ip": ["192.168.1.1", "999.999.999.999", "10.0.0.5", "invalid_ip"],
        }
    )
