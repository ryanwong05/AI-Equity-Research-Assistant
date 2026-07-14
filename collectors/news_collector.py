import hashlib
import sqlite3
import time
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import requests


# =========================
# 基础设置
# =========================

DATABASE_PATH = "news.db"

# 开发时可以使用 5 或 10 秒。
# 正式运行建议改成 300～900 秒。
FETCH_INTERVAL_SECONDS = 900

REQUEST_TIMEOUT_SECONDS = 60

TICKERS = {
    "AAPL": '"Apple Inc"'
    # "NVDA": '"Nvidia" OR "NVDA"',
    # "TSM": '"Taiwan Semiconductor" OR "TSMC" OR "TSM"',
    # "GOOG": '"Google" OR "Alphabet" OR "GOOG"',
    # "MSFT": '"Microsoft" OR "MSFT"',
    # "META": '"Meta Platforms" OR "Facebook" OR "META"',
    # "AMD": '"Advanced Micro Devices" OR "AMD"',
    # "AMZN": '"Amazon" OR "AMZN"',
    # "AVGO": '"Broadcom" OR "AVGO"',
    # "TSLA": '"Tesla" OR "TSLA"',
}

GDELT_API_URL = "https://api.gdeltproject.org/api/v2/doc/doc"


# =========================
# 数据库
# =========================

def create_database() -> None:
    """
    创建本地 SQLite 数据库和 news 表。

    SQLite 不需要单独运行数据库服务器，
    很适合我们现在的 MVP。
    """
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS news (
                id TEXT PRIMARY KEY,
                ticker TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL UNIQUE,
                source TEXT,
                source_domain TEXT,
                published_at TEXT,
                language TEXT,
                image_url TEXT,
                fetched_at TEXT NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_news_ticker
            ON news(ticker)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_news_published_at
            ON news(published_at)
            """
        )

        connection.commit()


def make_article_id(url: str) -> str:
    """
    根据文章 URL 生成稳定的唯一 ID。

    同一条 URL 每次生成的 ID 都一样，
    因此可以用来防止重复保存。
    """
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def save_articles(ticker: str, articles: list[dict[str, Any]]) -> int:
    """
    把文章保存到数据库。

    返回本次真正新增的文章数量。
    已经存在的 URL 会被自动跳过。
    """
    inserted_count = 0
    fetched_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DATABASE_PATH) as connection:
        for article in articles:
            url = article.get("url")

            if not url:
                continue

            article_id = make_article_id(url)
            source_domain = article.get("domain") or urlparse(url).netloc

            cursor = connection.execute(
                """
                INSERT INTO news (
                    id,
                    ticker,
                    title,
                    url,
                    source,
                    source_domain,
                    published_at,
                    language,
                    image_url,
                    fetched_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(url) DO NOTHING
                """,
                (
                    article_id,
                    ticker,
                    article.get("title", "Untitled"),
                    url,
                    article.get("source"),
                    source_domain,
                    article.get("seendate"),
                    article.get("language"),
                    article.get("socialimage"),
                    fetched_at,
                ),
            )

            if cursor.rowcount == 1:
                inserted_count += 1

        connection.commit()

    return inserted_count


# =========================
# 新闻抓取
# =========================

def fetch_company_news(
    ticker: str,
    search_query: str,
    max_records: int = 5,
) -> list[dict[str, Any]]:
    """
    从 GDELT 搜索一家公司的相关新闻。

    这个函数只负责抓取，不负责 AI 分析。
    """
    params = {
        "query": search_query,
        "mode": "ArtList",
        "format": "json",
        "maxrecords": max_records,
        "sort": "DateDesc",
        "timespan": "1h",
    }

    headers = {
        "User-Agent": "AI-Equity-Collector/0.1"
    }

    try:
        response = requests.get(
            GDELT_API_URL,
            params=params,
            headers=headers,
            timeout=(10,30),
        )

        response.raise_for_status()
        data = response.json()

        articles = data.get("articles", [])

        if not isinstance(articles, list):
            print(f"[WARNING] {ticker}: unexpected article format")
            return []

        return articles

    except requests.Timeout:
        print(f"[ERROR] {ticker}: request timed out")
        return []

    except requests.HTTPError as error:
        status_code = error.response.status_code
        print(f"[ERROR] {ticker}: HTTP {status_code}")
        return []

    except requests.RequestException as error:
        print(f"[ERROR] {ticker}: request failed: {error}")
        return []

    except ValueError:
        print(f"[ERROR] {ticker}: response was not valid JSON")
        return []


# =========================
# 单轮抓取
# =========================

def run_collection_cycle() -> None:
    """
    完成一整轮抓取。

    一轮会依次检查 TICKERS 中的所有公司。
    """
    cycle_started_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print()
    print("=" * 60)
    print(f"Collection cycle started: {cycle_started_at}")
    print("=" * 60)

    total_received = 0
    total_inserted = 0

    for ticker, search_query in TICKERS.items():
        articles = fetch_company_news(
            ticker=ticker,
            search_query=search_query,
        )

        inserted_count = save_articles(
            ticker=ticker,
            articles=articles,
        )

        total_received += len(articles)
        total_inserted += inserted_count

        print(
            f"{ticker}: "
            f"received={len(articles)}, "
            f"new={inserted_count}"
        )

        # 避免在同一瞬间连续请求太多次
        time.sleep(1)

    print("-" * 60)
    print(f"Received: {total_received}")
    print(f"New articles saved: {total_inserted}")
    print(f"Database: {DATABASE_PATH}")


# =========================
# 持续运行
# =========================

def run_forever(interval_seconds: int) -> None:
    """
    持续运行 collector。

    按 Ctrl + C 可以停止程序。
    """
    print("News collector started")
    print(f"Tickers: {', '.join(TICKERS.keys())}")
    print(f"Interval: {interval_seconds} seconds")
    print("Press Ctrl + C to stop")

    while True:
        try:
            run_collection_cycle()

        except Exception as error:
            # 单轮出现未知错误时，不让整个程序彻底停止
            print(f"[UNEXPECTED ERROR] {error}")

        print(f"Next cycle in {interval_seconds} seconds...")

        try:
            time.sleep(interval_seconds)

        except KeyboardInterrupt:
            print("\nCollector stopped by user.")
            break


if __name__ == "__main__":
    create_database()
    run_forever(FETCH_INTERVAL_SECONDS)