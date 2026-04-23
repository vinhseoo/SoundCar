@echo off
echo === Engine Sound Database System ===
echo.
echo Starting Backend (FastAPI on port 8089)...
start "Backend" cmd /k "cd /d %~dp0backend && pip install -r requirements.txt -q && uvicorn main:app --reload --port 8089"
timeout /t 3 /nobreak >nul

echo Starting Frontend (Vite on port 5173)...
start "Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo Both servers starting...
echo Backend : http://localhost:8089
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8089/docs
echo.
pause
