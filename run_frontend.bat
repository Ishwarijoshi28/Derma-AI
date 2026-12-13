@echo off
setlocal
title Dr.Derma AI - React Frontend
echo ========================================================
echo Starting Dr.Derma AI Modern Frontend (React + Vite)
echo URL: http://localhost:5173
echo ========================================================
cd /d "%~dp0frontend"

REM 1. Use npm if available on PATH
where npm >nul 2>&1
if %errorlevel%==0 (
    call npm run dev
    goto :done
)

REM 2. Use node if available on PATH
where node >nul 2>&1
if %errorlevel%==0 (
    if not exist "node_modules\vite\bin\vite.js" goto :missing_deps
    node node_modules\vite\bin\vite.js --port 5173
    goto :done
)

REM 3. Discover Node.js in standard Windows install/runtime directories
set "NODE_EXE="
if exist "%ProgramFiles%\nodejs\node.exe" set "NODE_EXE=%ProgramFiles%\nodejs\node.exe"
if not defined NODE_EXE if exist "%ProgramFiles(x86)%\nodejs\node.exe" set "NODE_EXE=%ProgramFiles(x86)%\nodejs\node.exe"
if not defined NODE_EXE if exist "%LOCALAPPDATA%\Programs\nodejs\node.exe" set "NODE_EXE=%LOCALAPPDATA%\Programs\nodejs\node.exe"
if not defined NODE_EXE if exist "%LOCALAPPDATA%\OpenAI\Codex\runtimes\cua_node" (
    for /d %%D in ("%LOCALAPPDATA%\OpenAI\Codex\runtimes\cua_node\*") do (
        if not defined NODE_EXE if exist "%%~fD\bin\node.exe" set "NODE_EXE=%%~fD\bin\node.exe"
    )
)

if not defined NODE_EXE goto :missing_node
if not exist "node_modules\vite\bin\vite.js" goto :missing_deps
for %%I in ("%NODE_EXE%") do set "PATH=%%~dpI;%PATH%"
"%NODE_EXE%" node_modules\vite\bin\vite.js --port 5173
goto :done

:missing_node
echo [ERROR] Node.js / npm was not found on PATH or standard install directories.
echo Install Node.js LTS from https://nodejs.org/ and run "npm install" in frontend\.
goto :done

:missing_deps
echo [ERROR] frontend\node_modules is not installed. Run "npm install" inside frontend\.

:done
pause
