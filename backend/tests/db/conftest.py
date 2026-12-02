"""Fixtures for database tests."""

import pytest

from app.db import init_db


@pytest.fixture
def conn(tmp_path):
    """A fresh seeded database in a temp directory."""
    c = init_db(tmp_path / "test.db")
    yield c
    c.close()
