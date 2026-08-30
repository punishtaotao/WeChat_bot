# PyInstaller Build Steps (WeChat 4.1.13 compatible build)

Run inside a Python 3.12 environment with omni-bot-sdk configured.

## 1. Install PyInstaller

```bash
pip install pyinstaller
```

## 2. Build command (full arguments — none are optional)

```bash
pyinstaller --noconfirm --onedir --console --name WeChatAIBot ^
  --paths <this project directory> ^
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

Why these flags:
- `--collect-all omni_bot_sdk`: bundles YOLO model data files
- `--copy-metadata openai-bot-plugin`: the plugin is loaded dynamically via entry_points; metadata is required
- `--hidden-import pymem / sqlcipher3 / yara / Crypto`: the SDK's compiled modules (fuck_zxl.pyd etc.)
  import these **dynamically** — PyInstaller's static analysis cannot see them, and missing any one
  causes ModuleNotFoundError at runtime

## 3. Manual fixes after building (PyInstaller misses these)

Inside `dist/WeChatAIBot/`:

```bash
# 3.1 Restore dynamically imported modules from the Python environment
copy <venv>\Lib\site-packages\yara.cp312-win_amd64.pyd _internal\
xcopy /e /i /q <venv>\Lib\site-packages\Crypto _internal\Crypto
xcopy /e /i /y /q <venv>\Lib\site-packages\cryptography _internal\cryptography

# 3.2 YOLO models load via relative paths — copy them next to the exe
xcopy /e /i /q _internal\omni_bot_sdk\yolo omni_bot_sdk\yolo

# 3.3 Runtime files
copy <project>\config.yaml .
copy <project>\trayicon.py .
mkdir nanomq
copy <nanomq folder>\nanomq.exe nanomq\
```

## 4. Known issues

- Do NOT use one-file mode (`--onefile`): torch unpacking makes every start take 5+ minutes
- The output is an ~830MB folder; first start imports torch and takes 1-2 minutes
- The target machine needs WeChat 4.1.13 installed and a freshly extracted dbkey (the key is
  bound to machine + account)
