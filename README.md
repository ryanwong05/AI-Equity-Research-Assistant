# AI Equity Research Assistant

## Overview

AI Equity Research Assistant is a Python-based stock research tool that analyzes multiple public companies and generates preliminary Buy / Hold / Sell recommendations with explanations.

The goal is not to predict short-term stock prices, but to help investors quickly identify companies worth deeper research.

## Core Features

- Analyze multiple stock tickers at once
- Collect financial data using Yahoo Finance
- Evaluate key financial metrics
- Generate rule-based Buy / Hold / Sell ratings
- Explain the reasons behind each rating
- Display results in a Streamlit dashboard

## Project Structure

```text
AI Equity Research Assistant/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── collectors/
│   └── yahoo.py
│
├── analysis/
│   └── financial.py
│
├── scoring/
│   └── scorer.py
│
├── utils/
│   └── formatters.py
│
├── data/
├── frontend/
└── tests/