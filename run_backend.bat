@echo off
title Dr.Derma AI - FastAPI Backend
echo ========================================================
echo Starting Dr.Derma AI Backend Server (FastAPI + SQLite)
echo Interactive Swagger Docs: http://127.0.0.1:8000/docs
echo ========================================================
cd /d "%~dp0backend"
set PYTHONPATH=.
if exist "..\.venv\Scripts\python.exe" (
    "..\.venv\Scripts\python.exe" --version >nul 2>&1
    if not errorlevel 1 (
        "..\.venv\Scripts\python.exe" run.py
        goto :done
    )
)
if exist "..\venv\Scripts\python.exe" (
    "..\venv\Scripts\python.exe" --version >nul 2>&1
    if not errorlevel 1 (
        "..\venv\Scripts\python.exe" run.py
        goto :done
    )
)
python run.py
:done
pause
