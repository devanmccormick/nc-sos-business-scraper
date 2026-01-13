# NC Secretary of State Business Scraper

Python script to scrape the North Carolina Secretary of State business search site and download relevant PDF documents for given business names.

## Features

- Search businesses by name via NC SOS search
- Parse search results (entity name, SOSID, detail links)
- Discover and download PDF links from entity detail pages
- Save PDFs under `downloads/<sosid>/` with readable filenames
- Optional PDF validation and metadata extraction (PyPDF2)
- Configurable output directory, delay, and User-Agent via env or CLI

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Search by business name and download PDFs (default: up to 5 entities):

```bash
python scraper.py "Business Name LLC"
```

Options:

- `-o`, `--output` — Output directory (default: `downloads`)
- `-n`, `--max` — Max entities to process (default: 5)

Environment:

- `NC_SOS_OUTPUT_DIR` — Output directory
- `NC_SOS_DELAY` — Delay in seconds between requests (default: 2.0)
- `NC_SOS_SEARCH_NAME` — Default search term if none given on CLI

## Project layout

- `config.py` — URLs, output dir, delay, User-Agent
- `scraper.py` — Search, PDF discovery, download logic; CLI entrypoint
- `pdf_utils.py` — PDF validation and metadata (PyPDF2)

## Requirements

- Python 3.10+
- requests, beautifulsoup4, PyPDF2 (see `requirements.txt`)

## License

Proprietary — Private. All rights reserved.
