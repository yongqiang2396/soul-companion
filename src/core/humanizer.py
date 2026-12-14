import time
import random
import logging
import re
from typing import Callable, List, Optional
from dataclasses import dataclass

from ..config import CFG

LOG = logging.getLogger(__name__)

@dataclass
class HumanizerConfig:
    ms_per_char: int = 85
    base_delay_ms: int = 800
    gap_range_ms: tuple = (700, 2600)
    long_pause_prob: float = 0.12
    long_pause_range_ms: tuple = (3000, 8000)
    burst_max: int = 3
    split_on_newline: bool = True
    split_on_punct: bool = True

class Humanizer:
    """像人一样打字：延迟 → 分条 → 停顿"""
    def __init__(self, cfg: dict = None):
        c = cfg or CFG.humanizer
        self.cfg = HumanizerConfig(**c)
        self._last_send_ts = 0

    def _typing_duration(self, text: str) -> float:
        """按字数计算打字时长 + 抖动"""
        base = len(text) * self.cfg.ms_per_char + self.cfg.base_delay_ms
        jitter = random.uniform(-0.15, 0.25) * base
        return max(300, (base + jitter) / 1000)  # 秒，最小 0.3s

    def _split_message(self, text: str) -> List[str]:
        """拆分长消息：换行优先，标点次之，超长强制切"""
        parts = []
        if self.cfg.split_on_newline and '\n' in text:
            parts = [p.strip() for p in text.split('\n') if p.strip()]
        elif self.cfg.split_on_punct:
            # 按中文标点切，保留标点
            parts = re.split(r'([。！？!?])', text)
            merged = []
            for i in range(0, len(parts), 2):
                seg = parts[i]
                if i + 1 < len(parts):
                    seg += parts[i + 1]
                seg = seg.strip()
                if seg:
                    merged.append(seg)
            parts = merged
        else:
            parts = [text]

        # 强制拆分过长片段（>80字）
        final = []
        for p in parts:
            if len(p) > 80:
                mid = len(p) // 2
                cut = p.rfind('，', 0, mid)
                if cut == -1:
                    cut = p.rfind('、', 0, mid)
                if cut == -1:
                    cut = mid
                final.append(p[:cut+1])
                final.append(p[cut+1:])
            else:
                final.append(p)

        # 限制最大条数
        if len(final) > self.cfg.burst_max:
            extra = final[self.cfg.burst_max - 1:]
            final = final[:self.cfg.burst_max - 1]
            final.append(' '.join(extra))
        return final

    async def say(self, text: str, send_fn: Callable[[str], None], 
                  typing_fn: Optional[Callable[[bool], None]] = None) -> List[str]:
        """
        拟人化发送
        :param text: 要发的完整文本
        :param send_fn: 发送函数 (text) -> None
        :param typing_fn: 可选，设置"正在输入"状态 (on: bool) -> None
        :return: 实际发出的每条文本列表
        """
        parts = self._split_message(text)
        sent = []

        for i, part in enumerate(parts):
            # 打字延迟
            dur = self._typing_duration(part)
            if typing_fn:
                typing_fn(True)
            LOG.debug(f"[Humanizer] Typing {len(part)} chars for {dur:.2f}s")
            # 使用同步 sleep（在异步函数中用 asyncio.sleep 更好，但为了兼容同步调用）
            time.sleep(dur)

            # 发送
            send_fn(part)
            sent.append(part)
            LOG.info(f"[Humanizer] Sent [{i+1}/{len(parts)}]: {part[:30]}...")

            if typing_fn:
                typing_fn(False)

            # 条间停顿（最后一条不停）
            if i < len(parts) - 1:
                gap = random.uniform(*self.cfg.gap_range_ms) / 1000
                # 概率触发长停顿
                if random.random() < self.cfg.long_pause_prob:
                    gap += random.uniform(*self.cfg.long_pause_range_ms) / 1000
                LOG.debug(f"[Humanizer] Gap {gap:.2f}s")
                time.sleep(gap)

        return sent