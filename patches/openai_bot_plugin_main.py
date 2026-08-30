import time
from typing import Optional

import openai
from pydantic import BaseModel
from omni_bot_sdk.plugins.interface import (
    Bot,
    Plugin,
    PluginExcuteContext,
    PluginExcuteResponse,
    MessageType,
    SendTextMessageAction,
)


class OpenAIBotPluginConfig(BaseModel):
    """
    OpenAI Bot 插件配置
    enabled: 是否启用该插件
    keyword: 消息包含该关键词才回复（不区分大小写），空字符串=全部回复
    group_reply: 是否回复群聊（群聊还要求 @ 或引用）
    blacklist: 永不回复的对象（显示名）
    openai_api_key: OpenAI API密钥
    openai_base_url: OpenAI API基础URL
    openai_model: OpenAI模型名称
    priority: 插件优先级
    prompt: 系统提示词
    """

    enabled: bool = False
    keyword: str = "bot"
    group_reply: bool = False
    blacklist: list = []
    openai_api_key: str = "unknown"
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-3.5-turbo"
    priority: int = 100
    prompt: str = (
        "你是一个聊天机器人，请根据用户的问题给出回答。历史对话：{{chat_history}} 当前时间：{{time_now}} "
        "你的昵称：{{self_nickname}} 群昵称：{{room_nickname}} 消息来自于：{{contact_nickname}}"
    )


# ==================== 自定义发送器（适配微信 4.1.13，带落点验证） ====================
import os as _os
import sys as _sys

import time as _time

import pyautogui
import pyperclip
import win32gui

pyautogui.FAILSAFE = False

_trayicon = None
for _p in (
    r"D:\AI\wechat-bot\vision",
    _os.path.dirname(_sys.executable) if getattr(_sys, "frozen", False) else _os.getcwd(),
):
    if _os.path.exists(_os.path.join(_p, "trayicon.py")) and _p not in _sys.path:
        _sys.path.insert(0, _p)
try:
    import trayicon as _trayicon
except ImportError:
    pass

BASE_W, BASE_H = 1008, 1312
SEARCH_BOX = (148, 55)
INPUT_BOX = (504, 1212)

# 官方/系统账号永不回复
SYSTEM_ACCOUNTS = {"微信团队", "微信支付", "微信运动", "文件传输助手", "腾讯新闻"}


def _find_wechat():
    hwnd = win32gui.FindWindow("Qt51514QWindowIcon", "微信")
    if not hwnd:
        hwnd = win32gui.FindWindow("Qt51514QWindowIcon", "Weixin")
    return hwnd


def _ocr_title_region(rect) -> str:
    """OCR 微信窗口左上角的当前聊天标题区域，返回识别出的文本"""
    try:
        import numpy as np
        import mss
        from rapidocr import RapidOCR

        l, t, r, b = rect
        w, h = r - l, b - t
        box = {
            "left": l + int(w * 0.22),
            "top": t + int(h * 0.004),
            "width": int(w * 0.75),
            "height": max(28, int(h * 0.045)),
        }
        with mss.mss() as sct:
            shot = sct.grab(box)
            img = np.array(shot)[:, :, :3]
        if not hasattr(_ocr_title_region, "_engine"):
            _ocr_title_region._engine = RapidOCR()
        result = _ocr_title_region._engine(img)
        txts = getattr(result, "txts", None) or []
        return " ".join(txts)
    except Exception as e:
        print(f"[direct_send_text] OCR标题失败(跳过验证): {e}", flush=True)
        return ""


def _verify_chat_title(rect, target: str) -> bool:
    """验证当前打开的聊天是否为目标。OCR 不可用时放行（宁可错发也不瘫痪）。"""
    ocr = _ocr_title_region(rect)
    if not ocr:
        return True  # OCR 失败时放行
    ok = (target in ocr) or (len(target) >= 2 and target[:2] in ocr)
    print(f"[direct_send_text] 标题验证: OCR='{ocr[:40]}' 目标='{target}' -> {ok}", flush=True)
    return ok


def direct_send_text(target: str, text: str, verify: bool = True) -> bool:
    try:
        hwnd = _find_wechat()
        if not hwnd:
            return False
        l, t, r, b = win32gui.GetWindowRect(hwnd)
        sx = (r - l) / BASE_W
        sy = (b - t) / BASE_H
        import win32con

        win32gui.SetForegroundWindow(hwnd)
        _time.sleep(0.3)

        # 1. 搜索联系人并切换会话
        sbx, sby = l + int(SEARCH_BOX[0] * sx), t + int(SEARCH_BOX[1] * sy)
        pyautogui.click(sbx, sby)
        _time.sleep(0.4)
        pyperclip.copy(target)
        pyautogui.hotkey("ctrl", "v")
        _time.sleep(0.8)
        pyautogui.press("enter")
        _time.sleep(0.6)

        # 2. 落点验证：标题不含目标名则放弃（防误发到别的聊天）
        if verify:
            rect2 = win32gui.GetWindowRect(hwnd)
            if not _verify_chat_title(rect2, target):
                pyautogui.press("esc")
                print(f"[direct_send_text] 落点验证失败，放弃发送 -> {target}", flush=True)
                return False

        # 3. 输入框粘贴并发送
        ibx, iby = l + int(INPUT_BOX[0] * sx), t + int(INPUT_BOX[1] * sy)
        pyautogui.click(ibx, iby)
        _time.sleep(0.4)
        pyperclip.copy(text)
        pyautogui.hotkey("ctrl", "v")
        _time.sleep(0.4)
        pyautogui.press("enter")
        _time.sleep(0.2)
        return True
    except Exception as e:
        print(f"[direct_send_text] 发送失败: {e}", flush=True)
        return False


# =======================================================================


class OpenAIBotPlugin(Plugin):
    """
    OpenAI 聊天机器人插件实现类
    """

    priority = 100
    name = "openai-bot-plugin"

    def __init__(self, bot: "Bot"):
        super().__init__(bot)
        self.api_key = self.plugin_config.openai_api_key
        self.base_url = self.plugin_config.openai_base_url
        self.model = self.plugin_config.openai_model
        self.enabled = self.plugin_config.enabled
        self.keyword = getattr(self.plugin_config, "keyword", "bot")
        self.group_reply = getattr(self.plugin_config, "group_reply", False)
        self.blacklist = set(
            getattr(self.plugin_config, "blacklist", []) or []
        ) | SYSTEM_ACCOUNTS
        self.priority = getattr(self.plugin_config, "priority", self.__class__.priority)
        self.user = bot.user_info
        self.prompt = self.plugin_config.prompt
        openai.api_key = self.api_key
        openai.base_url = self.base_url

    def get_ai_response(self, msg, chat_history) -> Optional[str]:
        if not self.enabled:
            return None
        try:
            if msg.local_type == MessageType.Quote:
                content = msg.content
            else:
                content = (
                    msg.parsed_content.replace(f"@{self.user.nickname}", "")
                    .replace("\u2005", "")
                    .strip()
                )
            messages = []
            time_now = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            system_prompt = self.prompt
            system_prompt = system_prompt.replace(
                "{{chat_history}}", chat_history or ""
            )
            system_prompt = system_prompt.replace("{{time_now}}", time_now)
            system_prompt = system_prompt.replace(
                "{{self_nickname}}", self.user.nickname
            )
            system_prompt = system_prompt.replace(
                "{{room_nickname}}", msg.room.display_name if msg.room else ""
            )
            system_prompt = system_prompt.replace(
                "{{contact_nickname}}", msg.contact.display_name if msg.contact else ""
            )
            messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": content})
            response = openai.chat.completions.create(
                model=self.model,
                messages=messages,
                user=msg.room.username if msg.is_chatroom else msg.contact.username,
            )
            answer = response.choices[0].message.content.strip()
            return answer
        except Exception as e:
            self.logger.error(f"获取AI响应时出错: {e}")
            return None

    async def handle_message(self, plusginExcuteContext: PluginExcuteContext) -> None:
        if not self.enabled:
            return
        message = plusginExcuteContext.get_message()

        # 只处理文本消息
        if message.local_type != MessageType.Text:
            return

        # 群聊一律不回复（用户要求：限制不可在群里回复）
        if message.is_chatroom:
            return

        target = message.contact.display_name if message.contact else ""
        # 黑名单（含官方账号）
        if not target or target in self.blacklist:
            return

        # 关键词门槛：文本包含关键词才回复（不区分大小写）
        content = (message.parsed_content or "").replace("\u2005", "").strip()
        if self.keyword and self.keyword.lower() not in content.lower():
            return

        chat_history = plusginExcuteContext.get_context().get("chat_history", "")
        if _trayicon:
            _trayicon.set_active(20)  # 托盘闪烁：正在处理消息
        response = self.get_ai_response(msg=message, chat_history=chat_history)
        if not response:
            self.logger.error("AI 响应为空，跳过发送")
            plusginExcuteContext.should_stop = True
            return

        ok = direct_send_text(target=target, text=response, verify=True)
        self.logger.info(
            f"自定义发送器 -> {target}: {response[:50]} | 发送{'成功' if ok else '被拦截(落点验证失败)'}"
        )
        plusginExcuteContext.should_stop = True

    def get_plugin_name(self) -> str:
        return self.name

    def get_plugin_description(self) -> str:
        return "OpenAI 聊天机器人插件（自定义 4.1.13 发送器 + 关键词门槛 + 落点验证）"

    @classmethod
    def get_plugin_config_schema(cls):
        return OpenAIBotPluginConfig
