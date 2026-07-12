"""
utils/storage.py

职责：
把股票原始数据保存到本地 JSON 文件，
以及从本地重新读取数据。

这样可以反复修改和测试分析模块，
而不必每次都重新调用 Alpha Vantage API。
"""

import json
from datetime import datetime
from pathlib import Path


# 项目根目录下的 data 文件夹
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def save_stock_data(symbol: str, stock_data: dict) -> Path:
    """
    保存一只股票的数据。

    例如：
    AAPL -> data/AAPL.json
    """
    symbol = symbol.upper().strip()

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    payload = {
        "symbol": symbol,
        "fetched_at": datetime.now().isoformat(timespec="seconds"),
        "data": stock_data,
    }

    file_path = DATA_DIR / f"{symbol}.json"

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(
            payload,
            file,
            ensure_ascii=False,
            indent=2,
        )

    return file_path


def load_stock_data(symbol: str) -> dict | None:
    """
    读取本地保存的数据。

    如果文件不存在，返回 None。
    """
    symbol = symbol.upper().strip()
    file_path = DATA_DIR / f"{symbol}.json"

    if not file_path.exists():
        return None

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def stock_data_exists(symbol: str) -> bool:
    """
    检查某只股票是否已有本地数据。
    """
    symbol = symbol.upper().strip()
    file_path = DATA_DIR / f"{symbol}.json"

    return file_path.exists()