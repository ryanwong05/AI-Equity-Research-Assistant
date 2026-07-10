import os
import requests
# dotenv: 帮python读env文件的东西
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("ALPHA_VANTAGE_API_KEY")

if not api_key:
    raise ValueError("没有读取到 ALPHA_VANTAGE_API_KEY")

params = {
    "function": "GLOBAL_QUOTE",
    "symbol": "AAPL",
    "apikey": api_key,
}

response = requests.get(
    "https://www.alphavantage.co/query",
    params=params,
    timeout=20,
)

response.raise_for_status()
data = response.json()

print(data)