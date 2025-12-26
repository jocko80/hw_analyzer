# core/validators.py
import re
import ipaddress


def is_valid_mac(mac: str) -> bool:
    if not isinstance(mac, str):
        return False
    cleaned = re.sub(r"[-:.]", "", mac.strip())
    return bool(re.fullmatch(r"[0-9a-fA-F]{12}", cleaned))


def is_valid_ip(ip: str) -> bool:
    if not isinstance(ip, str):
        return False
    try:
        ipaddress.ip_address(ip.strip())
        return True
    except Exception:
        return False
