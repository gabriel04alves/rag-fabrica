"""Fixtures comuns às páginas."""

import time

import pytest


@pytest.fixture
def servidor_em_utc(monkeypatch):
    """O processo no fuso UTC, como o contêiner sem TZ: a página não pode depender do fuso do host."""
    monkeypatch.setenv("TZ", "UTC")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()
