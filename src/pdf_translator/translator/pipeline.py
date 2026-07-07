"""Structure-preserving helpers for translating document text."""

from __future__ import annotations

from dataclasses import replace
from typing import Callable

from pdf_translator.models import (
    Document,
    Footer,
    Header,
    Heading,
    Page,
    PageContent,
    Paragraph,
    RegionContent,
    Table,
    TableCell,
    TableCellContent,
    TextRun,
)

TextTranslator = Callable[[str], str]


def translate_document_text(
    document: Document,
    translate_text: TextTranslator,
) -> Document:
    """Translate editable text while preserving document structure.

    Milestone 5 translates `TextRun.text` values inside `Paragraph` and
    `Heading` elements. Page order, paragraph order, run order, metadata,
    layout fields, and non-text elements are preserved. Images and other
    non-text content are passed through unchanged.
    """

    return replace(
        document,
        pages=tuple(_translate_page(page, translate_text) for page in document.pages),
    )


def _translate_page(page: Page, translate_text: TextTranslator) -> Page:
    return replace(
        page,
        content=tuple(
            _translate_page_content(element, translate_text)
            for element in page.content
        ),
        headers=tuple(
            _translate_header(header, translate_text) for header in page.headers
        ),
        footers=tuple(
            _translate_footer(footer, translate_text) for footer in page.footers
        ),
    )


def _translate_header(header: Header, translate_text: TextTranslator) -> Header:
    return replace(
        header,
        content=tuple(
            _translate_region_content(element, translate_text)
            for element in header.content
        ),
    )


def _translate_footer(footer: Footer, translate_text: TextTranslator) -> Footer:
    return replace(
        footer,
        content=tuple(
            _translate_region_content(element, translate_text)
            for element in footer.content
        ),
    )


def _translate_region_content(
    element: RegionContent,
    translate_text: TextTranslator,
) -> RegionContent:
    if isinstance(element, Paragraph):
        return _translate_paragraph(element, translate_text)

    if isinstance(element, Heading):
        return _translate_heading(element, translate_text)

    if isinstance(element, Table):
        return _translate_table(element, translate_text)

    return element


def _translate_page_content(
    element: PageContent,
    translate_text: TextTranslator,
) -> PageContent:
    if isinstance(element, Paragraph):
        return _translate_paragraph(element, translate_text)

    if isinstance(element, Heading):
        return _translate_heading(element, translate_text)

    if isinstance(element, Table):
        return _translate_table(element, translate_text)

    return element


def _translate_table(table: Table, translate_text: TextTranslator) -> Table:
    return replace(
        table,
        rows=tuple(
            tuple(_translate_table_cell(cell, translate_text) for cell in row)
            for row in table.rows
        ),
    )


def _translate_table_cell(
    cell: TableCell,
    translate_text: TextTranslator,
) -> TableCell:
    return replace(
        cell,
        content=tuple(
            _translate_table_cell_content(element, translate_text)
            for element in cell.content
        ),
    )


def _translate_table_cell_content(
    element: TableCellContent,
    translate_text: TextTranslator,
) -> TableCellContent:
    if isinstance(element, Paragraph):
        return _translate_paragraph(element, translate_text)

    if isinstance(element, Heading):
        return _translate_heading(element, translate_text)

    return element


def _translate_paragraph(
    paragraph: Paragraph,
    translate_text: TextTranslator,
) -> Paragraph:
    return replace(
        paragraph,
        runs=tuple(_translate_run(run, translate_text) for run in paragraph.runs),
    )


def _translate_heading(
    heading: Heading,
    translate_text: TextTranslator,
) -> Heading:
    return replace(
        heading,
        runs=tuple(_translate_run(run, translate_text) for run in heading.runs),
    )


def _translate_run(run: TextRun, translate_text: TextTranslator) -> TextRun:
    return replace(run, text=translate_text(run.text))
