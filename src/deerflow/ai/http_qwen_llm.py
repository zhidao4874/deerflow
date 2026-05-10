"""
LangChain LLM wrapper that calls the local FastAPI inference endpoint.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import requests
from langchain_core.callbacks import CallbackManagerForLLMRun
from langchain_core.language_models.llms import LLM
from pydantic import Field


class HttpQwenLLM(LLM):
    """LLM implementation backed by local /infer HTTP API."""

    api_url: str = Field(default="http://127.0.0.1:8000/infer")
    timeout: int = Field(default=60)
    max_tokens: int = Field(default=256)
    temperature: float = Field(default=0.7)
    top_p: float = Field(default=0.9)

    @property
    def _llm_type(self) -> str:
        return "http-qwen-vllm"

    @property
    def _identifying_params(self) -> Dict[str, Any]:
        return {
            "api_url": self.api_url,
            "timeout": self.timeout,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
        }

    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        payload = {
            "prompt": prompt,
            "max_tokens": kwargs.get("max_tokens", self.max_tokens),
            "temperature": kwargs.get("temperature", self.temperature),
            "top_p": kwargs.get("top_p", self.top_p),
            "stop": stop,
        }
        response = requests.post(self.api_url, json=payload, timeout=self.timeout)
        response.raise_for_status()
        body = response.json()
        return body.get("text", "")
