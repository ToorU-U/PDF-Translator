# PDF / Word Technical Translator

PDF / Word Technical Translator is a tool project for converting Chinese technical documents into professional, editable English DOCX documents.

The project is not a one-off translation workspace. It is intended to become a reusable pipeline for technical manuals, engineering documents, wiring guides, service instructions, and similar documents.

## Goal

Convert Chinese PDF or Word technical documents into editable English Word documents while preserving document structure as much as possible.

Primary output:

- `translated_editable.docx`
- `translation_report.md`
- `images_to_translate/`
- `image_mapping.json`

## Core Principles

- Body text must become editable Word text.
- Headings must use Word heading styles.
- Tables must become Word tables where feasible.
- Images must be inserted as independent image objects.
- Full-page screenshots must not be used as a substitute for document reconstruction.
- Image translation is handled separately by ChatGPT or another image-editing workflow.
- This tool exports images and records their positions; it does not directly translate text inside images.
- Quality checks must block failed outputs.

## Current Phase

Milestone 5 establishes the translation pipeline foundation for structured `Document` objects. The translator boundary consumes a parsed `Document` and returns a translated `Document` while preserving page order, paragraph order, run order, metadata, layout fields, non-text elements, and empty pages.

This milestone uses fake translators only: a no-op translator for pipeline wiring and a deterministic translator for tests. Real OpenAI translation will be added in Milestone 6. DOCX/PDF generation should consume an already translated `Document` in a later milestone.

Milestone 4 completed the initial PDF parser foundation:

- 4.1 PDF loading
- 4.2 plain text extraction
- 4.3 build the typed `Document` model from extracted PDF text

The PDF parser returns a structured `Document` with ordered `Page` objects and editable `Paragraph` content for extracted text.

## Documentation

- [Project Guidelines](docs/PROJECT_GUIDELINES.md)
- [Workflow](docs/WORKFLOW.md)
- [Agent Development Guide](AGENTS.md)
- [QA Checklist](docs/QA_CHECKLIST.md)
- [Terminology](docs/TERMINOLOGY.md)
