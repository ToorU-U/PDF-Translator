"""Translation interfaces for structured document models."""

from __future__ import annotations

from typing import Protocol

from pdf_translator.models import Document


class DocumentTranslator(Protocol):
    """Translate a structured document while preserving its shape."""

    def translate_document(self, document: Document) -> Document:
        """Return a translated copy of the document."""
        ...
