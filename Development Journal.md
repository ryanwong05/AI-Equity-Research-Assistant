# AI Equity Research Assistant Development Journal

---

# 2026-07-08

## 🎯 今日目标

正式启动 AI Equity Research Assistant 项目。

希望最终做出一个能够：

- 获取股票数据
- 自动分析基本面
- 自动分析新闻
- AI 总结投资观点
- 通过网页展示结果

的完整 AI 股票分析助手。

---

## 今天完成了什么

### 1. 项目正式开始

建立了整个项目。

学习到：

一个 AI 项目并不是只有一个 app.py。

随着功能越来越多，需要提前规划好目录结构。

目前项目结构：

```
analysis/
collectors/
data/
frontend/
scoring/
tests/
utils/
```

以后不同模块分别负责不同工作。

这样后续增加新闻分析、AI 总结、数据库，都不会互相影响。

---

### 2. 明确整个系统流程

第一次真正开始理解：

```
用户输入股票代码
        ↓
数据获取(Data Collector)
        ↓
数据分析(Analysis)
        ↓
评分(Scoring)
        ↓
网页展示(Streamlit)
```

以前一直觉得 AI 就是一段代码。

今天第一次意识到：

AI 项目其实是很多模块共同工作的系统。

---

### 3. 建立 GitHub 仓库

学习内容：

为什么要使用 Git。

Git 不只是备份。

它真正的作用是：

- 保存开发历史
- 回滚错误
- 多人协作
- 云端同步

以后整个项目都会放在 GitHub 上持续开发。

---

### 4. 学会 requirements.txt

第一次理解：

requirements.txt

不是代码。

而是告诉别人：

"这个项目需要哪些 Python Library。"

别人只需要：

```
pip install -r requirements.txt
```

整个开发环境就可以快速恢复。

这是 Python 项目的标准做法。

---

## 今天最大的收获

以前：

我觉得写项目就是一直往 app.py 里面写代码。

现在：

开始意识到：

真正的软件开发，需要先设计整个系统，而不是先写代码。

---

## 明天计划

开始接入股票数据。

# 2026-07-09

## 🎯 今日目标

让 AI Assistant 能够真正获取股票数据。

---

## 今天完成了什么

### 1. 接入 Yahoo Finance

最开始选择使用：

```
yfinance
```

原因：

- 免费
- 使用简单
- 社区很多教程

最初成功获取到了股票数据。

例如：

```
AAPL
TSM
NVDA
```

可以读取：

- 公司名称
- 市值
- PE
- EPS
- 收盘价

第一次真正让 AI Assistant "拥有了数据"。

---

### 2. 理解 app.py 的职责

开始重新理解：

app.py 不应该负责所有事情。

它真正负责的是：

```
网页
↓

用户输入

↓

按钮点击

↓

调用其它模块
```

它更像：

整个项目的控制中心(Control Layer)。

而不是负责分析股票。

以后尽量不要把业务逻辑写进 app.py。

---

### 3. 理解 yahoo.py 的职责

新建：

```
collectors/yahoo.py
```

它的职责只有一个：

```
获取股票数据
```

例如：

```
AAPL
↓

Yahoo API

↓

Python Dictionary
```

然后把数据返回给 app.py。

这样以后如果：

Yahoo

↓

Finnhub

↓

Polygon

↓

Alpha Vantage

只需要修改：

```
yahoo.py
```

整个网页完全不用修改。

第一次真正理解：

"模块化设计（Modular Design）"

---

## 今天遇到的最大问题

### Yahoo Finance Rate Limit

随着不断测试：

Yahoo 返回：

```
429 Too Many Requests
```

也就是：

```
YFRateLimitError
```

项目第一次遇到了真正的工程问题。

不是代码不会写。

而是：

数据源开始限制访问。

这让我意识到：

开发 AI 产品时，

代码只是其中一部分。

数据源的稳定性同样重要。

---

## 排查过程

今天尝试了很多方法：

- 修改 requests
- 降低请求速度
- 查看 yfinance 源码
- 更换 headers
- 重启程序

最后发现：

真正的问题来自：

Yahoo 官方限流。

并不是代码 Bug。

---

## 今天最大的收获

今天最大的成长不是学会 Yahoo。

而是第一次理解：

软件开发很多时候不是：

"代码写错了。"

而是：

"第三方服务出现限制。"

以后遇到 Bug，

第一件事应该判断：

到底是：

自己的代码

还是：

外部服务。

不要急着修改代码。

---

## 明天计划

寻找更加稳定的数据源。

考虑：

- Alpha Vantage
- Finnhub
- Polygon


# 2026-07-10
1. venv：管理这个项目安装了哪些 Python 库（比如 requests、streamlit、alpha_vantage）。
2. .env：管理这个项目的配置和秘密信息（API Key、密码等）。
3. requirements.txt：记录这个项目依赖了哪些 Python 库，方便别人一键安装。

## Progress

Today I built the basic framework for the AI Equity Research Assistant.

The project now includes three main components:

1. **Company Data Storage**
   - Created a local data storage structure for saving company fundamental data.
   - Added support for storing previously fetched data so that analysis can be repeated without consuming additional API requests.
   - Separated data fetching from data analysis.

2. **Fundamental Analysis**
   - Built the initial `fundamental.py` module.
   - Added functions for cleaning and converting raw financial data.
   - Created the basic framework for evaluating valuation, profitability, growth, debt, and return on equity.
   - Prepared the analysis module to work with locally saved company data.

3. **News Collector**
   - Created the initial news collector structure.
   - Added a recurring collection cycle that can run automatically at a configurable interval.
   - Added local SQLite storage for collected news.
   - Implemented URL-based deduplication to prevent the same article from being saved repeatedly.
   - Tested GDELT as an initial news source, but found that broad company searches were unstable and frequently exceeded the server-side query time limit.
   - Decided to keep the collector architecture while replacing GDELT with a more reliable news source such as Google News RSS.

## Current Project Structure

```text
Data Source
    ↓
Collector / Fetcher
    ↓
Local Storage
    ↓
Fundamental or News Analysis
    ↓
Streamlit Interface
```


# 2026-07-11

### Progress

Today I updated and improved the fundamental analysis module.

### Fundamental Analysis Updates

- Refined the structure of `fundamental.py`.
- Improved the handling of missing, invalid, and differently formatted financial data.
- Updated the data cleaning process so values can be converted into a consistent numerical format before analysis.
- Improved the logic used to evaluate:
  - Valuation
  - Profitability
  - Revenue growth
  - Debt levels
  - Return on equity
- Made the analysis output clearer and easier to connect to the Streamlit interface.
- Continued separating raw company data from the analysis logic so the same saved data can be analyzed repeatedly without making another API request.

### Core of the Fundamental Analysis Module

The core of the module is to transform raw financial data into a consistent and explainable analysis result.

The process has three main stages:

```
text
Raw company data
    ↓
Clean and normalize each financial value
    ↓
Apply analysis rules and generate explanations
```