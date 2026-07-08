import streamlit as st

st.title("AI Equity Research Assistant")

ticker = st.text_input("Enter stock ticker", "AAPL")

if st.button("Analyze"):
    st.write(f"Analyzing {ticker}...")
    st.success("App is working!")