import requests
from bs4 import BeautifulSoup
import demjson3
import scraper.config as config
import re

def build_headers():
    return {
        "User-Agent": config.user_agent(),
        "Accept-Language": config.accept_language(),
        "Accept": "text/html,application/xhtml+xml",
        "Connection": "close",
    }

def fetch_html(link):
    config.polite_delay()
    response = requests.get(
        link,
        headers=build_headers(),
        timeout=config.random_timeout()
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "lxml")
    return soup

def scrape_pdp(link):
    config.polite_delay()
    soup = fetch_html(link)
    for script in soup.find_all("script"):
        text = script.get_text()
        if not text:
            continue
        normalized = text.lstrip()
        if not normalized.startswith("window.__myx ="):
            continue
        content = normalized.split("=", 1)[1].strip()
        decoded = demjson3.decode(content)
        data = decoded["pdpData"]
        return data
    return None

def scrape_collections(link, rows, offset):
    config.polite_delay()
    link = f"{link}?rows={rows}&o={offset}"
    soup = fetch_html(link)
    for script in soup.find_all("script"):
        text = script.get_text()
        if not text:
            continue
        normalized = text.lstrip()
        if not normalized.startswith("window.__myx ="):
            continue
        content = normalized.split("=", 1)[1].strip()
        decoded = demjson3.decode(content)
        data = decoded["searchData"]["results"]["products"]
        return data
    return None

def scrape_product_catalog(link):
    config.polite_delay()
    soup = fetch_html(link)
    for script in soup.find_all("script"):
        text = script.get_text()
        if not text:
            continue
        if "window.__myx_navigationData__" not in text:
            continue
        match = re.search(
            r'window\.__myx_navigationData__\s*=\s*(\{.*?\});',
            text,
            re.DOTALL
        )
        if not match:
            continue
        json_text = match.group(1)
        data = demjson3.decode(json_text)
        return data
    return None
