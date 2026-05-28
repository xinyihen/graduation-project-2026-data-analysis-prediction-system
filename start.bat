@echo off
title Project Launcher
color 0A

echo ========================================
echo            Project Launcher
echo ========================================
echo.

echo [1/5] Starting backend server...
if exist "%~dp0server\start.bat" (
echo Executing: "%~dp0server\start.bat"
start "Backend Server" "%~dp0server\start.bat"
) else (
echo Skipping: server\start.bat not found.
)
echo.

echo Waiting for backend server to start...
timeout /t 3 /nobreak >nul
echo.

echo [2/5] Starting frontend development server...
if exist "%~dp0web\start.bat" (
echo Executing: "%~dp0web\start.bat"
start "Frontend Dev Server" "%~dp0web\start.bat"
) else (
echo Skipping: web\start.bat not found.
)
echo.

echo Waiting for frontend development server to start...
timeout /t 3 /nobreak >nul
echo.

echo [3/5] Starting algorithm server...
if exist "%~dp0algorithm\start.bat" (
echo Executing: "%~dp0algorithm\start.bat"
start "Algorithm Server" "%~dp0algorithm\start.bat"
) else (
echo Skipping: algorithm\start.bat not found.
)
echo.

echo Waiting for algorithm server to start...
timeout /t 3 /nobreak >nul
echo.

echo [4/5] Starting vision server...
if exist "%~dp0vision\start.bat" (
echo Executing: "%~dp0vision\start.bat"
start "Vision Server" "%~dp0vision\start.bat"
) else (
echo Skipping: vision\start.bat not found.
)
echo.

echo Waiting for vision server to start...
timeout /t 3 /nobreak >nul
echo.

echo [5/5] Starting AI assistant (BigModel)...
if exist "%~dp0bigmodel\start.bat" (
echo Executing: "%~dp0bigmodel\start.bat"
start "AI Assistant" "%~dp0bigmodel\start.bat"
) else (
echo Skipping: bigmodel\start.bat not found.
)
echo.

echo Waiting for AI assistant to start...
timeout /t 3 /nobreak >nul
echo.

echo ========================================
echo              Startup Complete!
echo ========================================
echo.
echo Service URLs:
echo   Frontend: http://127.0.0.1:12341
echo   Backend: http://127.0.0.1:12340
echo   AI Assistant: Check bigmodel console for URL
echo.
echo Note: Both services are running in the background
echo Use stop.bat to stop all services
echo.
echo Press any key to close this window...
pause >nul
