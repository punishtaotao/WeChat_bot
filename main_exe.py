# -*- coding: utf-8 -*-
"""exe 打包入口：启动 nanomq -> 托盘 -> 机器人"""
import os
import subprocess
import sys

# 基准目录：exe 所在目录（打包模式）或本文件目录（源码模式）
if getattr(sys, "frozen", False):
    BASE = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
if BASE not in sys.path:
    sys.path.insert(0, BASE)


def start_nanomq():
    """启动旁边的 nanomq.exe（若有）"""
    for cand in (
        os.path.join(BASE, "nanomq", "nanomq.exe"),
        os.path.join(BASE, "nanomq.exe"),
    ):
        if os.path.exists(cand):
            try:
                CREATE_NO_WINDOW = 0x08000000
                subprocess.Popen(
                    [cand, "start"],
                    cwd=os.path.dirname(cand),
                    creationflags=CREATE_NO_WINDOW,
                )
                print("[main_exe] nanomq 已启动:", cand, flush=True)
            except Exception as e:
                print("[main_exe] nanomq 启动失败(忽略):", e, flush=True)
            return


def main():
    start_nanomq()

    import trayicon

    trayicon.run_detached()  # 系统托盘：空闲绿色，工作中橙色闪烁
    trayicon.set_active(60)

    from omni_bot_sdk.bot import Bot

    Bot(config_path=os.path.join(BASE, "config.yaml")).start()


if __name__ == "__main__":
    main()
