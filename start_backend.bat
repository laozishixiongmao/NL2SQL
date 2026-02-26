@echo off
chcp 65001 >nul
echo ========================================
echo         Start NL2SQL Backend API
echo ========================================
echo.

REM Activate virtual environment
echo [1/3] Activating Python virtual environment...
call .\venv\Scripts\activate

REM Check Ollama service
echo [2/3] Checking Ollama service status...
curl -s http://localhost:11435/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Ollama service not running, please start Ollama service first
    echo Run command: .\start_ollama.bat
    pause
    exit /b 1
)
echo ✅ Ollama service is normal

REM Start backend API service
echo [3/3] Starting backend API service...
echo API service will start at http://localhost:5000
python api_server.py

echo.
echo ========================================
echo Backend API service stopped
echo ========================================
pause