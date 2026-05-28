@echo off
cd /d D:\BAIDUN~1
for /d %%d in (src*) do if exist %%d\python.exe set PY=%%d
cd /d C:\Users\86183\project
%PY%\python.exe -m pip install numpy pandas scikit-learn torch matplotlib --user
%PY%\python.exe project\algorithm\script\train_all.py
pause
