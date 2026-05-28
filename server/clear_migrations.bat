@echo off
chcp 65001 >nul
echo ========================================
echo 清除迁移脚本和数据库文件
echo ========================================
echo.

REM 获取脚本所在目录
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo [1/5] 正在清除 dataset 模块的迁移脚本...
if exist "dataset\migrations\000*.py" (
    del /q "dataset\migrations\000*.py"
    echo     ✓ 已删除 dataset\migrations\000*.py
) else (
    echo     - dataset\migrations\ 目录下没有迁移文件
)

echo.
echo [2/5] 正在清除 functions 模块的迁移脚本...
if exist "functions\migrations\000*.py" (
    del /q "functions\migrations\000*.py"
    echo     ✓ 已删除 functions\migrations\000*.py
) else (
    echo     - functions\migrations\ 目录下没有迁移文件
)

echo.
echo [3/5] 正在清除 history 模块的迁移脚本...
if exist "history\migrations\000*.py" (
    del /q "history\migrations\000*.py"
    echo     ✓ 已删除 history\migrations\000*.py
) else (
    echo     - history\migrations\ 目录下没有迁移文件
)

echo.
echo [4/5] 正在清除 users 模块的迁移脚本...
if exist "users\migrations\000*.py" (
    del /q "users\migrations\000*.py"
    echo     ✓ 已删除 users\migrations\000*.py
) else (
    echo     - users\migrations\ 目录下没有迁移文件
)

echo.
echo [5/5] 正在删除数据库文件...
if exist "db.sqlite3" (
    REM 尝试删除数据库文件，如果被占用则提示
    del /f /q "db.sqlite3" 2>nul
    if exist "db.sqlite3" (
        echo     ✗ 无法删除 db.sqlite3，文件可能被其他进程占用
        echo     请先关闭 Django 开发服务器或其他正在使用数据库的进程
    ) else (
        echo     ✓ 已删除 db.sqlite3
    )
) else (
    echo     - db.sqlite3 文件不存在
)

echo.
echo ========================================
echo 清理完成！
echo ========================================
echo.
echo 注意：__init__.py 文件已保留，migrations 目录结构完整
echo.
pause

