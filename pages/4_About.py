"""Project details and reference-based ROUGE evaluation."""
import streamlit as st
from utils.ui import CSS,page_header
from utils.evaluation import rouge_scores

st.set_page_config(page_title="About | AI News Brief",page_icon="✦",layout="wide")
st.markdown(CSS,unsafe_allow_html=True)
page_header("ABOUT THE PROJECT","News, distilled with Transformers.","A modular learning project for abstractive summarization using pretrained encoder-decoder models.")
st.markdown("### How it works")
st.write("The default model, `facebook/bart-large-cnn`, is a pretrained BART encoder-decoder fine-tuned for news summarization. The encoder reads the source and builds contextual representations; the autoregressive decoder produces a concise paraphrase. Long inputs are split at sentence boundaries to fit the tokenizer limit, summarized independently, then optionally reduced in a second pass. The optional `sshleifer/distilbart-cnn-6-6` model is a smaller distilled BART checkpoint for faster CPU inference; `google/flan-t5-base` is an alternative text-to-text encoder-decoder.")
st.markdown("### Technology")
st.write("Python · Streamlit · Hugging Face Transformers · PyTorch · Pandas · Plotly · SQLite · PyPDF · ReportLab")
st.markdown("### ROUGE evaluation")
st.info("ROUGE-1, ROUGE-2, and ROUGE-L compare a generated summary with a human-written reference. Scores require a genuine reference summary; this app never invents or fabricates evaluation scores.")
with st.form("rouge_form"):
    prediction=st.text_area("Generated summary")
    reference=st.text_area("Human reference summary")
    run=st.form_submit_button("Calculate ROUGE")
if run:
    try:
        scores=rouge_scores(prediction,reference)
        cols=st.columns(3)
        for c,(name,value) in zip(cols,scores.items()): c.metric(name.upper(),f"{value:.4f}")
    except Exception as exc: st.error(str(exc))
st.markdown("### Limitations and next steps")
st.write("Abstractive models can omit details or produce inaccurate statements. Scanned PDFs need OCR, model weights require an initial network download, and large batch jobs may be slow on CPU. Future work could add OCR, user accounts, source attribution, model quantization, and benchmark evaluation on a labeled news dataset.")
