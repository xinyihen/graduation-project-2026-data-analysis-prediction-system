@echo on
echo ========================================
echo Starting project environment installation
echo ========================================

echo.
echo [1/6] Installing algorithm directory dependencies...
if exist "%~dp0algorithm" (
    cd algorithm
    echo Executing: uv sync
    start uv sync
    echo Algorithm directory dependencies installation completed
    cd ..
) else (
    echo Skipping: algorithm directory not found.
)

echo.
echo [2/6] Installing vision directory dependencies...
if exist "%~dp0vision" (
    cd vision
    echo Executing: uv sync
    start uv sync
    echo Vision directory dependencies installation completed
    cd ..
) else (
    echo Skipping: vision directory not found.
)

echo.
echo [3/6] Installing bigmodel directory dependencies...
if exist "%~dp0bigmodel" (
    cd bigmodel
    echo Executing: uv sync
    start uv sync
    echo Bigmodel directory dependencies installation completed
    cd ..
) else (
    echo Skipping: bigmodel directory not found.
)

echo.
echo [4/6] Installing server directory dependencies...
if exist "%~dp0server" (
    cd server
    echo Executing: uv sync
    start uv sync
    echo Server directory dependencies installation completed

    cd ..
) else (
    echo Skipping: server directory not found.
)

echo.
echo [5/6] Initializing server directory...
if exist "%~dp0server\init.bat" (
    echo Executing: "%~dp0server\init.bat"
    start "" "%~dp0server\init.bat"
) else (
    echo Skipping: server\init.bat not found.
)
echo.

echo.
echo [6/6] Installing web directory dependencies...
if exist "%~dp0web" (
    cd web
    echo Executing: npm install --no-fund --no-audit --prefer-offline
    npm install --no-fund --no-audit --prefer-offline
    echo Web directory dependencies installation completed
    cd ..
) else (
    echo Skipping: web directory not found.
)


echo.
echo ========================================
echo All environment dependencies installed successfully!
echo ========================================
pause 