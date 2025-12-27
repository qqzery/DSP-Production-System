@echo off
chcp 65001
echo ============================================
echo    DSP PRODUCTION SYSTEM - BUILD SCRIPT
echo ============================================
echo.

echo [1/5] Checking Python installation...
python --version >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python 3.7+ from python.org
    pause
    exit /b 1
)

echo [2/5] Creating folder structure...
if not exist "data" mkdir data
if not exist "results" mkdir results
if not exist "results\cutting_plans" mkdir results\cutting_plans
if not exist "results\tech_cards" mkdir results\tech_cards
if not exist "results\reports" mkdir results\reports

echo [3/5] Installing dependencies...
python -m pip install --upgrade pip
pip install pyinstaller
pip install matplotlib numpy Pillow

echo [4/5] Building executable...
pyinstaller --onefile ^
            --windowed ^
            --name="DSP_System" ^
            --add-data="data;data" ^
            --add-data="results;results" ^
            --clean ^
            main.py

echo.
echo ============================================
echo SUCCESS! Executable created successfully!
echo Location: dist\DSP_System.exe
echo ============================================
echo.
echo To run the program:
echo 1. Go to the 'dist' folder
echo 2. Double-click 'DSP_System.exe'
echo 3. That's it!
echo.
pause