# core/exporter.py
from pathlib import Path
import pandas as pd
from datetime import datetime
import re
import logging

logger = logging.getLogger(__name__)


def export_data(sheets: dict[str, pd.DataFrame], output_dir: Path, base_name: str):
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    for sheet_name, df in sheets.items():
        safe_name = re.sub(r"[^a-zA-Z0-9_]", "_", sheet_name)
        output_file = output_dir / f"{base_name}_{safe_name}_{timestamp}.csv"
        df.to_csv(output_file, index=False)
        logger.info(f"Сохранено: {output_file}")
