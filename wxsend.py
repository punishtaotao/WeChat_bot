# -*- coding: utf-8 -*-
"""
自定义微信 4.1.13 发送器（替代 SDK 编译版 RPA 中坏掉的发送环节）
用法: python wxsend.py <目标联系人名> <要发送的文本>
"""
import sys
import time

import pyautogui
import pyperclip
import win32gui
import win32con

pyautogui.FAILSAFE = False

# 以当前 SDK 强制的窗口尺寸 (1008x1312) 为基准的实测坐标
BASE_W, BASE_H = 1008, 1312
SEARCH_BOX = (148, 55)      # 搜索框（相对窗口左上角）
INPUT_BOX = (504, 1212)     # 消息输入框（相对窗口左上角）


def find_wechat():
    hwnd = win32gui.FindWindow("Qt51514QWindowIcon", "微信")
    if not hwnd:
        hwnd = win32gui.FindWindow("Qt51514QWindowIcon", "Weixin")
    return hwnd


def send_text(target: str, text: str) -> bool:
    hwnd = find_wechat()
    if not hwnd:
        print("微信窗口未找到", flush=True)
        return False
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    sx = (r - l) / BASE_W
    sy = (b - t) / BASE_H

    try:
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(0.8)

        # 1. 搜索联系人
        sbx, sby = l + int(SEARCH_BOX[0] * sx), t + int(SEARCH_BOX[1] * sy)
        pyautogui.click(sbx, sby)
        time.sleep(1.0)
        pyperclip.copy(target)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(1.5)
        pyautogui.press("enter")
        time.sleep(1.2)

        # 2. 输入框粘贴并发送
        ibx, iby = l + int(INPUT_BOX[0] * sx), t + int(INPUT_BOX[1] * sy)
        pyautogui.click(ibx, iby)
        time.sleep(0.8)
        pyperclip.copy(text)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.8)
        pyautogui.press("enter")
        time.sleep(0.5)
        print(f"发送完成 -> {target}: {text[:30]}", flush=True)
        return True
    except Exception as e:
        print(f"发送失败: {e}", flush=True)
        return False


if __name__ == "__main__":
    ok = send_text(sys.argv[1], sys.argv[2])
    sys.exit(0 if ok else 1)
