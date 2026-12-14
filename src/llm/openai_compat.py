import httpx
import json
import logging
from typing import List, AsyncIterator, Optional

from .base import LLMClient, LLMConfig, Message, LLMResponse

LOG = logging.getLogger(__name__)

class OpenAICompatibleClient(LLMClient):
    """支持所有 OpenAI 兼容 API：DeepSeek、Kimi、通义、Ollama、OpenRouter、OneAPI..."""
    
    def __init__(self):
        self._client: Optional[httpx.AsyncClient] = None

    def _get_client(self, cfg: LLMConfig) -> httpx.AsyncClient:
        if self._client is None or str(self._client.base_url) != cfg.base_url:
            if self._client:
                self._client.close()
            self._client = httpx.AsyncClient(
                base_url=cfg.base_url,
                timeout=cfg.timeout,
                headers={
                    "Authorization": f"Bearer {cfg.api_key}" if cfg.api_key else "",
                    "Content-Type": "application/json",
                }
            )
        return self._client

    def _build_payload(self, messages: List[Message], cfg: LLMConfig, stream: bool) -> dict:
        return {
            "model": cfg.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": cfg.temperature,
            "max_tokens": cfg.max_tokens,
            "presence_penalty": cfg.presence_penalty,
            "frequency_penalty": cfg.frequency_penalty,
            "stream": stream,
        }

    async def chat(self, messages: List[Message], cfg: LLMConfig) -> LLMResponse:
        client = self._get_client(cfg)
        payload = self._build_payload(messages, cfg, stream=False)
        
        try:
            resp = await client.post("/chat/completions", json=payload)
            resp.raise_for_status()
            data = resp.json()
            choice = data["choices"][0]
            return LLMResponse(
                content=choice["message"]["content"],
                usage=data.get("usage"),
                model=data.get("model", cfg.model),
            )
        except httpx.HTTPStatusError as e:
            LOG.error(f"[LLM] HTTP {e.response.status_code}: {e.response.text}")
            raise
        except Exception as e:
            LOG.error(f"[LLM] Chat error: {e}")
            raise

    async def stream_chat(self, messages: List[Message], cfg: LLMConfig) -> AsyncIterator[str]:
        if not cfg.supports_stream:
            # 不支持流式，退回非流式
            resp = await self.chat(messages, cfg)
            yield resp.content
            return

        client = self._get_client(cfg)
        payload = self._build_payload(messages, cfg, stream=True)
        
        try:
            async with client.stream("POST", "/chat/completions", json=payload) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line or line == "data: [DONE]":
                        continue
                    if line.startswith("data: "):
                        try:
                            chunk = json.loads(line[6:])
                            delta = chunk["choices"][0]["delta"]
                            if "content" in delta and delta["content"]:
                                yield delta["content"]
                        except:
                            pass
        except Exception as e:
            LOG.error(f"[LLM] Stream error: {e}")
            raise