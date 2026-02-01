# Quick Start Guide for SDO

## Step-by-Step Setup (5 minutes)

### 1. Install Ollama (if not already installed)

**Windows:**
- Download from https://ollama.ai/download/windows
- Run installer
- Open PowerShell and run: `ollama pull llama2`

**macOS:**
```bash
brew install ollama
ollama pull llama2
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama2
```

### 2. Install Python Dependencies

Open a terminal in the SDO directory:

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

This will take a few minutes as it downloads ML models.

### 3. Configure Your Directories

```bash
# Copy example config
copy .env.example .env    # Windows
cp .env.example .env      # macOS/Linux

# Edit .env with your preferred editor
notepad .env              # Windows
nano .env                 # macOS/Linux
```

Update these lines in `.env`:
```ini
WATCH_DIRECTORY=C:\Users\YourUsername\Downloads
OUTPUT_BASE_DIRECTORY=C:\Users\YourUsername\Documents\Organized
```

### 4. Test Your Setup

```bash
python main.py test
```

You should see green checkmarks (✓) for all tests. If you see red X marks:
- Make sure Ollama is running: `ollama serve`
- Check that dependencies installed correctly
- Verify directory paths exist

### 5. Try It Out!

**Option A: Process a test file**

Create a test file:
```bash
echo "Invoice #12345 dated January 15, 2024 for $1,234.56" > test_invoice.txt
python main.py process test_invoice.txt
```

Check the `logs/decisions.log` to see how it was classified!

**Option B: Start watching (dry run)**

Test without moving files:
```bash
python main.py start --dry-run
```

Drop a file in your watch directory and see the log output.

**Option C: Start for real**

```bash
python main.py start
```

Now SDO will automatically organize files that appear in your watch directory!

### 6. Common Commands

```bash
# Start with processing existing files
python main.py start --process-existing

# View statistics
python main.py stats

# Generate full report
python main.py report

# Show configuration
python main.py config

# Stop: Press Ctrl+C
```

## Troubleshooting

**"Ollama connection failed"**
- Run `ollama serve` in another terminal
- Check that http://localhost:11434 is accessible

**"PyPDF2 not installed" or similar**
- Rerun: `pip install -r requirements.txt`
- Make sure virtual environment is activated

**Files not being processed**
- Check file format is supported (.pdf, .docx, .txt)
- Check file isn't temporary (.tmp, .part, etc.)
- Look at `logs/decisions.log` for details

**Low confidence scores**
- This is normal for the first few files
- System improves as it learns from more documents
- You can manually move files to train the system

## What Happens When I Run SDO?

1. SDO watches your specified directory
2. When a new file appears, it:
   - Reads the content
   - Asks the LLM "what type of document is this?"
   - Decides where to put it based on confidence
   - Moves it safely (never overwrites)
   - Logs everything with explanations

3. Files go to different folders based on confidence:
   - **High (≥85%)** → `auto_organized/[Category]/`
   - **Medium (60-85%)** → Will ask you (currently just logs)
   - **Low (<60%)** → `low_confidence/`

4. Everything is logged in `logs/decisions.log`

## Tips for Best Results

1. **Start with a test folder** - Don't point it at critical files initially
2. **Use dry-run mode first** - Test before actually moving files
3. **Check the logs** - `logs/decisions.log` explains every decision
4. **Give feedback** - Move files to correct locations, SDO learns from this
5. **Be patient** - First run downloads models (~500MB), subsequent runs are faster

## Next Steps

- Read the full [README.md](README.md) for detailed information
- Customize thresholds in `.env` to match your preferences
- Set up for different document types or use cases
- Review the architecture to understand how it works

## Need Help?

- Check `logs/decisions.log` for processing details
- Run `python main.py test` to diagnose issues
- Review the troubleshooting section in README.md
- All operations are safe - SDO never deletes files!

---

**Ready to organize!** 🚀
