"""
alpha.py

职责（Responsibility）：
负责与 Alpha Vantage API 通信，并获取股票数据。

工作流程：

用户输入股票代码
        ↓
get_global_quote("AAPL")
        ↓
requests 向 Alpha Vantage 发送 HTTP 请求
        ↓
API 返回 JSON 数据
        ↓
转换成 Python Dictionary
        ↓
返回给 app.py

设计思想：
- alpha.py 只负责获取数据（Data Layer）
- 不负责分析
- 不负责网页展示
- 不负责 AI 总结

遵循 Single Responsibility Principle（单一职责原则）。
"""

"""
collectors/alpha.py

职责：
从 Alpha Vantage 获取股票行情和公司基本面数据，
并把第三方 API 返回的数据整理成项目统一格式。
"""

import os
from typing import Any

import requests
from dotenv import load_dotenv


load_dotenv()

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
BASE_URL = "https://www.alphavantage.co/query"


def _to_float(value: Any) -> float | None:
    """
    尝试把 API 返回值转换成 float。

    Alpha Vantage 有时会返回：
    "316.2200"
    "None"
    "-"
    ""

    无法转换时返回 None，避免程序直接崩溃。
    """
    try:
        if value in (None, "", "None", "-"):
            return None

        return float(str(value).replace("%", "").replace(",", ""))

    except (TypeError, ValueError):
        return None


def _to_int(value: Any) -> int | None:
    """
    尝试把 API 返回值转换成 int。
    无法转换时返回 None。
    """
    try:
        if value in (None, "", "None", "-"):
            return None

        return int(float(str(value).replace(",", "")))

    except (TypeError, ValueError):
        return None


def _request_alpha_vantage(function: str, symbol: str) -> dict:
    """
    向 Alpha Vantage 发送通用请求。

    function:
        GLOBAL_QUOTE
        OVERVIEW
        TIME_SERIES_DAILY
        等接口名称

    symbol:
        股票代码，例如 AAPL
    """
    if not API_KEY:
        raise ValueError("没有读取到 ALPHA_VANTAGE_API_KEY")

    params = {
        "function": function,
        "symbol": symbol,
        "apikey": API_KEY,
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=20,
    )

    response.raise_for_status()

    data = response.json()

    # Alpha Vantage 达到额度限制时，可能返回 Information 或 Note。
    if "Information" in data:
        raise RuntimeError(data["Information"])

    if "Note" in data:
        raise RuntimeError(data["Note"])

    if "Error Message" in data:
        raise ValueError(data["Error Message"])

    return data


def get_global_quote(symbol: str) -> dict:
    """
    获取股票最新行情，并整理成统一格式。
    """
    symbol = symbol.upper().strip()

    data = _request_alpha_vantage(
        function="GLOBAL_QUOTE",
        symbol=symbol,
    )

    quote = data.get("Global Quote", {})

    if not quote:
        raise ValueError(f"没有找到股票 {symbol} 的行情数据")

    return {
        "symbol": quote.get("01. symbol"),
        "open": _to_float(quote.get("02. open")),
        "high": _to_float(quote.get("03. high")),
        "low": _to_float(quote.get("04. low")),
        "price": _to_float(quote.get("05. price")),
        "volume": _to_int(quote.get("06. volume")),
        "latest_trading_day": quote.get("07. latest trading day"),
        "previous_close": _to_float(
            quote.get("08. previous close")
        ),
        "change": _to_float(quote.get("09. change")),
        "change_percent": _to_float(
            quote.get("10. change percent")
        ),
    }


def get_company_overview(symbol: str) -> dict:
    """
    获取公司基本信息、估值和盈利能力指标。
    """
    symbol = symbol.upper().strip()

    data = _request_alpha_vantage(
        function="OVERVIEW",
        symbol=symbol,
    )

    if not data or "Symbol" not in data:
        raise ValueError(f"没有找到股票 {symbol} 的公司概览数据")

    return {
        "symbol": data.get("Symbol"),
        "name": data.get("Name"),
        "description": data.get("Description"),
        "exchange": data.get("Exchange"),
        "currency": data.get("Currency"),
        "country": data.get("Country"),
        "sector": data.get("Sector"),
        "industry": data.get("Industry"),

        # 公司规模
        "market_cap": _to_int(data.get("MarketCapitalization")),

        # 估值
        "pe_ratio": _to_float(data.get("PERatio")),
        "peg_ratio": _to_float(data.get("PEGRatio")),
        "price_to_book": _to_float(data.get("PriceToBookRatio")),
        "price_to_sales": _to_float(
            data.get("PriceToSalesRatioTTM")
        ),
        "ev_to_ebitda": _to_float(data.get("EVToEBITDA")),

        # 盈利与成长
        "eps": _to_float(data.get("EPS")),
        "revenue_per_share": _to_float(
            data.get("RevenuePerShareTTM")
        ),
        "profit_margin": _to_float(data.get("ProfitMargin")),
        "operating_margin": _to_float(
            data.get("OperatingMarginTTM")
        ),
        "return_on_assets": _to_float(
            data.get("ReturnOnAssetsTTM")
        ),
        "return_on_equity": _to_float(
            data.get("ReturnOnEquityTTM")
        ),
        "quarterly_earnings_growth": _to_float(
            data.get("QuarterlyEarningsGrowthYOY")
        ),
        "quarterly_revenue_growth": _to_float(
            data.get("QuarterlyRevenueGrowthYOY")
        ),

        # 风险与价格区间
        "beta": _to_float(data.get("Beta")),
        "week_52_high": _to_float(data.get("52WeekHigh")),
        "week_52_low": _to_float(data.get("52WeekLow")),
        "analyst_target_price": _to_float(
            data.get("AnalystTargetPrice")
        ),

        # 股息
        "dividend_per_share": _to_float(
            data.get("DividendPerShare")
        ),
        "dividend_yield": _to_float(data.get("DividendYield")),
    }


def get_stock_data(symbol: str) -> dict:
    """
    获取一只股票目前用于 MVP 分析的数据。

    当前包含：
    1. 最新行情 quote
    2. 公司概览 overview
    """
    symbol = symbol.upper().strip()

    return {
        "quote": get_global_quote(symbol),
        "overview": get_company_overview(symbol),
    }