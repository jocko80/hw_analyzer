# main.py
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse

from typing import Optional


from pathlib import Path
import shutil
import logging

from config import APP_NAME, OUTPUT_DIR, OUTPUT_BASE
from core.loader import load_hardware_data
from core.enricher import enrich_hardware_data
from core.vendor_db import VendorDB
from core.exporter import export_data
from utils import run_in_thread
from fastapi.staticfiles import StaticFiles


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title=APP_NAME, version="0.1.0")

# Создаём экземпляр VendorDB
vendor_db = VendorDB()

# Раздача статических файлов
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def get_ui():
    return FileResponse("static/index.html")


@app.on_event("startup")
async def startup_event():
    await vendor_db.ensure_up_to_date()


@app.get("/health")
def health_check():
    return {"status": "healthy", "app": APP_NAME}


@app.get("/enrich/")
def enrich_info():
    return {
        "error": "Используй POST для загрузки файла",
        "usage": "См. главную страницу /",
    }


@app.post("/enrich/")
async def enrich_file(
    file: UploadFile = File(...),
    format: str = Query("json", description="Формат ответа: json или html"),
):

    logger.info(f"Получен файл: {file.filename}")
    # Проверяем формат файла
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

        sheets = await run_in_thread(load_hardware_data, temp_path)

        enriched_sheets = {}
        for name, df in sheets.items():
            enriched_df = await enrich_hardware_data(df, vendor_db)
            enriched_sheets[name] = enriched_df

        await run_in_thread(export_data, enriched_sheets, OUTPUT_DIR, OUTPUT_BASE)

        # Подготавливаем результат
        result = {
            "processed": len(enriched_sheets),
            "sheets": [
                {"name": name, "rows": len(df)} for name, df in enriched_sheets.items()
            ],
            "saved_to": str(OUTPUT_DIR),
            "format": temp_path.suffix.lower().lstrip("."),
        }

        logger.info(f"Успешно обработано: {result}")

        # 🔽 Новый формат: HTML-таблицы
        if format == "html":
            html_tables = "<h2>Результаты обогащения</h2>"
            for sheet_name, df in enriched_sheets.items():
                html_tables += f"<h3>📋 {sheet_name}</h3>"
                html_tables += df.to_html(
                    table_id=f"table-{sheet_name}",
                    classes="data",
                    border=0,
                    index=False,
                )
                html_tables += "<hr>"

            full_html = f"""
            <html>
            <head>
                <title>Результаты</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 40px; }}
                    table.data {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                    table.data th, table.data td {{
                        border: 1px solid #ddd; padding: 8px; text-align: left;
                    }}
                    table.data th {{ background-color: #f2f2f2; }}
                    hr {{ border: 1px solid #eee; }}
                </style>
            </head>
            <body>
                <a href="/">← Назад</a>
                {html_tables}
            </body>
            </html>
            """
            return HTMLResponse(
                content=full_html, status_code=200, media_type="text/html"
            )

        # Стандартный JSON
        return JSONResponse(content=result)

    except Exception as e:
        logger.error(f"Ошибка обработки: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка обработки: {str(e)}")
