@echo off
rem Windows: double-click to start
cd /d "%~dp0"
python -m pip install -r requirements.txt
python app.py
pause
