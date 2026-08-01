"""
Unit Test Suite for Module 10: Content Cleaning Engine.

Tests HTML tag stripping, CSS/JS stripping, cookie popup removal, ad removal,
paragraph deduplication, whitespace normalization, and CleanerNode execution.
"""

import pytest

from backend.src.schemas.cleaner import CleanContentRequest
from backend.src.utils.cleaner import ContentCleanerEngine
from backend.src.workflow.nodes import CleanerNode


def test_html_and_css_js_stripping() -> None:
    """Verifies scripts, inline styles, navigation headers, and footers are stripped."""
    cleaner = ContentCleanerEngine()
    html_raw = """
    <html>
    <head>
        <style>body { background: red; }</style>
        <script>console.log('tracker');</script>
    </head>
    <body>
        <header><nav><a href="#">Home</a></nav></header>
        <main>
            <p>Artificial Intelligence is transforming enterprise automation.</p>
        </main>
        <footer><p>Copyright © 2026 All rights reserved.</p></footer>
    </body>
    </html>
    """

    res = cleaner.clean(CleanContentRequest(raw_content=html_raw))
    assert "console.log" not in res.clean_text
    assert "background: red" not in res.clean_text
    assert "Artificial Intelligence is transforming enterprise automation." in res.clean_text
    assert "Copyright © 2026" not in res.clean_text


def test_ad_and_cookie_notice_filtering() -> None:
    """Verifies cookie consent notices and ad blocks are filtered out."""
    cleaner = ContentCleanerEngine()
    html_raw = """
    <div>
        <div class="cookie-banner">This website uses cookies. Accept All Cookies to proceed.</div>
        <p>Main research content regarding quantum computing.</p>
        <div class="ad-sponsored">Sponsored Link: Buy cheap products!</div>
    </div>
    """

    res = cleaner.clean(CleanContentRequest(raw_content=html_raw, remove_ads=True, remove_cookies=True))
    assert "Accept All Cookies" not in res.clean_text
    assert "Sponsored Link" not in res.clean_text
    assert "Main research content regarding quantum computing." in res.clean_text


def test_paragraph_deduplication() -> None:
    """Verifies repeated paragraphs are removed."""
    cleaner = ContentCleanerEngine()
    text_raw = """
    Important research sentence number one.
    
    Important research sentence number two.
    
    Important research sentence number one.
    """

    res = cleaner.clean(CleanContentRequest(raw_content=text_raw, dedupe_paragraphs=True))
    assert res.removed_paragraphs_count == 1
    assert res.clean_text.count("Important research sentence number one.") == 1


def test_whitespace_normalization() -> None:
    """Verifies non-breaking spaces and excessive blank lines are normalized."""
    cleaner = ContentCleanerEngine()
    raw_text = "Paragraph   one   with   spaces.\xa0\xa0\n\n\n\n\nParagraph   two."

    res = cleaner.clean(CleanContentRequest(raw_content=raw_text))
    assert "\xa0" not in res.clean_text
    assert "Paragraph one with spaces." in res.clean_text
    assert "\n\n\n\n" not in res.clean_text


@pytest.mark.asyncio
async def test_cleaner_workflow_node() -> None:
    """Verifies CleanerNode integrates directly into Workflow Engine context updates."""
    node = CleanerNode(
        node_id="clean_1",
        name="Clean Scraped Text",
        parameters={"raw_content": "<p>Raw <b>scraped</b> content.</p>"},
    )

    updates = await node.process({})
    assert "cleaned_text" in updates
    assert updates["cleaned_text"] == "Raw scraped content."
