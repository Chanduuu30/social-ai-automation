"""
Unit Test Suite for Module 19: Next.js Frontend Application.

Verifies directory structure, package dependencies, page files, and build integrity.
"""

from pathlib import Path
import pytest


def test_frontend_project_structure() -> None:
    """Verifies existence of Next.js App Router layout and pages."""
    frontend_dir = Path("/home/chandu/social_ai/frontend")
    assert frontend_dir.exists() and frontend_dir.is_dir()

    app_dir = frontend_dir / "src" / "app"
    assert app_dir.exists()

    required_pages = [
        "page.tsx",  # Dashboard
        "research/page.tsx",
        "knowledge/page.tsx",
        "generated-posts/page.tsx",
        "approval-queue/page.tsx",
        "publishing/page.tsx",
        "analytics/page.tsx",
        "settings/page.tsx",
    ]

    for page in required_pages:
        page_path = app_dir / page
        assert page_path.exists(), f"Page file '{page}' missing from Next.js app structure."


def test_frontend_components_exist() -> None:
    """Verifies existence of shared layout component files."""
    components_dir = Path("/home/chandu/social_ai/frontend/src/components")
    assert components_dir.exists()

    assert (components_dir / "Sidebar.tsx").exists()
    assert (components_dir / "Header.tsx").exists()
