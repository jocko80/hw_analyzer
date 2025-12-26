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

        # 4. Показываем результаты с поиском
        st.header("📊 Результаты обогащения")

        for sheet_name, df in enriched_sheets.items():
            st.subheader(f"📋 {sheet_name} ({len(df)} строк)")

            # Копия для фильтрации
            filtered_df = df.copy()

            # Поле поиска по MAC
            search_mac = st.text_input(
                f"🔍 Поиск по MAC-адресу ({sheet_name})",
                key=f"search_{sheet_name}",
                placeholder="Введите часть MAC (например, aa:bb:cc, aabbcc, 00-1A-2B)",
            )

            if search_mac:
                # Убираем разделители и ищем частично
                clean_search = (
                    search_mac.strip().replace(":", "").replace("-", "").lower()
                )
                mask = (
                    filtered_df["mac"]
                    .str.replace(":", "", regex=False)
                    .str.replace("-", "", regex=False)
                    .str.lower()
                    .str.contains(clean_search, na=False)
                )
                filtered_df = filtered_df[mask]
                if len(filtered_df) > 0:
                    st.info(f"✅ Найдено: {len(filtered_df)} строк")
                else:
                    st.warning("❌ Ничего не найдено")

            # Показываем отфильтрованную таблицу
            if not filtered_df.empty:
                st.dataframe(filtered_df, use_container_width=True)
            else:
                if search_mac:
                    st.info("Таблица пуста — попробуйте другой запрос")
                # Не показываем пустую таблицу

            # График: топ-10 вендоров (только если есть vendor и данные)
            if "vendor" in df.columns and len(filtered_df) > 0:
                st.caption("Топ-10 вендоров (в отфильтрованных данных)")
                # top_vendors = filtered_df["vendor"].value_counts().head(10)
                top_vendors = filtered_df["vendor"].value_counts()
                st.bar_chart(top_vendors)

            # Кнопка: скачать отфильтрованные данные
            @st.cache_data
            def convert_df(_df):
                return _df.to_csv(index=False).encode("utf-8")

            csv = convert_df(filtered_df)
            download_label = f"📥 Скачать отфильтрованные данные ({sheet_name}.csv)"
            st.download_button(
                label=download_label,
                data=csv,
                file_name=f"{sheet_name}_filtered.csv",
                mime="text/csv",
                key=f"download_{sheet_name}",
            )

        # 5. Статистика в боковой панели
        st.sidebar.header("📈 Статистика")
        total_rows = sum(len(df) for df in enriched_sheets.values())
        st.sidebar.write(f"**Всего строк**: {total_rows}")
        st.sidebar.write(f"**Обработано листов**: {len(enriched_sheets)}")

        # Подсчёт уникальных вендоров
        all_vendors = pd.concat(
            [df["vendor"] for df in enriched_sheets.values() if "vendor" in df.columns],
            ignore_index=True,
        )
        unique_vendors = all_vendors.nunique()
        st.sidebar.write(f"**Уникальных вендоров**: {unique_vendors}")

    except Exception as e:
        st.error("❌ Произошла ошибка при обработке файла")
        st.exception(e)
    finally:
        # Удаляем временный файл
        if temp_path.exists():
            os.unlink(temp_path)

# Подвал
st.markdown("---")
st.caption(
    "🛠️ Hardware Analyzer | Built with Streamlit | Использует твою FastAPI-логику"
)
