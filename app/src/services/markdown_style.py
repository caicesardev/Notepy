from PySide6.QtGui import QColor, QTextBlock, QTextCharFormat, QTextCursor, QTextDocument, QTextFormat, QTextFrameFormat, QTextTable

from src.models.theme_colors import ThemeColors

PARAGRAPH_SPACING = 10
TABLE_SPACING = 14
TABLE_CELL_PADDING = 6


def style_markdown_document(document: QTextDocument, colors: ThemeColors) -> None:
    block = document.begin()
    while block.isValid():
        style_block(block, colors)
        block = block.next()
    for frame in document.rootFrame().childFrames():
        if isinstance(frame, QTextTable):
            style_table(frame, colors)


def style_block(block: QTextBlock, colors: ThemeColors) -> None:
    cursor = QTextCursor(block)
    block_format = block.blockFormat()
    if block_format.hasProperty(QTextFormat.Property.BlockQuoteLevel):
        cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
        quote_format = QTextCharFormat()
        quote_format.setForeground(QColor(colors.muted))
        quote_format.setFontItalic(True)
        cursor.mergeCharFormat(quote_format)
    if cursor.currentTable() is None and not block.textList():
        block_format.setBottomMargin(PARAGRAPH_SPACING)
        cursor.setBlockFormat(block_format)


def style_table(table: QTextTable, colors: ThemeColors) -> None:
    table_format = table.format()
    table_format.setTopMargin(TABLE_SPACING)
    table_format.setBottomMargin(TABLE_SPACING)
    table_format.setBorderCollapse(True)
    table_format.setBorder(1)
    table_format.setBorderStyle(QTextFrameFormat.BorderStyle.BorderStyle_Solid)
    table_format.setBorderBrush(QColor(colors.border))
    table_format.setCellPadding(TABLE_CELL_PADDING)
    table.setFormat(table_format)
