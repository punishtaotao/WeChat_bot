# PyInstaller 打包步骤（微信 4.1.13 兼容版）

在配置好 omni-bot-sdk 的 Python 3.12 环境里执行。

## 1. 安装 PyInstaller

```bash
pip install pyinstaller
```

## 2. 打包命令（完整参数，缺一不可）

```bash
pyinstaller --noconfirm --onedir --console --name WeChatAIBot ^
  --paths <本项目目录> ^
  --collect-all omni_bot_sdk ^
  --collect-all rapidocr ^
  --collect-all ultralytics ^
  --collect-all openai_bot_plugin ^
  --copy-metadata openai-bot-plugin ^
  --hidden-import trayicon ^
  --hidden-import pymem ^
  --hidden-import sqlcipher3 ^
  --hidden-import mss ^
  --hidden-import yara ^
  --hidden-import Crypto ^
  main_exe.py
```

说明：
- `--collect-all omni_bot_sdk`：打包 YOLO 模型等数据文件
- `--copy-metadata openai-bot-plugin`：插件通过 entry_points 动态加载，必须带上元数据
- `--hidden-import pymem / sqlcipher3 / yara / Crypto`：SDK 编译模块（fuck_zxl.pyd 等）内部
  **动态导入**这些包，PyInstaller 静态分析看不见，缺了会报 ModuleNotFoundError

## 3. 打包后手工补齐（PyInstaller 收集不全的部分）

在 `dist/WeChatAIBot/` 里：

```bash
# 3.1 从 Python 环境补齐动态导入的模块
copy <venv>\Lib\site-packages\yara.cp312-win_amd64.pyd _internal\
xcopy /e /i /q <venv>\Lib\site-packages\Crypto _internal\Crypto
xcopy /e /i /y /q <venv>\Lib\site-packages\cryptography _internal\cryptography

# 3.2 YOLO 模型按相对路径加载，需要复制到 exe 目录
xcopy /e /i /q _internal\omni_bot_sdk\yolo omni_bot_sdk\yolo

# 3.3 运行文件
copy <本项目>\config.yaml .
copy <本项目>\trayicon.py .
mkdir nanomq
copy <nanomq目录>\nanomq.exe nanomq\
```

## 4. 已知问题

- 单文件模式（--onefile）不推荐：torch 解压导致每次启动 5 分钟以上
- 产物约 830MB 文件夹；首次启动导入 torch 需要 1-2 分钟
- 目标机器需要自装微信 4.1.13 并重新提取 dbkey（密钥绑定机器+账号）
