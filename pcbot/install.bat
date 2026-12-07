@echo off
chcp 65001 >nul
cd /d "%~dp0"
title PC bot - o'rnatish
set PYTHONUTF8=1

set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python --version >nul 2>&1 && set "PY=python"
if not defined PY (
  echo Python topilmadi. Ochilgan saytdan o'rnating va "Add Python to PATH" belgisini qo'ying.
  echo Keyin install.bat ni qayta ishga tushiring.
  start "" https://www.python.org/downloads/
  pause
  exit /b 1
)

echo [1/2] Kutubxonalar o'rnatilmoqda...
%PY% -m pip install --upgrade -r requirements.txt
if errorlevel 1 (
  echo pip xato berdi. Internetni tekshiring.
  pause
  exit /b 1
)

echo [2/2] Sozlash...
%PY% pc_bot.py --setup
if errorlevel 1 (
  pause
  exit /b 1
)

echo.
echo Tayyor! Bu oynani yopishingiz mumkin. Muammo bo'lsa: pcbot.log fayliga qarang.
pause
