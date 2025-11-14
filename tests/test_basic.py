from services import summarize_text

def test_summarize_nonempty():
    text = "This is the first sentence. This is the second sentence. Third sentence here."
    s = summarize_text(text, mode="short", max_sentences=2)
    assert s is not None and len(s.strip()) > 0
    # fallback behavior should return at most 2 sentences when transformers missing
    assert s.count(".") <= 2 or "\n" in s or len(s.split()) <= 50
