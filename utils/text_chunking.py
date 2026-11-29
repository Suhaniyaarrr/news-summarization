"""Sentence-aware chunking for the encoder input limit."""
import re


def chunk_text(text: str, tokenizer, max_tokens: int = 900) -> list[str]:
    """Split text into tokenizer-safe chunks, preferring sentence boundaries."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks, current = [], []
    for sentence in sentences:
        if not sentence:
            continue
        candidate = " ".join(current + [sentence])
        ids = tokenizer.encode(candidate, add_special_tokens=True, truncation=False)
        if current and len(ids) > max_tokens:
            chunks.append(" ".join(current))
            current = [sentence]
        else:
            current.append(sentence)
        # Split exceptionally long single sentences by token windows.
        if len(tokenizer.encode(" ".join(current), add_special_tokens=True)) > max_tokens:
            words = " ".join(current).split()
            current = []
            piece = []
            for word in words:
                trial = " ".join(piece + [word])
                if piece and len(tokenizer.encode(trial, add_special_tokens=True)) > max_tokens:
                    chunks.append(trial.rsplit(" ", 1)[0])
                    piece = [word]
                else:
                    piece.append(word)
            current = piece
    if current:
        chunks.append(" ".join(current))
    return chunks
