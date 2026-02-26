@echo off
chcp 65001 >nul
echo ========================================
echo         NL2SQL One-Click Start
echo ========================================
echo.
echo This script will start all services:
echo 1. Ollama Service (port 11435)
echo 2. Backend API Service (port 5000)
echo 3. Frontend Service (port 3000)
echo.
echo ========================================
echo Starting services...
echo ========================================
echo.

REM Start Ollama service in new terminal
echo [1/3] Starting Ollama service...
start "Ollama Service" cmd /k "chcp 65001 >nul && .\start_ollama.bat"

REM Wait 3 seconds for Ollama to start
timeout /t 3 /nobreak >nul

REM Start backend API service in new terminal
echo [2/3] Starting Backend API service...
start "Backend API" cmd /k "chcp 65001 >nul && .\start_backend.bat"

REM Wait 2 seconds for backend to start
timeout /t 2 /nobreak >nul

REM Start frontend service in new terminal
echo [3/3] Starting Frontend service...
start "Frontend" cmd /k "chcp 65001 >nul && .\start_frontend.bat"

REM Wait for all services to start
echo.
echo ========================================
echo Services starting sequence completed!
echo ========================================
echo.
echo Please check each terminal for service status
echo Frontend will be available at: http://localhost:3000
echo.
pause