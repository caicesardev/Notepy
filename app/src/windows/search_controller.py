from PySide6.QtCore import QObject, QTimer

from src.models.text_match import TextMatch
from src.services.text_search import (
    InvalidSearchPattern,
    find_matches,
    next_match_index,
    previous_match_index,
    replace_matches,
    replacement_for,
)
from src.widgets.find_bar import FindBar
from src.widgets.text_editor import TextEditor

REFRESH_DELAY_MS = 150


class SearchController(QObject):
    def __init__(self, find_bar: FindBar, editor: TextEditor) -> None:
        super().__init__(find_bar)
        self._find_bar = find_bar
        self._editor = editor
        self._matches: list[TextMatch] = []
        self._refresh_timer = QTimer(self, singleShot=True, interval=REFRESH_DELAY_MS)
        self._refresh_timer.timeout.connect(self._refresh_matches)
        self._editor.textChanged.connect(self._schedule_refresh)
        find_bar.options_changed.connect(self._search_from_selection)
        find_bar.find_requested.connect(self.find)
        find_bar.replace_requested.connect(self._replace_current)
        find_bar.replace_all_requested.connect(self._replace_all)
        find_bar.closed.connect(self._leave_search)

    def set_editor(self, editor: TextEditor) -> None:
        if editor is self._editor:
            return
        self._editor.textChanged.disconnect(self._schedule_refresh)
        self._editor.show_matches([])
        self._editor = editor
        self._editor.textChanged.connect(self._schedule_refresh)
        if self._find_bar.isVisible():
            self._refresh_matches()

    def open_bar(self, replace_mode: bool) -> None:
        selection = self._editor.selected_text
        self._find_bar.open_bar("" if "\n" in selection else selection, replace_mode)
        self._refresh_matches()

    def find(self, backward: bool) -> None:
        if not self._find_bar.search_options.text:
            self.open_bar(replace_mode=False)
            return
        self._refresh_matches()
        cursor = self._editor.textCursor()
        if backward:
            self._select_match(previous_match_index(self._matches, cursor.selectionStart()))
        else:
            self._select_match(next_match_index(self._matches, cursor.selectionEnd()))

    def _search_from_selection(self) -> None:
        self._refresh_matches()
        self._select_match(next_match_index(self._matches, self._editor.textCursor().selectionStart()))

    def _replace_current(self, replacement: str) -> None:
        self._refresh_matches()
        cursor = self._editor.textCursor()
        current = TextMatch(cursor.selectionStart(), cursor.selectionEnd())
        if current in self._matches:
            options = self._find_bar.search_options
            try:
                text = replacement_for(self._editor.text_content, current, options, replacement)
            except InvalidSearchPattern:
                self._find_bar.show_invalid_pattern()
                return
            position = self._editor.replace_range(current.start, current.end, text)
            self._editor.select_range(position, position)
        self.find(backward=False)

    def _replace_all(self, replacement: str) -> None:
        options = self._find_bar.search_options
        try:
            text, count = replace_matches(self._editor.text_content, options, replacement)
        except InvalidSearchPattern:
            self._find_bar.show_invalid_pattern()
            return
        if count:
            self._editor.replace_document_text(text)
        self._refresh_matches()

    def _schedule_refresh(self) -> None:
        if self._find_bar.isVisible():
            self._refresh_timer.start()

    def _refresh_matches(self) -> None:
        self._refresh_timer.stop()
        try:
            self._matches = find_matches(self._editor.text_content, self._find_bar.search_options)
        except InvalidSearchPattern:
            self._matches = []
            self._find_bar.show_invalid_pattern()
        else:
            self._show_result()
        self._editor.show_matches(self._matches if self._find_bar.isVisible() else [])

    def _select_match(self, index: int | None) -> None:
        if index is None:
            return
        match = self._matches[index]
        self._editor.select_range(match.start, match.end)
        self._show_result()

    def _show_result(self) -> None:
        cursor = self._editor.textCursor()
        current = TextMatch(cursor.selectionStart(), cursor.selectionEnd())
        position = self._matches.index(current) + 1 if current in self._matches else 0
        self._find_bar.show_result(position, len(self._matches))

    def _leave_search(self) -> None:
        self._editor.show_matches([])
        self._editor.setFocus()
