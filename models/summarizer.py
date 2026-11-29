"""Cached pretrained Transformers summarization pipeline."""
import streamlit as st
from utils.text_chunking import chunk_text
from utils.preprocessing import clean_text

MODELS = {
    "BART (CNN news)": "facebook/bart-large-cnn",
    "DistilBART (CNN news, lighter)": "sshleifer/distilbart-cnn-6-6",
    "T5 (text-to-text)": "google/flan-t5-base",
}


@st.cache_resource(show_spinner="Loading pretrained model (first run may download several GB)…")
def load_pipeline(model_name: str):
    """Load a model once per Streamlit process and use CUDA when available."""
    # Keep the dashboard navigable even when the heavy inference dependencies
    # are not installed yet; surface their installation error only on generation.
    import torch
    from transformers import pipeline
    device = 0 if torch.cuda.is_available() else -1
    return pipeline("summarization", model=model_name, tokenizer=model_name, device=device)


def summarize(text: str, model_label: str, min_length: int, max_length: int) -> tuple[str, str]:
    """Summarize text, first reducing long articles into safe chunks."""
    text = clean_text(text)
    if not text:
        raise ValueError("Enter or upload an article before generating a summary.")
    if min_length < 1 or max_length <= min_length:
        raise ValueError("Maximum summary length must be greater than the minimum.")
    model_id = MODELS[model_label]
    summarizer = load_pipeline(model_id)
    tokenizer = summarizer.tokenizer
    input_limit = min(getattr(tokenizer, "model_max_length", 1024), 1024)
    if input_limit > 100_000:
        input_limit = 1024
    chunks = chunk_text(text, tokenizer, max_tokens=input_limit - 8)
    summaries = []
    for chunk in chunks:
        model_input = f"summarize: {chunk}" if model_label.startswith("T5") else chunk
        n = len(tokenizer.encode(model_input, add_special_tokens=True))
        target_max = min(max_length, max(20, n - 2))
        target_min = min(min_length, max(1, target_max - 1))
        result = summarizer(model_input, min_length=target_min, max_length=target_max,
                            do_sample=False, truncation=True)
        summaries.append(result[0]["summary_text"].strip())
    # A second pass makes multi-chunk outputs read as one coherent summary.
    if len(summaries) > 1:
        combined = " ".join(summaries)
        if len(tokenizer.encode(combined, add_special_tokens=True)) < input_limit - 4:
            model_input = f"summarize: {combined}" if model_label.startswith("T5") else combined
            result = summarizer(model_input, min_length=min_length,
                                max_length=max_length, do_sample=False, truncation=True)
            combined = result[0]["summary_text"].strip()
    else:
        combined = summaries[0]
    return combined, model_id
