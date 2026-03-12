@echo off
echo Starting ATM Report Generator System...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher and try again
    pause
    exit /b 1
)

REM Check if database exists, if not create it
if not exist "atm_reports.db" (
    echo Initializing database...
    python database_setup.py
    if errorlevel 1 (
        echo Error: Failed to initialize database
        pause
        exit /b 1
    )
    echo Database initialized successfully!
)

REM Install dependencies if needed
echo Checking dependencies...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Error: Failed to install dependencies
        pause
        exit /b 1
    )
)

echo.
echo Starting Flask application...
echo The system will be available at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

python app.py

pause
