import os
import re
from typing import Optional

# Try to import transformers pipeline; if not available, we'll fall back to a simple summarizer.
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
    TRANSFORMERS_AVAILABLE = True
except Exception:
    TRANSFORMERS_AVAILABLE = False

# Choose a small-ish summarization model by default (can be overridden with env var)
HF_SUMMARY_MODEL = os.getenv("HF_SUMMARY_MODEL", "sshleifer/distilbart-cnn-12-6")

_summarizer = None


def _get_summarizer():
    global _summarizer
    if _summarizer is not None:
        return _summarizer
    if not TRANSFORMERS_AVAILABLE:
        return None
    try:
        # lazy load
        _summarizer = pipeline("summarization", model=HF_SUMMARY_MODEL)
        return _summarizer
    except Exception:
        _summarizer = None
        return None


def _simple_sentence_split(text: str):
    # naive sentence splitter: split on . ! ? and newlines
    parts = re.split(r'(?<=[\.\?\!])\s+|\n+', text.strip())
    parts = [p.strip() for p in parts if p.strip()]
    return parts


def summarize_text(text: str, mode: str = "short", max_sentences: int = 3) -> str:
    """
    Return a summary string. Uses HF model if available, otherwise a simple sentence-based extractor.
    mode: "short" | "long" | "bullet"
    """
    text = text.strip()
    if not text:
        return ""

    summ = None
    summarizer = _get_summarizer()
    if summarizer:
        # map mode -> lengths: these are approximate token lengths for HF summarizers
        if mode == "short":
            min_len, max_len = 20, 60
        elif mode == "long":
            min_len, max_len = 60, 180
        elif mode == "bullet":
            min_len, max_len = 20, 80
        else:
            min_len, max_len = 20, 60
        try:
            res = summarizer(text, min_length=min_len, max_length=max_len, truncation=True)
            summ = res[0]["summary_text"].strip()
        except Exception:
            summ = None

    if not summ:
        # fallback: pick first N sentences (max_sentences) and optionally format as bullets
        sents = _simple_sentence_split(text)
        chosen = sents[:max(1, min(len(sents), max_sentences))]
        if mode == "bullet":
            summ = "\n".join(f"- {s}" for s in chosen)
        else:
            summ = " ".join(chosen)
    return summ


# ---------- File text extraction ----------
def extract_text_from_file(path: str) -> str:
    """
    Extract text from .txt, .pdf, .docx (returns plain text).
    """
    path = path.lower()
    if path.endswith(".pdf"):
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(path)
            pages = []
            for p in reader.pages:
                txt = p.extract_text()
                if txt:
                    pages.append(txt)
            return "\n".join(pages).strip()
        except Exception:
            pass

    if path.endswith(".docx"):
        try:
            import docx
            doc = docx.Document(path)
            paras = [p.text for p in doc.paragraphs if p.text and p.text.strip()]
            return "\n".join(paras).strip()
        except Exception:
            pass

    # default: plain text
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().strip()
    except Exception:
        return ""
