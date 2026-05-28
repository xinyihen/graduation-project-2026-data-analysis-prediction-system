@echo off
chcp 65001 >nul

cd /d "%~dp0"
set VENV_PYTHON=%~dp0.venv\Scripts\python.exe

echo =============================================
echo  抖音数据分析平台 - 直接启动模式
echo  使用虚拟环境Python直接启动，绕过uv
echo =============================================
echo.

echo 启动数据展示界面 (端口: 8510)...
start "数据展示" "%VENV_PYTHON%" -m streamlit run "%~dp0visual\ui_data.py" --server.port 8510 --server.headless true --server.runOnSave false --logger.level error --theme.base light --server.enableCORS false --server.enableXsrfProtection false --server.corsAllowedOrigins "*"
timeout /t 5 /nobreak >nul

echo 启动预测界面 (端口: 8511)...
start "预测界面" "%VENV_PYTHON%" -m streamlit run "%~dp0visual\ui_predict.py" --server.port 8511 --server.headless true --server.runOnSave false --logger.level error --theme.base light --server.enableCORS false --server.enableXsrfProtection false --server.corsAllowedOrigins "*"
timeout /t 5 /nobreak >nul

echo 启动推荐系统界面 (端口: 8512)...
start "推荐系统" "%VENV_PYTHON%" -m streamlit run "%~dp0visual\ui_recommend.py" --server.port 8512 --server.headless true --server.runOnSave false --logger.level error --theme.base light --server.enableCORS false --server.enableXsrfProtection false --server.corsAllowedOrigins "*"

echo.
echo =============================================
echo  所有界面启动命令已执行！
echo.
echo  访问地址:
echo    数据展示: http://localhost:8510
echo    预测界面: http://localhost:8511
echo    推荐系统: http://localhost:8512
echo =============================================
echo.
echo 按任意键查看状态...
pause >nul

echo.
echo 运行状态:
tasklist /fi "IMAGENAME eq python.exe" /v 2>nul | findstr streamlit
echo.

echo 按任意键退出...
pause
