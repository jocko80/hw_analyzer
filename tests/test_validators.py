# tests/test_validators.py
import pytest
from core.validators import is_valid_mac, is_valid_ip


@pytest.mark.parametrize(
    "mac,expected",
    [
        ("00:1E:4A:00:00:01", True),
        ("00-1E-4A-00-00-01", True),
        ("invalid", False),
        ("", False),
    ],
)
def test_mac_parametrized(mac, expected):
    assert is_valid_mac(mac) is expected


class TestValidators:
    def test_valid_mac_formats(self):
        assert is_valid_mac("00:1E:4A:00:00:01") is True
        assert is_valid_mac("00-1E-4A-00-00-01") is True
        assert is_valid_mac("001E4A000001") is True
        assert is_valid_mac("b8:27:eb:01:02:03") is True

    def test_invalid_mac(self):
        assert is_valid_mac("00:1E:4G:00:00:01") is False  # G не hex
        assert is_valid_mac("123") is False
        assert is_valid_mac("00:1E:4A:00") is False
        assert is_valid_mac(None) is False
        assert is_valid_mac("") is False
        assert is_valid_mac("   ") is False

    def test_valid_ip(self):
        assert is_valid_ip("192.168.1.1") is True
        assert is_valid_ip("10.0.0.5") is True
        assert is_valid_ip("2001:db8::1") is True
        assert is_valid_ip(" ::1 ") is True

    def test_invalid_ip(self):
        assert is_valid_ip("999.999.999.999") is False
        assert is_valid_ip("abc.def") is False
        assert is_valid_ip("") is False
        assert is_valid_ip(None) is False
        assert is_valid_ip("192.168.1.0.1") is False
