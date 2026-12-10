"""Настройки Sphinx для документации Star Drift."""

import os
import sys

# Чтобы autodoc нашёл пакет game и main.py.
sys.path.insert(0, os.path.abspath(".."))

project = "Star Drift"
author = "Долгих Максим Сергеевич"
copyright = "2026, " + author
release = "1.0.0"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.viewcode",
]

# pygame не нужен для сборки документации.
autodoc_mock_imports = ["pygame"]
autodoc_member_order = "bysource"
autodoc_default_options = {
    "members": True,
    "undoc-members": True,
    "show-inheritance": True,
}

language = "ru"
templates_path = []
exclude_patterns = ["_build"]

html_theme = "alabaster"
html_title = "Star Drift — документация"
