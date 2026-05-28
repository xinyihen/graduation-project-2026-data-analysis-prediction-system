@echo off
REM SQLite to MySQL Migration Tool Startup Script
REM Usage: Double-click to run or execute sqlite2mysql.bat in command line

echo ============================================================
echo   SQLite to MySQL Data Migration Tool
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [Error] Python not found, please install Python first
    pause
    exit /b 1
)

REM Run migration script
python tools/sqlite2mysql.py

echo.
echo ============================================================
echo   Completed
echo ============================================================
echo.
pause

