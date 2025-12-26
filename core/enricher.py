# core/enricher.py
import pandas as pd
from .validators import is_valid_mac, is_valid_ip


async def enrich_hardware_data(df: pd.DataFrame, vendor_db) -> pd.DataFrame:
    if df.empty:
        return df

    df = df.fillna("").astype(str).copy()

    if "mac" in df.columns:
        df["mac"] = df["mac"].str.strip().str.lower()
        df["mac_valid"] = df["mac"].apply(is_valid_mac)

        vendors = []
        for mac in df["mac"]:
            if is_valid_mac(mac):
                # ✅ await здесь — потому что lookup_vendor асинхронный
                vendor = await vendor_db.lookup_vendor(mac)
            else:
                vendor = "unknown"
            vendors.append(vendor)
        df["vendor"] = vendors

    if "ip" in df.columns:
        df["ip"] = df["ip"].str.strip()
        df["ip_valid"] = df["ip"].apply(is_valid_ip)

    return df
