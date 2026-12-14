# Soul Companion - APK 构建指南

## 🎯 项目简介
基于 `ai-companion` 核心架构（Memory/Humanizer/Waker/Role/Brain）移植的 Soul 自动匹配+陪聊应用。
- **记忆按人存**：跨场合对话流，记得住每个人
- **拟人化发送**：打字延迟、智能分条、随机停顿
- **唤醒判断**：@/名字/提问/关键词/概率/潜水冷却
- **多模型支持**：DeepSeek/Kimi/通义/Ollama/OpenRouter/OneAPI 任选
- **角色卡驱动**：Markdown 格式，支持体检

---

## 📦 环境要求

### 构建机（推荐 Ubuntu 22.04+ / WSL2 / 云服务器）
```bash
# 安装基础依赖
sudo apt update && sudo apt install -y \
    git zip unzip openjdk-17-jdk python3-pip python3-venv \
    libncurses5 libstdc++6 zlib1g-dev build-essential ccache \
    autoconf automake libtool pkg-config libffi-dev libssl-dev

# 安装 buildozer
pip install --user buildozer
export PATH="$HOME/.local/bin:$PATH"

# 验证
buildozer version
```

### 手机端运行要求
- Android 7.0+ (API 24+)
- **已开启 USB 调试** 或 **Shizuku/Root**
- 已安装 Soul App 并登录
- **授予 uiautomator2 服务权限**（首次运行会自动推送安装）

---

## 🔨 构建步骤

### 1. 获取源码
```bash
cd /root/workspace
# 项目已在 soul-companion 目录
cd soul-companion
```

### 2. 首次构建（约 15-30 分钟，下载 SDK/NDK）
```bash
buildozer -v android debug
```

### 3. 后续增量构建（约 1-3 分钟）
```bash
buildozer -v android debug
```

### 4. 生成产物
```
bin/soulcompanion-1.0.0-arm64-v8a-debug.apk
bin/soulcompanion-1.0.0-armeabi-v7a-debug.apk
```

### 5. 安装到手机
```bash
# 方式一：ADB
adb install -r bin/soulcompanion-1.0.0-arm64-v8a-debug.apk

# 方式二：Termux 传文件安装
# 手机端：termux-open bin/soulcompanion-1.0.0-arm64-v8a-debug.apk
```

---

## ⚙️ 首次运行配置

安装打开 App 后，会在手机生成配置目录：
```
/sdcard/Download/soul_companion/
├── data/
│   ├── config.json      # 核心配置（必改 API Key）
│   ├── role.md          # 角色卡（可自定义）
│   └── people/          # 记忆数据（自动生成）
```

### 必须配置：API Key
编辑 `config.json`，找到 `llm.models.<你选的模型>.api_key_env` 对应的环境变量名，在手机上设置：

**方式一：Termux 临时设置（重启失效）**
```bash
export DEEPSEEK_API_KEY="sk-xxxxxxxxxxxxx"
# 或
export KIMI_API_KEY="sk-xxxxxxxxxxxxx"
```

**方式二：Termux:Boot 永久设置（推荐）**
```bash
# 安装 termux:boot
pkg install termux:boot
mkdir -p ~/.termux/boot
cat > ~/.termux/boot/env.sh << 'EOF'
export DEEPSEEK_API_KEY="sk-xxxxxxxxxxxxx"
export KIMI_API_KEY="sk-xxxxxxxxxxxxx"
EOF
chmod +x ~/.termux/boot/env.sh
```

**方式三：App 内设置（后续版本支持）**

---

## 🚀 使用流程

### 1. 打开 App，检查状态
- 顶部显示：`状态: 就绪` / `匹配: 0 | 回复: 0 | 错误: 0`
- 右上角：⚙️设置 🧪干跑 🐛测试模型

### 2. 选择模型
- 点击「当前模型」下拉菜单
- 可选：DeepSeek / Kimi / 通义千问 / Ollama本地 / OpenRouter / OneAPI

### 3. 测试模型连通性
- 点击 🐛 图标
- 日志显示 `✓ 连通正常` 即可

### 4. 编辑角色卡（可选）
- 点击角色卡区域的 ✏️ 图标
- 按 `role.example.md` 格式修改
- 点击 ✓ 体检：检查边界/示例/长度

### 5. 开启干跑模式（强烈建议先跑）
- 点击 🧪 图标开启 `干跑模式: 开启`
- 点击 ▶ 启动服务
- 观察日志：只打印不发消息，调人设/模型/唤醒参数

### 6. 正式运行
- 关闭干跑模式
- 点击 ▶ 启动服务
- 观看自动匹配 → 进聊天 → 拟人回复 → 记忆积累

---

## 📱 核心操作说明

| 功能 | 入口 | 说明 |
|---|---|---|
| 启动/停止 | 主按钮 | 绿色=启动，红色=停止 |
| 切换模型 | 下拉菜单 | 实时生效，无需重启 |
| 测试模型 | 🐛 图标 | 验证 API Key/网络 |
| 干跑模式 | 🧪 图标 | 只打印不发，调试必开 |
| 角色编辑 | ✏️ 图标 | 弹窗编辑 Markdown |
| 角色体检 | ✓ 图标 | Lint 检查常见坑 |
| 刷新统计 | 🔄 图标 | 更新匹配/回复/错误计数 |
| 清空日志 | 🗑️ 图标 | 清理实时日志区 |

---

## 🔧 关键参数调优（config.json）

```json
{
  "soul": {
    "max_matches_per_run": 20,        // 单次运行最大匹配次数
    "min_interval_sec": 35,           // 两次匹配最小间隔(秒)
    "match_timeout_sec": 30,          // 等待匹配超时
    "send_delay_range": [1.2, 2.5]    // 匹配后延迟发送范围
  },
  "humanizer": {
    "ms_per_char": 85,                // 每字打字毫秒数
    "base_delay_ms": 800,             // 基础延迟
    "gap_range_ms": [700, 2600],      // 条间停顿范围
    "long_pause_prob": 0.12,          // 长停顿概率
    "burst_max": 3                    // 单次最多发几条
  },
  "waker": {
    "probability": 0.08,              // 随机唤醒概率
    "keywords": ["在吗","睡了吗","干嘛呢","回我","说话"],
    "dive_after_wake_ms": 15000       // 说完后潜水冷却(ms)
  },
  "runtime": {
    "dry_run": false                  // true=干跑
  }
}
```

---

## ⚠️ 风控与合规（必读）

| 风险 | 缓解措施 |
|---|---|
| **账号封禁** | 单日 ≤20 次匹配，间隔 ≥35s，随机抖动 |
| **文案重复** | 模板池 ≥20 条 + Spintax 旋转，去重率 <10% |
| **新号养号** | 前 3 天每日 ≤5 次，逐步提升 |
| **验证码/滑块** | 遇到立即停止，人工处理 |
| **多号隔离** | 不同账号用不同设备/网络/指纹 |
| **隐私合规** | 仅本地存储记忆，不上传任何数据 |

> **Soul 用户协议禁止脚本/自动化操作**，违规可能导致永久封号。  
> 仅建议用于**个人学习研究**、**自动化测试验证**场景。  
> 任何商业化/批量运营均属违规，**请自行承担风险**。

---

## 🐛 常见问题

### Q: 构建失败 `SDK license not accepted`
```bash
# 手动接受许可
yes | $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --licenses
# 或在 buildozer.spec 中已设置 android.accept_sdk_license = True
```

### Q: 运行时 `uiautomator2` 连不上
- 手机开启「USB 调试」+「USB 调试(安全设置)」
- 首次运行会自动推送 `atx-agent`，需在手机上点击「安装」
- 或使用 Shizuku：`dsh-go` 设置 → 手机操控 → 开启 Shizuku

### Q: 模型返回 401/403
- 检查 `config.json` 中 `api_key_env` 对应的环境变量是否设置
- 确认 Key 有效、有余额、网络可达
- 国内网络访问 DeepSeek/Kimi 正常，OpenAI 需代理

### Q: 角色卡不生效
- 点击 ✓ 体检查看警告
- 确保 `boundaries`（边界）和 `examples`（示例）非空
- 角色卡过长会被截断（>3500 字）

### Q: 消息监听不到
- Soul UI 更新可能导致选择器失效
- 修改 `src/transport/soul.py` 中的 `SELECTORS`
- 用 `dsh-go` 手机操控 → 读屏 确认当前元素文本

---

## 🔄 更新与维护

### 更新代码后重新构建
```bash
cd /root/workspace/soul-companion
buildozer -v android debug
```

### 清理缓存重新构建
```bash
buildozer android clean
buildozer -v android debug
```

### 导出 Release 版（需签名）
```bash
# 编辑 buildozer.spec 设置 android.debug = False
# 配置签名密钥
buildozer -v android release
```

---

## 📂 目录结构速查

```
soul-companion/
├── buildozer.spec          # 打包配置
├── main.py                 # Kivy 入口
├── BUILD.md                # 本文件
├── assets/
│   ├── icon.png            # 应用图标
│   └── presplash.png       # 启动画面
└── src/
    ├── config.py           # 统一配置管理
    ├── core/
    │   ├── memory.py       # 记忆：按人存账本+对话流
    │   ├── humanizer.py    # 拟人：延迟/分条/停顿
    │   ├── waker.py        # 唤醒：@/名字/提问/关键词/概率
    │   ├── role.py         # 角色卡：MD→Prompt+体检
    │   └── brain.py        # 大脑：组装上下文→调模型→写回记忆
    ├── transport/
    │   └── soul.py         # Soul传输层：uiautomator2驱动
    └── llm/
        ├── base.py         # LLM抽象基类
        ├── openai_compat.py# OpenAI兼容实现
        └── factory.py      # 工厂：按配置创建客户端
```

---

## 🤝 致谢

核心架构参考自 **[ai-companion](https://github.com/ai-companion/ai-companion)**：
> 决定一个陪聊像不像人的，不是模型，是**三件小事**：
> **记不记得你**、**打字像不像人**、**知不知道自己该不该说话**。

---

## 📄 License

MIT License - 仅供学习研究使用，请遵守目标平台用户协议。