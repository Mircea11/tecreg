"""Local TECREG web application and evidence API."""
from contextlib import asynccontextmanager
from threading import Lock
import logging
import os
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from grounded_answer import GroundedAnswer, add_explanation

# Initialise the retrieval engine once at application startup.
ROOT = Path(__file__).resolve().parent.parent
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app):
    if not os.getenv('TECREG_DATABASE_URL'):
        raise RuntimeError('Load .env.tecreg first.')
    with httpx.Client(timeout=180, trust_env=False) as client:
        app.state.client = client
        app.state.engine = GroundedAnswer(client)
        app.state.lock = Lock()
        yield

app = FastAPI(title='TECREG', version='0.3.1', lifespan=lifespan)

# Serve only the explicit public frontend files, never the repository root or data directory.
@app.get('/', include_in_schema=False)
def home():
    return FileResponse(ROOT / 'index.html')

@app.get('/workspace.html', include_in_schema=False)
def workspace():
    return FileResponse(ROOT / 'workspace.html')

@app.get('/style.css', include_in_schema=False)
def stylesheet():
    return FileResponse(ROOT / 'style.css', media_type='text/css')

@app.get('/assets/hero-europe-night.jpg', include_in_schema=False)
def hero():
    return FileResponse(ROOT / 'assets/hero-europe-night.jpg', media_type='image/jpeg')

# Validate incoming questions; provide a switch for evidence-only requests.
class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    generate: bool = True

# The benchmark checks diagnostics_schema before capturing; a stale server
# must not be registered as the new experimental configuration.
@app.get('/api/health')
def health():
    return {'status': 'ready', 'mode': 'legal_evidence_and_explanation', 'language': 'en', 'ask_revision': 'controlled-evidence-20261207', 'diagnostics_schema': 1}

# Retrieve evidence and optionally generate a separately labelled explanation.
@app.post('/api/ask')
def ask(body: Question, request: Request):
    question = body.question.strip()
    if not question:
        raise HTTPException(422, 'Enter a question.')
    try:
        with request.app.state.lock:
            result = request.app.state.engine.answer(question)
            if body.generate:
                result = add_explanation(request.app.state.client, question, result)
            return result
    except Exception:
        logger.exception('Evidence retrieval failed')
        raise HTTPException(503, 'Legal evidence service unavailable.') from None
