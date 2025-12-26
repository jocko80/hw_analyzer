# core/loader.py
from pathlib import Path
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def load_hardware_data(file_path: Path) -> dict[str, pd.DataFrame]:
    if not file_path.exists():
        raise FileNotFoundError(f"Файл не найден: {file_path}")

    try:
        if file_path.suffix.lower() == ".ods":
            data = pd.read_excel(file_path, engine="odf", sheet_name=None, dtype=str)
            logger.info("Формат: ODS")
        else:
            data = pd.read_excel(file_path, sheet_name=None, dtype=str)
            logger.info(f"Формат: Excel ({file_path.suffix})")

        logger.info(f"Загружено {len(data)} листов")
        return data
    except Exception as e:
        logger.error(f"Ошибка чтения {file_path.suffix}: {e}")
        raise
