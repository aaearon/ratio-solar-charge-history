"""Command-line interface for the ratio extractor."""

import argparse
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import List, Optional, Tuple

from ratio_extractor.preprocessor import load_image
from ratio_extractor.card_detector import detect_cards, crop_card
from ratio_extractor.ocr import ocr_card
from ratio_extractor.parser import parse_card_text
from ratio_extractor.models import ChargingSession
from ratio_extractor.exporter import deduplicate, export


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)
logger = logging.getLogger(__name__)


def process_image(image_path: Path) -> List[ChargingSession]:
    """Process a single image and extract charging sessions.

    Args:
        image_path: Path to the screenshot

    Returns:
        List of extracted ChargingSession objects
    """
    sessions = []
    filename = image_path.name

    try:
        # Load image
        img = load_image(str(image_path))

        # Detect cards
        boxes = detect_cards(img)

        if not boxes:
            logger.warning(f"No cards detected in {filename}")
            return sessions

        # Process each card
        for i, bbox in enumerate(boxes):
            try:
                # Crop card
                card_img = crop_card(img, bbox)

                # OCR the card
                text = ocr_card(card_img)

                # Parse the text
                session = parse_card_text(text, filename)

                if session:
                    sessions.append(session)
                else:
                    logger.debug(f"Could not parse card {i+1} in {filename}")

            except Exception as e:
                logger.warning(f"Error processing card {i+1} in {filename}: {e}")

    except FileNotFoundError:
        logger.error(f"Image not found: {image_path}")
    except Exception as e:
        logger.error(f"Error processing {filename}: {e}")

    return sessions


def detect_format(output_path: Path) -> str:
    """Detect output format from file extension.

    Args:
        output_path: Path to output file

    Returns:
        Format string ('csv', 'markdown', or 'json')
    """
    ext = output_path.suffix.lower()
    format_map = {
        ".csv": "csv",
        ".md": "markdown",
        ".markdown": "markdown",
        ".json": "json",
    }
    return format_map.get(ext, "csv")


def find_images(input_dir: Path) -> List[Path]:
    """Find all image files in a directory.

    Args:
        input_dir: Directory to search

    Returns:
        List of image file paths
    """
    extensions = {".png", ".jpg", ".jpeg", ".PNG", ".JPG", ".JPEG"}
    images = []

    for ext in extensions:
        images.extend(input_dir.glob(f"*{ext}"))

    return sorted(images)


def main(args: Optional[List[str]] = None) -> int:
    """Main entry point for the CLI.

    Args:
        args: Command-line arguments (uses sys.argv if None)

    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    parser = argparse.ArgumentParser(
        description="Extract EV charging session data from Ratio Charger screenshots"
    )
    parser.add_argument(
        "input_dir",
        type=Path,
        help="Directory containing screenshot images"
    )
    parser.add_argument(
        "output_file",
        type=Path,
        nargs="?",
        default=Path("charging_sessions.csv"),
        help="Output file path (default: charging_sessions.csv). "
             "Format auto-detected from extension: .csv, .md, .json"
    )
    parser.add_argument(
        "-f", "--format",
        choices=["csv", "markdown", "json"],
        default=None,
        help="Output format (default: auto-detect from extension)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    parser.add_argument(
        "-j", "--jobs",
        type=int,
        default=None,
        help="Number of parallel workers (default: CPU count)"
    )

    parsed_args = parser.parse_args(args)

    if parsed_args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    input_dir = parsed_args.input_dir
    output_file = parsed_args.output_file
    output_format = parsed_args.format or detect_format(output_file)
    num_workers = parsed_args.jobs or os.cpu_count() or 1

    # Validate input directory
    if not input_dir.exists():
        logger.error(f"Input directory does not exist: {input_dir}")
        return 1

    if not input_dir.is_dir():
        logger.error(f"Input path is not a directory: {input_dir}")
        return 1

    # Find images
    images = find_images(input_dir)
    if not images:
        logger.error(f"No images found in {input_dir}")
        return 1

    logger.info(f"Found {len(images)} images to process (using {num_workers} workers)")

    # Process all images in parallel
    all_sessions: List[ChargingSession] = []
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        # Submit all tasks
        future_to_path = {
            executor.submit(process_image, path): path
            for path in images
        }

        # Collect results as they complete
        for future in as_completed(future_to_path):
            path = future_to_path[future]
            try:
                sessions = future.result()
                all_sessions.extend(sessions)
                logger.info(f"Processed {path.name}: {len(sessions)} sessions")
            except Exception as e:
                logger.error(f"Failed to process {path.name}: {e}")

    # Deduplicate
    original_count = len(all_sessions)
    unique_sessions = deduplicate(all_sessions)
    duplicates_removed = original_count - len(unique_sessions)

    # Export
    export(unique_sessions, str(output_file), output_format)

    # Summary
    logger.info("=" * 50)
    logger.info("Processing complete!")
    logger.info(f"  Images processed: {len(images)}")
    logger.info(f"  Total records extracted: {original_count}")
    logger.info(f"  Duplicates removed: {duplicates_removed}")
    logger.info(f"  Unique records saved: {len(unique_sessions)}")
    logger.info(f"  Output: {output_file} ({output_format})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
