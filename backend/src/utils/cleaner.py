"""
Content Cleaning Engine Core Implementation.

Filters out HTML tags, CSS declarations, JavaScript blocks, headers, footers,
ads, cookie consent banners, repeat paragraphs, and normalizes whitespace.
"""

import re
from typing import Sequence
from bs4 import BeautifulSoup

from backend.src.core.logging import logger
from backend.src.schemas.cleaner import CleanContentRequest, CleanedContentResponse


class ContentCleanerEngine:
    """Production Content Cleaner Engine."""

    # Phrases commonly indicating cookie notices, newsletter popups, or boilerplate
    BOILERPLATE_PATTERNS = [
        re.compile(r"accept\s+(all\s+)?cookies", re.I),
        re.compile(r"this\s+website\s+uses\s+cookies", re.I),
        re.compile(r"privacy\s+policy", re.I),
        re.compile(r"subscribe\s+to\s+(our\s+)?newsletter", re.I),
        re.compile(r"all\s+rights\s+reserved", re.I),
        re.compile(r"copyright\s+©", re.I),
        re.compile(r"share\s+on\s+(facebook|twitter|linkedin|whatsapp)", re.I),
        re.compile(r"click\s+here\s+to\s+read\s+more", re.I),
    ]

    def clean(self, request: CleanContentRequest) -> CleanedContentResponse:
        """Executes full cleaning pipeline on raw content input.

        Args:
            request: CleanContentRequest with options.

        Returns:
            CleanedContentResponse: Cleaned text DTO.
        """
        raw_text = request.raw_content
        orig_char_count = len(raw_text)

        # 1. Parse HTML structure & remove code/boilerplate elements
        if "<" in raw_text and ">" in raw_text:
            cleaned_text = self._strip_html_boilerplate(raw_text, request.remove_ads, request.remove_cookies)
        else:
            cleaned_text = raw_text

        # 2. Split into paragraphs
        paragraphs = [p.strip() for p in cleaned_text.split("\n") if p.strip()]

        # 3. Filter out boilerplate phrase sentences
        filtered_paragraphs: list[str] = []
        for p in paragraphs:
            if self._is_boilerplate_paragraph(p):
                continue
            filtered_paragraphs.append(p)

        # 4. Deduplicate paragraphs
        removed_count = 0
        if request.dedupe_paragraphs:
            unique_paragraphs, removed_count = self._deduplicate_paragraphs(filtered_paragraphs)
        else:
            unique_paragraphs = filtered_paragraphs

        # 5. Normalize whitespace
        final_text = self._normalize_whitespace("\n\n".join(unique_paragraphs))

        cleaned_char_count = len(final_text)
        word_count = len(final_text.split())

        logger.info(f"Cleaned content: {orig_char_count} chars -> {cleaned_char_count} chars ({word_count} words). Removed {removed_count} duplicate paragraphs.")

        return CleanedContentResponse(
            clean_text=final_text,
            original_character_count=orig_char_count,
            cleaned_character_count=cleaned_char_count,
            word_count=word_count,
            removed_paragraphs_count=removed_count,
        )

    def _strip_html_boilerplate(self, html_raw: str, remove_ads: bool, remove_cookies: bool) -> str:
        """Strips HTML, CSS, JS, headers, footers, and ad/cookie DOM nodes while preserving paragraph flow."""
        soup = BeautifulSoup(html_raw, "html.parser")

        # Strip structural script/style tags
        for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside", "iframe", "form"]):
            tag.decompose()

        # Strip CSS / ID selectors for ads & cookie popups
        if remove_ads or remove_cookies:
            selectors = []
            if remove_ads:
                selectors.extend([
                    "[class*='ad']", "[class*='banner']", "[class*='sponsor']",
                    "[id*='ad']", "[id*='banner']", ".google-auto-placed"
                ])
            if remove_cookies:
                selectors.extend([
                    "[class*='cookie']", "[class*='gdpr']", "[class*='consent']",
                    "[id*='cookie']", "[id*='gdpr']", "[class*='modal']", "[class*='popup']"
                ])
            for selector in selectors:
                try:
                    for node in soup.select(selector):
                        node.decompose()
                except Exception:
                    pass

        # Append newlines after block-level tags before getting text
        for block in soup.find_all(["p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "br", "section", "article"]):
            block.append("\n")

        # Extract text with space separator for inline tags
        text = soup.get_text(separator=" ")
        return text

    def _is_boilerplate_paragraph(self, paragraph: str) -> bool:
        """Checks if a paragraph consists primarily of cookie or boilerplate phrases."""
        if len(paragraph) < 15:
            # Very short noise paragraphs like "Menu", "Home", "Share"
            if paragraph.lower() in {"home", "menu", "share", "search", "login", "register", "contact"}:
                return True

        for pattern in self.BOILERPLATE_PATTERNS:
            if pattern.search(paragraph):
                return True
        return False

    def _deduplicate_paragraphs(self, paragraphs: list[str]) -> tuple[list[str], int]:
        """Removes exact and near-duplicate paragraphs."""
        seen: set[str] = set()
        unique: list[str] = []
        removed = 0

        for p in paragraphs:
            # Normalize paragraph for comparison
            normalized = re.sub(r"\W+", "", p.lower())
            if not normalized:
                continue

            if normalized in seen:
                removed += 1
                continue

            seen.add(normalized)
            unique.append(p)

        return unique, removed

    def _normalize_whitespace(self, text: str) -> str:
        """Collapses non-breaking spaces, multi-space gaps, and limits consecutive blank lines."""
        # Replace non-breaking spaces
        text = text.replace("\xa0", " ").replace("\u200b", "")
        
        # Replace multi-spaces per line
        lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
        
        # Collapse multiple blank lines to double newlines
        clean_lines = []
        blank_counter = 0
        for line in lines:
            if not line:
                blank_counter += 1
                if blank_counter <= 1:
                    clean_lines.append("")
            else:
                blank_counter = 0
                clean_lines.append(line)

        return "\n".join(clean_lines).strip()
