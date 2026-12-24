from collections.abc import Callable, Iterator
from pathlib import Path

from PySide6.QtCore import QMimeData, QRect, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QDragEnterEvent,
    QDragMoveEvent,
    QDropEvent,
    QFont,
    QPainter,
    QPaintEvent,
    QResizeEvent,
    QTextBlock,
    QTextCursor,
    QTextFormat,
    QWheelEvent,
)
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget

from src.models.text_match import TextMatch
from src.models.theme_colors import LIGHT_COLORS, ThemeColors
from src.services.zoom import DEFAULT_ZOOM_PERCENT, ZOOM_STEP_PERCENT, clamp_zoom, zoomed_point_size
from src.widgets.line_number_area import LineNumberArea

PARAGRAPH_SEPARATOR = "\u2029"
GUTTER_PADDING = 14
MIN_GUTTER_DIGITS = 2
DOCUMENT_MARGIN = 8
MAX_HIGHLIGHTED_MATCHES = 1000
DEFAULT_TAB_WIDTH = 4


class TextEditor(QPlainTextEdit):
    zoom_changed = Signal(int)
    files_dropped = Signal(list)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._base_font = QFont(self.font())
        self._zoom_percent = DEFAULT_ZOOM_PERCENT
        self._tab_width = DEFAULT_TAB_WIDTH
        self._colors = LIGHT_COLORS
        self._shows_line_numbers = True
        self._matches: list[TextMatch] = []
        self._line_number_area = LineNumberArea(self)
        self.document().setDocumentMargin(DOCUMENT_MARGIN)
        self.document().setModified(False)
        self.blockCountChanged.connect(self._update_gutter_width)
        self.updateRequest.connect(self._scroll_gutter)
        self.cursorPositionChanged.connect(self._refresh_highlights)
        self._update_gutter_width()

    @property
    def text_content(self) -> str:
        return self.document().toRawText().replace(PARAGRAPH_SEPARATOR, "\n")

    @property
    def selected_text(self) -> str:
        return self.textCursor().selectedText().replace(PARAGRAPH_SEPARATOR, "\n")

    @property
    def zoom_percent(self) -> int:
        return self._zoom_percent

    @property
    def base_font(self) -> QFont:
        return QFont(self._base_font)

    @property
    def cursor_line(self) -> int:
        return self.textCursor().blockNumber() + 1

    @property
    def cursor_column(self) -> int:
        return self.textCursor().positionInBlock() + 1

    @property
    def line_count(self) -> int:
        return self.document().blockCount()

    @property
    def character_count(self) -> int:
        return self.document().characterCount() - 1

    @property
    def selected_character_count(self) -> int:
        cursor = self.textCursor()
        return cursor.selectionEnd() - cursor.selectionStart()

    def set_colors(self, colors: ThemeColors) -> None:
        self._colors = colors
        self._refresh_highlights()
        self._line_number_area.update()
        self.viewport().update()

    def set_base_font(self, font: QFont) -> None:
        self._base_font = QFont(font)
        self._apply_zoomed_font()

    def set_tab_width(self, width: int) -> None:
        self._tab_width = width
        self._apply_tab_stops()

    def set_word_wrap(self, enabled: bool) -> None:
        mode = QPlainTextEdit.LineWrapMode.WidgetWidth if enabled else QPlainTextEdit.LineWrapMode.NoWrap
        self.setLineWrapMode(mode)

    def set_line_numbers_visible(self, visible: bool) -> None:
        self._shows_line_numbers = visible
        self._line_number_area.setVisible(visible)
        self._update_gutter_width()

    def set_zoom(self, percent: int) -> None:
        clamped = clamp_zoom(percent)
        if clamped == self._zoom_percent:
            return
        self._zoom_percent = clamped
        self._apply_zoomed_font()
        self.zoom_changed.emit(clamped)

    def zoom_in(self) -> None:
        self.set_zoom(self._zoom_percent + ZOOM_STEP_PERCENT)

    def zoom_out(self) -> None:
        self.set_zoom(self._zoom_percent - ZOOM_STEP_PERCENT)

    def reset_zoom(self) -> None:
        self.set_zoom(DEFAULT_ZOOM_PERCENT)

    def show_matches(self, matches: list[TextMatch]) -> None:
        self._matches = matches
        self._refresh_highlights()

    def select_range(self, start: int, end: int) -> None:
        cursor = self.textCursor()
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        self.setTextCursor(cursor)

    def replace_range(self, start: int, end: int, text: str) -> int:
        cursor = self.textCursor()
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        cursor.insertText(text)
        return cursor.position()

    def replace_document_text(self, text: str) -> None:
        cursor = self.textCursor()
        line = cursor.blockNumber()
        self.replace_range(0, self.character_count, text)
        self.go_to_line(min(line + 1, self.line_count))

    def go_to_line(self, line_number: int) -> None:
        block = self.document().findBlockByNumber(line_number - 1)
        if block.isValid():
            self.setTextCursor(QTextCursor(block))
            self.centerCursor()

    def delete_forward(self) -> None:
        cursor = self.textCursor()
        cursor.deleteChar()
        self.setTextCursor(cursor)

    def transform_selection(self, transform: Callable[[str], str]) -> None:
        cursor = self.textCursor()
        if not cursor.hasSelection():
            cursor.select(QTextCursor.SelectionType.WordUnderCursor)
            self.setTextCursor(cursor)
        self._transform_range(cursor.selectionStart(), cursor.selectionEnd(), transform)

    def transform_lines(self, transform: Callable[[str], str]) -> None:
        if self.textCursor().hasSelection():
            first, last = self._selected_blocks()
            self._transform_range(first.position(), block_end(last), transform)
            return
        transformed = transform(self.text_content)
        if transformed != self.text_content:
            self.replace_document_text(transformed)

    def duplicate_lines(self) -> None:
        first, last = self._selected_blocks()
        start, end = first.position(), block_end(last)
        lines = self._text_between(start, end)
        new_end = self.replace_range(end, end, f"\n{lines}")
        self.select_range(end + 1, new_end)

    def delete_lines(self) -> None:
        first, last = self._selected_blocks()
        start, end = first.position(), block_end(last)
        if last.next().isValid():
            end += 1
        elif first.previous().isValid():
            start -= 1
        self.replace_range(start, end, "")

    def move_lines_up(self) -> None:
        first, last = self._selected_blocks()
        previous = first.previous()
        if not previous.isValid():
            return
        start, end = previous.position(), block_end(last)
        lines = self._text_between(first.position(), end)
        length = end - first.position()
        self.replace_range(start, end, f"{lines}\n{previous.text()}")
        self.select_range(start, start + length)

    def move_lines_down(self) -> None:
        first, last = self._selected_blocks()
        following = last.next()
        if not following.isValid():
            return
        start, end = first.position(), block_end(following)
        lines = self._text_between(start, block_end(last))
        length = block_end(last) - start
        self.replace_range(start, end, f"{following.text()}\n{lines}")
        self.select_range(end - length, end)

    def line_number_area_width(self) -> int:
        if not self._shows_line_numbers:
            return 0
        digits = max(MIN_GUTTER_DIGITS, len(str(self.line_count)))
        return self.fontMetrics().horizontalAdvance("9") * digits + 2 * GUTTER_PADDING

    def paint_line_numbers(self, area: QWidget, event: QPaintEvent) -> None:
        painter = QPainter(area)
        painter.fillRect(event.rect(), QColor(self._colors.base))
        painter.setPen(QColor(self._colors.margin_line))
        painter.drawLine(area.width() - 1, event.rect().top(), area.width() - 1, event.rect().bottom())
        painter.setFont(self.font())
        current_block = self.textCursor().blockNumber()
        for block, geometry in self._visible_blocks(event.rect()):
            is_current = block.blockNumber() == current_block
            painter.setPen(QColor(self._colors.text if is_current else self._colors.muted))
            line = QRect(0, round(geometry.top()), area.width() - GUTTER_PADDING, self.fontMetrics().height())
            painter.drawText(line, Qt.AlignmentFlag.AlignRight, str(block.blockNumber() + 1))
        painter.end()

    def paintEvent(self, event: QPaintEvent) -> None:
        if self._colors.ruled_line:
            self._paint_ruled_lines(event)
        super().paintEvent(event)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        contents = self.contentsRect()
        self._line_number_area.setGeometry(
            contents.left(), contents.top(), self.line_number_area_width(), contents.height()
        )

    def wheelEvent(self, event: QWheelEvent) -> None:
        if not event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            super().wheelEvent(event)
            return
        scroll = event.angleDelta().y()
        if scroll > 0:
            self.zoom_in()
        elif scroll < 0:
            self.zoom_out()
        event.accept()

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if self._contains_local_files(event.mimeData()):
            event.acceptProposedAction()
            return
        super().dragEnterEvent(event)

    def dragMoveEvent(self, event: QDragMoveEvent) -> None:
        if self._contains_local_files(event.mimeData()):
            event.acceptProposedAction()
            return
        super().dragMoveEvent(event)

    def dropEvent(self, event: QDropEvent) -> None:
        if self._contains_local_files(event.mimeData()):
            event.acceptProposedAction()
            self.files_dropped.emit(self._local_files(event.mimeData()))
            return
        super().dropEvent(event)

    def _apply_zoomed_font(self) -> None:
        font = QFont(self._base_font)
        font.setPointSizeF(zoomed_point_size(self._base_font.pointSizeF(), self._zoom_percent))
        self.setFont(font)
        self._apply_tab_stops()
        self._update_gutter_width()

    def _apply_tab_stops(self) -> None:
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * self._tab_width)

    def _update_gutter_width(self) -> None:
        width = self.line_number_area_width()
        self.setViewportMargins(width, 0, 0, 0)
        contents = self.contentsRect()
        self._line_number_area.setGeometry(contents.left(), contents.top(), width, contents.height())

    def _scroll_gutter(self, rect: QRect, vertical_scroll: int) -> None:
        if vertical_scroll:
            self._line_number_area.scroll(0, vertical_scroll)
            if self._colors.ruled_line:
                self.viewport().update()
        else:
            self._line_number_area.update(0, rect.y(), self._line_number_area.width(), rect.height())

    def _refresh_highlights(self) -> None:
        selections = [self._current_line_highlight()]
        cursor = self.textCursor()
        current = TextMatch(cursor.selectionStart(), cursor.selectionEnd())
        for match in self._matches[:MAX_HIGHLIGHTED_MATCHES]:
            color = self._colors.current_match if match == current else self._colors.match
            selections.append(self._match_highlight(match, color))
        self.setExtraSelections(selections)
        self._line_number_area.update()

    def _current_line_highlight(self) -> QTextEdit.ExtraSelection:
        selection = QTextEdit.ExtraSelection()
        selection.format.setBackground(QColor(self._colors.current_line))
        selection.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
        selection.cursor = self.textCursor()
        selection.cursor.clearSelection()
        return selection

    def _match_highlight(self, match: TextMatch, color: str) -> QTextEdit.ExtraSelection:
        selection = QTextEdit.ExtraSelection()
        selection.format.setBackground(QColor(color))
        selection.cursor = QTextCursor(self.document())
        selection.cursor.setPosition(min(match.start, self.character_count))
        selection.cursor.setPosition(min(match.end, self.character_count), QTextCursor.MoveMode.KeepAnchor)
        return selection

    def _transform_range(self, start: int, end: int, transform: Callable[[str], str]) -> None:
        original = self._text_between(start, end)
        transformed = transform(original)
        if transformed != original:
            self.select_range(start, self.replace_range(start, end, transformed))

    def _text_between(self, start: int, end: int) -> str:
        cursor = QTextCursor(self.document())
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        return cursor.selectedText().replace(PARAGRAPH_SEPARATOR, "\n")

    def _selected_blocks(self) -> tuple[QTextBlock, QTextBlock]:
        cursor = self.textCursor()
        first = self.document().findBlock(cursor.selectionStart())
        last = self.document().findBlock(cursor.selectionEnd())
        ends_before_line = cursor.hasSelection() and cursor.selectionEnd() == last.position()
        return first, last.previous() if ends_before_line else last

    def _visible_blocks(self, area: QRect) -> Iterator[tuple[QTextBlock, QRect]]:
        block = self.firstVisibleBlock()
        while block.isValid():
            geometry = self.blockBoundingGeometry(block).translated(self.contentOffset())
            if geometry.top() > area.bottom():
                return
            if block.isVisible() and geometry.bottom() >= area.top():
                yield block, geometry.toRect()
            block = block.next()

    def _paint_ruled_lines(self, event: QPaintEvent) -> None:
        painter = QPainter(self.viewport())
        painter.setPen(QColor(self._colors.ruled_line))
        spacing = self.fontMetrics().lineSpacing()
        first_line = self.blockBoundingGeometry(self.firstVisibleBlock()).translated(self.contentOffset()).top()
        y = first_line + spacing
        while y <= event.rect().bottom():
            painter.drawLine(event.rect().left(), round(y), event.rect().right(), round(y))
            y += spacing
        painter.end()

    def _contains_local_files(self, mime_data: QMimeData) -> bool:
        return bool(self._local_files(mime_data))

    @staticmethod
    def _local_files(mime_data: QMimeData) -> list[Path]:
        return [Path(url.toLocalFile()) for url in mime_data.urls() if url.isLocalFile()]


def block_end(block: QTextBlock) -> int:
    return block.position() + block.length() - 1
