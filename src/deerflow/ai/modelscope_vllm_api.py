"""
Download Qwen3.5-2B from ModelScope and serve inference with vLLM + FastAPI.

Run:
    python modelscope_vllm_api.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


MODEL_ID = "Qwen/Qwen3.5-2B-Instruct"
MODEL_DIR = Path("/home/deerflow/models/qwen3_5_2b")

_vllm_engine = None


class InferRequest(BaseModel):
    prompt: str = Field(..., min_length=1, description="User input prompt")
    max_tokens: int = Field(256, ge=1, le=2048)
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    top_p: float = Field(0.9, ge=0.0, le=1.0)
    stop: Optional[list[str]] = None


class InferResponse(BaseModel):
    text: str
    model_path: str


def download_model() -> str:
    """Download model from ModelScope to local path if needed."""
    from modelscope import snapshot_download

    MODEL_DIR.parent.mkdir(parents=True, exist_ok=True)
    local_path = snapshot_download(
        MODEL_ID,
        local_dir=str(MODEL_DIR),
        local_files_only=False,
    )
    return local_path


def get_engine():
    """Lazily initialize vLLM engine."""
    global _vllm_engine
    if _vllm_engine is None:
        from vllm import LLM

        model_path = str(MODEL_DIR if MODEL_DIR.exists() else download_model())
        _vllm_engine = LLM(
            model=model_path,
            trust_remote_code=True,
            dtype="auto",
        )
    return _vllm_engine


app = FastAPI(title="Qwen3.5-2B vLLM API", version="1.0.0")


@app.on_event("startup")
def warmup():
    # Download + initialize once at startup to reduce first-request latency.
    get_engine()


@app.get("/health")
def health():
    return {"status": "ok", "model_dir": str(MODEL_DIR)}


@app.post("/infer", response_model=InferResponse)
def infer(req: InferRequest):
    try:
        from vllm import SamplingParams

        engine = get_engine()
        params = SamplingParams(
            max_tokens=req.max_tokens,
            temperature=req.temperature,
            top_p=req.top_p,
            stop=req.stop,
        )
        outputs = engine.generate([req.prompt], params)
        text = outputs[0].outputs[0].text if outputs and outputs[0].outputs else ""
        return InferResponse(text=text, model_path=str(MODEL_DIR))
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    uvicorn.run(
        "modelscope_vllm_api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )
