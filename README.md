# Ratio Charger Screenshot Data Extractor

A Python CLI tool to extract EV charging session data from Ratio Charger app screenshots using OCR.

## Features

- Card detection using OpenCV contour analysis
- OCR extraction using Tesseract
- Regex parsing for dates, times, durations, kWh, and license plates
- Automatic deduplication of overlapping screenshots
- Parallel processing with configurable workers
- CSV export sorted by date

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
# Basic usage
python ratio_extractor.py ./screenshots ./charging_sessions.csv

# With verbose output
python ratio_extractor.py ./screenshots ./output.csv -v

# Limit parallel workers
python ratio_extractor.py ./screenshots ./output.csv -j 4
```

### CLI Arguments

| Argument | Description |
|----------|-------------|
| `input_dir` | Directory containing screenshot images |
| `output_file` | Output CSV file path (default: charging_sessions.csv) |
| `-v, --verbose` | Enable verbose/debug output |
| `-j, --jobs` | Number of parallel workers (default: CPU count) |

## Output Format

The CSV output contains:

| Column | Description |
|--------|-------------|
| date | ISO date (YYYY-MM-DD) |
| license_plate | Vehicle license plate or empty |
| start_time | Session start time (HH:MM) |
| end_time | Session end time (HH:MM) |
| duration_hours | Duration hours component |
| duration_minutes | Duration minutes component |
| kwh | Energy consumed |
| source_file | Source screenshot filename |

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
└── exporter.py         # CSV export with deduplication
```

## Running Tests

```bash
source .venv/bin/activate
python3 -m pytest tests/ -v
```

## License

MIT
