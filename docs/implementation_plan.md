# Ratio Charger Screenshot Data Extractor

## Overview

Build a Python script that extracts EV charging session data from screenshots of the Ratio Charger mobile app and outputs the data to a CSV file.

## Input

- **Source**: Directory containing PNG/JPG screenshots from the Ratio Charger app
- **Format**: Mobile screenshots (typically 750x1624 or similar iOS resolution)
- **Content**: Each screenshot contains multiple charging session cards arranged vertically

## Screenshot Structure

Each charging session card contains these fields:

| Field | Label | Example Value | Notes |
|-------|-------|---------------|-------|
| Date | `DATE` | `JAN 14, 2025` | Month abbreviated, day, 4-digit year |
| License | `LICENSE` | `ABC123` or `-` | License plate or dash if empty |
| Time | `TIME` | `23:00-07:40` | Start-end time in 24h format |
| Duration | `DURATION` | `8h 40m` | Hours and minutes |
| Energy | (right side) | `8,4 kWh` | European decimal format (comma) |

### Visual Layout
- Cards are blue rounded rectangles on a dark blue background
- Labels (DATE, LICENSE, TIME, DURATION) are in light blue uppercase text
- Values are in white text below labels
- kWh value is displayed prominently on the right side of each card

## Output

### CSV File Structure

```csv
date,license,start_time,end_time,duration_hours,duration_minutes,kwh,source_file
2025-01-14,ABC123,23:00,07:40,8,40,8.4,IMG_2479.PNG
2025-01-14,,03:00,07:39,4,39,8.0,IMG_2479.PNG
```

### Column Definitions

| Column | Type | Format | Description |
|--------|------|--------|-------------|
| `date` | string | `YYYY-MM-DD` | ISO date format |
| `license` | string | text or empty | License plate, empty string if "-" |
| `start_time` | string | `HH:MM` | 24-hour format |
| `end_time` | string | `HH:MM` | 24-hour format |
| `duration_hours` | integer | | Hours component |
| `duration_minutes` | integer | | Minutes component |
| `kwh` | float | | Energy in kWh (convert comma to period) |
| `source_file` | string | | Original filename for traceability |

## Technical Requirements

### Dependencies
- `pytesseract` - OCR engine
- `Pillow` (PIL) - Image processing
- `tesseract-ocr` - System package

### Processing Steps

1. **Image Loading**: Read all PNG/JPG files from input directory
2. **Preprocessing**:
   - Convert to grayscale
   - Increase contrast to improve OCR on blue/white text
   - Consider inverting colors if OCR struggles with light text on dark background
3. **OCR Extraction**: Run Tesseract on each image
4. **Text Parsing**: Use regex patterns to extract structured data from OCR text
5. **Data Validation**: Validate dates, times, and numeric values
6. **Deduplication**: Remove duplicate entries (same date + time + kwh)
7. **CSV Output**: Write to CSV with headers, sorted by date descending

### Regex Patterns

```python
# Date: "JAN 14, 2025" or "OCT 08, 2024"
date_pattern = r'([A-Z]{3})\s+(\d{1,2}),?\s+(\d{4})'

# Time range: "23:00-07:40"
time_pattern = r'(\d{2}:\d{2})-(\d{2}:\d{2})'

# Duration: "8h 40m" or "90h 7m"
duration_pattern = r'(\d+)h\s*(\d+)m'

# kWh: "8,4 kWh" or "12,1 kWh"
kwh_pattern = r'(\d+)[,.](\d+)\s*kWh'

# License: alphanumeric or dash
license_pattern = r'LICENSE\s*\n?\s*([A-Z0-9]+|-)'
```

### Card Detection Strategy

Since cards are arranged vertically, parse the OCR text sequentially and group fields by their vertical position. Look for the pattern:
1. DATE label followed by date value
2. LICENSE label followed by license value
3. TIME label followed by time range
4. DURATION label followed by duration value
5. kWh value (standalone number with kWh suffix)

## Error Handling

- **OCR Failures**: Log warnings for unreadable text, continue processing
- **Missing Fields**: Allow partial records but log which fields are missing
- **Invalid Values**: Skip records with unparseable dates/times, log errors
- **Duplicates**: Silently skip exact duplicates based on date + start_time + kwh

## CLI Interface

```bash
python ratio_extractor.py <input_directory> [output_file.csv]
```

- `input_directory`: Required. Path to folder with screenshots
- `output_file.csv`: Optional. Defaults to `charging_sessions.csv`

### Example Usage

```bash
python ratio_extractor.py ./screenshots ./output/charging_data.csv
```

## Output Summary

After processing, print:
- Total images processed
- Total records extracted
- Duplicates removed
- Records with warnings/errors
- Output file path

## Testing

Test with the provided 8 sample screenshots. Expected records:
- ~40 charging sessions total (5 per screenshot)
- Date range: Sep 2024 - Jan 2025
- Mix of sessions with license plate (ABC123) and without (-)