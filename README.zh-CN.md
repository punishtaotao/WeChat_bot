# WeChat_bot — 微信 AI 自动回复机器人（微信 4.1.13 实测可用）

[English](README.md)

基于 [omni-bot-sdk](https://github.com/weixin-omni/omni-bot-sdk-oss)（视觉识别 RPA + 数据库监听，零注入）的
个人微信 AI 自动回复机器人。**在微信 4.1.13 上实测收发全链路可用**，消息包含关键词 `bot` 时自动调用
GLM（智谱，免费）生成回复并发送。

## 工作原理

```
微信 4.x 窗口 ⇄ pyweixin/数据库监听（收消息） ⇄ 本项目（关键词过滤 → GLM） ⇄ 自定义发送器（发消息）
```

- 收消息：只读轮询微信本地加密数据库（dbkey 解密）
- 发消息：视觉 + OCR 定位界面元素，真实键鼠输入（绕过了 SDK 内置 RPA 在 4.1.13 上点不中输入框的问题）
- 运行时零注入、不碰协议，封号风险低于 hook 类方案

## 功能特性

- 🔑 **关键词触发**：消息包含 `bot` 才回复（不区分大小写），其余一律忽略
- 💬 私聊自动回复；**群聊完全静默**（可配置开启 @ 触发）
- 🚫 官方账号黑名单（微信团队/微信支付等永不回复，避免刷屏死循环）
- 🧠 每会话独立上下文记忆，GLM 生成回复（OpenAI 兼容接口，可换 DeepSeek 等）
- 🎯 **发送前落点 OCR 验证**：当前聊天标题与目标不符时放弃发送，杜绝误发
- 🟢 **系统托盘状态灯**：待机绿色常亮 / 处理消息橙色闪烁

## 目录说明

| 文件 | 说明 |
|---|---|
| `run_bot.py` | 源码模式入口（需 Python 3.12 + omni-bot-sdk 环境） |
| `main_exe.py` | exe 打包入口（自动启动 nanomq + 托盘 + 机器人） |
| `wxsend.py` | 独立测试用发送器 |
| `trayicon.py` | 系统托盘模块 |
| `config.example.yaml` | 配置模板（填入你的 API Key 和 dbkey 后改名 config.yaml） |
| `start_bot.bat` | 一键启动（自动拉起 nanomq） |
| `patches/openai_bot_plugin_main.py` | 针对微信 4.1.13 修补版的 openai 插件（关键词门槛 + 自定义发送器 + 落点验证） |
| `build_exe.md` | PyInstaller 打包步骤与完整命令 |

## 快速开始（源码模式）

1. 安装 Python 3.12 与依赖（见 `requirements.txt`），并按官方文档安装 omni-bot-sdk
2. 将 `patches/openai_bot_plugin_main.py` 覆盖到插件包同名文件（4.1.13 兼容关键）
3. 复制 `config.example.yaml` 为 `config.yaml`，填入 GLM/DeepSeek API Key 和 dbkey
4. 启动微信并登录 → 双击 `start_bot.bat` → **手离开鼠标**（机器人靠真实键鼠操作微信）
5. 其他账号发消息（包含 `bot`）即可收到 AI 回复

## 打包为 exe

见 `build_exe.md`。产物约 830MB 文件夹，双击 `WeChatAIBot.exe` 即可运行
（目标机器仍需自装微信 4.1.13 并重新提取 dbkey）。

## ⚠️ 免责声明

- 本项目基于第三方开源库实现，**非微信官方功能**，违反微信使用条款的风险自负
- 请仅用于学习研究，勿用于骚扰、营销等场景
- 运行期间机器人会占用鼠标键盘，人机不能同时使用
- 收消息依赖数据库密钥（dbkey），提取工具与流程请参考 omni-bot-sdk 官方文档
