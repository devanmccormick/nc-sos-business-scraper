"""NC Secretary of State business search scraper and PDF downloader."""
import json
import logging
import os
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from config import (
    REQUEST_DELAY_SECONDS,
    SEARCH_BY_TITLE_URL,
    USER_AGENT,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class NCSOSScraper:
    """Scrape NC SOS business search and download related PDFs."""

    def __init__(self, output_dir: str = "downloads", delay: float = None):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        self.output_dir = Path(output_dir)
        self.delay = delay if delay is not None else REQUEST_DELAY_SECONDS

    def _get(self, url: str, params: dict = None, data: dict = None) -> requests.Response:
        time.sleep(self.delay)
        if data:
            return self.session.post(url, data=data, timeout=30)
        return self.session.get(url, params=params, timeout=30)

    def search_by_name(self, business_name: str) -> list[dict]:
        """Search businesses by name; return list of entity dicts (name, sosid, link, etc.)."""
        results = []
        try:
            resp = self._get(SEARCH_BY_TITLE_URL, params={"name": business_name})
            resp.raise_for_status()
        except requests.RequestException as e:
            logger.error("Search request failed: %s", e)
            return results

        soup = BeautifulSoup(resp.text, "html.parser")
        tables = soup.find_all("table")
        for table in tables:
            rows = table.find_all("tr")
            for row in rows[1:]:
                cells = row.find_all("td")
                if len(cells) < 2:
                    continue
                links = row.find_all("a", href=True)
                detail_url = None
                for a in links:
                    href = a.get("href", "")
                    if "detail" in href.lower() or "id=" in href or "/search/" in href:
                        detail_url = urljoin(resp.url, href)
                        break
                name_cell = cells[0].get_text(strip=True) if cells else ""
                id_cell = cells[1].get_text(strip=True) if len(cells) > 1 else ""
                sosid = re.sub(r"[^0-9]", "", id_cell) or None
                results.append({
                    "name": name_cell,
                    "sosid": sosid,
                    "detail_url": detail_url,
                })
        return results

    def find_pdf_links(self, page_url: str) -> list[dict]:
        """From a detail/list page, find all PDF links; return list of {url, text}."""
        pdfs = []
        try:
            resp = self._get(page_url)
            resp.raise_for_status()
        except requests.RequestException as e:
            logger.error("Page request failed %s: %s", page_url, e)
            return pdfs

        soup = BeautifulSoup(resp.text, "html.parser")
        for a in soup.find_all("a", href=True):
            href = a.get("href", "").strip()
            if href.lower().endswith(".pdf") or "pdf" in href.lower():
                full_url = urljoin(resp.url, href)
                text = a.get_text(strip=True) or os.path.basename(urlparse(full_url).path)
                pdfs.append({"url": full_url, "text": text})
        return pdfs

    def download_pdf(self, url: str, save_path: Path) -> bool:
        """Download a single PDF to save_path. Returns True on success."""
        try:
            resp = self.session.get(url, timeout=30)
            resp.raise_for_status()
            save_path.parent.mkdir(parents=True, exist_ok=True)
            save_path.write_bytes(resp.content)
            logger.info("Downloaded: %s -> %s", url, save_path)
            return True
        except requests.RequestException as e:
            logger.error("Download failed %s: %s", url, e)
            return False

    def scrape_and_download(self, business_name: str, max_entities: int = 10) -> list[dict]:
        """Search by name, then for each entity (up to max_entities) find and download PDFs."""
        entities = self.search_by_name(business_name)[:max_entities]
        report = []

        for ent in entities:
            name = ent.get("name", "unknown")
            sosid = ent.get("sosid") or "no-id"
            detail_url = ent.get("detail_url")
            entity_dir = self.output_dir / str(sosid)
            entity_dir.mkdir(parents=True, exist_ok=True)

            downloaded = []
            if detail_url:
                pdfs = self.find_pdf_links(detail_url)
                for i, pdf in enumerate(pdfs):
                    url = pdf["url"]
                    ext = ".pdf" if not url.lower().endswith(".pdf") else ""
                    safe_name = re.sub(r'[^\w\-.]', '_', pdf.get("text", "doc")[:80])
                    path = entity_dir / f"{safe_name}{ext}"
                    if self.download_pdf(url, path):
                        downloaded.append(str(path))
            report.append({
                "name": name,
                "sosid": sosid,
                "detail_url": detail_url,
                "downloaded": downloaded,
            })
        return report


def main():
    """Example: search and download for a given business name."""
    import argparse
    parser = argparse.ArgumentParser(description="NC SOS business search and PDF download")
    parser.add_argument("name", nargs="?", default="", help="Business name to search")
    parser.add_argument("-o", "--output", default="downloads", help="Output directory")
    parser.add_argument("-n", "--max", type=int, default=5, help="Max entities to process")
    args = parser.parse_args()
    name = args.name.strip() or os.environ.get("NC_SOS_SEARCH_NAME", "LLC")
    scraper = NCSOSScraper(output_dir=args.output)
    report = scraper.scrape_and_download(name, max_entities=args.max)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
