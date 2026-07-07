"""Tests for structure-preserving document translation."""

from __future__ import annotations

import unittest
from pathlib import Path

from pdf_translator.models import (
    BoundingBox,
    Document,
    Footer,
    Header,
    Heading,
    Image,
    Metadata,
    Page,
    Paragraph,
    SourceDocument,
    Table,
    TableCell,
    TextRun,
)
from pdf_translator.translator import DeterministicTranslator, NoOpTranslator


class TranslatorTests(unittest.TestCase):
    def test_noop_translator_returns_equivalent_document(self) -> None:
        document = _sample_document()

        translated = NoOpTranslator().translate_document(document)

        self.assertEqual(translated, document)
        self.assertIs(translated, document)

    def test_deterministic_translator_preserves_document_structure(self) -> None:
        document = _sample_document()

        translated = DeterministicTranslator().translate_document(document)

        self.assertIsNot(translated, document)
        self.assertIs(translated.source, document.source)
        self.assertEqual(translated.metadata, document.metadata)
        self.assertEqual(len(translated.pages), len(document.pages))
        self.assertEqual(
            tuple(page.index for page in translated.pages),
            tuple(page.index for page in document.pages),
        )
        self.assertEqual(len(translated.pages[0].content), 4)
        self.assertEqual(translated.pages[1].content, ())

    def test_deterministic_translator_translates_paragraph_runs_in_order(self) -> None:
        document = _sample_document()

        translated = DeterministicTranslator().translate_document(document)

        first_paragraph = translated.pages[0].content[0]
        second_paragraph = translated.pages[0].content[2]
        self.assertIsInstance(first_paragraph, Paragraph)
        self.assertIsInstance(second_paragraph, Paragraph)
        self.assertEqual(
            tuple(run.text for run in first_paragraph.runs),
            ("[translated] Hello", "[translated] world"),
        )
        self.assertEqual(
            first_paragraph.bounding_box,
            document.pages[0].content[0].bounding_box,
        )
        self.assertEqual(first_paragraph.runs[0].font_name, "Arial")
        self.assertTrue(first_paragraph.runs[1].bold)
        self.assertEqual(
            tuple(run.text for run in second_paragraph.runs),
            ("[translated] Second paragraph",),
        )

    def test_deterministic_translator_translates_heading_runs_in_order(self) -> None:
        document = _sample_document()

        translated = DeterministicTranslator().translate_document(document)

        heading = translated.pages[0].content[1]
        self.assertIsInstance(heading, Heading)
        self.assertEqual(heading.level, 2)
        self.assertEqual(heading.numbering, "1.1")
        self.assertEqual(
            heading.bounding_box,
            document.pages[0].content[1].bounding_box,
        )
        self.assertEqual(
            tuple(run.text for run in heading.runs),
            ("[translated] Section", "[translated] title"),
        )

    def test_deterministic_translator_translates_header_and_footer_headings(
        self,
    ) -> None:
        box = BoundingBox(x=10, y=20, width=30, height=40)
        document = Document(
            source=SourceDocument(path=Path("manual.pdf")),
            pages=(
                Page(
                    index=0,
                    headers=(
                        Header(
                            content=(
                                Heading(
                                    level=1,
                                    runs=(TextRun(text="Header title"),),
                                    bounding_box=box,
                                    numbering="H1",
                                ),
                            ),
                        ),
                    ),
                    footers=(
                        Footer(
                            content=(
                                Heading(
                                    level=2,
                                    runs=(TextRun(text="Footer title"),),
                                    bounding_box=box,
                                    numbering="F1",
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        )

        translated = DeterministicTranslator().translate_document(document)

        header_heading = translated.pages[0].headers[0].content[0]
        footer_heading = translated.pages[0].footers[0].content[0]
        self.assertIsInstance(header_heading, Heading)
        self.assertIsInstance(footer_heading, Heading)
        self.assertEqual(header_heading.level, 1)
        self.assertEqual(header_heading.numbering, "H1")
        self.assertEqual(header_heading.bounding_box, box)
        self.assertEqual(header_heading.runs[0].text, "[translated] Header title")
        self.assertEqual(footer_heading.level, 2)
        self.assertEqual(footer_heading.numbering, "F1")
        self.assertEqual(footer_heading.bounding_box, box)
        self.assertEqual(footer_heading.runs[0].text, "[translated] Footer title")

    def test_deterministic_translator_translates_table_cell_headings(self) -> None:
        box = BoundingBox(x=10, y=20, width=30, height=40)
        document = Document(
            source=SourceDocument(path=Path("manual.pdf")),
            pages=(
                Page(
                    index=0,
                    content=(
                        Table(
                            rows=(
                                (
                                    TableCell(
                                        content=(
                                            Heading(
                                                level=3,
                                                runs=(
                                                    TextRun(text="Cell"),
                                                    TextRun(text="heading"),
                                                ),
                                                bounding_box=box,
                                                numbering="T1",
                                            ),
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        )

        translated = DeterministicTranslator().translate_document(document)

        table = translated.pages[0].content[0]
        self.assertIsInstance(table, Table)
        heading = table.rows[0][0].content[0]
        self.assertIsInstance(heading, Heading)
        self.assertEqual(heading.level, 3)
        self.assertEqual(heading.numbering, "T1")
        self.assertEqual(heading.bounding_box, box)
        self.assertEqual(
            tuple(run.text for run in heading.runs),
            ("[translated] Cell", "[translated] heading"),
        )

    def test_deterministic_translator_supports_explicit_mappings(self) -> None:
        document = Document(
            source=SourceDocument(path=Path("manual.pdf")),
            pages=(
                Page(
                    index=0,
                    content=(Paragraph(runs=(TextRun(text="Hello"),)),),
                ),
            ),
        )

        translated = DeterministicTranslator(
            translations={"Hello": "Bonjour"}
        ).translate_document(document)

        paragraph = translated.pages[0].content[0]
        self.assertIsInstance(paragraph, Paragraph)
        self.assertEqual(paragraph.runs[0].text, "Bonjour")

    def test_image_non_text_content_is_preserved(self) -> None:
        document = _sample_document()

        translated = DeterministicTranslator().translate_document(document)

        original_image = document.pages[0].content[3]
        translated_image = translated.pages[0].content[3]
        self.assertIs(translated_image, original_image)

    def test_empty_pages_pass_through_safely(self) -> None:
        document = Document(
            source=SourceDocument(path=Path("empty.pdf")),
            pages=(Page(index=0),),
        )

        translated = DeterministicTranslator().translate_document(document)

        self.assertEqual(len(translated.pages), 1)
        self.assertEqual(translated.pages[0].index, 0)
        self.assertEqual(translated.pages[0].content, ())


def _sample_document() -> Document:
    box = BoundingBox(x=1, y=2, width=3, height=4)
    image = Image(image_id="figure-1", bounding_box=box)
    return Document(
        source=SourceDocument(path=Path("manual.pdf")),
        metadata=Metadata(title="Manual", language="zh"),
        pages=(
            Page(
                index=0,
                content=(
                    Paragraph(
                        runs=(
                            TextRun(text="Hello", font_name="Arial"),
                            TextRun(text="world", bold=True),
                        ),
                        bounding_box=box,
                    ),
                    Heading(
                        level=2,
                        runs=(
                            TextRun(text="Section", font_size=14, bold=True),
                            TextRun(text="title", italic=True),
                        ),
                        bounding_box=box,
                        numbering="1.1",
                    ),
                    Paragraph(runs=(TextRun(text="Second paragraph"),)),
                    image,
                ),
                media_box=box,
            ),
            Page(index=1),
        ),
    )


if __name__ == "__main__":
    unittest.main()
