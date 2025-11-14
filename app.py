import os
import tempfile
import shutil
import aiofiles
from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException, Depends
from pydantic import BaseModel
from services import summarize_text, extract_text_from_file

app = FastAPI(title="MySummarizer", version="0.1")

# --- Authentication ---
# set environment variable API_KEYS to comma-separated API keys, e.g. "key1,key2"
API_KEYS = {k.strip() for k in os.getenv("API_KEYS", "devkey").split(",") if k.strip()}


def require_api_key(x_api_key: str = Header(None)):
    if not x_api_key or x_api_key not in API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key")
    return x_api_key


# --- Request models ---
class SummarizeRequest(BaseModel):
    text: str
    mode: str = "short"   # short | long | bullet
    max_sentences: int = 3


# --- Endpoints ---
@app.get("/v1/health")
def health():
    return {"status": "ok"}


@app.post("/v1/summarize")
def summarize(req: SummarizeRequest, api_key: str = Depends(require_api_key)):
    summary = summarize_text(req.text, mode=req.mode, max_sentences=req.max_sentences)
    return {
        "summary": summary,
        "original_words": len(req.text.split()),
        "summary_words": len(summary.split())
    }


@app.post("/v1/summarize/file")
async def summarize_file(
    file: UploadFile = File(...),
    mode: str = Form("short"),
    max_sentences: int = Form(3),
    api_key: str = Depends(require_api_key)
):
    # save uploaded file to a temporary location and extract text
    tmp_dir = tempfile.mkdtemp(prefix="mysum-")
    try:
        tmp_path = f"{tmp_dir}/{file.filename}"
        async with aiofiles.open(tmp_path, "wb") as out:
            content = await file.read()
            await out.write(content)

        text = extract_text_from_file(tmp_path)
        summary = summarize_text(text, mode=mode, max_sentences=max_sentences)
        return {"summary": summary, "original_words": len(text.split()), "summary_words": len(summary.split())}
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
