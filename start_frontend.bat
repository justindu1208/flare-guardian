@echo off
echo Starting FlareGuardian Frontend...

REM Change to the frontend directory
cd /d "%~dp0frontend"

REM Install dependencies
echo Installing frontend dependencies...
npm install

REM Start the Next.js development server
echo Starting FlareGuardian UI on port 3000...
npm run dev

pause