import os
import time
import logging
import threading
import json
from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.properties import StringProperty, BooleanProperty, ListProperty, NumericProperty
from kivy.metrics import dp
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.dropitem import MDDropDownItem
from kivymd.uix.spinner import MDSpinner
from kivymd.uix.tab import MDTabsBase
from kivymd.uix.slider import MDSlider
from kivymd.uix.selectioncontrol import MDSwitch
from kivymd.uix.dialog import MDDialog
from kivymd.uix.list import TwoLineListItem

# 初始化日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%H:%M:%S'
)
LOG = logging.getLogger(__name__)

# 延迟导入核心模块（避免打包时依赖问题）
def get_core_modules():
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from src.config import CFG, Config
    from src.core.memory import Memory
    from src.core.role import Role
    from src.core.humanizer import Humanizer
    from src.core.waker import Waker
    from src.core.brain import Brain
    from src.transport.soul import SoulTransport
    return CFG, Config, Memory, Role, Humanizer, Waker, Brain, SoulTransport

# ============ 设置页面 KV ============
SETTINGS_KV = '''
<SettingsTab@MDBoxLayout,MDTabsBase>:
    orientation: 'vertical'
    padding: dp(16)
    spacing: dp(12)
    adaptive_height: True

<SettingRow@MDBoxLayout>:
    orientation: 'horizontal'
    spacing: dp(12)
    size_hint_y: None
    height: dp(56)
    MDLabel:
        id: label
        text: "设置项"
        font_style: "Body1"
        theme_text_color: "Primary"
        size_hint_x: 0.45
        valign: "middle"
        halign: "left"
    MDBoxLayout:
        id: control_area
        orientation: 'horizontal'
        spacing: dp(8)
        size_hint_x: 0.55
        adaptive_height: True

<SliderRow@SettingRow>:
    MDSlider:
        id: slider
        min: 0
        max: 100
        value: 50
        step: 1
        size_hint_x: 0.7
        on_value: root.dispatch('on_slider_change', self.value)
    MDLabel:
        id: value_label
        text: "50"
        font_style: "Body2"
        theme_text_color: "Secondary"
        size_hint_x: 0.2
        halign: "right"
        valign: "middle"

<SwitchRow@SettingRow>:
    MDSwitch:
        id: switch
        active: False
        pos_hint: {"center_y": .5}
        on_active: root.dispatch('on_switch_change', self.active)

<InputRow@SettingRow>:
    MDTextField:
        id: input_field
        hint_text: "输入值"
        mode: "fill"
        size_hint_x: 0.7
        on_text_validate: root.dispatch('on_input_change', self.text)

<MultiInputRow@SettingRow>:
    MDTextField:
        id: input_field
        hint_text: "用逗号分隔"
        mode: "fill"
        size_hint_x: 0.7
        multiline: False
        on_text_validate: root.dispatch('on_input_change', self.text)

<SectionHeader@MDLabel>:
    text: "分组标题"
    font_style: "H6"
    theme_text_color: "Primary"
    size_hint_y: None
    height: dp(40)
    padding: [0, dp(8), 0, dp(4)]

<InfoLabel@MDLabel>:
    text: "提示信息"
    font_style: "Caption"
    theme_text_color: "Hint"
    size_hint_y: None
    height: dp(30)
    halign: "left"

SettingsScreen:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "设置"
            elevation: 4
            left_action_items: [["arrow-left", lambda x: app.close_settings()]]
            right_action_items: [["content-save", lambda x: app.save_all_settings()]]
        
        MDTabs:
            id: settings_tabs
            on_tab_switch: app.on_tab_switch(*args)
            
            SettingsTab:
                title: "Soul自动化"
                MDScrollView:
                    MDBoxLayout:
                        id: soul_settings_content
                        orientation: 'vertical'
                        spacing: dp(8)
                        adaptive_height: True
                        padding: [0, dp(8), 0, 0]
            
            SettingsTab:
                title: "拟人化发送"
                MDScrollView:
                    MDBoxLayout:
                        id: humanizer_settings_content
                        orientation: 'vertical'
                        spacing: dp(8)
                        adaptive_height: True
                        padding: [0, dp(8), 0, 0]
            
            SettingsTab:
                title: "唤醒判断"
                MDScrollView:
                    MDBoxLayout:
                        id: waker_settings_content
                        orientation: 'vertical'
                        spacing: dp(8)
                        adaptive_height: True
                        padding: [0, dp(8), 0, 0]
            
            SettingsTab:
                title: "记忆与模型"
                MDScrollView:
                    MDBoxLayout:
                        id: memory_model_settings_content
                        orientation: 'vertical'
                        spacing: dp(8)
                        adaptive_height: True
                        padding: [0, dp(8), 0, 0]
            
            SettingsTab:
                title: "运行控制"
                MDScrollView:
                    MDBoxLayout:
                        id: runtime_settings_content
                        orientation: 'vertical'
                        spacing: dp(8)
                        adaptive_height: True
                        padding: [0, dp(8), 0, 0]
'''

# ============ 主界面 KV（增加 SettingsScreen 导入）==========
MAIN_KV = '''
<LogLine@MDLabel>:
    font_size: "11sp"
    font_name: "RobotoMono-Regular"
    size_hint_y: None
    height: self.texture_size[1] + dp(2)
    text_size: self.width, None
    markup: True
    halign: "left"
    valign: "middle"

MDScreen:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "Soul Companion"
            elevation: 4
            right_action_items: 
                - ["cog", lambda x: app.open_settings()]
                - ["flask-outline", lambda x: app.toggle_dry_run()]
                - ["bug-report", lambda x: app.test_model()]
        
        MDScrollView:
            MDBoxLayout:
                id: main_content
                orientation: 'vertical'
                padding: dp(16)
                spacing: dp(12)
                adaptive_height: True
                size_hint_x: 1
                
                # 状态卡
                MDCard:
                    id: status_card
                    padding: dp(16)
                    radius: [12, 12, 12, 12]
                    elevation: 2
                    MDBoxLayout:
                        orientation: 'vertical'
                        spacing: dp(8)
                        MDLabel:
                            id: status_label
                            text: "状态: " + app.status_text
                            font_style: "H6"
                            theme_text_color: "Primary"
                        MDLabel:
                            id: stats_label
                            text: app.stats_text
                            font_style: "Body2"
                            theme_text_color: "Secondary"
                        MDBoxLayout:
                            spacing: dp(8)
                            size_hint_y: None
                            height: dp(48)
                            MDRaisedButton:
                                id: toggle_btn
                                text: "▶ 启动服务" if not app.running else "■ 停止服务"
                                on_release: app.toggle_service()
                                md_bg_color: app.theme_cls.primary_color if not app.running else app.theme_cls.error_color
                            MDIconButton:
                                icon: "refresh"
                                on_release: app.refresh_stats()
                                tooltip_text: "刷新统计"
                
                # 模型选择卡
                MDCard:
                    padding: dp(16)
                    radius: [12, 12, 12, 12]
                    elevation: 2
                    MDBoxLayout:
                        orientation: 'vertical'
                        spacing: dp(8)
                        MDLabel:
                            text: "当前模型"
                            font_style: "H6"
                            theme_text_color: "Primary"
                        MDBoxLayout:
                            spacing: dp(8)
                            size_hint_y: None
                            height: dp(56)
                            MDDropDownItem:
                                id: model_dropdown
                                pos_hint: {"center_y": .5}
                                on_release: app.open_model_menu()
                                text: "当前: " + app.current_model_name
                            MDIconButton:
                                icon: "test-tube"
                                on_release: app.test_model()
                                tooltip_text: "测试模型连通性"
                
                # 角色卡预览/编辑
                MDCard:
                    padding: dp(16)
                    radius: [12, 12, 12, 12]
                    elevation: 2
                    MDBoxLayout:
                        orientation: 'vertical'
                        spacing: dp(8)
                        MDBoxLayout:
                            spacing: dp(8)
                            size_hint_y: None
                            height: dp(40)
                            MDLabel:
                                text: "角色卡"
                                font_style: "H6"
                                theme_text_color: "Primary"
                            MDIconButton:
                                icon: "pencil"
                                on_release: app.edit_role()
                                tooltip_text: "编辑角色卡"
                            MDIconButton:
                                icon: "check-circle-outline"
                                on_release: app.lint_role()
                                tooltip_text: "体检角色卡"
                        MDTextField:
                            id: role_preview
                            readonly: True
                            multiline: True
                            max_height: dp(200)
                            hint_text: "角色卡内容预览..."
                            mode: "fill"
                            fill_color: 0, 0, 0, 0.1
                
                # 实时日志
                MDCard:
                    padding: dp(16)
                    radius: [12, 12, 12, 12]
                    elevation: 2
                    MDBoxLayout:
                        orientation: 'vertical'
                        spacing: dp(8)
                        size_hint_y: None
                        height: dp(300)
                        MDBoxLayout:
                            spacing: dp(8)
                            size_hint_y: None
                            height: dp(40)
                            MDLabel:
                                text: "实时日志"
                                font_style: "H6"
                                theme_text_color: "Primary"
                            MDIconButton:
                                icon: "delete-outline"
                                on_release: app.clear_log()
                                tooltip_text: "清空日志"
                        MDScrollView:
                            id: log_scroll
                            bar_width: dp(4)
                            bar_color: app.theme_cls.primary_color
                            MDBoxLayout:
                                id: log_container
                                orientation: 'vertical'
                                spacing: dp(1)
                                adaptive_height: True
                                size_hint_x: 1
                                padding: [dp(4), 0, dp(4), 0]
'''

# 合并 KV
KV = SETTINGS_KV + "\n" + MAIN_KV


class SettingsTab(MDBoxLayout):
    pass


class SettingRow(MDBoxLayout):
    pass


class SliderRow(SettingRow):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.register_event_type('on_slider_change')
        self.register_event_type('on_input_change')
        self.register_event_type('on_switch_change')

    def on_slider_change(self, value):
        pass

    def on_input_change(self, text):
        pass

    def on_switch_change(self, active):
        pass


class SwitchRow(SettingRow):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.register_event_type('on_switch_change')

    def on_switch_change(self, active):
        pass


class InputRow(SettingRow):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.register_event_type('on_input_change')

    def on_input_change(self, text):
        pass


class MultiInputRow(SettingRow):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.register_event_type('on_input_change')

    def on_input_change(self, text):
        pass


class SectionHeader(MDLabel):
    pass


class InfoLabel(MDLabel):
    pass


class SettingsScreen(MDScreen):
    pass


class SoulCompanionApp(MDApp):
    running = BooleanProperty(False)
    dry_run = BooleanProperty(False)
    status_text = StringProperty("就绪")
    stats_text = StringProperty("匹配: 0  |  回复: 0  |  错误: 0")
    log_lines = ListProperty([])
    current_model_name = StringProperty("DeepSeek")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.transport = None
        self.brain = None
        self._log_max_lines = 300
        self.model_menu = None
        self.settings_screen = None
        self._settings_widgets = {}  # 存储设置控件引用 {section: {key: widget}}
        self._pending_settings = {}  # 待保存的设置

    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Teal"
        self.theme_cls.accent_palette = "Amber"
        self.theme_cls.font_styles.update({
            "RobotoMono-Regular": ["RobotoMono-Regular", 16, False, 0.15],
        })
        return Builder.load_string(KV)

    def on_start(self):
        CFG, Config, Memory, Role, Humanizer, Waker, Brain, SoulTransport = get_core_modules()
        self.CFG = CFG
        
        self.dry_run = CFG.runtime.get('dry_run', False)
        CFG.runtime['dry_run'] = self.dry_run
        
        self.memory = Memory()
        self.role = Role.load()
        self.humanizer = Humanizer()
        self.waker = Waker()
        self.brain = Brain(self.memory, self.role, self.humanizer, self.waker)
        self.transport = SoulTransport(self.brain)
        
        self._update_model_dropdown()
        self._update_role_preview()
        self._append_log("[APP] 初始化完成", "success")

    # ============ 设置页面构建 ============
    def open_settings(self):
        if self.settings_screen is None:
            self.settings_screen = Builder.load_string(SETTINGS_KV)
            self._build_all_settings_tabs()
        # 切换到设置屏幕
        self.root.current = 'settings' if hasattr(self.root, 'current') else None
        # 简单方式：用 ScreenManager 或直接 add_widget
        if not hasattr(self.root, 'manager'):
            # 创建一个简单的 ScreenManager 替换根布局
            from kivymd.uix.screenmanager import MDScreenManager
            sm = MDScreenManager()
            main_screen = self.root
            main_screen.name = 'main'
            self.settings_screen.name = 'settings'
            sm.add_widget(main_screen)
            sm.add_widget(self.settings_screen)
            self.root = sm
        self.root.current = 'settings'

    def close_settings(self):
        if hasattr(self.root, 'current'):
            self.root.current = 'main'

    def _build_all_settings_tabs(self):
        """构建所有设置标签页"""
        self._build_soul_settings()
        self._build_humanizer_settings()
        self._build_waker_settings()
        self._build_memory_model_settings()
        self._build_runtime_settings()

    def _build_soul_settings(self):
        content = self.settings_screen.ids.soul_settings_content
        cfg = self.CFG.soul
        widgets = {}
        
        # 最大匹配次数
        w = self._add_slider_row(content, "最大匹配次数/次", "max_matches_per_run", 
                                 cfg.get('max_matches_per_run', 20), 1, 100, "每次运行最多匹配多少次")
        widgets['max_matches_per_run'] = w
        
        # 最小间隔
        w = self._add_slider_row(content, "匹配间隔(秒)", "min_interval_sec",
                                 cfg.get('min_interval_sec', 35), 10, 120, "两次匹配之间的最小间隔")
        widgets['min_interval_sec'] = w
        
        # 匹配超时
        w = self._add_slider_row(content, "匹配超时(秒)", "match_timeout_sec",
                                 cfg.get('match_timeout_sec', 30), 10, 60, "等待匹配结果的最长时间")
        widgets['match_timeout_sec'] = w
        
        # 发送延迟范围（两个滑块）
        delay = cfg.get('send_delay_range', [1.2, 2.5])
        w1 = self._add_slider_row(content, "发送延迟-最小(秒)", "send_delay_min",
                                  delay[0], 0.5, 10.0, "匹配成功后最小延迟发送")
        w2 = self._add_slider_row(content, "发送延迟-最大(秒)", "send_delay_max",
                                  delay[1], 0.5, 10.0, "匹配成功后最大延迟发送")
        widgets['send_delay_min'] = w1
        widgets['send_delay_max'] = w2
        
        self._settings_widgets['soul'] = widgets

    def _build_humanizer_settings(self):
        content = self.settings_screen.ids.humanizer_settings_content
        cfg = self.CFG.humanizer
        widgets = {}
        
        w = self._add_slider_row(content, "每字打字毫秒数", "ms_per_char",
                                 cfg.get('ms_per_char', 85), 30, 200, "越大打字越慢")
        widgets['ms_per_char'] = w
        
        w = self._add_slider_row(content, "基础延迟(ms)", "base_delay_ms",
                                 cfg.get('base_delay_ms', 800), 200, 3000, "每条消息的基础延迟")
        widgets['base_delay_ms'] = w
        
        w = self._add_slider_row(content, "条间停顿-最小(ms)", "gap_min",
                                 cfg.get('gap_range_ms', [700, 2600])[0], 200, 5000, "分条发送时的最小停顿")
        w2 = self._add_slider_row(content, "条间停顿-最大(ms)", "gap_max",
                                  cfg.get('gap_range_ms', [700, 2600])[1], 200, 10000, "分条发送时的最大停顿")
        widgets['gap_min'] = w
        widgets['gap_max'] = w2
        
        w = self._add_slider_row(content, "长停顿概率", "long_pause_prob",
                                 int(cfg.get('long_pause_prob', 0.12) * 100), 0, 50, "触发长停顿的概率(%)")
        widgets['long_pause_prob'] = w
        
        w = self._add_slider_row(content, "长停顿-最小(ms)", "long_pause_min",
                                 cfg.get('long_pause_range_ms', [3000, 8000])[0], 1000, 20000, "长停顿最小时长")
        w2 = self._add_slider_row(content, "长停顿-最大(ms)", "long_pause_max",
                                  cfg.get('long_pause_range_ms', [3000, 8000])[1], 1000, 30000, "长停顿最大时长")
        widgets['long_pause_min'] = w
        widgets['long_pause_max'] = w2
        
        w = self._add_slider_row(content, "单次最多发几条", "burst_max",
                                 cfg.get('burst_max', 3), 1, 8, "拟人化拆分后的最大条数")
        widgets['burst_max'] = w
        
        w = self._add_switch_row(content, "按换行符分条", "split_on_newline",
                                 cfg.get('split_on_newline', True), "遇到换行自动拆分为多条")
        widgets['split_on_newline'] = w
        
        w = self._add_switch_row(content, "按标点符号分条", "split_on_punct",
                                 cfg.get('split_on_punct', True), "按中文标点自动拆分")
        widgets['split_on_punct'] = w
        
        self._settings_widgets['humanizer'] = widgets

    def _build_waker_settings(self):
        content = self.settings_screen.ids.waker_settings_content
        cfg = self.CFG.waker
        widgets = {}
        
        w = self._add_slider_row(content, "随机唤醒概率(%)", "probability",
                                 int(cfg.get('probability', 0.08) * 100), 0, 50, "无触发条件时的随机回复概率")
        widgets['probability'] = w
        
        w = self._add_input_row(content, "触发关键词(逗号分隔)", "keywords",
                               ','.join(cfg.get('keywords', [])), "如: 在吗,睡了吗,干嘛呢")
        widgets['keywords'] = w
        
        w = self._add_slider_row(content, "潜水冷却(秒)", "dive_after_wake_sec",
                                 cfg.get('dive_after_wake_ms', 15000) // 1000, 5, 120, "说完话后多少秒内不再唤醒")
        widgets['dive_after_wake_sec'] = w
        
        w = self._add_switch_row(content, "被@必醒", "at_mention",
                                 cfg.get('at_mention', True), "检测到@提及必定回复")
        widgets['at_mention'] = w
        
        w = self._add_switch_row(content, "叫名字必醒", "name_mention",
                                 cfg.get('name_mention', True), "消息包含设定名字必定回复")
        widgets['name_mention'] = w
        
        w = self._add_switch_row(content, "疑问句必醒", "question",
                                 cfg.get('question', True), "检测到问号/语气词必定回复")
        widgets['question'] = w
        
        w = self._add_input_row(content, "名字列表(逗号分隔)", "names",
                               ','.join(cfg.get('names', [])), "如: 小鱼,鱼鱼,AI")
        widgets['names'] = w
        
        w = self._add_input_row(content, "主人ID列表(逗号分隔)", "owner_ids",
                               ','.join(cfg.get('owner_ids', [])), "这些用户发消息必醒")
        widgets['owner_ids'] = w
        
        self._settings_widgets['waker'] = widgets

    def _build_memory_model_settings(self):
        content = self.settings_screen.ids.memory_model_settings_content
        cfg = self.CFG
        widgets = {}
        
        # 记忆设置
        content.add_widget(SectionHeader(text="记忆设置"))
        
        w = self._add_slider_row(content, "最大特质数", "max_traits",
                                 cfg.memory.get('max_traits', 40), 10, 200, "长期性格特质保留上限")
        widgets['max_traits'] = w
        
        w = self._add_slider_row(content, "最大事实数", "max_facts",
                                 cfg.memory.get('max_facts', 60), 10, 300, "硬性事实保留上限")
        widgets['max_facts'] = w
        
        w = self._add_slider_row(content, "最大话题数", "max_topics",
                                 cfg.memory.get('max_topics', 20), 5, 100, "近期话题保留上限")
        widgets['max_topics'] = w
        
        w = self._add_slider_row(content, "上下文轮数", "recent_turns",
                                 cfg.memory.get('recent_turns_for_prompt', 16), 4, 50, "注入Prompt的最近对话轮数")
        widgets['recent_turns'] = w
        
        # 模型参数
        content.add_widget(SectionHeader(text="模型参数"))
        
        w = self._add_slider_row(content, "Temperature", "temperature",
                                 int(cfg.llm.get('temperature', 0.85) * 100), 10, 150, "采样温度(÷100)")
        widgets['temperature'] = w
        
        w = self._add_slider_row(content, "Max Tokens", "max_tokens",
                                 cfg.llm.get('max_tokens', 300), 50, 2000, "单次回复最大token数")
        widgets['max_tokens'] = w
        
        w = self._add_slider_row(content, "Presence Penalty", "presence_penalty",
                                 int(cfg.llm.get('presence_penalty', 0.3) * 100), -200, 200, "话题新颖度惩罚(÷100)")
        widgets['presence_penalty'] = w
        
        w = self._add_slider_row(content, "Frequency Penalty", "frequency_penalty",
                                 int(cfg.llm.get('frequency_penalty', 0.3) * 100), -200, 200, "重复惩罚(÷100)")
        widgets['frequency_penalty'] = w
        
        self._settings_widgets['memory_model'] = widgets

    def _build_runtime_settings(self):
        content = self.settings_screen.ids.runtime_settings_content
        cfg = self.CFG.runtime
        widgets = {}
        
        w = self._add_switch_row(content, "干跑模式", "dry_run",
                                 cfg.get('dry_run', False), "仅打印日志不真正发送消息")
        widgets['dry_run'] = w
        
        w = self._add_switch_row(content, "自动启动", "auto_start",
                                 cfg.get('auto_start', False), "App启动时自动开始服务(需权限)")
        widgets['auto_start'] = w
        
        # 日志级别选择
        log_levels = ["DEBUG", "INFO", "WARNING", "ERROR"]
        current = cfg.get('log_level', 'INFO')
        row = self._add_dropdown_row(content, "日志级别", "log_level", current, log_levels)
        widgets['log_level'] = row
        
        # 重置按钮
        btn = MDRaisedButton(
            text="恢复默认配置",
            md_bg_color=self.theme_cls.error_color,
            on_release=lambda x: self._reset_to_defaults(),
            size_hint_y=None,
            height=dp(48),
        )
        content.add_widget(btn)
        
        # 导出/导入配置
        btn2 = MDRaisedButton(
            text="导出配置到文件",
            on_release=lambda x: self._export_config(),
            size_hint_y=None,
            height=dp(48),
        )
        content.add_widget(btn2)
        
        btn3 = MDRaisedButton(
            text="从文件导入配置",
            on_release=lambda x: self._import_config(),
            size_hint_y=None,
            height=dp(48),
        )
        content.add_widget(btn3)
        
        self._settings_widgets['runtime'] = widgets

    # ============ 通用行构建器 ============
    def _add_section(self, content, title):
        content.add_widget(SectionHeader(text=title))

    def _add_info(self, content, text):
        content.add_widget(InfoLabel(text=text))

    def _add_slider_row(self, content, label, key, value, min_v, max_v, hint=""):
        from kivymd.uix.boxlayout import MDBoxLayout
        row = SliderRow()
        row.ids.label.text = label
        row.ids.slider.min = min_v
        row.ids.slider.max = max_v
        row.ids.slider.value = value
        row.ids.value_label.text = str(value)
        row.ids.slider.bind(value=lambda s, v: setattr(row.ids.value_label, 'text', str(int(v)) if isinstance(min_v, int) else f"{v:.1f}"))
        if hint:
            row.ids.label.tooltip_text = hint
        content.add_widget(row)
        return row

    def _add_switch_row(self, content, label, key, value, hint=""):
        from kivymd.uix.boxlayout import MDBoxLayout
        row = SwitchRow()
        row.ids.label.text = label
        row.ids.switch.active = value
        if hint:
            row.ids.label.tooltip_text = hint
        content.add_widget(row)
        return row

    def _add_input_row(self, content, label, key, value, hint=""):
        from kivymd.uix.boxlayout import MDBoxLayout
        row = InputRow()
        row.ids.label.text = label
        row.ids.input_field.text = value
        row.ids.input_field.hint_text = hint
        if hint:
            row.ids.label.tooltip_text = hint
        content.add_widget(row)
        return row

    def _add_dropdown_row(self, content, label, key, value, options):
        from kivymd.uix.boxlayout import MDBoxLayout
        row = InputRow()
        row.ids.label.text = label
        # 用 DropDownItem
        from kivymd.uix.dropitem import MDDropDownItem
        from kivymd.uix.menu import MDDropdownMenu
        dropdown = MDDropDownItem(
            text=f"当前: {value}",
            pos_hint={"center_y": .5},
        )
        menu_items = [{"text": opt, "on_release": lambda o=opt: self._on_dropdown_select(dropdown, o)} for opt in options]
        menu = MDDropdownMenu(caller=dropdown, items=menu_items, width_mult=3)
        dropdown.bind(on_release=lambda x: menu.open())
        row.ids.control_area.clear_widgets()
        row.ids.control_area.add_widget(dropdown)
        row.dropdown = dropdown
        row.menu = menu
        return row

    def _on_dropdown_select(self, dropdown, option):
        dropdown.set_item(f"当前: {option}")
        dropdown.menu.dismiss()

    # ============ 设置保存/加载 ============
    def save_all_settings(self):
        """收集所有控件值并保存到 CFG"""
        try:
            # Soul
            w = self._settings_widgets.get('soul', {})
            if w:
                self.CFG.soul['max_matches_per_run'] = int(w['max_matches_per_run'].ids.slider.value)
                self.CFG.soul['min_interval_sec'] = int(w['min_interval_sec'].ids.slider.value)
                self.CFG.soul['match_timeout_sec'] = int(w['match_timeout_sec'].ids.slider.value)
                self.CFG.soul['send_delay_range'] = [
                    float(w['send_delay_min'].ids.slider.value),
                    float(w['send_delay_max'].ids.slider.value),
                ]
            
            # Humanizer
            w = self._settings_widgets.get('humanizer', {})
            if w:
                self.CFG.humanizer['ms_per_char'] = int(w['ms_per_char'].ids.slider.value)
                self.CFG.humanizer['base_delay_ms'] = int(w['base_delay_ms'].ids.slider.value)
                self.CFG.humanizer['gap_range_ms'] = [
                    int(w['gap_min'].ids.slider.value),
                    int(w['gap_max'].ids.slider.value),
                ]
                self.CFG.humanizer['long_pause_prob'] = w['long_pause_prob'].ids.slider.value / 100
                self.CFG.humanizer['long_pause_range_ms'] = [
                    int(w['long_pause_min'].ids.slider.value),
                    int(w['long_pause_max'].ids.slider.value),
                ]
                self.CFG.humanizer['burst_max'] = int(w['burst_max'].ids.slider.value)
                self.CFG.humanizer['split_on_newline'] = w['split_on_newline'].ids.switch.active
                self.CFG.humanizer['split_on_punct'] = w['split_on_punct'].ids.switch.active
            
            # Waker
            w = self._settings_widgets.get('waker', {})
            if w:
                self.CFG.waker['probability'] = w['probability'].ids.slider.value / 100
                self.CFG.waker['keywords'] = [k.strip() for k in w['keywords'].ids.input_field.text.split(',') if k.strip()]
                self.CFG.waker['dive_after_wake_ms'] = int(w['dive_after_wake_sec'].ids.slider.value * 1000)
                self.CFG.waker['at_mention'] = w['at_mention'].ids.switch.active
                self.CFG.waker['name_mention'] = w['name_mention'].ids.switch.active
                self.CFG.waker['question'] = w['question'].ids.switch.active
                self.CFG.waker['names'] = [n.strip() for n in w['names'].ids.input_field.text.split(',') if n.strip()]
                self.CFG.waker['owner_ids'] = [o.strip() for o in w['owner_ids'].ids.input_field.text.split(',') if o.strip()]
            
            # Memory & Model
            w = self._settings_widgets.get('memory_model', {})
            if w:
                self.CFG.memory['max_traits'] = int(w['max_traits'].ids.slider.value)
                self.CFG.memory['max_facts'] = int(w['max_facts'].ids.slider.value)
                self.CFG.memory['max_topics'] = int(w['max_topics'].ids.slider.value)
                self.CFG.memory['recent_turns_for_prompt'] = int(w['recent_turns'].ids.slider.value)
                self.CFG.llm['temperature'] = w['temperature'].ids.slider.value / 100
                self.CFG.llm['max_tokens'] = int(w['max_tokens'].ids.slider.value)
                self.CFG.llm['presence_penalty'] = w['presence_penalty'].ids.slider.value / 100
                self.CFG.llm['frequency_penalty'] = w['frequency_penalty'].ids.slider.value / 100
                # 更新 brain 的 LLM 配置
                from src.llm.factory import get_active_llm_config
                self.brain.llm_cfg = get_active_llm_config()
            
            # Runtime
            w = self._settings_widgets.get('runtime', {})
            if w:
                self.CFG.runtime['dry_run'] = w['dry_run'].ids.switch.active
                self.dry_run = self.CFG.runtime['dry_run']
                self.CFG.runtime['auto_start'] = w['auto_start'].ids.switch.active
                self.CFG.runtime['log_level'] = w['log_level'].dropdown.text.replace("当前: ", "")
                # 更新日志级别
                logging.getLogger().setLevel(getattr(logging, self.CFG.runtime['log_level']))
            
            # 保存到文件
            self.CFG.save()
            self._append_log("[SETTINGS] 所有设置已保存", "success")
            
        except Exception as e:
            self._append_log(f"[SETTINGS] 保存失败: {e}", "error")
            LOG.exception("Save settings failed")

    def _reset_to_defaults(self):
        """恢复默认配置"""
        from src.config import DEFAULT_CONFIG
        self.CFG.soul = DEFAULT_CONFIG['soul'].copy()
        self.CFG.humanizer = DEFAULT_CONFIG['humanizer'].copy()
        self.CFG.waker = DEFAULT_CONFIG['waker'].copy()
        self.CFG.memory = DEFAULT_CONFIG['memory'].copy()
        self.CFG.llm = DEFAULT_CONFIG['llm'].copy()
        self.CFG.runtime = DEFAULT_CONFIG['runtime'].copy()
        self.CFG.save()
        # 重建 UI
        self._rebuild_settings_ui()
        self._append_log("[SETTINGS] 已恢复默认配置", "warning")

    def _rebuild_settings_ui(self):
        """重新构建设置 UI 以反映默认值"""
        for content_id in ['soul_settings_content', 'humanizer_settings_content', 
                           'waker_settings_content', 'memory_model_settings_content', 
                           'runtime_settings_content']:
            content = self.settings_screen.ids[content_id]
            content.clear_widgets()
        self._build_all_settings_tabs()

    def _export_config(self):
        """导出配置到文件"""
        from src.config import DATA_DIR
        export_file = DATA_DIR / f"config_export_{time.strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(export_file, 'w', encoding='utf-8') as f:
                json.dump(self.CFG.__dict__, f, ensure_ascii=False, indent=2)
            self._append_log(f"[SETTINGS] 配置已导出: {export_file}", "success")
        except Exception as e:
            self._append_log(f"[SETTINGS] 导出失败: {e}", "error")

    def _import_config(self):
        """从文件导入配置（简单弹窗选择）"""
        from src.config import DATA_DIR
        files = list(DATA_DIR.glob("config_export_*.json"))
        if not files:
            self._append_log("[SETTINGS] 未找到导出的配置文件", "warning")
            return
        # 简单取最新的
        latest = max(files, key=lambda f: f.stat().st_mtime)
        try:
            with open(latest, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.CFG.soul = data.get('soul', self.CFG.soul)
            self.CFG.humanizer = data.get('humanizer', self.CFG.humanizer)
            self.CFG.waker = data.get('waker', self.CFG.waker)
            self.CFG.memory = data.get('memory', self.CFG.memory)
            self.CFG.llm = data.get('llm', self.CFG.llm)
            self.CFG.runtime = data.get('runtime', self.CFG.runtime)
            self.CFG.save()
            self._rebuild_settings_ui()
            self._append_log(f"[SETTINGS] 已从 {latest.name} 导入", "success")
        except Exception as e:
            self._append_log(f"[SETTINGS] 导入失败: {e}", "error")

    # ============ 原有功能保持 ============
    def _update_model_dropdown(self):
        menu_items = []
        for key, m in self.CFG.llm['models'].items():
            active = "✓ " if key == self.CFG.llm['active_model'] else ""
            menu_items.append({
                "text": f"{active}{m['name']} ({m['model']})",
                "on_release": lambda k=key: self._select_model(k),
                "divider": "Full" if key != list(self.CFG.llm['models'].keys())[-1] else None,
            })
        self.model_menu = MDDropdownMenu(
            caller=self.root.ids.model_dropdown,
            items=menu_items,
            width_mult=4,
            max_height=dp(300),
        )
        active_model = self.CFG.llm['models'][self.CFG.llm['active_model']]
        self.current_model_name = f"{active_model['name']} ({active_model['model']})"
        self.root.ids.model_dropdown.set_item(f"当前: {self.current_model_name}")

    def _select_model(self, key: str):
        self.CFG.llm['active_model'] = key
        self.CFG.save()
        from src.llm.factory import get_active_llm_config
        self.brain.llm_cfg = get_active_llm_config()
        self._update_model_dropdown()
        self._append_log(f"[APP] 切换模型: {key}", "info")
        self.model_menu.dismiss()

    def _update_role_preview(self):
        preview = self.role.raw[:3000]
        if len(self.role.raw) > 3000:
            preview += "\n\n[... 内容过长已截断，完整内容请编辑查看 ...]"
        self.root.ids.role_preview.text = preview

    def toggle_service(self):
        if self.running:
            self.stop_service()
        else:
            self.start_service()

    def start_service(self):
        if self.running:
            return
        active_model = self.CFG.llm['models'][self.CFG.llm['active_model']]
        env_key = active_model.get('api_key_env', '')
        if env_key and not os.getenv(env_key):
            self._append_log(f"[WARN] 未设置环境变量 {env_key}，模型可能无法调用", "warning")
        
        self.running = True
        self.root.ids.toggle_btn.text = "■ 停止服务"
        self.root.ids.toggle_btn.md_bg_color = self.theme_cls.error_color
        self.status_text = "运行中"
        self._append_log("[APP] 服务启动", "success")
        
        self.transport_thread = threading.Thread(target=self._run_transport, daemon=True)
        self.transport_thread.start()

    def stop_service(self):
        if not self.running:
            return
        self.running = False
        if self.transport:
            self.transport.stop()
        self.root.ids.toggle_btn.text = "▶ 启动服务"
        self.root.ids.toggle_btn.md_bg_color = self.theme_cls.primary_color
        self.status_text = "已停止"
        self._append_log("[APP] 服务停止", "warning")

    def _run_transport(self):
        try:
            self.transport.start()
        except Exception as e:
            self._append_log(f"[APP] 传输层异常: {e}", "error")
            import traceback
            LOG.exception("Transport crashed")
        finally:
            Clock.schedule_once(lambda dt: self._on_transport_stopped())

    def _on_transport_stopped(self):
        if self.running:
            self.running = False
            self.root.ids.toggle_btn.text = "▶ 启动服务"
            self.root.ids.toggle_btn.md_bg_color = self.theme_cls.primary_color
            self.status_text = "异常停止"
            self._append_log("[APP] 传输层意外停止", "error")

    def refresh_stats(self):
        if self.transport:
            s = self.transport.stats
            self.stats_text = f"匹配: {s['matched']}  |  回复: {s['replied']}  |  错误: {s['errors']}"

    def toggle_dry_run(self):
        self.dry_run = not self.dry_run
        self.CFG.runtime['dry_run'] = self.dry_run
        self.CFG.save()
        status = "开启" if self.dry_run else "关闭"
        self._append_log(f"[APP] 干跑模式: {status} (仅打印不发送)", "info" if self.dry_run else "warning")

    def test_model(self):
        import asyncio
        from src.llm.factory import create_llm_client, get_active_llm_config
        from src.llm.base import Message
        
        async def _test():
            try:
                client = create_llm_client()
                cfg = get_active_llm_config()
                resp = await client.chat([
                    Message(role="system", content="你是测试助手，只回复收到"),
                    Message(role="user", content="测试"),
                ], cfg)
                self._append_log(f"[MODEL TEST] ✓ 连通正常: {resp.content[:50]}", "success")
            except Exception as e:
                self._append_log(f"[MODEL TEST] ✗ 连通失败: {e}", "error")
        
        threading.Thread(target=lambda: asyncio.run(_test()), daemon=True).start()

    def edit_role(self):
        from kivymd.uix.dialog import MDDialog
        from kivymd.uix.textfield import MDTextField
        from kivymd.uix.button import MDFlatButton
        
        field = MDTextField(
            text=self.role.raw,
            multiline=True,
            max_height=dp(400),
            hint_text="编辑角色卡 (Markdown 格式)...",
            mode="fill",
        )
        
        def save_callback(*args):
            self.role.raw = field.text
            self.role = Role.parse(field.text)
            self.role.raw = field.text
            from src.config import ROLE_FILE
            ROLE_FILE.write_text(field.text, encoding='utf-8')
            self._update_role_preview()
            self._append_log("[APP] 角色卡已保存", "success")
            dialog.dismiss()
        
        dialog = MDDialog(
            title="编辑角色卡",
            type="custom",
            content_cls=field,
            buttons=[
                MDFlatButton(text="取消", on_release=lambda x: dialog.dismiss()),
                MDFlatButton(text="保存", on_release=save_callback),
            ],
            size_hint=(0.95, 0.8),
        )
        dialog.open()

    def lint_role(self):
        result = self.role.lint()
        if result['ok']:
            self._append_log("[LINT] ✓ 角色卡体检通过", "success")
        else:
            for w in result['warn']:
                self._append_log(f"[LINT] ⚠ {w}", "warning")
            for e in result['error']:
                self._append_log(f"[LINT] ✗ {e}", "error")

    def clear_log(self):
        self.log_lines = []
        self._update_log_ui()

    def _append_log(self, text: str, level: str = "info"):
        colors = {
            "info": "#E0E0E0",
            "success": "#4CAF50",
            "warning": "#FFC107",
            "error": "#EF5350",
        }
        color = colors.get(level, "#E0E0E0")
        timestamp = time.strftime("%H:%M:%S")
        safe_text = text.replace('[', '\\[').replace(']', '\\]')
        line = f"[color={color}][{timestamp}] {safe_text}[/color]"
        self.log_lines.append(line)
        if len(self.log_lines) > self._log_max_lines:
            self.log_lines = self.log_lines[-self._log_max_lines:]
        Clock.schedule_once(lambda dt: self._update_log_ui())

    def _update_log_ui(self):
        container = self.root.ids.log_container
        container.clear_widgets()
        for line in self.log_lines:
            lbl = MDLabel(
                text=line,
                markup=True,
                font_size="11sp",
                font_name="RobotoMono-Regular",
                size_hint_y=None,
                height=20,
                text_size=(container.width - dp(20), None),
                halign="left",
                valign="middle",
            )
            container.add_widget(lbl)
        Clock.schedule_once(lambda dt: setattr(self.root.ids.log_scroll, 'scroll_y', 0))

    def on_stop(self):
        self.stop_service()


if __name__ == '__main__':
    SoulCompanionApp().run()