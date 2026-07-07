"""Deterministic translator implementation for tests and local smoke checks."""

from __future__ import annotations

from pdf_translator.models import Document
from pdf_translator.translator.pipeline import translate_document_text


class DeterministicTranslator:
    """Translate text with predictable mappings and optional prefix fallback."""

    def __init__(
        self,
        translations: dict[str, str] | None = None,
        *,
        prefix: str = "[translated] ",
    ) -> None:
        self.translations = translations or {}
        self.prefix = prefix

    def translate_document(self, document: Document) -> Document:
        """Return a structurally equivalent document with translated run text."""

        return translate_document_text(document, self.translate_text)

    def translate_text(self, text: str) -> str:
        """Translate one text run deterministically."""

        return self.translations.get(text, f"{self.prefix}{text}")
