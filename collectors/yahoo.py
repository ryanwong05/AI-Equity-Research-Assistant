import yfinance as yf


def get_stock_info(ticker):
    stock = yf.Ticker(ticker)
    info = stock.info

    return {
        "name": info.get("longName"),
        "price": info.get("currentPrice"),
        "market_cap": info.get("marketCap"),
        "pe": info.get("trailingPE"),
    }