from PySide6.QtCore import QEvent, QLocale, Qt, Signal
from PySide6.QtWidgets import QMenu, QStatusBar, QToolButton, QWidget

from src.models.file_format import FileFormat
from src.models.line_ending import LineEnding
from src.models.text_encoding import TextEncoding
from src.services.zoom import DEFAULT_ZOOM_PERCENT


class DocumentStatusBar(QStatusBar):
    go_to_line_requested = Signal()
    reset_zoom_requested = Signal()
    line_ending_selected = Signal(object)
    encoding_selected = Signal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._file_format = FileFormat()
        self._zoom_percent = DEFAULT_ZOOM_PERCENT
        self._cursor_position = (1, 1)
        self._counts = (0, 0, 0)
        self.setSizeGripEnabled(False)
        self._position_button = self._add_section()
        self._counts_button = self._add_section()
        self._zoom_button = self._add_section()
        self._line_ending_button = self._add_section()
        self._encoding_button = self._add_section()
        self._counts_button.setEnabled(False)
        self._position_button.clicked.connect(self.go_to_line_requested)
        self._zoom_button.clicked.connect(self.reset_zoom_requested)
        self._line_ending_button.setMenu(self._build_menu(LineEnding, self.line_ending_selected))
        self._encoding_button.setMenu(self._build_menu(TextEncoding, self.encoding_selected))
        self._retranslate()

    def show_cursor_position(self, line: int, column: int) -> None:
        self._cursor_position = (line, column)
        template = self.tr("Ln {line}, Col {column}")
        self._position_button.setText(template.format(line=line, column=column))

    def show_counts(self, words: int, characters: int, selected_characters: int) -> None:
        self._counts = (words, characters, selected_characters)
        template = self.tr("Selected: {selected} of {characters}") if selected_characters else self.tr(
            "Words: {words}   Characters: {characters}"
        )
        locale = QLocale()
        self._counts_button.setText(
            template.format(
                words=locale.toString(words),
                characters=locale.toString(characters),
                selected=locale.toString(selected_characters),
            )
        )

    def show_zoom(self, percent: int) -> None:
        self._zoom_percent = percent
        self._zoom_button.setText(f"{percent}%")

    def show_file_format(self, file_format: FileFormat) -> None:
        self._file_format = file_format
        self._line_ending_button.setText(file_format.line_ending.label)
        self._encoding_button.setText(file_format.encoding.label)

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self._retranslate()
        super().changeEvent(event)

    def _add_section(self) -> QToolButton:
        button = QToolButton(self)
        button.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.addPermanentWidget(button)
        return button

    def _build_menu(self, options: type[LineEnding] | type[TextEncoding], selected: Signal) -> QMenu:
        menu = QMenu(self)
        for option in options:
            menu.addAction(option.label, lambda chosen=option: selected.emit(chosen))
        return menu

    def _retranslate(self) -> None:
        self._position_button.setToolTip(self.tr("Go to line"))
        self._zoom_button.setToolTip(self.tr("Restore default zoom"))
        self._line_ending_button.setToolTip(self.tr("Change line endings"))
        self._encoding_button.setToolTip(self.tr("Change encoding"))
        self.show_cursor_position(*self._cursor_position)
        self.show_counts(*self._counts)
        self.show_zoom(self._zoom_percent)
        self.show_file_format(self._file_format)
