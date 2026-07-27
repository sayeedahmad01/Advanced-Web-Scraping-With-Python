"""
Simple breadth-first internal-link web crawler.

Usage:
    python crawler.py

Crawls up to MAX_PAGES pages starting from START_URL, staying within the
same domain, and saves the results to crawled_pages.json.
"""

import json
import time
import urllib.robotparser
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

START_URL = "https://www.microsoft.com/en-us/about"
MAX_PAGES = 300
REQUEST_DELAY = 1.0          # seconds between requests (be polite)
TIMEOUT = 10                 # seconds
USER_AGENT = "Mozilla/5.0 (compatible; SimpleCrawler/1.0; +https://example.com/bot)"

HEADERS = {"User-Agent": USER_AGENT}


def get_domain(url):
    return urlparse(url).netloc


def load_robots(start_url):
    """Load robots.txt for the target domain so we don't crawl disallowed paths."""
    parsed = urlparse(start_url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = urllib.robotparser.RobotFileParser()
    try:
        rp.set_url(robots_url)
        rp.read()
    except Exception:
        rp = None  # if robots.txt can't be read, fall back to no restrictions
    return rp


def fetch_page(url):
    """Fetch a page and return its HTML text, or None on failure."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
        content_type = resp.headers.get("Content-Type", "")
        if "text/html" not in content_type:
            return None
        return resp.text
    except requests.RequestException as e:
        print(f"  [error] {url} -> {e}")
        return None


def extract_internal_links(html, base_url, domain):
    """Parse HTML and return a list of absolute, same-domain, deduplicated links."""
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    links = set()

    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].strip()

        # skip empty, anchors, mailto/tel, and javascript links
        if not href or href.startswith("#") or href.startswith(("mailto:", "tel:", "javascript:")):
            continue

        absolute_url = urljoin(base_url, href)
        parsed = urlparse(absolute_url)

        # normalize: strip fragment, keep query if you want it (often better to drop for crawling)
        clean_url = parsed._replace(fragment="").geturl()

        if get_domain(clean_url) == domain:
            links.add(clean_url)

    return list(links)


def crawl(start_url, max_pages=MAX_PAGES):
    domain = get_domain(start_url)
    rp = load_robots(start_url)

    visited = set()
    queue = [start_url]
    pages_data = []

    while queue and len(visited) < max_pages:
        url = queue.pop(0)
        if url in visited:
            continue

        # respect robots.txt if it loaded successfully
        if rp is not None:
            try:
                if not rp.can_fetch(USER_AGENT, url):
                    print(f"  [skip - robots.txt] {url}")
                    visited.add(url)
                    continue
            except Exception:
                pass

        visited.add(url)
        print(f"[{len(visited)}/{max_pages}] Fetching: {url}")

        html = fetch_page(url)
        if html is None:
            continue

        title_tag = BeautifulSoup(html, "html.parser").find("title")
        title = title_tag.get_text(strip=True) if title_tag else ""

        pages_data.append({"url": url, "title": title})

        links = extract_internal_links(html, url, domain)
        for link in links:
            if link not in visited:
                queue.append(link)

        time.sleep(REQUEST_DELAY)  # be polite, avoid hammering the server

    return pages_data


if __name__ == "__main__":
    results = crawl(START_URL, MAX_PAGES)

    with open("crawled_pages.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nDone. Crawled {len(results)} pages. Saved to crawled_pages.json")