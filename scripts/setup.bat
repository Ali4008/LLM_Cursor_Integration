@echo off
REM Setup script for Windows - Modal LLM Service

echo ========================================
echo Modal LLM Service - Setup
echo ========================================

echo.
echo 1. Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    echo Please ensure Python 3.11+ is installed
    pause
    exit /b 1
)

echo.
echo 2. Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo 3. Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo 4. Setting up Modal authentication...
echo Please follow the browser prompts to authenticate with Modal
python -m modal setup
if errorlevel 1 (
    echo ERROR: Modal setup failed
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo Next steps:
echo 1. Run: scripts\download.bat (to download models)
echo 2. Run: scripts\deploy.bat (to deploy service)
echo 3. Run: scripts\test.bat (to test deployment)
echo.
pause
