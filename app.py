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

两个主要操作：

1. Fetch / Refresh Data
   调用 Alpha Vantage，并把结果保存到本地。

2. Analyze Saved Data
   读取本地数据并运行分析，不调用 Alpha Vantage。
"""

import streamlit as st

from analysis.fundamental import analyze_fundamental
from collectors.alpha import get_stock_data
from utils.storage import load_stock_data, save_stock_data


st.title("AI Equity Research Assistant")

ticker = st.text_input(
    "Stock Ticker",
    "AAPL",
)

ticker = ticker.upper().strip()


# 两个按钮并排显示
fetch_column, analyze_column = st.columns(2)


with fetch_column:
    fetch_clicked = st.button(
        "Fetch / Refresh Data",
        use_container_width=True,
    )


with analyze_column:
    analyze_clicked = st.button(
        "Analyze Saved Data",
        use_container_width=True,
    )


# ==============================
# 按钮一：重新请求并保存数据
# ==============================

if fetch_clicked:
    try:
        if not ticker:
            raise ValueError("请输入股票代码。")

        with st.spinner("正在从 Alpha Vantage 获取数据..."):
            stock_data = get_stock_data(ticker)

        file_path = save_stock_data(
            ticker,
            stock_data,
        )

        st.success(
            f"{ticker} 数据获取成功，并已保存到 {file_path.name}"
        )

        st.subheader("Fetched Data")
        st.write(stock_data)

    except Exception as error:
        st.error("股票数据获取失败。")
        st.exception(error)


# ==============================
# 按钮二：读取本地数据并分析
# ==============================

if analyze_clicked:
    try:
        if not ticker:
            raise ValueError("请输入股票代码。")

        saved_record = load_stock_data(ticker)

        if saved_record is None:
            st.warning(
                f"没有找到 {ticker} 的本地数据，"
                "请先点击 Fetch / Refresh Data。"
            )

        else:
            stock_data = saved_record["data"]
            fetched_at = saved_record["fetched_at"]

            analysis_result = analyze_fundamental(
                stock_data
            )

            st.caption(
                f"本地数据获取时间：{fetched_at}"
            )

            st.subheader("Fundamental Analysis")
            # st.write 会把整个字典一次性展示
            st.write(analysis_result)

            st.subheader("Analysis Summary")
            # 只有markdown 会用文本格式展示它，\n\n 会变成真正的分段
            st.markdown(analysis_result["summary"])

            with st.expander("查看保存的原始数据"):
                st.write(stock_data)

    except Exception as error:
        st.error("基本面分析失败。")
        st.exception(error)