import json
import time
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any
from threading import Lock
import logging

from ..config import CFG, DATA_DIR

LOG = logging.getLogger(__name__)

PEOPLE_FILE = DATA_DIR / 'people' / 'people.json'
TURNS_FILE = DATA_DIR / 'people' / 'turns.jsonl'

@dataclass
class PersonMemory:
    user_id: str
    name: str = ""
    traits: List[str] = field(default_factory=list)      # 长期特质
    facts: List[str] = field(default_factory=list)       # 硬性事实
    topics: List[str] = field(default_factory=list)      # 近期话题
    pending: List[str] = field(default_factory=list)     # 待办/想问的事
    interactions: int = 0
    first_seen_at: int = 0
    last_seen_at: int = 0

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> 'PersonMemory':
        return cls(**d)

class Memory:
    """按「人」存的记忆账本 + 跨场合对话流"""
    def __init__(self, cfg: dict = None):
        self.cfg = cfg or CFG.memory
        self._lock = Lock()
        self._people: Dict[str, PersonMemory] = {}
        self._load()

    def _load(self):
        PEOPLE_FILE.parent.mkdir(parents=True, exist_ok=True)
        if PEOPLE_FILE.exists():
            with open(PEOPLE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self._people = {k: PersonMemory.from_dict(v) for k, v in data.items()}
        LOG.info(f"[Memory] Loaded {len(self._people)} people")

    def _save(self):
        with self._lock:
            with open(PEOPLE_FILE, 'w', encoding='utf-8') as f:
                json.dump({k: v.to_dict() for k, v in self._people.items()}, f, ensure_ascii=False, indent=2)

    def _append_turn(self, where: str, who: str, text: str, reply: str = ""):
        """写入跨场合对话流"""
        row = {
            "t": int(time.time() * 1000),
            "where": where,
            "who": who,
            "text": text,
            "reply": reply,
        }
        with self._lock:
            with open(TURNS_FILE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')

    # ---- 对外 API ----
    def get_or_create(self, user_id: str, name: str = "") -> PersonMemory:
        if user_id not in self._people:
            now = int(time.time() * 1000)
            self._people[user_id] = PersonMemory(
                user_id=user_id,
                name=name or f"用户{user_id[-4:]}",
                first_seen_at=now,
                last_seen_at=now,
            )
            self._save()
        else:
            self._people[user_id].last_seen_at = int(time.time() * 1000)
            if name and not self._people[user_id].name:
                self._people[user_id].name = name
                self._save()
        return self._people[user_id]

    def remember(self, user_id: str, **kwargs):
        """记忆写入：traits/facts/topics/pending"""
        p = self.get_or_create(user_id)
        changed = False
        for k, v in kwargs.items():
            if k in ('traits', 'facts', 'topics', 'pending') and isinstance(v, list):
                lst = getattr(p, k)
                for item in v:
                    if item not in lst:
                        lst.append(item)
                        changed = True
                # 裁剪
                max_len = self.cfg.get(f'max_{k}', 50)
                if len(lst) > max_len:
                    setattr(p, k, lst[-max_len:])
                    changed = True
        if changed:
            p.last_seen_at = int(time.time() * 1000)
            self._save()

    def record_interaction(self, user_id: str, where: str, who: str, text: str, reply: str):
        """记录一轮对话"""
        p = self.get_or_create(user_id)
        p.interactions += 1
        p.last_seen_at = int(time.time() * 1000)
        self._save()
        self._append_turn(where, who, text, reply)

    def render_person(self, user_id: str) -> str:
        """生成注入提示词的人设账本文本"""
        p = self._people.get(user_id)
        if not p:
            return ""
        lines = [f"【关于 {p.name}（{p.user_id}）的一本账】"]
        if p.traits:
            lines.append("你了解他：" + "、".join(p.traits[-self.cfg.get('max_traits', 40):]))
        if p.facts:
            lines.append("他告诉过你：" + "、".join(p.facts[-self.cfg.get('max_facts', 60):]))
        if p.topics:
            lines.append("最近聊过：" + "、".join(p.topics[-self.cfg.get('max_topics', 20):]))
        if p.pending:
            lines.append("你想问/想说：" + "、".join(p.pending[-self.cfg.get('max_pending', 10):]))
        lines.append(f"你们互动过 {p.interactions} 次")
        return "\n".join(lines)

    def recent_turns(self, user_id: str, limit: int = None) -> List[dict]:
        """读取最近 N 轮对话（跨场合）"""
        limit = limit or self.cfg.get('recent_turns_for_prompt', 16)
        turns = []
        if not TURNS_FILE.exists():
            return turns
        with open(TURNS_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    row = json.loads(line.strip())
                    # 简单匹配：where 以 user_id 结尾，或 who 匹配
                    p = self._people.get(user_id)
                    if row.get('where', '').endswith(f":{user_id}") or (p and row.get('who') == p.name):
                        turns.append(row)
                except:
                    pass
        return turns[-limit:]

    def render_recent(self, user_id: str, limit: int = None) -> str:
        turns = self.recent_turns(user_id, limit)
        if not turns:
            return ""
        lines = ["【最近的对话】"]
        for t in turns:
            who = t.get('who', '?')
            text = t.get('text', '')
            reply = t.get('reply', '')
            lines.append(f"{who}：{text}")
            if reply:
                lines.append(f"你：{reply}")
        return "\n".join(lines)

    def render_full_context(self, user_id: str) -> str:
        """完整上下文：人设账本 + 最近对话"""
        parts = []
        person = self.render_person(user_id)
        if person:
            parts.append(person)
        recent = self.render_recent(user_id)
        if recent:
            parts.append(recent)
        return "\n\n".join(parts)