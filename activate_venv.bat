@echo off
chcp 65001 >nul

REM Change to script directory
cd /d "%~dp0"

echo Activating NL2SQL virtual environment...

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found
    echo Please run setup_venv.bat first to create the virtual environment
    pause
    exit /b 1
)

call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)

echo [OK] Virtual environment activated successfully
echo.
echo Current Python path:
where python
echo.
echo Available commands:
echo   python main.py --help         Show help
echo   python main.py --health-check System health check
echo   python main.py --interactive  Interactive mode
echo.
echo Type 'deactivate' to exit virtual environment
echo.

REM Keep the command window open
cmd