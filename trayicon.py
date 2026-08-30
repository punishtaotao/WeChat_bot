# -*- coding: utf-8 -*-
"""
系统托盘图标模块
- 机器人运行时常驻托盘：空闲=绿色常亮，处理消息=橙色闪烁
- 右键菜单可退出
"""
import threading
import time

ACTIVE_UNTIL = 0.0  # 活动截止时间戳
_lock = threading.Lock()
_icon = None


def set_active(seconds: int = 20):
    """标记机器人正在工作（由插件在收发消息时调用）"""
    global ACTIVE_UNTIL
    with _lock:
        ACTIVE_UNTIL = time.time() + seconds


def _make_icon(color):
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([6, 6, 58, 58], fill=color + (255,))
    d.ellipse([22, 20, 42, 34], fill=(255, 255, 255, 230))
    d.ellipse([26, 36, 38, 48], fill=(255, 255, 255, 230))
    return img


def _blink_loop(icon):
    green = _make_icon((76, 175, 80))
    orange = _make_icon((255, 152, 0))
    dim = _make_icon((120, 120, 120))
    on = True
    while True:
        try:
            with _lock:
                active = time.time() < ACTIVE_UNTIL
            if active:
                icon.icon = orange if on else dim
                icon.title = "微信AI机器人 - 工作中..."
                on = not on
            else:
                icon.icon = green
                icon.title = "微信AI机器人 - 待机中"
                on = True
        except Exception:
            pass
        time.sleep(0.5)


def run_detached():
    """在后台线程启动托盘图标（不阻塞主线程）"""
    global _icon

    def _run():
        global _icon
        try:
            import pystray

            menu = pystray.Menu(
                pystray.MenuItem("微信AI机器人运行中", None, enabled=False)
            )
            _icon = pystray.Icon("wechat_bot", _make_icon((76, 175, 80)), "微信AI机器人", menu)
            t = threading.Thread(target=_blink_loop, args=(_icon,), daemon=True)
            t.start()
            _icon.run()
        except Exception as e:
            print(f"[trayicon] 托盘启动失败(不影响机器人): {e}", flush=True)

    threading.Thread(target=_run, daemon=True).start()


if __name__ == "__main__":
    run_detached()
    set_active(30)
    time.sleep(60)
