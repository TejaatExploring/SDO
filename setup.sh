#!/bin/bash

echo "================================"
echo "SDO Setup Script"
echo "================================"
echo

echo "[1/5] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi
python3 --version

echo
echo "[2/5] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi

echo
echo "[3/5] Activating virtual environment..."
source venv/bin/activate

echo
echo "[4/5] Installing dependencies..."
echo "This may take a few minutes..."
pip install --upgrade pip
pip install -r requirements.txt

echo
echo "[5/5] Setting up configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "Created .env file. Please edit it with your directories."
    echo
    echo "Opening .env in default editor..."
    sleep 2
    ${EDITOR:-nano} .env
else
    echo ".env file already exists."
fi

echo
echo "================================"
echo "Setup Complete!"
echo "================================"
echo
echo "Next steps:"
echo "1. Make sure Ollama is installed and running"
echo "2. Run: ollama pull llama2"
echo "3. Edit .env with your directories"
echo "4. Run: python main.py test"
echo "5. Run: python main.py start"
echo
echo "For detailed instructions, see QUICKSTART.md"
echo
