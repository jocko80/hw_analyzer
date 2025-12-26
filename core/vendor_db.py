from mac_vendor_lookup import AsyncMacLookup
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class VendorDB:
    def __init__(self):
        self.lookup = AsyncMacLookup()

    async def ensure_up_to_date(self):
        cache = Path(self.lookup.cache_path)
        if not cache.exists():
            logger.info("Загружаю базу вендоров...")
            try:
                await self.lookup.update_vendors()
                logger.info("✅ База готова.")
            except Exception as e:
                logger.warning(f"⚠️ Не удалось обновить: {e}")

    async def lookup_vendor(self, mac: str) -> str:
        try:
            if not mac or mac.strip() == "":
                return "unknown"
            return await self.lookup.lookup(mac)
        except Exception:
            return "unknown"
