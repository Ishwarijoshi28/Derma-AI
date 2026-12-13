@echo off
title Dr.Derma AI - Launch All Services
echo ========================================================
echo Launching Dr.Derma AI Full-Stack Application
echo Backend:  http://127.0.0.1:8000 (FastAPI API & Swagger)
echo Frontend: http://localhost:5173 (React Vite SPA)
echo ========================================================

start "Dr.Derma Backend" cmd /c "%~dp0run_backend.bat"
timeout /t 3 /nobreak >nul
start "Dr.Derma Frontend" cmd /c "%~dp0run_frontend.bat"
timeout /t 3 /nobreak >nul

start http://localhost:5173
echo Application launched! Check the respective windows for logs.
