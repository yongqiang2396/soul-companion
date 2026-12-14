from .base import LLMClient, LLMConfig
from .openai_compat import OpenAICompatibleClient
from ..config import CFG

def create_llm_client() -> LLMClient:
    """根据配置创建 LLM 客户端"""
    # 目前所有主流 API 都是 OpenAI 兼容格式
    return OpenAICompatibleClient()

def get_active_llm_config() -> LLMConfig:
    """从全局配置获取当前激活模型的 LLMConfig"""
    m = CFG.get_active_llm_config()
    return LLMConfig(
        base_url=m['base_url'],
        model=m['model'],
        api_key=m.get('api_key', ''),
        temperature=m.get('temperature', 0.85),
        max_tokens=m.get('max_tokens', 300),
        presence_penalty=m.get('presence_penalty', 0.3),
        frequency_penalty=m.get('frequency_penalty', 0.3),
        supports_stream=m.get('supports_stream', True),
    )