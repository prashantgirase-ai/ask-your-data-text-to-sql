"""Streamlit UI. Run: streamlit run src/app.py"""
import os
import plotly.express as px
import streamlit as st
from db import run_query
from llm import generate_sql, summarize

st.set_page_config(page_title="Ask-Your-Data", layout="wide")
st.title("Ask-Your-Data: text-to-SQL copilot")
if not os.getenv("ANTHROPIC_API_KEY"):
    st.warning("Set ANTHROPIC_API_KEY to enable question answering.")

q = st.text_input("Ask a question about sales", "Which product category had the highest revenue in 2025?")
if st.button("Ask") and q:
    try:
        sql, df, attempts = generate_sql(q, run_query)
    except Exception as e:
        st.error(str(e)); st.stop()
    st.subheader("Generated SQL"); st.code(sql, language="sql")
    if attempts > 1:
        st.caption(f"Self-corrected after {attempts - 1} failed attempt(s).")
    st.dataframe(df, use_container_width=True)
    if len(df.columns) >= 2 and len(df) > 1 and df.iloc[:, -1].dtype.kind in "fi":
        x, y = df.columns[0], df.columns[-1]
        fig = px.line(df, x=x, y=y, markers=True) if "month" in x or "date" in x or "year" in x else px.bar(df, x=x, y=y)
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Insight"); st.write(summarize(q, df))
