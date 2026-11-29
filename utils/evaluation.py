"""Reference-based ROUGE evaluation; scores require real references."""
from rouge_score import rouge_scorer


def rouge_scores(prediction: str, reference: str) -> dict[str, float]:
    if not prediction.strip() or not reference.strip():
        raise ValueError("Both a generated summary and a reference summary are required.")
    scores = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True).score(reference, prediction)
    return {key: round(value.fmeasure, 4) for key, value in scores.items()}
