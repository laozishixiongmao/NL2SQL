@echo off
chcp 65001 >nul

REM Change to script directory
cd /d "%~dp0"

echo ========================================
echo    NL2SQL Virtual Environment Setup
echo ========================================

echo Current directory: %CD%

REM Check if requirements.txt exists
if not exist "requirements.txt" (
    echo [ERROR] requirements.txt not found in current directory
    echo Please make sure you are running this script from the nl2sql folder
    dir
    pause
    exit /b 1
)

echo [OK] requirements.txt found

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

echo [OK] Python is installed

REM Create virtual environment
echo Creating virtual environment...
if exist "venv" (
    echo Removing existing virtual environment...
    rmdir /s /q venv
)

python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo [OK] Virtual environment created successfully

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)

echo [OK] Virtual environment activated

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
echo Reading from: %CD%\requirements.txt
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    echo Please check the requirements.txt file format
    pause
    exit /b 1
)

echo [OK] Dependencies installed successfully

echo.
echo ========================================
echo   Setup Completed Successfully!
echo ========================================
echo.
echo To activate virtual environment:
echo   activate_venv.bat
echo.
echo To run the project:
echo   python main.py --help
echo.
pause