@echo off
echo ==============================================
echo   High-End Naukri Auto Job Applier Starter
echo ==============================================
echo.

cd /d "%~dp0backend"
echo [1/2] Starting FastAPI Backend on port 8000...
start cmd /k "title Naukri Backend && echo Starting FastAPI Backend... && uvicorn main:app --reload"

cd /d "%~dp0frontend"
echo [2/2] Starting React Frontend on port 5173...
start cmd /k "title Naukri Frontend && echo Starting React Frontend... && npm run dev"

echo.
echo Waiting for servers to initialize...
timeout /t 5 /nobreak >nul

echo Opening Applier Dashboard in your browser...
start http://localhost:5173
