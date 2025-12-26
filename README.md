# Инструмент для анализа оборудования: определение вендора по MAC, валидация IP/MAC, экспорт в CSV.
 
ЗАДАЧА Изучение принципо разработки SOLID

Анализировать Excel-файл с устройствами (MAC, IP), 
определять вендора по MAC, 
валидировать данные и сохранять в CSV.

# Структура проекта
hw_analyzer/
├── main.py                  # Точка входа
├── config.py                # Конфиг
├── core/
│   ├── validators.py        # Валидация данных
│   ├── enricher.py          # Обогащение (MAC → vendor)
│   ├── loader.py            # Загрузка файлов
│   ├── exporter.py          # Экспорт
│   └── vendor_db.py         # Управление базой вендоров
├── tests/                   # Тесты
│   ├── test_validators.py
│   └── test_enricher.py
├── static/
│   └── index.html          # ← новый файл
└── data/
    ├── input/
    │   └── hardware.ods     # Пример входного файла
    └── cleaned/             # результаты


---
# Установка пакетов для проекта
pip install pandas odfpy mac-vendor-lookup pytest

---
# Запуск
python main.py

# Запуск тестов
python -m unittest discover tests/

# Как запустить тесты pytest

# Запустить все тесты
pytest

# С подробным выводом
pytest -v

# Только тесты валидаторов
pytest tests/test_validators.py

# С остановкой при первой ошибке
pytest -x

# Показать, что вызывается (для дебага)
pytest --capture=no

---
✅ pyproject.toml — управление зависимостями и настройками
✅ pytest-cov — измерение покрытия кода
✅ GitHub Actions — автоматический запуск тестов при коммите

# Запуск тестов + отчёт о покрытии в консоли
pytest --cov=core --cov-report=term-missing

# Генерация HTML-отчёта
pytest --cov=core --cov-report=html:coverage_report

# Открыть в браузере
# linux/mac:
open coverage_report/index.html

---
## 4. ✅ Сборка и запуск
Собрать образ
bash
   `docker build -t hw-analyzer` .
Запустить (без файла)
bash
   `docker run --rm hw-analyzer`
# Ошибка: файл не найден — нормально
Запустить с монтированием данных
bash
# Создайте файл: data/input/hardware.ods
# Или скопируйте тестовый

docker run --rm \
  -v $(pwd)/data:/app/data \
  hw-analyzer
📁 Ваши данные в data/input/ и результаты в data/cleaned/ — на хосте.

5. ✅ Запуск с обновлением базы вендоров (первый запуск)
bash
docker run --rm \
  -v $(pwd)/data:/app/data \
  hw-analyzer
Первый запуск:

Скачает manuf.txt (если нет)
Сохранит в ~/.cache/mac-vendors/oui.txt внутри контейнера
Чтобы сохранить кеш — смонтируйте и кеш:

bash
docker run --rm \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/cache:/root/.cache/mac-vendors \
  hw-analyzer
