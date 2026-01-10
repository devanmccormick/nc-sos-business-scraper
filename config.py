"""Configuration for NC SOS business scraper."""
import os

BASE_URL = "https://www.sosnc.gov/online_services/search"
SEARCH_BY_TITLE_URL = "https://www.sosnc.gov/online_services/search/by_title/Business_Registration"

OUTPUT_DIR = os.environ.get("NC_SOS_OUTPUT_DIR", "downloads")
REQUEST_DELAY_SECONDS = float(os.environ.get("NC_SOS_DELAY", "2.0"))
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
