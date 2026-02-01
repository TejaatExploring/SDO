# Semantic Desktop Organizer (SDO)

**Privacy-First Local File Organization using Generative AI**

SDO automatically organizes your files by understanding their content using local AI models. Everything runs on your machine - no cloud, no data leaves your computer.

## Features

✅ **100% Local Processing** - All AI processing happens on your machine  
✅ **Privacy First** - No cloud APIs, your data stays private  
✅ **Semantic Understanding** - Uses LLMs to understand document content  
✅ **Intelligent Organization** - Automatically categorizes and organizes files  
✅ **Explainable AI** - Every decision is logged with human-readable explanations  
✅ **Learning System** - Adapts to your corrections over time  
✅ **Safe Operations** - Never deletes files, handles conflicts gracefully  

## System Requirements

- Python 3.8 or higher
- [Ollama](https://ollama.ai/) installed and running locally
- 4GB+ RAM (for embedding models)
- Windows, macOS, or Linux

## Supported File Types

- PDF (.pdf)
- Word Documents (.docx)
- Plain Text (.txt)

## Installation

### 1. Install Ollama

Download and install Ollama from [https://ollama.ai/](https://ollama.ai/)

After installation, pull a model (e.g., llama2):
```bash
ollama pull llama2
```

### 2. Clone the Repository

```bash
git clone <repository-url>
cd SDO
```

### 3. Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure SDO

Copy the example configuration:
```bash
copy .env.example .env
```

Edit `.env` to configure your directories:
```ini
WATCH_DIRECTORY=C:\Users\YourUsername\Downloads
OUTPUT_BASE_DIRECTORY=C:\Users\YourUsername\Documents\Organized
OLLAMA_MODEL=llama2
```

## Quick Start

### Test Your Setup

Before running SDO, test that everything is configured correctly:

```bash
python main.py test
```

This will verify:
- Directories are accessible
- Ollama is running and reachable
- Embedding model loads correctly
- All dependencies are installed

### Start Organizing

Start SDO to watch your directory and automatically organize new files:

```bash
python main.py start
```

To process existing files when starting:

```bash
python main.py start --process-existing
```

### Process Specific Files

Process a single file:

```bash
python main.py process path/to/document.pdf
```

Process all files in a directory:

```bash
python main.py process path/to/directory
```

### View Statistics

See how many files have been organized:

```bash
python main.py stats
```

### Generate Report

Get a comprehensive report:

```bash
python main.py report

# Or save to file
python main.py report --output report.txt
```

### Dry Run Mode

Test without actually moving files:

```bash
python main.py start --dry-run
python main.py process document.pdf --dry-run
```

## How It Works

SDO processes files through a sophisticated pipeline:

1. **File Detection** - Monitors your watch directory for new/modified files
2. **Content Extraction** - Reads text from PDF, DOCX, or TXT files
3. **Semantic Analysis** - Uses local LLM to understand document type, entities, and context
4. **Embedding Generation** - Creates vector embeddings for similarity search
5. **Knowledge Lookup** - Checks for similar previously-processed documents
6. **Decision Making** - Determines organization strategy based on confidence:
   - **High confidence (≥85%)** → Auto-organize
   - **Medium confidence (60-85%)** → Request user confirmation
   - **Low confidence (<60%)** → Place in review folder
7. **Safe Execution** - Moves files with conflict handling (never overwrites)
8. **Learning** - Stores results and learns from user corrections

## Directory Structure

After running SDO, your output directory will contain:

```
Organized/
├── auto_organized/
│   ├── Finance/
│   │   ├── Tax/
│   │   │   └── 2024/
│   │   └── Invoices/
│   ├── Personal/
│   │   └── Letters/
│   └── Work/
│       └── Reports/
├── needs_review/          # Medium confidence files
└── low_confidence/         # Low confidence files
```

## Configuration Options

Edit `.env` to customize behavior:

| Setting | Default | Description |
|---------|---------|-------------|
| `WATCH_DIRECTORY` | Downloads | Directory to monitor |
| `OUTPUT_BASE_DIRECTORY` | Documents/Organized | Where to organize files |
| `OLLAMA_MODEL` | llama2 | LLM model for semantic analysis |
| `OLLAMA_HOST` | http://localhost:11434 | Ollama server URL |
| `EMBEDDING_MODEL` | all-MiniLM-L6-v2 | Sentence transformer model |
| `MAX_TEXT_LENGTH` | 1000 | Characters to extract from documents |
| `CONFIDENCE_THRESHOLD_AUTO` | 0.85 | Auto-organize threshold |
| `CONFIDENCE_THRESHOLD_REVIEW` | 0.60 | Review threshold |
| `CHECK_INTERVAL_SECONDS` | 5 | File monitoring interval |

## Explainability & Logs

All decisions are logged in human-readable format:

```
logs/
├── decisions.log          # Human-readable processing log
├── decisions.json         # Structured JSON log
└── feedback.json          # User corrections for learning
```

View a processing decision:
```
================================================================================
TIMESTAMP: 2026-02-01 10:30:45
FILE: invoice_2024.pdf
PATH: C:\Users\...\invoice_2024.pdf

TEXT PREVIEW:
  Invoice #12345
  Date: January 15, 2024
  Amount: $1,234.56...

SEMANTIC ANALYSIS:
  Document Type: invoice
  Entities: ['Invoice #12345', '2024']
  Time Reference: 2024-01-15
  Importance: high
  Recurrence: one-time
  Confidence: 0.92
  Suggested Category: Finance/Tax/2024
  Reasoning: Clear invoice with date reference and financial content

DECISION:
  Type: auto_organize
  Category: Finance/Tax/2024
  Confidence: 0.92
  Reasoning: High confidence (0.92) - automatic organization

ACTION:
  Status: SUCCESS
  Destination: C:\...\Organized\auto_organized\Finance\Tax\2024\invoice_2024.pdf
================================================================================
```

## Learning from Feedback

SDO learns from your corrections:

1. **Manual Moves** - If you move a file back or to a different location, SDO detects this as feedback
2. **Pattern Learning** - After 2+ similar corrections, SDO learns the pattern
3. **Confidence Adjustment** - Frequently corrected categories get lower confidence
4. **Future Improvement** - Learned patterns are applied to future documents

View learned patterns:
```bash
python main.py stats
```

## Troubleshooting

### Ollama Connection Error

Make sure Ollama is running:
```bash
ollama serve
```

Test connection:
```bash
ollama list
```

### Import Errors

Reinstall dependencies:
```bash
pip install --upgrade -r requirements.txt
```

### PDF Reading Issues

Some PDFs may have poor text extraction. This is a limitation of the PDF format, not SDO.

### Performance

First run will be slower as models download. Subsequent runs are faster as models are cached.

## Architecture

SDO consists of 10 modular components:

1. **File Watcher** - Monitors directories for changes
2. **Content Reader** - Extracts text from documents
3. **Semantic Profiler** - LLM-based document understanding
4. **Embedding Generator** - Creates vector embeddings
5. **Knowledge Memory** - FAISS vector database for similarity search
6. **Decision Engine** - Confidence-based decision making
7. **Action Executor** - Safe file operations
8. **Explainability Logger** - Human-readable audit trail
9. **Feedback Handler** - Learning from user corrections
10. **Orchestrator** - Coordinates all modules

## Privacy & Security

- ✅ All processing is local
- ✅ No network calls (except to localhost Ollama)
- ✅ No telemetry or analytics
- ✅ File contents never logged in plaintext
- ✅ All data stays on your machine

## Performance Notes

- **First-time setup**: Models download automatically (~500MB)
- **Cold start**: 10-20 seconds for model loading
- **Per-file processing**: 2-5 seconds depending on document size
- **Memory usage**: ~2GB with default models

## Limitations

- Only supports PDF, DOCX, and TXT files
- Text extraction quality depends on source format
- Requires Ollama running locally
- LLM accuracy varies by model and document complexity

## Advanced Usage

### Custom Models

Use different Ollama models by editing `.env`:
```ini
OLLAMA_MODEL=mistral
# or
OLLAMA_MODEL=llama3
```

### Custom Categories

The system learns categories from the LLM's output. To influence categorization, you can:
1. Manually move files to desired categories
2. SDO will learn your preferences over time

### Batch Processing

Process multiple directories:
```bash
for dir in folder1 folder2 folder3; do
    python main.py process "$dir"
done
```

## Development

Project structure:
```
SDO/
├── sdo/                    # Main package
│   ├── __init__.py
│   ├── config.py           # Configuration management
│   ├── content_reader.py   # File content extraction
│   ├── semantic_profiler.py # LLM-based analysis
│   ├── embedding_generator.py # Vector embeddings
│   ├── knowledge_memory.py # FAISS vector store
│   ├── decision_engine.py  # Decision logic
│   ├── action_executor.py  # File operations
│   ├── explainability_logger.py # Audit logging
│   ├── feedback_handler.py # Learning system
│   ├── file_watcher.py     # Directory monitoring
│   ├── orchestrator.py     # Main coordinator
│   └── cli.py              # Command-line interface
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── .env.example            # Configuration template
└── README.md               # This file
```

## Contributing

Contributions welcome! Please ensure:
- All tests pass
- Code follows existing style
- Documentation is updated
- Privacy requirements are maintained

## License

[Add your license here]

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review logs for troubleshooting

## Acknowledgments

Built with:
- [Ollama](https://ollama.ai/) - Local LLM runtime
- [Sentence Transformers](https://www.sbert.net/) - Embeddings
- [FAISS](https://github.com/facebookresearch/faiss) - Vector search
- [Watchdog](https://github.com/gorakhargosh/watchdog) - File monitoring

---

**Remember: SDO never deletes files. All operations are safe and reversible.**
