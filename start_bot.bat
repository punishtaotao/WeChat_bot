@echo off
chcp 65001 >nul 2>&1
cd /d %~dp0
echo [0/3] Closing VPet desktop pet (avoids hotkey conflicts)...
taskkill /f /im VPet-Simulator.Windows.exe >nul 2>&1
echo [1/3] Starting nanomq message service...
start /b D:\AI\wechat-bot	oolsin
anomq.exe start
timeout /t 2 >nul
echo [2/3] Make sure WeChat is logged in (click "Enter WeChat" if the login window shows)
echo [3/3] Starting bot - DO NOT touch mouse/keyboard after this! Init takes 1-3 min
timeout /t 3 >nul
".venv\Scripts\python.exe" run_bot.py
pause