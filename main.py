# main.py
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from pathlib import Path
import shutil
import logging

from config import APP_NAME, OUTPUT_DIR, OUTPUT_BASE
from core.loader import load_hardware_data
from core.enricher import enrich_hardware_data
from core.vendor_db import VendorDB
from core.exporter import export_data
from utils import run_in_thread

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title=APP_NAME, version="0.1.0")

# Создаём экземпляр VendorDB
vendor_db = VendorDB()


@app.on_event("startup")
async def startup_event():
    await vendor_db.ensure_up_to_date()


@app.get("/health")
def health_check():
    return {"status": "healthy", "app": APP_NAME}


@app.post("/enrich/")
async def enrich_file(file: UploadFile = File(...)):
    allowed = (".ods", ".xlsx", ".xls")
    if not file.filename.lower().endswith(allowed):
        raise HTTPException(
            status_code=400, detail="Поддерживаемые форматы: .ods, .xlsx, .xls"
        )

    temp_path = Path("data/input") / file.filename
    temp_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with temp_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        logger.info(f"Файл загружен: {temp_path}")

        # Загружаем в потоке — безопасно для ODS
        sheets = await run_in_thread(load_hardware_data, temp_path)

        enriched_sheets = {}
        for name, df in sheets.items():
            enriched_df = await enrich_hardware_data(df, vendor_db)
            enriched_sheets[name] = enriched_df

        # Экспорт в потоке
        await run_in_thread(export_data, enriched_sheets, OUTPUT_DIR, OUTPUT_BASE)

        result = {
            "processed": len(enriched_sheets),
            "sheets": [
                {"name": name, "rows": len(df)} for name, df in enriched_sheets.items()
            ],
            "saved_to": str(OUTPUT_DIR),
            "format": temp_path.suffix.lower().lstrip("."),
        }

        logger.info(f"Успешно обработано: {result}")
        return JSONResponse(content=result)

    except Exception as e:
        logger.error(f"Ошибка обработки: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка обработки: {str(e)}")
