"""Single article summarization workspace."""
import hashlib
import html
import time
import streamlit as st
import streamlit.components.v1 as components
from utils.preprocessing import clean_text, word_count, extract_uploaded_text
from models.summarizer import summarize, MODELS
from utils.database import save_summary
from utils.export import summary_pdf
from utils.ui import CSS, page_header, metric

st.set_page_config(page_title="Summarize | AI News Brief", page_icon="✦", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
page_header("SINGLE ARTICLE", "Your reading workspace.", "Paste or upload a report, tune summary length, then generate a brief with a pretrained Transformer.")
if "article_text" not in st.session_state: st.session_state.article_text = ""
if "summary_result" not in st.session_state: st.session_state.summary_result = None
upload = st.file_uploader("Import a TXT or PDF article", type=["txt", "pdf"], help="Text-based PDFs are supported; image-only scans need OCR first.")
if upload and hashlib.sha256(upload.getvalue()).hexdigest() != st.session_state.get("uploaded_signature"):
    try:
        imported = extract_uploaded_text(upload)
        if imported:
            st.session_state.article_text = imported
            st.session_state.uploaded_signature = hashlib.sha256(upload.getvalue()).hexdigest()
        else: st.warning("No selectable text was found in this document.")
    except Exception as exc: st.error(f"Could not read that file: {exc}")
toolbar1,toolbar2=st.columns([1,5])
with toolbar1:
    if st.button("↻ Use sample article", help="Loads example source text into the editor."):
        st.session_state.article_text = ("City officials announced a three-year plan to expand electric bus service across the metropolitan region on Tuesday. The first phase will add 120 buses and charging equipment to four depots, with routes serving neighborhoods that currently have limited public transit. Officials estimate the project will reduce annual carbon emissions by 18,000 metric tons and shorten average commute times by 12 minutes. The program is funded by a mix of municipal bonds and a federal clean transport grant. Transit unions welcomed the investment but said the city must recruit and train 200 additional mechanics and drivers before the new service begins next spring. The council will review quarterly progress reports, and a public meeting is scheduled for next month.")
        st.session_state.summary_result = None
with toolbar2:
    if st.button("Clear workspace", help="Clears the article and current result."):
        st.session_state.article_text = ""; st.session_state.summary_result = None
        st.rerun()
left,right=st.columns([1.08,.92], gap="large")
with left:
    article = st.text_area("Article text", key="article_text", height=350, placeholder="Paste a news article here…", help="Long articles are split into tokenizer-safe sections automatically.")
    wc=word_count(article)
    st.caption(f"{len(article):,} characters · {wc:,} words · about {max(1, round(wc/220))} min read")
    title=st.text_input("Article title", value="News article", help="Used in history and download filenames.")
    preset=st.radio("Summary detail", ["Short", "Medium", "Long"], horizontal=True, index=1)
    preset_values={"Short":(35,90),"Medium":(70,160),"Long":(120,260)}
    default_min,default_max=preset_values[preset]
    min_len=st.slider("Minimum summary tokens", 10, 180, default_min, 5, key=f"min_{preset}", help="A lower bound for the generated output length.")
    max_len=st.slider("Maximum summary tokens", 40, 400, default_max, 10, key=f"max_{preset}", help="An upper bound for the generated output length.")
    if max_len <= min_len: st.warning("Set maximum tokens higher than minimum tokens before generating.")
    model_label=st.selectbox("Summarization model", list(MODELS), help="BART is fine-tuned for CNN/DailyMail news. T5 is an optional alternative.")
    generate=st.button("✦ Generate summary", type="primary", use_container_width=True, disabled=(not article.strip() or max_len<=min_len))
    regenerate=st.button("↻ Regenerate with current settings", use_container_width=True, disabled=(not article.strip() or max_len<=min_len))
    if generate or regenerate:
        try:
            started=time.perf_counter()
            with st.spinner("Loading the pretrained model and writing your brief…"):
                result,model_id=summarize(article,model_label,min_len,max_len)
            elapsed=time.perf_counter()-started
            st.session_state.summary_result={"summary":result,"model":model_id,"duration":elapsed,"title":title,"article":article}
            save_summary(title or "Untitled article", article, result, model_id, wc, word_count(result), elapsed)
            st.success(f"Summary generated and saved in {elapsed:.1f} seconds.")
        except Exception as exc: st.error(f"Summary generation failed: {exc}")
with right:
    st.markdown("### Generated brief")
    result=st.session_state.summary_result
    if not result:
        st.markdown('<div class="result-card">Your generated summary will appear here.<br><span class="section-note">Choose your settings, then run the pretrained model.</span></div>',unsafe_allow_html=True)
    else:
        summary=result["summary"]
        st.markdown(f'<div class="result-card">{html.escape(summary).replace(chr(10),"<br>")}</div>',unsafe_allow_html=True)
        original_words=word_count(result["article"])
        sw=word_count(summary); ratio=(1-sw/max(original_words,1))*100
        cols=st.columns(3)
        for col,label,val in zip(cols,["Source words","Brief words","Compression"],[f"{original_words:,}",f"{sw:,}",f"{ratio:.1f}%"]):
            with col: metric(label,val)
        saved=max(0,round((original_words-sw)/220))
        st.caption(f"Estimated reading time saved: ~{saved} minute(s) · Model: {result['model']} · Generation: {result['duration']:.1f}s")
        components.html(f"""<button onclick=\"navigator.clipboard.writeText({summary!r}).then(()=>this.innerText='Copied!')\" style=\"padding:10px 15px;border-radius:9px;border:1px solid #53699b;background:#202d49;color:#fff;cursor:pointer\">Copy summary</button>""",height=45)
        st.download_button("Download TXT", f"{result['title']}\n\n{summary}".encode(), file_name="news-summary.txt", mime="text/plain")
        st.download_button("Download PDF", summary_pdf(result["title"],summary), file_name="news-summary.pdf", mime="application/pdf")
