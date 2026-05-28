@echo off
chcp 65001 > nul
cd /d "C:\Users\86183\project"
set PYTHONPATH=C:\Users\86183\project\project\algorithm
python -c "import numpy; print('numpy OK')" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Installing packages...
    python -m pip install numpy pandas scikit-learn torch matplotlib --user
)
python -c "
import sys
sys.path.insert(0, 'project\\algorithm')
import json

# Load config
with open('project\\algorithm\\config\\algorithm.json', 'r') as f:
    config = json.load(f)

selected = config['train']['algorithm']['value']
print(f'Training: {selected}')
"
pause
