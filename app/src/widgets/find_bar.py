from PySide6.QtCore import QEvent, Qt, Signal
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QFrame, QWidget

from src.models.search_options import SearchOptions
from src.models.theme_colors import ThemeColors
from src.services.icons import themed_icon
from ui.FindBar_ui import Ui_FindBar


class FindBar(QFrame, Ui_FindBar):
    options_changed = Signal()
    find_requested = Signal(bool)
    replace_requested = Signal(str)
    replace_all_requested = Signal(str)
    closed = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setupUi(self)
        self.find_edit.textChanged.connect(self.options_changed)
        for toggle in (self.case_button, self.words_button, self.regex_button):
            toggle.toggled.connect(self.options_changed)
        self.next_button.clicked.connect(lambda: self.find_requested.emit(False))
        self.previous_button.clicked.connect(lambda: self.find_requested.emit(True))
        self.replace_button.clicked.connect(self._request_replace)
        self.replace_edit.returnPressed.connect(self._request_replace)
        self.replace_all_button.clicked.connect(lambda: self.replace_all_requested.emit(self.replace_edit.text()))
        self.close_button.clicked.connect(self.close_bar)

    @property
    def search_options(self) -> SearchOptions:
        return SearchOptions(
            text=self.find_edit.text(),
            case_sensitive=self.case_button.isChecked(),
            whole_words=self.words_button.isChecked(),
            use_regex=self.regex_button.isChecked(),
        )

    def open_bar(self, initial_text: str, replace_mode: bool) -> None:
        self.replace_row.setVisible(replace_mode)
        self.show()
        if initial_text:
            self.find_edit.setText(initial_text)
        self.find_edit.setFocus()
        self.find_edit.selectAll()

    def close_bar(self) -> None:
        self.hide()
        self.closed.emit()

    def show_result(self, current: int, total: int) -> None:
        if not self.find_edit.text():
            self.result_label.clear()
        elif total == 0:
            self.result_label.setText(self.tr("No results"))
        else:
            self.result_label.setText(self.tr("{current} of {total}").format(current=current or "–", total=total))
        self._set_actions_enabled(total > 0)

    def show_invalid_pattern(self) -> None:
        self.result_label.setText(self.tr("Invalid expression"))
        self._set_actions_enabled(False)

    def set_colors(self, colors: ThemeColors) -> None:
        self.previous_button.setIcon(themed_icon("previous", colors.text))
        self.next_button.setIcon(themed_icon("next", colors.text))
        self.close_button.setIcon(themed_icon("close", colors.text))

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self.close_bar()
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and self.find_edit.hasFocus():
            self.find_requested.emit(bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier))
        else:
            super().keyPressEvent(event)

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslateUi(self)
            self.options_changed.emit()
        super().changeEvent(event)

    def _request_replace(self) -> None:
        self.replace_requested.emit(self.replace_edit.text())

    def _set_actions_enabled(self, enabled: bool) -> None:
        for button in (self.previous_button, self.next_button, self.replace_button, self.replace_all_button):
            button.setEnabled(enabled)
