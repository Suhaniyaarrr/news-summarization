# AI News Brief — Transformer News Summarization

A beginner-friendly, modular Streamlit application for generating concise news summaries with pretrained Hugging Face Transformer models. BART (`facebook/bart-large-cnn`) is the default; DistilBART and FLAN-T5 are alternatives. The app does not train models from scratch and does not substitute traditional machine learning for the Transformer models.

## Problem statement and objectives

Long news reports take time to review. This project provides an interactive workspace to paste or upload articles, create short/medium/long abstractive summaries, process multiple articles from CSV, compare word counts and reading time, and keep a searchable local history. Long articles are divided into tokenizer-safe chunks before generation.

## Project structure

```text
news-summarization/
├── app.py                         # Home dashboard and live database analytics
├── requirements.txt
├── README.md
├── models/
│   └── summarizer.py              # Cached Hugging Face summarization pipelines
├── utils/
│   ├── preprocessing.py           # Text cleanup and TXT/PDF extraction
│   ├── text_chunking.py           # Sentence-aware token-limit chunking
│   ├── database.py                # SQLite history and search
│   ├── export.py                  # TXT/PDF/CSV export helpers
│   ├── evaluation.py              # Reference-based ROUGE-1/2/L
│   └── ui.py                      # Shared premium theme and Plotly charts
├── pages/
│   ├── 1_Summarize.py
│   ├── 2_Batch_Summarization.py
│   ├── 3_History.py
│   └── 4_About.py
├── data/                          # Local SQLite database is created here
└── assets/                        # Optional static assets
```

## Technology stack

- Python 3.10 or later
- Streamlit dashboard and multipage navigation
- Hugging Face Transformers and PyTorch
- BART CNN/DailyMail default; lighter DistilBART CNN/DailyMail and FLAN-T5 alternatives
- Pandas and NumPy-compatible processing, Plotly analytics
- PyPDF for selectable PDF text and ReportLab for PDF downloads
- SQLite for local history; ROUGE Score for evaluation

## Transformer architecture and model

BART is a denoising sequence-to-sequence Transformer. Its encoder reads the source article bidirectionally; its decoder generates a summary one token at a time using attention to the encoded article and previously generated tokens. `facebook/bart-large-cnn` is pretrained and fine-tuned on CNN/DailyMail summarization data. `sshleifer/distilbart-cnn-6-6` is a distilled BART alternative designed for faster CPU inference; `google/flan-t5-base` is a text-to-text encoder-decoder model. The first selection of each model downloads its pretrained weights from Hugging Face and caches them for reuse. CUDA is selected automatically when PyTorch detects an available GPU; otherwise inference runs on CPU.

For long sources, the app segments text near sentence boundaries, respects the tokenizer's input limit, summarizes each segment, and performs a final reduction pass when the combined chunk summaries fit. This helps with input length, but chunking can weaken relationships between details far apart in the original article.

## Installation

Create and activate a virtual environment, then install the pinned compatible dependency ranges:

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

PyTorch's best installation command can depend on the operating system and CUDA version. If the default `torch` wheel is not appropriate for your hardware, install the matching official PyTorch build before installing the remaining packages.

## Run the app

From the project directory:

```bash
streamlit run app.py
```

Use the left navigation to open **Summarize Article**, **Batch Summarization**, **History**, and **About**. The home dashboard and all charts read actual records from `data/summaries.db`. Generated history is local to this project folder. TXT and text-based PDF uploads are supported. The batch page expects one article per CSV row and allows choosing the article and optional title columns.

## Features

- Dark navy, blue, and violet dashboard styling with responsive Streamlit columns.
- TXT/PDF upload, editable article input, word/character counter, and sample source text.
- BART, DistilBART, and T5 model selector; preset lengths plus minimum and maximum token sliders.
- Chunked long article handling, generation progress spinner, and actionable errors.
- Source and summary word counts, compression percentage, and estimated reading time saved.
- Copy, TXT, and PDF summary downloads.
- CSV batch processing with row-level errors, progress, searchable results, and CSV download.
- SQLite summary archive with search, model filters, original article view, and confirmed record deletion.
- Activity, word-count comparison, summary-length, and compression charts based on saved data.
- Optional ROUGE evaluation only when both generated and human reference summaries are provided.

## Evaluation

ROUGE-1, ROUGE-2, and ROUGE-L are reference-based overlap metrics. They require human-written reference summaries. A score computed on a single example is not a complete model benchmark; use a representative labeled dataset and report the evaluation method. The app does not fabricate references or scores.

## Screenshots

Screenshots can be added here after launching the app in a local browser. No screenshots are bundled yet.

## Limitations and future enhancements

- BART and T5 require substantial memory; CPU generation can be slow. DistilBART is available for lower-memory CPU inference. The BART weights take several GB of disk space after download.
- Output is generated text and may omit important details or make factual mistakes. Verify summaries before relying on them.
- PDF extraction only reads embedded/selectable text; scanned page images need OCR.
- Chunking can miss cross-section context. The optional second pass reduces repetition but cannot guarantee coherence.
- SQLite history is local and currently has no account separation, encryption, or automatic retention policy.
- Batch processing is sequential to limit memory use; very large CSV files can take a long time.

Possible improvements include OCR, quantized inference, async jobs, user authentication, source citations, richer model benchmarking, and a deployable database service.
