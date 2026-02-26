@echo off
chcp 65001 >nul
echo ========================================
echo         Start NL2SQL Frontend Project
echo ========================================
echo.

REM Check if Node.js is installed
echo [1/4] Checking Node.js environment...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js not installed, please install Node.js first
    echo Download: https://nodejs.org/
    pause
    exit /b 1
)
echo ✅ Node.js environment is normal

REM Check frontend dependencies
echo [2/4] Checking frontend dependencies...
if not exist "frontend\node_modules" (
    echo Installing frontend dependencies...
    cd frontend
    npm install
    cd ..
) else (
    echo ✅ Frontend dependencies are installed
)

REM Start frontend development server
echo [3/4] Starting Vue development server...
echo Frontend service will start at http://localhost:3000
cd frontend
start cmd /k "npm run dev"
cd ..

REM Wait for frontend service to start
echo [4/4] Waiting for frontend service to start...
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo ✅ Frontend service started successfully
echo Please make sure backend API service is also running
echo Access: http://localhost:3000
echo ========================================
echo.
pause