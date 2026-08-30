import os
import sys

sys.path.insert(0, os.path.abspath(os.getcwd()))

try:
    from omni_bot_sdk.bot import Bot
except ImportError as e:
    print(f"ImportError: {e}")
    sys.exit(1)

import trayicon


def main():
    trayicon.run_detached()  # 系统托盘图标：空闲绿色常亮，工作中橙色闪烁
    trayicon.set_active(60)  # 启动阶段视为工作中
    bot = Bot(config_path="./config.yaml")
    bot.start()


if __name__ == "__main__":
    main()
