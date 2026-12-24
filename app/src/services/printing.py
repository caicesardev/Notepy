from pathlib import Path

from PySide6.QtGui import QFont, QPageLayout, QTextDocument
from PySide6.QtPrintSupport import QPrinter

from src.models.theme_colors import LIGHT_COLORS
from src.services.markdown_style import style_markdown_document


def build_printable_document(text: str, font: QFont, as_markdown: bool) -> QTextDocument:
    document = QTextDocument()
    document.setDefaultFont(font)
    if as_markdown:
        document.setMarkdown(text)
        style_markdown_document(document, LIGHT_COLORS)
    else:
        document.setPlainText(text)
    return document


def export_pdf(document: QTextDocument, path: Path, page_layout: QPageLayout) -> None:
    with path.open("ab"):
        pass
    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
    printer.setOutputFileName(str(path))
    printer.setPageLayout(page_layout)
    printer.setDocName(path.stem)
    document.print_(printer)
