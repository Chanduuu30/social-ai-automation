"""
Unit Test Suite for Module 1: Project Structure.

Verifies directory layout integrity, package imports, and health endpoint basic contract.
"""

from pathlib import Path
from fastapi.testclient import TestClient

from backend.src.main import app


def test_directory_structure_exists() -> None:
    """Verifies that all core directory components are present in the filesystem."""
    root_dir = Path(__file__).resolve().parent.parent
    
    required_paths = [
        root_dir / "pyproject.toml",
        root_dir / "requirements.txt",
        root_dir / ".gitignore",
        root_dir / ".env.example",
        root_dir / "backend" / "src" / "__init__.py",
        root_dir / "backend" / "src" / "core" / "__init__.py",
        root_dir / "backend" / "src" / "core" / "logging.py",
        root_dir / "backend" / "src" / "domain" / "__init__.py",
        root_dir / "backend" / "src" / "infrastructure" / "__init__.py",
        root_dir / "backend" / "src" / "services" / "__init__.py",
        root_dir / "backend" / "src" / "api" / "__init__.py",
        root_dir / "backend" / "src" / "main.py",
    ]

    for path in required_paths:
        assert path.exists(), f"Required path missing: {path}"


def test_package_imports() -> None:
    """Verifies that python packages within the clean architecture layers import cleanly."""
    import backend.src.core.logging as logging_module
    import backend.src.domain as domain_module
    import backend.src.infrastructure as infra_module
    import backend.src.services as services_module
    import backend.src.api as api_module

    assert logging_module is not None
    assert domain_module is not None
    assert infra_module is not None
    assert services_module is not None
    assert api_module is not None


def test_health_check_endpoint() -> None:
    """Verifies that the core FastAPI application boots up and responds to /health."""
    client = TestClient(app)
    response = client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Social AI Automation Platform"
    assert "version" in data
