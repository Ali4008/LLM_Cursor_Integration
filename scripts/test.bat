@echo off
REM Testing script for Windows - Modal LLM Service

echo ========================================
echo Modal LLM Service - Testing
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
echo Testing deployed LLM service...

REM Check if client example exists
if exist examples\client.py (
    python examples\client.py
) else (
    echo ERROR: Client example not found
    echo Please ensure examples\client.py exists and is configured
    pause
    exit /b 1
)

echo.
echo ========================================
echo Testing completed!
echo ========================================
echo.
echo If you see successful responses above, your deployment is working correctly
echo You can now integrate the service into your applications
echo.
pause
