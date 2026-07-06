@echo off
chcp 65001 >nul
title CPO Agent Setup

echo ========================================
echo  CPO Agent Setup
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.10+
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [OK] Python found

REM Install deps
echo.
echo Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Dependency install failed
    pause
    exit /b 1
)
echo [OK] Dependencies installed

REM Check API key
echo.
python -c "import os; key=os.environ.get('DEEPSEEK_KEY','') or os.environ.get('DEEPSEEK_API_KEY',''); print('[OK] DEEPSEEK_KEY configured' if key else '[WARN] DEEPSEEK_KEY not set')"

echo.
echo ========================================
echo  To start: run run.bat
echo  Or: streamlit run cpo_dashboard.py
echo ========================================
pause
