@echo off
cd /d "%~dp0"

echo Activating venv...
call venv\Scripts\activate.bat

echo Starting Market Risk Dashboard...
python -m streamlit run app.py

pause
