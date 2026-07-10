"""
app.py

==============================
AI Equity Research Assistant
Frontend Controller
==============================

职责（Responsibility）：
1. 接收用户输入（股票代码）
2. 调用 Data Collector 获取数据
3. 将结果展示到网页
4. 处理异常并提示用户

注意：
app.py 只负责"展示（Presentation Layer）"。

它不负责：
❌ 获取股票数据
❌ 分析股票
❌ 调用 AI
❌ 计算评分

这些工作都会交给其它模块完成。

项目流程：

用户输入股票代码
        │
        ▼
app.py
        │
        ▼
collectors/alpha.py
        │
        ▼
Alpha Vantage API
        │
        ▼
返回 Python Dictionary
        │
        ▼
app.py 显示网页
"""

import streamlit as st
# Streamlit：负责网页前端。

from collectors.alpha import get_stock_data
# 从 Data Collector 导入获取股票数据的函数。


# ==============================
# 页面标题
# ==============================

st.title("AI Equity Research Assistant")


# ==============================
# 用户输入股票代码
# ==============================

ticker = st.text_input(
    "Stock Ticker",
    "AAPL"
)

# text_input 会返回用户输入的字符串。
# 默认值设为 AAPL。


# ==============================
# 点击按钮开始分析
# ==============================

if st.button("Analyze"):

    try:

        # 清理用户输入：
        # upper() -> 全部转大写
        # strip() -> 去除首尾空格
        ticker = ticker.upper().strip()

        # 调用 Alpha Collector 获取数据
        info = get_stock_data(ticker)

        # 显示返回的数据
        st.write(info)

    except Exception as e:

        # 如果 API 请求失败
        st.error("Alpha Vantage 数据获取失败。")

        # 开发阶段显示详细错误
        st.write(e)

        # 产品正式上线后：
        # 可以删除 st.write(e)
        # 避免用户看到内部错误信息。