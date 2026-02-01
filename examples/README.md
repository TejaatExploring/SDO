# Example Test Files for SDO

This directory contains sample documents to test the Semantic Desktop Organizer.

## Files Included

1. **sample_invoice.txt** - A business invoice
   - Expected category: Finance/Invoices or similar
   - Document type: invoice
   - Should have high confidence

2. **sample_meeting_notes.txt** - Corporate meeting notes
   - Expected category: Work/Meetings or Business/Meetings
   - Document type: meeting notes
   - Should have high confidence

3. **sample_research_abstract.txt** - Academic research paper abstract
   - Expected category: Research/Healthcare or Academic
   - Document type: research/article
   - Should have high confidence

4. **sample_personal_letter.txt** - Personal correspondence
   - Expected category: Personal/Letters
   - Document type: personal_letter
   - Should have high confidence

## How to Test

### Test Individual File

```bash
python main.py process examples/sample_invoice.txt --dry-run
```

This will show you what SDO would do without actually moving the file.

### Test All Examples

```bash
python main.py process examples/ --dry-run
```

### View Results

Check the logs:
```bash
# Windows
type logs\decisions.log

# macOS/Linux
cat logs/decisions.log
```

Or view statistics:
```bash
python main.py stats
```

## What to Look For

After processing, check:

1. **Confidence Scores** - Should generally be > 0.7 for these clear examples
2. **Categories** - Should make semantic sense
3. **Reasoning** - Read the explanations in logs/decisions.log
4. **Consistency** - Similar documents should go to similar categories

## Creating Your Own Test Files

To test with your own documents:

1. Create a test folder
2. Add some sample files (PDF, DOCX, or TXT)
3. Run: `python main.py process path/to/test/folder --dry-run`
4. Review the logs to see how SDO would organize them

## Tips

- Start with dry-run mode to see decisions without moving files
- Check logs/decisions.log for detailed explanations
- The system improves with more examples
- Manually correcting misclassifications helps the system learn
