"""AI News Brief — Streamlit dashboard home."""
import streamlit as st
import pandas as pd
from utils.database import init_db, get_summaries
from utils.ui import CSS, page_header, metric, charts

st.set_page_config(page_title="AI News Brief", page_icon="✦", layout="wide", initial_sidebar_state="expanded")
st.markdown(CSS, unsafe_allow_html=True)
init_db()
st.sidebar.markdown("## ✦ News Brief")
st.sidebar.caption("Transformer-powered newsroom")
st.sidebar.markdown("Navigate with the pages above to summarize, process batches, and manage your local history.")
page_header("TRANSFORMER NEWSROOM", "Make the signal easy to see.", "Turn long-form reporting into concise, context-aware briefs with pretrained Hugging Face Transformers.")
df = get_summaries()
# Use clearly labeled illustrative rows to make the dashboard useful on first
# launch. They are in-memory only and never enter the real summary history.
demo_mode = df.empty
if demo_mode:
    from datetime import datetime, timedelta
    demo_date = datetime.now().astimezone()
    df = pd.DataFrame([
        {"created_at": (demo_date - timedelta(days=days)).isoformat(), "title": title,
         "model": model, "original_words": original, "summary_words": summary}
        for days, title, model, original, summary in [
            (0, "City expands electric bus service", "facebook/bart-large-cnn", 860, 108),
            (1, "Researchers report coastal restoration gains", "sshleifer/distilbart-cnn-6-6", 1240, 146),
            (2, "Central bank holds rates steady", "google/flan-t5-base", 710, 92),
            (4, "New rules target single-use packaging", "facebook/bart-large-cnn", 1030, 131),
            (6, "Hospitals test shared patient records", "sshleifer/distilbart-cnn-6-6", 940, 118),
        ]
    ])
if demo_mode:
    st.info("Showing illustrative demo data. It is not saved to history; your dashboard will switch to real records after your first summary.")
articles = len(df)
words = int(df["original_words"].sum()) if articles else 0
average = (1 - df["summary_words"].sum() / max(df["original_words"].sum(), 1)) * 100 if articles else 0
for col, label, value in zip(st.columns(4), ["Articles summarized", "Words processed", "Average compression", "Saved summaries"], [f"{articles:,}", f"{words:,}", f"{average:.1f}%", f"{articles:,}"]):
    with col: metric(label, value)
st.markdown("### Activity overview")
if not df.empty:
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    f1,f2=st.columns(2)
    with f1:
        model_filter=st.multiselect("Chart models",sorted(df["model"].dropna().unique()),default=sorted(df["model"].dropna().unique()))
    with f2:
        dates=df["created_at"].dropna().dt.date
        if not dates.empty:
            date_filter=st.date_input("Chart date range",value=(dates.min(),dates.max()))
            if isinstance(date_filter,tuple) and len(date_filter)==2:
                df=df[(df["created_at"].dt.date>=date_filter[0])&(df["created_at"].dt.date<=date_filter[1])]
    df=df[df["model"].isin(model_filter)]
charts(df)
st.markdown("### Recent summaries")
if df.empty:
    st.info("Your workspace is ready. Open **Summarize Article** to create the first real model-generated brief.")
else:
    st.dataframe(df.head(5)[["created_at", "title", "model", "original_words", "summary_words"]], use_container_width=True, hide_index=True)
st.markdown("### Quick actions")
a,b=st.columns(2)
with a:
    if st.button("✦ Summarize an article", use_container_width=True): st.switch_page("pages/1_Summarize.py")
with b:
    if st.button("▤ Process a CSV batch", use_container_width=True): st.switch_page("pages/2_Batch_Summarization.py")
