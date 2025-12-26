# utils.py
import asyncio
from concurrent.futures import ThreadPoolExecutor


def run_in_thread(func, *args):
    """Выполняет синхронную функцию в отдельном потоке"""
    with ThreadPoolExecutor() as pool:
        return asyncio.get_event_loop().run_in_executor(pool, func, *args)
