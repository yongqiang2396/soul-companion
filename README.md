# Soul Companion

> 基于 `ai-companion` 核心架构移植的 **Soul 自动匹配 + AI 陪聊** Android 应用。

> **决定一个陪聊像不像人的，不是模型，是三件小事：记不记得你、打字像不像人、知不知道自己该不该说话。**

---

## ✨ 核心特性

| 模块 | 能力 | 实现文件 |
|------|------|----------|
| **Memory** | 按人存账本 + 跨场合对话流 | `src/core/memory.py` |
| **Humanizer** | 打字延迟、智能分条、随机停顿 | `src/core/humanizer.py` |
| **Waker** | @/名字/提问/关键词/概率 + 潜水冷却 | `src/core/waker.py` |
| **Role** | Markdown 角色卡 → Prompt + 体检 | `src/core/role.py` |
| **Brain** | 组装上下文 → 调模型 → 写回记忆 | `src/core/brain.py` |
| **Transport** | uiautomator2 驱动 Soul：匹配→聊天→监听→回复 | `src/transport/soul.py` |
| **LLM** | DeepSeek/Kimi/通义/Ollama/OpenRouter/OneAPI | `src/llm/` |
| **Settings UI** | 5 标签页可视化配置 | `main.py` |

---

## 🏗️ 架构图

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Soul App  │────▶│  Transport  │────▶│    Brain    │
│  (uiautom2) │     │  (Soul.py)  │     │ (Core Loop) │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                    ┌─────────────┐     ┌──────▼──────┐
                    │   Memory    │◀────│  Humanizer  │
                    │ (People/Log)│     │ (Typing)    │
                    └─────────────┘     └─────────────┘
                           ▲
                           │
                    ┌──────┴──────┐
                    │    Role     │
                    │ (Prompt)    │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │    LLM      │
                    │ (Multi-API) │
                    └─────────────┘
```

---

## 🚀 快速开始

### 1. GitHub Actions 自动构建（推荐）

```bash
# 推送标签触发自动构建
git tag v1.0.0
git push origin v1.0.0
# 或手动触发：Actions → Build Soul Companion APK → Run workflow
```

构建产物在 **Actions → Artifacts** 或 **Releases** 下载。

### 2. 本地/服务器构建（需 x86_64 Linux）

```bash
# Ubuntu/WSL2
sudo apt update && sudo apt install -y \
  git zip unzip openjdk-17-jdk python3-pip \
  libncurses5 libstdc++6 zlib1g-dev build-essential ccache

pip install --user buildozer
export PATH="$HOME/.local/bin:$PATH"

git clone https://github.com/yourname/soul-companion.git
cd soul-companion
./build_apk.sh debug
```

---

## 📱 手机端运行

### 安装要求
- Android 7.0+ (API 24+)
- **已开启 USB 调试** 或 **Shizuku/Root**
- 已安装 Soul App 并登录

### 首次配置
安装打开 App 后，配置目录生成在：
```
/sdcard/Download/soul_companion/
├── data/
│   ├── config.json      # 核心配置（必改 API Key）
│   ├── role.md          # 角色卡（可自定义）
│   └── people/          # 记忆数据（自动生成）
```

**必须设置 API Key**（Termux 中）：
```bash
export DEEPSEEK_API_KEY="sk-xxxxxxxxxxxxx"
export KIMI_API_KEY="sk-xxxxxxxxxxxxx"
# 永久生效加到 ~/.termux/boot/env.sh
```

### 使用流程
1. 打开 App → 顶栏 🐛 **测试模型连通性**
2. 顶栏 🧪 开启 **干跑模式** → ▶ 启动服务 → 观察日志调试
3. 关闭干跑模式 → ▶ 启动服务 → 正式运行
4. ⚙️ 设置页实时调参（5 标签页：Soul自动化/拟人化/唤醒/记忆模型/运行控制）

---

## ⚙️ 关键参数速查

```json
// config.json 核心参数
{
  "soul": {
    "max_matches_per_run": 20,
    "min_interval_sec": 35,
    "send_delay_range": [1.2, 2.5]
  },
  "humanizer": {
    "ms_per_char": 85,
    "gap_range_ms": [700, 2600],
    "burst_max": 3
  },
  "waker": {
    "probability": 0.08,
    "keywords": ["在吗","睡了吗","干嘛呢"],
    "dive_after_wake_ms": 15000
  },
  "llm": {
    "active_model": "deepseek",
    "temperature": 0.85
  },
  "runtime": {
    "dry_run": false
  }
}
```

---

## ⚠️ 风控与合规（必读）

| 风险 | 缓解措施 |
|------|----------|
| **账号封禁** | 单日 ≤20 次匹配，间隔 ≥35s+随机抖动 |
| **文案重复** | 模板池 ≥20 条 + Spintax 旋转，去重率 <10% |
| **新号养号** | 前 3 天每日 ≤5 次，逐步提升 |
| **验证码/滑块** | 遇到立即停止，人工处理 |
| **多号隔离** | 不同账号用不同设备/网络/指纹 |

> **Soul 用户协议禁止脚本/自动化操作**，违规可能导致永久封号。  
> 仅建议用于**个人学习研究**、**自动化测试验证**场景。  
> 任何商业化/批量运营均属违规，**请自行承担风险**。

---

## 📂 项目结构

```
soul-companion/
├── .github/workflows/build.yml   # GitHub Actions 自动构建
├── buildozer.spec                # APK 打包配置
├── main.py                       # KivyMD 入口 + 设置页面
├── build_apk.sh                  # 一键构建脚本
├── BUILD.md                      # 详细构建/使用文档
├── requirements.txt              # Lint 依赖
├── .gitignore
├── assets/
│   ├── icon.png
│   └── presplash.png
└── src/
    ├── config.py                 # 统一配置（多模型/角色卡/参数）
    ├── core/
    │   ├── memory.py
    │   ├── humanizer.py
    │   ├── waker.py
    │   ├── role.py
    │   └── brain.py
    ├── transport/
    │   └── soul.py
    └── llm/
        ├── base.py
        ├── openai_compat.py
        └── factory.py
```

---

## 🤝 致谢

核心架构参考自 **[ai-companion](https://github.com/ai-companion/ai-companion)**。

---

## 📄 License

MIT License - 仅供学习研究使用，请遵守目标平台用户协议。