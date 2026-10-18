"""Confere o ambiente da primeira entrega (RNF08)."""

import importlib
import sys
from importlib.metadata import version

import pytest


def test_python_313():
    assert sys.version_info[:2] == (3, 13)


@pytest.mark.parametrize(
    "modulo",
    ["streamlit", "chromadb", "google.genai", "dotenv", "importlinter", "rag_fabrica"],
)
def test_bibliotecas_criticas_importam(modulo):
    importlib.import_module(modulo)


def test_streamlit_159_ou_superior():
    maior, menor = (int(p) for p in version("streamlit").split(".")[:2])
    assert (maior, menor) >= (1, 59)
