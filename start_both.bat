@echo off
echo Starting FlareGuardian Full Stack Application...

echo Setting up environment variables...
set NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws/swarm
set NEXT_PUBLIC_API_URL=http://localhost:8000

echo Starting backend server in new window...
start "FlareGuardian Backend" cmd /k "cd /d %~dp0 && call start_backend.bat"

timeout /t 5 /nobreak >nul

echo Starting frontend server in new window...
start "FlareGuardian Frontend" cmd /k "cd /d %~dp0 && call start_frontend.bat"

echo.
echo FlareGuardian is starting!
echo Backend will be available at http://localhost:8000
echo Frontend will be available at http://localhost:3000
echo.
echo The dashboard will automatically connect to the backend service.
pause