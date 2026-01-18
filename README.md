# Ratio Charger Screenshot Data Extractor

A Python CLI tool to extract EV charging session data from Ratio Charger app screenshots using OCR.

## Features

- Card detection using OpenCV contour analysis
- OCR extraction using Tesseract
- Regex parsing for dates, times, durations, kWh, and license plates
- Automatic deduplication of overlapping screenshots
- Parallel processing with configurable workers
- Multiple output formats: CSV, Markdown (LLM-friendly), JSON

## Requirements

- Python 3.10+
- tesseract-ocr system package

## Installation

```bash
# Install system dependency (Ubuntu/Debian)
sudo apt-get install tesseract-ocr

# Clone and set up Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
# Basic usage (CSV output)
python ratio_extractor.py ./screenshots ./charging_sessions.csv

# Markdown output (recommended for LLM analysis)
python ratio_extractor.py ./screenshots ./charging_sessions.md

# JSON output
python ratio_extractor.py ./screenshots ./charging_sessions.json

# Override format detection
python ratio_extractor.py ./screenshots ./output.txt --format markdown

# Limit parallel workers (leave 2 cores free)
python ratio_extractor.py ./screenshots ./output.md -j 14
```

### CLI Arguments

| Argument | Description |
|----------|-------------|
| `input_dir` | Directory containing screenshot images |
| `output_file` | Output file path (format auto-detected from extension) |
| `-f, --format` | Output format: `csv`, `markdown`, `json` (default: auto-detect) |
| `-v, --verbose` | Enable verbose/debug output |
| `-j, --jobs` | Number of parallel workers (default: CPU count) |

## Output Formats

### Markdown (recommended for LLMs)

Includes summary statistics and a clean table format:

```markdown
## Charging Summary
- Period: 2024-09-15 to 2025-01-14
- Sessions: 42
- Total: 287.4 kWh
- Average: 6.8 kWh/session

## Sessions
| Date | Start | End | Duration | kWh |
|------|-------|-----|----------|-----|
| 2025-01-14 | 23:00 | 07:40 | 8h 40m | 8.4 |
```

### JSON

Structured format with summary and pre-computed duration:

```json
{
  "summary": { "count": 42, "total_kwh": 287.4, ... },
  "sessions": [
    { "date": "2025-01-14", "duration_minutes": 520, "kwh": 8.4, ... }
  ]
}
```

### CSV

Traditional tabular format with all fields including source file for traceability.

## Architecture

```
ratio_extractor/
├── __init__.py         # Package init
├── cli.py              # CLI entry point with parallel processing
├── preprocessor.py     # Image loading and preprocessing
├── card_detector.py    # Card boundary detection
├── ocr.py              # Tesseract OCR wrapper
├── parser.py           # Regex parsing for fields
├── models.py           # ChargingSession dataclass
└── exporter.py         # Multi-format export (CSV, Markdown, JSON)
```

## Running Tests

```bash
source .venv/bin/activate
python3 -m pytest tests/ -v
```

## License

MIT
