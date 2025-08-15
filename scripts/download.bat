@echo off
REM Model download script for Windows - Modal LLM Service

echo ========================================
echo Modal LLM Service - Model Download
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
echo Downloading LLM models to Modal storage...
echo This may take several minutes depending on your connection...

modal run deploy.py::download_models
if errorlevel 1 (
    echo ERROR: Model download failed
    echo Please check your internet connection and Modal authentication
    pause
    exit /b 1
)

echo.
echo ========================================
echo Model download completed successfully!
echo ========================================
echo.
echo Models are now stored in Modal's persistent volume
echo You can now deploy the service with: scripts\deploy.bat
echo.
pause
