FROM python:3.11-slim AS builder

# Установка uv (лучше бинарник, но pip тоже работает)
RUN pip install --no-cache-dir uv

# Копируем pyproject.toml и uv.lock
COPY pyproject.toml uv.lock ./

# Создаём виртуальное окружение
RUN uv venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"


# Копируем исходный код
COPY . .

# Устанавливаем локальный пакет (без зависимостей — они уже установлены)
RUN uv pip install --no-deps --no-cache-dir .

# Финальный образ
FROM python:3.11-slim

# Создаём непривилегированного пользователя
RUN adduser --disabled-password appuser
USER appuser

# Копируем виртуальное окружение
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Рабочая директория
WORKDIR /app
COPY --from=builder --chown=appuser . .

# Проверка (опционально)
RUN python -c "import pandas" || (echo 'Import failed' && exit 1)

CMD ["python", "main.py"]
