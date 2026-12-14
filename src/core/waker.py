import time
import random
import logging
from dataclasses import dataclass, field
from typing import Dict, Optional, List
from threading import Lock

from ..config import CFG

LOG = logging.getLogger(__name__)

@dataclass
class WakerConfig:
    names: List[str] = field(default_factory=list)
    owner_ids: List[str] = field(default_factory=list)
    probability: float = 0.08
    at_mention: bool = True
    name_mention: bool = True
    question: bool = True
    keywords: List[str] = field(default_factory=list)
    dive_after_wake_ms: int = 15000
    group_at_only: bool = False

class Waker:
    """判断该不该醒：@、名字、提问、关键词、概率、主人"""
    def __init__(self, cfg: dict = None):
        c = cfg or CFG.waker
        self.cfg = WakerConfig(**c)
        self._dive_until: Dict[str, int] = {}  # key -> timestamp(ms)
        self._lock = Lock()

    def set_config(self, key: str, **kwargs):
        """运行时动态调整（如针对特定用户）"""
        pass

    def _is_diving(self, key: str) -> bool:
        with self._lock:
            until = self._dive_until.get(key, 0)
            return time.time() * 1000 < until

    def _set_dive(self, key: str):
        with self._lock:
            self._dive_until[key] = int(time.time() * 1000) + self.cfg.dive_after_wake_ms

    def should_wake(self, key: str, user_id: str, name: str, text: str, is_at_me: bool = False) -> dict:
        """
        返回 {wake: bool, reason: str}
        key: 会话键，Soul 用 user_id
        """
        # 1. 潜水期内不醒
        if self._is_diving(key):
            return {"wake": False, "reason": "diving"}

        reasons = []

        # 2. 被 @
        if self.cfg.at_mention and is_at_me:
            reasons.append("at_mention")

        # 3. 被叫名字
        if self.cfg.name_mention and self.cfg.names:
            for n in self.cfg.names:
                if n in text:
                    reasons.append("name_mention")
                    break

        # 4. 包含疑问句
        if self.cfg.question and ('?' in text or '？' in text or 
                                   text.endswith(('吗', '么', '呢', '吧', '嘛'))):
            reasons.append("question")

        # 5. 关键词
        if self.cfg.keywords:
            for kw in self.cfg.keywords:
                if kw in text:
                    reasons.append(f"keyword:{kw}")
                    break

        # 6. 主人说话必醒
        if user_id in self.cfg.owner_ids:
            reasons.append("owner")

        # 7. 随机概率（兜底）
        if not reasons and self.cfg.probability > 0:
            if random.random() < self.cfg.probability:
                reasons.append("random")

        wake = len(reasons) > 0
        if wake:
            self._set_dive(key)
            reason = reasons[0]
            LOG.info(f"[Waker] WAKE key={key} user={user_id} reason={reason}")
        else:
            LOG.debug(f"[Waker] SLEEP key={key} user={user_id}")

        return {"wake": wake, "reason": reasons[0] if reasons else "none"}