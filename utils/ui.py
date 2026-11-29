"""Shared visual system and analytics helpers."""
import streamlit as st
import plotly.express as px
import pandas as pd

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--ink:#e8edff;--muted:#98a4c5;--panel:#131a2c;--line:#26304a;--blue:#65a8ff;--violet:#a98bff}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}
.stApp{background:radial-gradient(ellipse at 10% 0%,#202950 0%,#101626 48%,#0b1020 100%)}
h1,h2,h3{font-family:'Space Grotesk',sans-serif;letter-spacing:-.035em;color:#f5f7ff}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#10172a,#0d1322);border-right:1px solid #26304a}
[data-testid="stSidebar"] *{color:#d9e2ff}
.hero{padding:32px 34px;border:1px solid #344166;border-radius:24px;background:linear-gradient(120deg,rgba(63,97,173,.35),rgba(111,71,181,.24)),#141b2e;box-shadow:0 24px 60px #05091488;margin-bottom:22px}
.eyebrow{color:#9ebdff;font-size:.78rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase}
.hero h1{font-size:2.5rem;margin:.35rem 0}.hero p{color:#bdc8e4;max-width:720px}
.metric{padding:20px 22px;border:1px solid #283653;border-radius:18px;background:linear-gradient(145deg,#18223a,#12192a);min-height:110px}
.metric-label{color:#9eaccb;font-size:.82rem}.metric-value{font-family:'Space Grotesk';font-size:1.8rem;font-weight:700;margin-top:8px;color:#f3f6ff}
.result-card{padding:22px 24px;border:1px solid #344166;border-radius:20px;background:linear-gradient(145deg,#18223a,#121827);line-height:1.75;color:#e7ecff}
div.stButton>button,div.stDownloadButton>button{border-radius:11px;border:1px solid #526ca8;background:linear-gradient(110deg,#327bd8,#7656c9);color:white;font-weight:700;transition:all .2s ease}
div.stButton>button:hover,div.stDownloadButton>button:hover{border-color:#a5bfff;transform:translateY(-1px);box-shadow:0 8px 24px #3d67bb44}
div[data-baseweb="input"]>div,div[data-baseweb="textarea"]>div,div[data-baseweb="select"]>div{background:#10182a!important;border-color:#35415e!important}
div[data-testid="stFileUploader"]{border:1px dashed #52618a;border-radius:14px;background:#11192a}
hr{border-color:#293553}
</style>
"""


def page_header(kicker, title, description):
    st.markdown(f'<div class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{description}</p></div>', unsafe_allow_html=True)


def metric(label, value):
    st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)


def charts(df):
    if df.empty:
        st.info("Charts will appear after you generate summaries. The dashboard reads directly from local SQLite history.")
        return
    df = df.copy()
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["compression_pct"] = (1 - df["summary_words"] / df["original_words"].clip(lower=1)) * 100
    c1, c2 = st.columns(2)
    # Build the date key as a named column; Series.reset_index(names=...) is
    # not supported across the full pandas versions used by this project.
    daily = (
        df.assign(Date=df["created_at"].dt.date)
        .groupby("Date")
        .size()
        .rename("Summaries")
        .reset_index()
    )
    fig = px.bar(daily, x="Date", y="Summaries", title="Daily summarization activity", color_discrete_sequence=["#65a8ff"])
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    c1.plotly_chart(fig, use_container_width=True)
    fig = px.scatter(df, x="original_words", y="summary_words", color="compression_pct", hover_name="title", title="Original vs. summarized words", color_continuous_scale="Purples")
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    c2.plotly_chart(fig, use_container_width=True)
    c3, c4 = st.columns(2)
    fig = px.histogram(df, x="summary_words", nbins=14, title="Summary length distribution", color_discrete_sequence=["#a98bff"])
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    c3.plotly_chart(fig, use_container_width=True)
    fig = px.histogram(df, x="compression_pct", nbins=14, title="Compression ratio distribution", color_discrete_sequence=["#55d6bd"])
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    c4.plotly_chart(fig, use_container_width=True)
