@echo off
echo DSP Production System - Launcher
echo.

if exist "dist\DSP_System.exe" (
    echo Found executable in dist folder, launching...
    start dist\DSP_System.exe
    goto :end
)

if exist "DSP_System.exe" (
    echo Found executable, launching...
    start DSP_System.exe
    goto :end
)

echo No executable found. Running from source...
echo.
python --version >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python 3.7+ or build the executable
    pause
    exit /b 1
)

echo Installing dependencies...
pip install matplotlib numpy Pillow

echo Starting program...
python main.py

:end
pause