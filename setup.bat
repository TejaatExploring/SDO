@echo off
echo ================================
echo SDO Setup Script
echo ================================
echo.

echo [1/5] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.8 or higher.
    pause
    exit /b 1
)
python --version

echo.
echo [2/5] Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

echo.
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo [4/5] Installing dependencies...
echo This may take a few minutes...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo [5/5] Setting up configuration...
if not exist .env (
    copy .env.example .env
    echo Created .env file. Please edit it with your directories.
    echo Opening .env in notepad...
    timeout /t 2 >nul
    notepad .env
) else (
    echo .env file already exists.
)

echo.
echo ================================
echo Setup Complete!
echo ================================
echo.
echo Next steps:
echo 1. Make sure Ollama is installed and running
echo 2. Run: ollama pull llama2
echo 3. Edit .env with your directories
echo 4. Run: python main.py test
echo 5. Run: python main.py start
echo.
echo For detailed instructions, see QUICKSTART.md
echo.
pause
