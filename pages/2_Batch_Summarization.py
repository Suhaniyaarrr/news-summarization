"""CSV batch summarization workflow."""
import time
import pandas as pd
import streamlit as st
from models.summarizer import summarize, MODELS
from utils.database import save_summary
from utils.preprocessing import clean_text, word_count
from utils.export import results_csv
from utils.ui import CSS, page_header

st.set_page_config(page_title="Batch | AI News Brief", page_icon="✦", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
page_header("BATCH STUDIO", "Summarize a whole newsroom.", "Upload a CSV, select the article column, preview the records, then process each valid article with the selected pretrained model.")
file=st.file_uploader("Upload CSV",type=["csv"],help="UTF-8 CSV with one article per row.")
if file:
    try: df=pd.read_csv(file)
    except Exception as exc: st.error(f"Could not read CSV: {exc}"); st.stop()
    if df.empty: st.warning("This CSV has no records."); st.stop()
    st.markdown("#### Preview")
    st.dataframe(df.head(8),use_container_width=True,hide_index=True)
    article_columns=df.columns.tolist()
    semantic_article=next((c for c in article_columns if any(k in str(c).lower() for k in ("article","content","body","text","news"))),None)
    inferred_article=semantic_article or max(article_columns,key=lambda c:df[c].dropna().astype(str).str.len().mean() if df[c].notna().any() else 0)
    col=st.selectbox("Article text column",article_columns,index=article_columns.index(inferred_article))
    title_options=["— Use row number —"]+article_columns
    inferred_title=next((c for c in article_columns if str(c).lower() in ("title","headline","name")),None)
    title_col=st.selectbox("Title column (optional)",title_options,index=title_options.index(inferred_title) if inferred_title else 0)
    model=st.selectbox("Model",list(MODELS))
    detail=st.select_slider("Summary detail",options=["Short","Medium","Long"],value="Medium")
    lengths={"Short":(35,90),"Medium":(70,160),"Long":(120,260)}
    min_len,max_len=lengths[detail]
    st.caption(f"Token bounds: {min_len}–{max_len}. Each valid row is saved to local history.")
    if len(df)>100: st.warning("Large CSV: processing is sequential and may take a long time; consider splitting the file into smaller batches.")
    if st.button("Start batch summarization",type="primary",disabled=(len(df)==0)):
        rows=[]; progress=st.progress(0,text="Starting…"); status=st.empty()
        for i,(_,row) in enumerate(df.iterrows(),start=1):
            article=clean_text(str(row[col])) if pd.notna(row[col]) else ""
            title=(str(row[title_col]) if title_col!="— Use row number —" and pd.notna(row[title_col]) else f"Row {i}")
            out={"title":title,"article":article,"summary":"","status":"failed","error":""}
            if not article: out["error"]="Empty article text"
            else:
                try:
                    tick=time.perf_counter(); summary,model_id=summarize(article,model,min_len,max_len); elapsed=time.perf_counter()-tick
                    out["summary"]=summary;out["status"]="success";out["model"]=model_id
                    save_summary(title,article,summary,model_id,word_count(article),word_count(summary),elapsed)
                except Exception as exc: out["error"]=str(exc)
            rows.append(out);progress.progress(i/len(df),text=f"Processed {i} of {len(df)}")
            status.caption(f"Successful: {sum(x['status']=='success' for x in rows)} · Failed: {sum(x['status']=='failed' for x in rows)}")
        st.session_state.batch_results=rows
        st.success("Batch processing finished.")
if st.session_state.get("batch_results"):
    rows=st.session_state.batch_results
    st.markdown("### Results")
    q=st.text_input("Search processed results",placeholder="Filter by title, article, or summary…")
    view=[r for r in rows if q.lower() in (r["title"]+r["article"]+r["summary"]+r["error"]).lower()]
    st.dataframe(pd.DataFrame(view),use_container_width=True,hide_index=True)
    st.download_button("Download processed CSV",results_csv(rows),file_name="news-summaries.csv",mime="text/csv")
    st.caption(f"{sum(r['status']=='success' for r in rows)} successful · {sum(r['status']=='failed' for r in rows)} failed")
