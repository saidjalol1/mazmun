@echo off
REM Complete setup script for Mazmun Project (Windows)
REM Runs everything from scratch to running server

setlocal EnableDelayedExpansion

echo ================================================================
echo          MAZMUN - PDF Search System Setup
echo          Complete Installation and Startup
echo ================================================================
echo.

REM Step 1: Check Python
echo [1/8] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.8+
    exit /b 1
)
for /f "tokens=*" %%a in ('python --version') do set PYTHON_VERSION=%%a
echo [OK] Found: %PYTHON_VERSION%
echo.

REM Step 2: Create virtual environment
echo [2/8] Creating virtual environment...
if exist venv (
    echo [SKIP] Virtual environment already exists
) else (
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        exit /b 1
    )
    echo [OK] Virtual environment created
)
echo.

REM Step 3: Activate virtual environment
echo [3/8] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    exit /b 1
)
echo [OK] Virtual environment activated
echo.

REM Step 4: Upgrade pip
echo [4/8] Upgrading pip...
python -m pip install --upgrade pip -q
echo [OK] Pip upgraded
echo.

REM Step 5: Install dependencies
echo [5/8] Installing dependencies...
echo    This may take 3-5 minutes...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    exit /b 1
)
echo [OK] All dependencies installed
echo.

REM Step 6: Download AI models
echo [6/8] Downloading AI models (~200MB)...
echo    This may take 2-5 minutes depending on internet speed...
python download_models.py
if errorlevel 1 (
    echo [ERROR] Failed to download models
    exit /b 1
)
echo [OK] AI models downloaded and cached
echo.

REM Step 7: Create migrations for main app
echo [7/9] Creating migrations for main app...
python manage.py makemigrations main
if errorlevel 1 (
    echo [WARNING] No new migrations to create
)
echo [OK] Migrations created
echo.

REM Step 8: Run all migrations
echo [8/9] Running database migrations...
python manage.py migrate
if errorlevel 1 (
    echo [ERROR] Failed to run migrations
    exit /b 1
)
echo [OK] Database migrations completed
echo.

REM Step 9: Verify migrations
echo [9/9] Verifying setup...
python manage.py check
if errorlevel 1 (
    echo [ERROR] System check failed
    exit /b 1
)
echo [OK] System check passed
echo.

REM Summary
echo ================================================================
echo                 SETUP COMPLETED!
echo ================================================================
echo.
echo Installation Summary:
echo    [OK] Virtual environment created
echo    [OK] Dependencies installed
echo    [OK] AI models downloaded (~200MB)
echo    [OK] Database migrated
echo.
echo Starting Django server...
echo.
echo    Server will start at: http://127.0.0.1:8000/
echo    Press Ctrl+C to stop
echo.
echo ================================================================
echo.

REM Start server
python manage.py runserver

REM If server stopped
echo.
echo Server stopped.
pause
