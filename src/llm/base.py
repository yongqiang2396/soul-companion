from abc import ABC, abstractmethod
from typing import List, Dict, Optional, AsyncIterator
from dataclasses import dataclass

@dataclass
class LLMConfig:
    base_url: str
    model: str
    api_key: str = ""
    temperature: float = 0.85
    max_tokens: int = 300
    presence_penalty: float = 0.3
    frequency_penalty: float = 0.3
    supports_stream: bool = True
    timeout: int = 30

@dataclass
class Message:
    role: str  # system/user/assistant
    content: str

@dataclass
class LLMResponse:
    content: str
    usage: Dict = None
    model: str = ""

class LLMClient(ABC):
    @abstractmethod
    async def chat(self, messages: List[Message], cfg: LLMConfig) -> LLMResponse:
        pass

    @abstractmethod
    async def stream_chat(self, messages: List[Message], cfg: LLMConfig) -> AsyncIterator[str]:
        pass