@echo off
echo Starting FlareGuardian Backend...

REM Change to the project directory
cd /d "%~dp0"

REM Activate the virtual environment if using uv
if exist "uv.exe" (
    echo Activating uv environment...
    uv venv
    call .venv\Scripts\activate.bat
)

REM Install dependencies if not already installed
if exist "pyproject.toml" (
    echo Installing dependencies...
    uv sync --all-extras
)

REM Start the FastAPI backend server
echo Starting FlareGuardian API server on port 8000...
python -m src.flare_guardian.api.app

pause