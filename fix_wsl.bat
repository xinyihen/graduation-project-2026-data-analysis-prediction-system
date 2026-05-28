@echo off
chcp 65001 >nul
echo 正在修复 WSL /etc/hosts 问题...

wsl -u root bash -c "cp /etc/hosts /etc/hosts.bak && cp /etc/hosts.bak /etc/hosts && rm -f /etc/hosts.bak"
if %ERRORLEVEL% EQU 0 (
    echo WSL hosts 修复成功！
) else (
    echo 尝试备选方案...
    wsl -u root bash -c "rm /etc/hosts && echo '127.0.0.1 localhost' > /etc/hosts"
)

echo.
echo 正在杀掉卡死的 8511 端口进程...
taskkill /PID 106812 /F 2>nul

echo.
echo 正在重新启动模型预测服务...
cd /d "%~dp0algorithm"
start "预测界面" ".venv\Scripts\python.exe" -m streamlit run "visual\ui_predict.py" --server.port 8511 --server.headless true --server.runOnSave false --logger.level error --theme.base light --server.enableCORS false --server.enableXsrfProtection false --server.corsAllowedOrigins "*"

echo.
echo 等待服务启动...
timeout /t 8 /nobreak >nul

echo.
echo 测试 http://127.0.0.1:8511/ ...
curl -s -o NUL -w "HTTP状态码: %%{http_code}\n" http://127.0.0.1:8511/ 2>nul

echo.
echo 请打开浏览器访问 http://127.0.0.1:8511/
echo.
pause
