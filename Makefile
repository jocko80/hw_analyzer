# Makefile — удобные команды для разработки
# В Makefile все команды должны начинаться с символа табуляции (\t), а не пробелов.
# 

# Цвета для вывода
GREEN  := $(shell tput -Txterm setaf 2)
YELLOW := $(shell tput -Txterm setaf 3)
RESET  := $(shell tput -Txterm sgr0)

# .PHONY
# Она говорит make, что перечисленные цели — файксы (не настоящие файлы), 
# и их не нужно проверять на наличие файла в системе.
 
.PHONY: help install test coverage run dev format lint check clean

help:
	@echo ''
	@echo '🚀 Доступные команды:'
	@echo '  help         Показать это сообщение'
	@echo '  install      Установить зависимости'
	@echo '  test         Запустить тесты'
	@echo '  coverage     Показать покрытие кода'
	@echo '  run          Запустить основное приложение (main.py)'
	@echo '  dev          Запустить веб-сервер в dev-режиме (Uvicorn)'
	@echo '  format       Отформатировать код (ruff)'
	@echo '  lint         Проверить стиль кода (ruff)'
	@echo '  check        Проверить стиль и форматирование'
	@echo '  clean        Очистить временные файлы и кэш'
	@echo ''

install:
	@echo "${GREEN}📦 Устанавливаем зависимости...${RESET}"
	uv venv .venv || true
	uv pip install -e .[all]

test:
	@echo "${GREEN}🧪 Запускаем тесты...${RESET}"
	uv run pytest -v

coverage:
	@echo "${GREEN}🧪 Покрытие кода...${RESET}"
	uv run pytest --cov=core --cov-report=term-missing

run:
	@echo "${GREEN}🔍 Запуск hw-analyzer...${RESET}"
	uv run python main.py

dev:
	@echo "${GREEN}💻 Запуск в dev-режиме (Uvicorn)...${RESET}"
	uv run uvicorn web.main:app --reload --host 0.0.0.0 --port 8000

format:
	@echo "${GREEN}✨ Форматируем код (Ruff)...${RESET}"
	uv run ruff format .

lint:
	@echo "${GREEN}🔍 Запуск линтера (Ruff)...${RESET}"
	uv run ruff check .

check:
	@echo "${GREEN}✅ Проверяем стиль и форматирование...${RESET}"
	uv run ruff check . && uv run ruff format . --check

clean:
	@echo "${GREEN}🧹 Удаляем кэш и временные файлы...${RESET}"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf .ruff_cache