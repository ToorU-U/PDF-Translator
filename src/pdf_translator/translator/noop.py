"""No-op translator implementation for pipeline wiring."""

from __future__ import annotations

from pdf_translator.models import Document


class NoOpTranslator:
    """Return documents unchanged while satisfying the translator boundary."""

    def translate_document(self, document: Document) -> Document:
        """Return the original document without modifying content."""

        return document
