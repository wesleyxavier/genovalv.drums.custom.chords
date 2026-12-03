from __future__ import annotations

import json
import urllib.request

from src.domain.entities import LlmModel


class LlamaCppReviewer:
    _MODEL_NAMES = {
        LlmModel.GEMMA: "gemma-4-12b-it-qat-q4_0",
        LlmModel.QWEN36: "Qwen3.6-35B-A3B-UD",
    }

    def __init__(self, llm_url: str = "http://localhost:11435/v1/chat/completions", timeout_s: float = 30.0) -> None:
        self._url = llm_url
        self._timeout_s = timeout_s

    def review(self, cifra_md: str, llm_model: LlmModel) -> str:
        body = json.dumps({
            "model": self._MODEL_NAMES.get(llm_model, "gemma-4-12b-it-qat-q4_0"),
            "messages": [
                {
                    "role": "system",
                    "content": "Revise apenas espaçamento e legibilidade da cifra em Markdown sem remover ou alterar códigos de bateria.",
                },
                {"role": "user", "content": cifra_md},
            ],
            "temperature": 0.1,
        }).encode("utf-8")
        req = urllib.request.Request(self._url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=self._timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return str(data["choices"][0]["message"]["content"]).strip() + "\n"
