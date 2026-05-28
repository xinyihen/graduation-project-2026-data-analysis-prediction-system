@echo off
chcp 65001 >nul
echo ========================================
echo  模型预测服务 - 诊断 + 前台启动
echo ========================================
echo.

:: Step 1: 检查端口 8511 占用并杀掉
echo [1/4] 检查端口 8511 占用...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8511" ^| findstr "LISTENING"') do (
    echo 发现占用进程 PID=%%a，正在杀掉...
    taskkill /PID %%a /F >nul 2>&1
    timeout /t 2 /nobreak >nul
)
echo 端口 8511 已释放
echo.

:: Step 2: 直接前台启动 Python，捕获所有输出
echo [2/4] 启动模型预测服务（前台模式，显示所有输出）...
echo.
cd /d "%~dp0algorithm"
echo 工作目录: %CD%
echo Python: .venv\Scripts\python.exe
echo 脚本: visual\ui_predict.py
echo.

:: 先测试Python能否正常导入
echo --- Python 导入测试 ---
.venv\Scripts\python.exe -c "import streamlit; print('streamlit OK:', streamlit.__version__)"
if %ERRORLEVEL% NEQ 0 (
    echo Python 环境异常！
    pause
    exit /b 1
)

.venv\Scripts\python.exe -c "import pandas; print('pandas OK:', pandas.__version__)"
.venv\Scripts\python.exe -c "import requests; print('requests OK:', requests.__version__)"
echo.

:: 尝试直接运行 ui_predict.py 看报错
echo --- 直接运行 ui_predict.py ---
.venv\Scripts\python.exe visual\ui_predict.py
echo.
echo 脚本执行完毕，退出码: %ERRORLEVEL%

echo.
echo [3/4] 等待 5 秒...
timeout /t 5 /nobreak >nul

:: 检查端口是否起来
echo.
echo [4/4] 检查端口 8511...
netstat -ano | findstr ":8511"
echo.

echo 请检查上方输出中是否有 LISTENING 状态的 :8511
echo.
echo 如果服务已启动，请在浏览器访问: http://127.0.0.1:8511/
echo 如果未启动，请截图上方错误信息。
echo.

pause
