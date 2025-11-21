@echo off
echo ================================================
echo         TETRIS - GUI Edition
echo           LILAC DREAMER
echo ================================================
echo.

cd /d "%~dp0"

REM Check if Python virtual environment exists for backend
if not exist "backend\venv" (
    echo [SETUP] Creating Python virtual environment for backend...
    cd backend
    python -m venv venv
    
    echo [SETUP] Installing backend dependencies...
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    call deactivate
    cd ..
    echo.
)

REM Check if GUI client dependencies are installed
if not exist ".gui_setup_complete" (
    echo [SETUP] Installing GUI client dependencies...
    pip install -r gui_requirements.txt
    if %errorlevel% equ 0 (
        echo. > .gui_setup_complete
        echo [SETUP COMPLETE] GUI client ready!
    ) else (
        echo [WARNING] Some dependencies may not have installed correctly.
        echo The game should still work, but you may experience issues.
    )
    echo.
)

echo ================================================
echo   Starting Tetris (Graphical Mode)
echo ================================================
echo.
echo [1/2] Starting Backend Server...
start "Tetris Backend" /MIN cmd /k "cd backend && venv\Scripts\activate.bat && python app.py"

REM Wait for backend to initialize
timeout /t 3 /nobreak >nul
echo [2/2] Launching GUI Client...
echo.

REM Launch the GUI client
python gui_client.py

REM When GUI client closes, close the backend too
echo.
echo Game closed. Stopping backend server...
taskkill /FI "WindowTitle eq Tetris Backend*" /T /F >nul 2>&1

echo.
echo ================================================
echo   Thank you for playing TETRIS!
echo ================================================
pause

