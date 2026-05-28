@echo off
chcp 65001 >nul

echo Starting algorithm system...
echo.


cd /d "%~dp0"



echo.
echo Starting UI...
call uv run python main\ui.py

echo.
echo Press any key to exit...
pause
