@echo off
chcp 65001 >nul
echo ========================================
echo         Start Ollama Service
echo ========================================
echo.

REM Stop all existing Ollama processes
echo [1/3] Stopping existing Ollama processes...
taskkill /IM ollama.exe /F >nul 2>&1

REM Set environment variable and start Ollama
echo [2/3] Setting environment variables...
set OLLAMA_HOST=0.0.0.0:11435

echo [3/3] Starting Ollama service...
echo Ollama will start on port 11435
echo Service logs below:
echo ========================================
echo.

REM Start Ollama service
ollama serve

echo.
echo ========================================
echo Ollama service stopped or error occurred
echo ========================================
pause