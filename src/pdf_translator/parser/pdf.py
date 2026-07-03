"""PDF document parser implementation."""

from __future__ import annotations

import fitz

from pdf_translator.models import Document, Page, Paragraph, SourceDocument, TextRun
from pdf_translator.parser.base import DocumentParser


class PdfDocumentParser(DocumentParser):
    """Extract plain text from a PDF into the shared document model."""

    def parse(self, source: SourceDocument) -> Document:
        """Build a structured document from extracted PDF page text."""

        with fitz.open(source.path) as pdf:
            pages = []
            for page in pdf:
                content = _paragraphs_from_page(page)
                pages.append(Page(index=page.number, content=content))

        return Document(source=source, pages=tuple(pages))


def _paragraphs_from_page(page: fitz.Page) -> tuple[Paragraph, ...]:
    """Create simple paragraph elements from a PDF page's text blocks."""

    paragraphs = []

    # TODO: Replace block-order text grouping with layout-aware reconstruction.
    for block in page.get_text("blocks", sort=True):
        if len(block) >= 7 and block[6] != 0:
            continue

        paragraphs.extend(_paragraphs_from_text(block[4]))

    return tuple(paragraphs)


def _paragraphs_from_text(text: str) -> tuple[Paragraph, ...]:
    """Split extracted text into editable paragraph elements."""

    paragraphs = []
    paragraph_lines = []

    for line in text.splitlines():
        if line.strip():
            paragraph_lines.append(line)
            continue

        if paragraph_lines:
            paragraphs.append(_paragraph_from_lines(paragraph_lines))
            paragraph_lines = []

    if paragraph_lines:
        paragraphs.append(_paragraph_from_lines(paragraph_lines))

    return tuple(paragraphs)


def _paragraph_from_lines(lines: list[str]) -> Paragraph:
    """Create one paragraph from adjacent extracted text lines."""

    return Paragraph(runs=(TextRun(text="\n".join(lines)),))
