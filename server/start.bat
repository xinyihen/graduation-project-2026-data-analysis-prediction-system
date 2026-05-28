@echo off
cd /d "%~dp0"

echo Starting backend...
.venv\Scripts\python.exe manage.py import_dataset --skip-if-exists --directory static/dataset
echo.
.venv\Scripts\python.exe manage.py runserver 0.0.0.0:12340
