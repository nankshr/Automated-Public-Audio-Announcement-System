@echo off
REM Startup script for Windows

echo 🔊 Starting Audio Announcement System...

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install/update dependencies
echo Checking dependencies...
pip install -q -r requirements.txt

REM Start the application
echo Launching Streamlit application...
streamlit run app.py

pause
