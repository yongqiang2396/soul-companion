import uiautomator2 as u2
import time
import random
import logging
import asyncio
from typing import Callable, Optional, Dict, List
from dataclasses import dataclass

from ..config import CFG
from ..core.brain import Brain, BrainContext
from ..core.memory import Memory
from ..core.role import Role
from ..core.humanizer import Humanizer
from ..core.waker import Waker

LOG = logging.getLogger(__name__)

# Soul UI 选择器（基于之前采集的 UI）
SELECTORS = {
    # 主界面
    "match_entry": 'textContains("灵魂匹配")',
    "start_match": 'textContains("开始匹配")',
    "immediate_match": 'textContains("立即匹配")',
    "chat_tab": 'textContains("聊天")',
    "post_btn": 'textContains("发布瞬间")',
    "back_btn": 'desc("返回")',
    
    # 匹配结果页
    "match_rate": 'textContains("匹配度")',
    "nickname": 'textMatches(".*[♈♉♊♋♌♍♎♏♐♑♒♓].*")',
    "bio": 'textMatches(".*签名.*|.*引力签.*")',
    "online_tag": 'textContains("在线")',
    
    # 聊天页
    "input_box": 'className("android.widget.EditText")',
    "send_btn": 'textContains("发送")',
    "voice_switch": 'textContains("语音")',
    "ai_assistant": 'textContains("AI助手")',
    "emoji_btn": 'textContains("表情")',
    "more_btn": 'textContains("更多")',
    
    # 消息列表
    "msg_list": 'className("androidx.recyclerview.widget.RecyclerView")',
}

@dataclass
class SoulMessage:
    user_id: str
    user_name: str
    text: str
    timestamp: int

class SoulTransport:
    """Soul 自动化传输层：匹配 → 进聊天 → 监听消息 → 发送回复"""
    
    def __init__(self, brain: Brain):
        self.brain = brain
        self.d = u2.connect()
        self.running = False
        self.current_chat_user: Optional[str] = None
        self.stats = {"matched": 0, "replied": 0, "errors": 0}
        
    def start(self):
        """启动主循环"""
        self.running = True
        self.d.app_start(CFG.soul["package"])
        time.sleep(3)
        LOG.info("[Soul] Transport started")
        self._main_loop()

    def stop(self):
        self.running = False
        self.d.app_stop(CFG.soul["package"])
        LOG.info("[Soul] Transport stopped")

    def _main_loop(self):
        """主循环：匹配 → 聊天 → 返回 → 间隔"""
        while self.running:
            try:
                if self._one_cycle():
                    self.stats["matched"] += 1
                else:
                    self.stats["errors"] += 1
            except Exception as e:
                LOG.error(f"[Soul] Cycle error: {e}")
                self.stats["errors"] += 1
                self._recover()
            
            # 间隔
            if self.running:
                interval = random.randint(
                    CFG.soul["min_interval_sec"], 
                    CFG.soul["min_interval_sec"] + 15
                )
                LOG.info(f"[Soul] Sleep {interval}s...")
                time.sleep(interval)

    def _one_cycle(self) -> bool:
        """单次完整循环"""
        # 1. 从主界面进入匹配
        if not self._tap(SELECTORS["match_entry"], "灵魂匹配入口"):
            return False
        time.sleep(1.5)
        
        if not self._tap(SELECTORS["start_match"], "开始匹配"):
            self._back()
            return False
        time.sleep(1)
        
        # 2. 点击立即匹配
        if not self._tap(SELECTORS["immediate_match"], "立即匹配"):
            self._back()
            return False
        
        # 3. 等待匹配结果
        if not self._wait_match_result():
            self._back()
            self._back()
            return False
        
        # 4. 提取对方信息
        profile = self._extract_profile()
        user_id = profile.get("user_id", f"soul_{int(time.time())}")
        user_name = profile.get("nickname", "新朋友")
        
        # 5. 进入聊天循环
        self.current_chat_user = user_id
        self._chat_loop(user_id, user_name)
        
        # 6. 返回主界面
        self._back()  # 离开聊天页
        time.sleep(0.8)
        self._back()  # 离开匹配结果页
        time.sleep(0.8)
        self.current_chat_user = None
        
        return True

    def _chat_loop(self, user_id: str, user_name: str):
        """聊天循环：监听消息 → 大脑处理 → 发送"""
        LOG.info(f"[Soul] Chat loop start: {user_name} ({user_id})")
        last_seen_msgs = set()
        
        while self.running and self.current_chat_user == user_id:
            try:
                # 读取最新消息
                new_msgs = self._get_new_messages(user_id, last_seen_msgs)
                
                for msg in new_msgs:
                    LOG.info(f"[Soul] New msg from {user_name}: {msg.text[:30]}")
                    
                    # 构建上下文
                    ctx = BrainContext(
                        user_id=user_id,
                        user_name=user_name,
                        where=f"soul:{user_id}",
                        text=msg.text,
                        is_at_me=False,  # Soul 1v1 默认全是对自己
                    )
                    
                    # 发送/输入回调
                    def send_fn(text: str):
                        self._input_send(text)
                    
                    def typing_fn(on: bool):
                        # Soul 无"正在输入"指示，可留空或模拟
                        pass
                    
                    # 大脑处理（同步运行异步）
                    import asyncio
                    asyncio.run(self.brain.process(ctx, send_fn, typing_fn))
                    self.stats["replied"] += 1
                
                # 检测对方是否离开/匹配结束
                if self._is_chat_ended():
                    LOG.info("[Soul] Chat ended by peer")
                    break
                    
            except Exception as e:
                LOG.error(f"[Soul] Chat loop error: {e}")
                self.stats["errors"] += 1
            
            time.sleep(2)  # 轮询间隔

    def _get_new_messages(self, user_id: str, seen: set) -> List[SoulMessage]:
        """获取新消息（简易版：读 RecyclerView 最后几条）"""
        msgs = []
        try:
            rv = self.d(SELECTORS["msg_list"])
            if rv.exists:
                items = rv.child(className="android.widget.TextView")
                for i in range(max(0, items.count - 5), items.count):
                    txt = items[i].get_text()
                    if txt and txt not in seen:
                        seen.add(txt)
                        # 简单判断：非自己发的（实际需更精确区分）
                        msgs.append(SoulMessage(
                            user_id=user_id,
                            user_name="",
                            text=txt,
                            timestamp=int(time.time() * 1000),
                        ))
        except Exception as e:
            LOG.debug(f"[Soul] Get msgs error: {e}")
        return msgs

    def _is_chat_ended(self) -> bool:
        """检测聊天是否结束（对方退出/匹配解除）"""
        return (self.d(textContains("对方已离开")).exists or 
                self.d(textContains("匹配结束")).exists or
                self.d(textContains("重新匹配")).exists or
                self.d(textContains("TA已离开")).exists)

    def _extract_profile(self) -> dict:
        """提取对方画像"""
        return {
            "user_id": f"soul_{int(time.time())}",
            "nickname": self._get_text(SELECTORS["nickname"]) or "新朋友",
            "match_rate": self._get_text(SELECTORS["match_rate"]) or "未知",
            "bio": self._get_text(SELECTORS["bio"]) or "",
        }

    def _wait_match_result(self, timeout: int = None) -> bool:
        timeout = timeout or CFG.soul["match_timeout_sec"]
        for _ in range(timeout):
            if self.d(SELECTORS["match_rate"]).exists:
                return True
            if self.d(textContains("暂无合适")).exists:
                return False
            if self.d(textContains("网络")).exists:
                return False
            if self.d(textContains("失败")).exists:
                return False
            time.sleep(1)
        return False

    def _input_send(self, text: str) -> bool:
        """输入并发送（回车键）"""
        try:
            box = self.d(SELECTORS["input_box"])
            if not box.wait(timeout=3):
                return False
            box.clear_text()
            box.set_text(text)
            time.sleep(random.uniform(0.2, 0.5))
            self.d.press("enter")
            return True
        except Exception as e:
            LOG.error(f"[Soul] Input send error: {e}")
            return False

    def _tap(self, selector: str, desc: str = "", timeout: int = 5) -> bool:
        try:
            el = self.d(selector).wait(timeout=timeout)
            if el.exists:
                el.click()
                time.sleep(random.uniform(0.4, 1.0))
                return True
        except Exception as e:
            LOG.warning(f"[Soul] Tap {desc} error: {e}")
        return False

    def _back(self):
        self.d.press("back")
        time.sleep(0.5)

    def _get_text(self, selector: str, timeout: int = 3) -> Optional[str]:
        try:
            el = self.d(selector).wait(timeout=timeout)
            return el.get_text().strip() if el.exists else None
        except:
            return None

    def _recover(self):
        """异常恢复：多层 back 回主页"""
        for _ in range(4):
            if self.d(SELECTORS["post_btn"]).exists:
                return
            self._back()
        # 实在不行重启
        self.d.app_stop(CFG.soul["package"])
        time.sleep(2)
        self.d.app_start(CFG.soul["package"])
        time.sleep(4)