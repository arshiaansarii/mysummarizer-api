# MySummarizer API

A small FastAPI-based text summarization API with file upload support.
Provides:
- POST /v1/summarize  (JSON text summarization)
- POST /v1/summarize/file  (upload PDF/DOCX/TXT)
- GET  /v1/health

## Quick start (Windows / PowerShell)

1. Create & activate venv
   python -m venv venv
   .\venv\Scripts\activate

2. Install dependencies
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt

   (If you do NOT want to run heavy HF models, remove transformers & torch from requirements before install.)

3. Set API keys (one or more comma-separated)
   setx API_KEYS "devkey"            # for PowerShell (persistent)
   # or in current session:
   $env:API_KEYS = "devkey"

4. Run locally
   python -m uvicorn app:app --reload

5. Open docs
   http://127.0.0.1:8000/docs

## Usage examples

1) JSON summarize (POST /v1/summarize)
Headers:
  X-API-Key: devkey
Body (JSON):
  {"text":"Your long text here", "mode":"short", "max_sentences":3}

2) File upload (POST /v1/summarize/file)
Form-data:
  file: (choose file)
  mode: short
  max_sentences: 3
Headers:
  X-API-Key: devkey

## Notes
- By default the service tries to use a Hugging Face summarization model (controlled by HF_SUMMARY_MODEL env var).
- If transformers/torch are not installed or model loading fails, a lightweight fallback (first N sentences) is used so the API remains responsive.
- For production: put real API key management, rate limiting, logging, monitoring, and paid billing (Stripe/RapidAPI).

## Tests
Run basic tests:
  pytest -q
