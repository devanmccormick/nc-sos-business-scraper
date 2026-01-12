"""PDF handling utilities: validation and metadata extraction."""
import logging
from pathlib import Path

try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None

logger = logging.getLogger(__name__)


def validate_pdf(path: Path) -> bool:
    """Return True if path is a valid PDF."""
    if not PdfReader:
        logger.warning("PyPDF2 not installed; skipping validation")
        return True
    try:
        with open(path, "rb") as f:
            reader = PdfReader(f)
            _ = len(reader.pages)
        return True
    except Exception as e:
        logger.debug("Invalid PDF %s: %s", path, e)
        return False


def get_pdf_metadata(path: Path) -> dict:
    """Extract title, page count, and creator from PDF if available."""
    if not PdfReader:
        return {}
    try:
        with open(path, "rb") as f:
            reader = PdfReader(f)
            meta = reader.metadata or {}
            return {
                "pages": len(reader.pages),
                "title": (meta.get("/Title") or "").strip() or None,
                "creator": (meta.get("/Creator") or "").strip() or None,
            }
    except Exception as e:
        logger.debug("Metadata read failed %s: %s", path, e)
        return {}
