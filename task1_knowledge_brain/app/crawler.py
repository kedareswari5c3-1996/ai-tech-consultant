
import json
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse
import xml.etree.ElementTree as ET

import httpx
from bs4 import BeautifulSoup

SITEMAP_URL = "https://support.brilliantdirectories.com/support/sitemap.xml"
ALLOWED_HOST = "support.brilliantdirectories.com"

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ARTICLES_FILE = DATA_DIR / "articles.json"

HEADERS = {
    "User-Agent": "AITechConsultantKnowledgeBrain/1.0"
}


def get_sitemap_urls() -> list[str]:
    """Get URLs from the Brilliant Directories sitemap."""

    with httpx.Client(timeout=30, follow_redirects=True) as client:
        response = client.get(SITEMAP_URL, headers=HEADERS)
        response.raise_for_status()

    root = ET.fromstring(response.content)
    urls = []

    for element in root.iter():
        if element.tag.endswith("loc") and element.text:
            url = element.text.strip()

            if urlparse(url).hostname == ALLOWED_HOST:
                urls.append(url)

    return list(dict.fromkeys(urls))


def load_saved_articles() -> dict:
    """Load existing articles so crawling can resume."""

    if not ARTICLES_FILE.exists():
        return {}

    with ARTICLES_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return {
        item["url"]: item
        for item in data
        if isinstance(item, dict) and item.get("url")
    }


def is_article_url(url: str) -> bool:
    """Check whether a URL points to an individual support article."""

    parsed = urlparse(url)

    return (
        parsed.hostname == ALLOWED_HOST
        and parsed.path.startswith("/support/solutions/articles/")
    )


def discover_article_urls(client, sitemap_urls, delay=0.5):
    """Find individual article links inside support section pages."""

    article_urls = set()
    discovery_errors = []
    pages_scanned = 0
    max_discovery_pages = 10

    for url in sitemap_urls:

        if is_article_url(url):
            article_urls.add(url)
            continue

        path = urlparse(url).path

        if not path.startswith("/support/solutions/"):
            continue

        if path == "/support/solutions":
            continue

        if pages_scanned >= max_discovery_pages:
            break

        try:
            response = client.get(url)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "lxml")
            pages_scanned += 1

            for link in soup.find_all("a", href=True):
                article_url = urljoin(url, link["href"])

                if is_article_url(article_url):
                    article_urls.add(article_url)

            time.sleep(delay)

        except (httpx.HTTPError, ValueError) as exc:
            discovery_errors.append({
                "url": url,
                "error": str(exc)
            })

    return sorted(article_urls), pages_scanned, discovery_errors


def extract_article(response, url):
    """Extract the useful text from an individual support article."""

    soup = BeautifulSoup(response.text, "lxml")

    for element in soup([
        "script", "style", "nav", "footer",
        "header", "aside", "form"
    ]):
        element.decompose()

    content = (
        soup.select_one("article")
        or soup.select_one(".article-body")
        or soup.select_one(".solution-content")
        or soup.select_one("main")
        or soup.body
        or soup
    )

    title_element = (
        content.find("h1")
        or soup.find("h1")
        or soup.title
    )

    title = (
        title_element.get_text(" ", strip=True)
        if title_element
        else url
    )

    text = content.get_text(" ", strip=True)

    return {
        "url": url,
        "title": title,
        "text": text[:50000],
        "article_type": "support_article"
    }


def crawl_articles(limit: int = 20, delay: float = 0.5) -> dict:
    """Discover and download individual support articles."""

    if limit < 1 or limit > 50:
        raise ValueError("limit must be between 1 and 50")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    sitemap_urls = get_sitemap_urls()
    articles = load_saved_articles()

    downloaded = 0
    errors = []

    with httpx.Client(
        timeout=30,
        follow_redirects=True,
        headers=HEADERS
    ) as client:

        article_urls, pages_scanned, discovery_errors = (
            discover_article_urls(client, sitemap_urls, delay)
        )

        errors.extend(discovery_errors)

        for url in article_urls:

            if downloaded >= limit:
                break

            if url in articles:
                continue

            try:
                response = client.get(url)
                response.raise_for_status()

                article = extract_article(response, url)

                if len(article["text"]) < 100:
                    errors.append({
                        "url": url,
                        "error": "Article content was too short"
                    })
                    continue

                articles[url] = article
                downloaded += 1

                print("Downloaded:", article["title"])

                time.sleep(delay)

            except (httpx.HTTPError, ValueError) as exc:
                errors.append({
                    "url": url,
                    "error": str(exc)
                })

    with ARTICLES_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            list(articles.values()),
            file,
            ensure_ascii=False,
            indent=2
        )

    return {
        "sitemap_urls_found": len(sitemap_urls),
        "section_pages_scanned": pages_scanned,
        "individual_articles_discovered": len(article_urls),
        "articles_downloaded_this_run": downloaded,
        "articles_saved_total": sum(
            1 for item in articles.values()
            if item.get("article_type") == "support_article"
        ),
        "errors": errors[:10]
    }
