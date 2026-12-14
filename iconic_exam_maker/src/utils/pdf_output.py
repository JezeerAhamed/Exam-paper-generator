"""Publish a PDF only after all pages have been encoded."""
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def check_images(questions):
    for position, item in enumerate(questions, 1):
        path = item.get("img_path") if isinstance(item, dict) else item
        if not path or not Path(path).is_file():
            raise FileNotFoundError(f"Missing image at position {position}. Restore or remove the question.")


def save_pages(pages, output):
    with NamedTemporaryFile(dir=Path(output).parent, suffix=".pdf", delete=False) as f:
        temporary = Path(f.name)
    try:
        pages[0].save(temporary, "PDF", resolution=300.0, save_all=True, append_images=pages[1:])
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)
