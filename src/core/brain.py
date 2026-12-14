import logging
from typing import List, Optional, Dict
from dataclasses import dataclass

from .memory import Memory
from .role import Role
from .humanizer import Humanizer
from .waker import Waker
from ..llm.factory import create_llm_client, get_active_llm_config, LLMConfig
from ..llm.base import Message

LOG = logging.getLogger(__name__)

@dataclass
class BrainContext:
    user_id: str
    user_name: str
    where: str  # "soul:user_id"
    text: str
    is_at_me: bool = False

class Brain:
    """大脑：记忆+角色+模型 → 回复 → 写回记忆"""
    def __init__(self, memory: Memory, role: Role, humanizer: Humanizer, waker: Waker):
        self.memory = memory
        self.role = role
        self.humanizer = humanizer
        self.waker = waker
        self.llm = create_llm_client()
        self.llm_cfg = get_active_llm_config()

    def should_wake(self, ctx: BrainContext) -> bool:
        """判断是否该回复"""
        result = self.waker.should_wake(
            key=ctx.user_id,
            user_id=ctx.user_id,
            name=ctx.user_name,
            text=ctx.text,
            is_at_me=ctx.is_at_me,
        )
        return result["wake"]

    def build_messages(self, ctx: BrainContext) -> List[Message]:
        """组装发给模型的 messages"""
        # 1. System prompt (角色 + 记忆)
        mem_text = self.memory.render_full_context(ctx.user_id)
        system_prompt = self.role.build_system_prompt(mem_text)
        
        messages = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=ctx.text),
        ]
        return messages

    async def generate_reply(self, ctx: BrainContext) -> str:
        """生成回复文本"""
        messages = self.build_messages(ctx)
        
        # 干跑模式：只打印不发
        from ..config import CFG
        if CFG.runtime.get('dry_run', False):
            LOG.info(f"[DRY RUN] Would send to LLM: {messages[-1].content[:50]}...")
            return "[DRY RUN] 这是一条测试回复"

        try:
            resp = await self.llm.chat(messages, self.llm_cfg)
            reply = resp.content.strip()
            LOG.info(f"[Brain] Generated reply: {reply[:50]}...")
            return reply
        except Exception as e:
            LOG.error(f"[Brain] LLM error: {e}")
            return "（网络抽了，等会再聊）"

    async def process(self, ctx: BrainContext, send_fn, typing_fn) -> bool:
        """完整处理流程：唤醒 → 生成 → 拟人发送 → 记忆"""
        # 1. 唤醒判断
        if not self.should_wake(ctx):
            LOG.debug(f"[Brain] Not waking for {ctx.user_id}")
            return False

        # 2. 生成回复
        reply = await self.generate_reply(ctx)
        if not reply:
            return False

        # 3. 拟人化发送
        sent_parts = await self.humanizer.say(reply, send_fn, typing_fn)

        # 4. 写回记忆
        full_reply = "\n".join(sent_parts)
        self.memory.record_interaction(
            user_id=ctx.user_id,
            where=ctx.where,
            who=ctx.user_name,
            text=ctx.text,
            reply=full_reply,
        )

        return True