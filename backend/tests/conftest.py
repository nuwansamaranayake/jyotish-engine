"""
Pytest Configuration and Fixtures

Shared fixtures for testing across all test modules.
"""

import os
import sys
from pathlib import Path

import pytest

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.config.settings import settings


@pytest.fixture(scope="session")
def test_settings():
    """Override settings for testing."""
    os.environ["ENVIRONMENT"] = "testing"
    os.environ["DEBUG"] = "true"
    return settings


@pytest.fixture
def sample_birth_data():
    """Sample birth data for testing."""
    return {
        "name": "Test Person",
        "birth_date": "1990-01-01",
        "birth_time": "12:00:00",
        "birth_location": "Mumbai, India",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "timezone": "Asia/Kolkata",
    }


@pytest.fixture
def gandhi_birth_data():
    """Mahatma Gandhi's birth data for validation."""
    return {
        "name": "Mahatma Gandhi",
        "birth_date": "1869-10-02",
        "birth_time": "07:45:00",
        "birth_location": "Porbandar, India",
        "latitude": 21.6417,
        "longitude": 69.6293,
        "timezone": "Asia/Kolkata",
    }


@pytest.fixture
def vivekananda_birth_data():
    """Swami Vivekananda's birth data for validation."""
    return {
        "name": "Swami Vivekananda",
        "birth_date": "1863-01-12",
        "birth_time": "06:33:00",
        "birth_location": "Kolkata, India",
        "latitude": 22.5726,
        "longitude": 88.3639,
        "timezone": "Asia/Kolkata",
    }


# Markers
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "validation: Accuracy validation tests")
    config.addinivalue_line("markers", "slow: Slow running tests")
    config.addinivalue_line("markers", "accuracy: Requires reference chart validation")
