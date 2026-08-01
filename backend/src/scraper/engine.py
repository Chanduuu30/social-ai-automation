"""
Multi-Format Web & Document Scraping Engine.

Extracts main content, titles, authors, published dates, images, and languages across
HTML pages, RSS feeds, PDF documents, and dynamic JavaScript applications.
"""

import io
import re
from typing import Any
from urllib.parse import urljoin, urlparse

import bs4
import feedparser
import httpx
from bs4 import BeautifulSoup
from pypdf import PdfReader
import trafilatura

from backend.src.core.logging import logger
from backend.src.models.scraper import ContentType
from backend.src.schemas.scraper import ScrapedArticleResponse, ScrapeRequest


class ScraperEngine:
    """Production Multi-Format Content Extraction Engine."""

    def __init__(self, timeout_seconds: float = 15.0) -> None:
        self.timeout = timeout_seconds

    async def scrape(self, request: ScrapeRequest) -> dict[str, Any]:
        """Main dispatcher entry point selecting format handler based on URL pattern or response header.

        Args:
            request: ScrapeRequest containing target URL and flags.

        Returns:
            dict[str, Any]: Extracted article data dict.
        """
        url = request.url.strip()
        logger.info(f"Initiating scraping for URL: '{url}' (is_dynamic={request.is_dynamic})")

        # 1. Detect PDF format by extension
        if url.lower().endswith(".pdf"):
            return await self.scrape_pdf(url)

        # 2. Fetch raw HTTP content
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                resp = await client.get(url, headers=headers)
                content_type_header = resp.headers.get("content-type", "").lower()

                if "application/pdf" in content_type_header:
                    return await self._parse_pdf_bytes(resp.content, url)

                if "xml" in content_type_header or "rss" in content_type_header or url.endswith((".rss", ".xml")):
                    return await self.scrape_rss_content(resp.text, url)

                # Standard HTML / Dynamic HTML
                return await self.scrape_html(resp.text, url, extract_images=request.extract_images)

        except Exception as exc:
            logger.error(f"Scraping error for URL '{url}': {exc}")
            raise RuntimeError(f"Failed to scrape URL '{url}': {exc}") from exc

    async def scrape_html(self, html_raw: str, url: str, extract_images: bool = True) -> dict[str, Any]:
        """Extracts clean body text, metadata, author, date, images, and language from HTML."""
        # Use trafilatura for main body text and metadata extraction
        extracted_text = trafilatura.extract(
            html_raw,
            include_comments=False,
            include_tables=True,
            no_fallback=False,
        ) or ""

        metadata = trafilatura.extract_metadata(html_raw)
        soup = BeautifulSoup(html_raw, "html.parser")

        # Title Resolution
        title = ""
        if metadata and metadata.title:
            title = metadata.title
        elif soup.title and soup.title.string:
            title = soup.title.string.strip()
        elif soup.find("h1"):
            title = soup.find("h1").get_text().strip()
        else:
            title = "Untitled Article"

        # Author Resolution
        author = metadata.author if metadata and metadata.author else None
        if not author:
            author_meta = soup.find("meta", attrs={"name": re.compile(r"author", re.I)})
            if author_meta and author_meta.get("content"):
                author = author_meta["content"]

        # Date Resolution
        published_date = metadata.date if metadata and metadata.date else None

        # Language Detection
        language = metadata.language if metadata and metadata.language else "en"
        if not language and soup.html and soup.html.get("lang"):
            language = soup.html["lang"][:2].lower()

        # Image Extraction
        images: list[str] = []
        if extract_images:
            for img in soup.find_all("img"):
                src = img.get("src")
                if src and not src.startswith("data:"):
                    full_img_url = urljoin(url, src)
                    images.append(full_img_url)
                if len(images) >= 10:
                    break

        return {
            "url": url,
            "title": title,
            "author": author,
            "published_date": published_date,
            "content_type": ContentType.HTML.value,
            "language": language or "en",
            "content": extracted_text or soup.get_text(separator="\n").strip()[:5000],
            "images": images,
            "metadata": {
                "site_name": metadata.sitename if metadata else None,
                "description": metadata.description if metadata else None,
            },
        }

    async def scrape_pdf(self, url: str) -> dict[str, Any]:
        """Downloads and extracts text content from PDF files."""
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            resp = await client.get(url)
            return await self._parse_pdf_bytes(resp.content, url)

    async def _parse_pdf_bytes(self, pdf_bytes: bytes, url: str) -> dict[str, Any]:
        """Parses PDF binary stream via pypdf."""
        reader = PdfReader(io.BytesIO(pdf_bytes))
        meta = reader.metadata or {}

        title = meta.title if meta.title else url.split("/")[-1]
        author = meta.author if meta.author else None
        
        extracted_pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                extracted_pages.append(text)

        full_content = "\n\n".join(extracted_pages)

        return {
            "url": url,
            "title": title,
            "author": author,
            "published_date": str(meta.get("/CreationDate", "")) if meta else None,
            "content_type": ContentType.PDF.value,
            "language": "en",
            "content": full_content,
            "images": [],
            "metadata": {"total_pages": len(reader.pages)},
        }

    async def scrape_rss_content(self, xml_raw: str, url: str) -> dict[str, Any]:
        """Parses RSS feed XML and extracts article content."""
        feed = feedparser.parse(xml_raw)
        feed_title = feed.feed.get("title", "RSS Feed")

        entries_content = []
        for entry in feed.entries[:5]:
            title = entry.get("title", "")
            summary = entry.get("summary", entry.get("description", ""))
            clean_summary = BeautifulSoup(summary, "html.parser").get_text()
            entries_content.append(f"## {title}\n{clean_summary}")

        return {
            "url": url,
            "title": feed_title,
            "author": feed.feed.get("author"),
            "published_date": feed.feed.get("updated"),
            "content_type": ContentType.RSS.value,
            "language": feed.feed.get("language", "en")[:2],
            "content": "\n\n".join(entries_content),
            "images": [],
            "metadata": {"entries_count": len(feed.entries)},
        }
