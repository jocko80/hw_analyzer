# config.py
from pathlib import Path
import os

# Пути — можно переопределить через переменные окружения
# INPUT_FILE = Path(os.getenv("INPUT_FILE", "data/input/hardware.ods"))
INPUT_FILE = Path(os.getenv("INPUT_FILE", "data/input/hardware.xlsx"))  # можно и .ods
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "data/cleaned"))
OUTPUT_BASE = os.getenv("OUTPUT_BASE", "hardware_clean")

APP_NAME = "Hardware Analyzer"
