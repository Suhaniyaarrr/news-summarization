"""Search, inspect, and delete locally stored summaries."""
import html
import streamlit as st
from utils.database import get_summaries, delete_summary
from utils.ui import CSS,page_header

st.set_page_config(page_title="History | AI News Brief",page_icon="✦",layout="wide")
st.markdown(CSS,unsafe_allow_html=True)
page_header("LOCAL ARCHIVE","Summary history.","Search, filter and revisit generated summaries. Records are stored in the project's local SQLite database.")
q=st.text_input("Search history",placeholder="Search titles, source articles, and summaries…")
models=get_summaries()["model"].dropna().unique().tolist()
chosen=st.selectbox("Filter by model",["All models"]+models)
df=get_summaries(q,chosen)
if df.empty: st.info("No matching summaries yet. Generated summaries appear here automatically.")
else:
    st.dataframe(df[["id","created_at","title","model","original_words","summary_words","duration_seconds"]],use_container_width=True,hide_index=True)
    ids=df["id"].tolist()
    selected=st.selectbox("Open a record",ids,format_func=lambda rid:f"#{rid} · {df.loc[df.id==rid,'title'].iloc[0]}")
    record=df.loc[df.id==selected].iloc[0]
    st.markdown("### Generated summary")
    st.markdown(f'<div class="result-card">{html.escape(record.summary).replace(chr(10),"<br>")}</div>',unsafe_allow_html=True)
    with st.expander("View original article"): st.write(record.article)
    confirm=st.checkbox("I confirm I want to delete this summary record")
    if st.button("Delete selected record",disabled=not confirm):
        delete_summary(int(selected)); st.success("Record deleted."); st.rerun()
