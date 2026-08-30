@echo off
chcp 65001 >nul
cd /d %~dp0
echo [0/3] 关闭虚拟桌宠模拟器（避免热键冲突干扰机器人）...
taskkill /f /im VPet-Simulator.Windows.exe >nul 2>&1
echo [1/3] 启动 nanomq 消息服务...
start /b D:\AI\wechat-bot\tools\bin\nanomq.exe start
timeout /t 2 >nul
echo [2/3] 请确认微信已登录（登录窗口就点「进入微信」）
echo [3/3] 启动机器人——启动后【不要碰鼠标键盘】！初始化约1-3分钟
timeout /t 3 >nul
D:\AI\wechat-bot\.venv312\Scripts\python.exe -X utf8 run_bot.py
pause
