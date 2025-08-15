@echo off
REM Deployment script for Windows - Modal LLM Service

echo ========================================
echo Modal LLM Service - Deployment
echo ========================================

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo ERROR: Virtual environment not found
    echo Please run scripts\setup.bat first
    pause
    exit /b 1
)

echo.
echo Deploying LLM service to Modal...
echo This may take a few minutes...

modal deploy deploy.py
if errorlevel 1 (
    echo ERROR: Deployment failed
    echo Please check the error messages above
    pause
    exit /b 1
)

echo.
echo ========================================
echo Deployment completed successfully!
echo ========================================
echo.
echo Your LLM service is now live on Modal
echo Check the output above for your service URL
echo.
echo Next steps:
echo 1. Run: scripts\test.bat (to test your deployment)
echo 2. Update examples\client.py with your service URL
echo.
pause
