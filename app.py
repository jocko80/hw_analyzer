# app.py
import asyncio
import streamlit as st
import pandas as pd
from pathlib import Path
import os

# Импортируем твои модули
from core.loader import load_hardware_data
from core.enricher import enrich_hardware_data
from core.vendor_db import VendorDB
from core.exporter import export_data
from config import OUTPUT_DIR, OUTPUT_BASE

# Настройка страницы
st.set_page_config(page_title="Hardware Analyzer", layout="wide")
st.title("📄 Hardware Analyzer")


# Инициализация базы вендоров
@st.cache_resource
def get_vendor_db():
    vendor_db = VendorDB()
    return vendor_db


vendor_db = get_vendor_db()

# Проверяем, загружена ли база
if not Path(vendor_db.lookup.cache_path).exists():
    with st.spinner("Загружаю базу вендоров... Это может занять 10–20 секунд"):
        asyncio.run(vendor_db.ensure_up_to_date())
    st.success("✅ База вендоров загружена!")

# Загрузка файла
uploaded_file = st.file_uploader(
    "Загрузите файл .ods, .xlsx или .xls",
    type=["ods", "xlsx", "xls"],
    help="Поддерживаются: OpenDocument (.ods), Excel (.xlsx, .xls)",
)

if uploaded_file:
    # Сохраняем временный файл
    file_ext = uploaded_file.name.split(".")[-1]
    temp_path = Path(f"temp_upload.{file_ext}")

    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    try:
        # 1. Загружаем данные
        with st.spinner("🔍 Загружаю данные из файла..."):
            sheets = load_hardware_data(temp_path)
        st.success(f"✅ Загружено {len(sheets)} листов")

        # 2. Обогащаем каждый лист
        enriched_sheets = {}
        progress_bar = st.progress(0)
        status_text = st.empty()

        for i, (name, df) in enumerate(sheets.items()):
            status_text.text(f"Обогащаем: {name}")
            with st.spinner(f"Лист '{name}'..."):
                enriched_df = asyncio.run(enrich_hardware_data(df, vendor_db))
                enriched_sheets[name] = enriched_df
            progress_bar.progress((i + 1) / len(sheets))

        st.success("✅ Все листы обогащены!")
        progress_bar.empty()
        status_text.empty()

        # 3. Экспортируем в CSV
        with st.spinner("💾 Экспортируем данные..."):
            export_data(enriched_sheets, OUTPUT_DIR, OUTPUT_BASE)
        st.info(f"📁 Данные сохранены в: `{OUTPUT_DIR}`")

        # 4. Показываем результаты
        st.header("📊 Результаты обогащения")

        for sheet_name, df in enriched_sheets.items():
            st.subheader(f"📋 {sheet_name} ({len(df)} строк)")

            # Отображаем таблицу
            st.dataframe(df, use_container_width=True)

            # График: топ-10 вендоров
            if "vendor" in df.columns:
                st.caption("Топ-10 вендоров")
                top_vendors = df["vendor"].value_counts().head(df["vendor"].nunique())
                st.bar_chart(top_vendors)

            # Кнопка: скачать как CSV
            @st.cache_data
            def convert_df(_df):
                return _df.to_csv(index=False).encode("utf-8")

            csv = convert_df(df)
            st.download_button(
                label=f"📥 Скачать {sheet_name}.csv",
                data=csv,
                file_name=f"{sheet_name}.csv",
                mime="text/csv",
                key=sheet_name,
            )

        # 5. Дополнительно: статистика
        st.sidebar.header("📈 Статистика")
        total_rows = sum(len(df) for df in enriched_sheets.values())
        st.sidebar.write(f"**Всего строк**: {total_rows}")
        st.sidebar.write(f"**Обработано листов**: {len(enriched_sheets)}")

        if "vendor" in df.columns:
            vendor_count = df["vendor"].nunique()
            st.sidebar.write(f"**Уникальных вендоров**: {vendor_count}")

    except Exception as e:
        st.error("❌ Произошла ошибка при обработке файла")
        st.exception(e)
        st.code(str(e), language="python")
