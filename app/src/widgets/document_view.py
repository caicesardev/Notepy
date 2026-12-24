from pathlib import Path

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QPlainTextEdit, QSplitter, QWidget

from src.models.file_format import FileFormat
from src.models.theme_colors import ThemeColors
from src.services.text_codec import read_text_file, write_text_file
from src.widgets.markdown_preview import MarkdownPreview
from src.widgets.text_editor import TextEditor

PREVIEW_DELAY_MS = 200


class DocumentView(QSplitter):
    state_changed = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.file_path: Path | None = None
        self._file_format = FileFormat()
        self._saved_format = self._file_format
        self._disk_timestamp: int | None = None
        self.editor = TextEditor(self)
        self.editor.setFrameShape(QPlainTextEdit.Shape.NoFrame)
        self._preview = MarkdownPreview(self)
        self._preview.hide()
        self._preview_timer = QTimer(self, singleShot=True, interval=PREVIEW_DELAY_MS)
        self._preview_timer.timeout.connect(self._refresh_preview)
        self.addWidget(self.editor)
        self.addWidget(self._preview)
        self.setChildrenCollapsible(False)
        self.setHandleWidth(1)
        self.setFocusProxy(self.editor)
        self.editor.document().modificationChanged.connect(self.state_changed)
        self.editor.textChanged.connect(self._schedule_preview)

    @property
    def file_format(self) -> FileFormat:
        return self._file_format

    @property
    def is_modified(self) -> bool:
        return self.editor.document().isModified() or self._file_format != self._saved_format

    @property
    def is_blank(self) -> bool:
        return self.file_path is None and not self.is_modified and self.editor.character_count == 0

    @property
    def is_preview_visible(self) -> bool:
        return not self._preview.isHidden()

    def load(self, path: Path) -> None:
        decoded = read_text_file(path)
        self.editor.setPlainText(decoded.text)
        self._file_format = decoded.file_format
        self._mark_as_saved(path)

    def save(self, path: Path) -> None:
        write_text_file(path, self.editor.text_content, self._file_format)
        self._mark_as_saved(path)

    def set_file_format(self, file_format: FileFormat) -> None:
        self._file_format = file_format
        self.state_changed.emit()

    def set_preview_visible(self, visible: bool) -> None:
        self._preview.setVisible(visible)
        if visible:
            self._refresh_preview()
            self.setSizes([self.width() // 2, self.width() // 2])

    def set_colors(self, colors: ThemeColors) -> None:
        self.editor.set_colors(colors)
        self._preview.set_colors(colors)
        if self.is_preview_visible:
            self._refresh_preview()

    def has_changed_on_disk(self) -> bool:
        timestamp = self._read_disk_timestamp()
        return timestamp is not None and timestamp != self._disk_timestamp

    def acknowledge_disk_changes(self) -> None:
        self._disk_timestamp = self._read_disk_timestamp()

    def _mark_as_saved(self, path: Path) -> None:
        self.file_path = path.absolute()
        self._saved_format = self._file_format
        self.editor.document().setModified(False)
        self.acknowledge_disk_changes()
        self.state_changed.emit()

    def _read_disk_timestamp(self) -> int | None:
        if self.file_path is None:
            return None
        try:
            return self.file_path.stat().st_mtime_ns
        except OSError:
            return None

    def _schedule_preview(self) -> None:
        if self.is_preview_visible:
            self._preview_timer.start()

    def _refresh_preview(self) -> None:
        base_directory = self.file_path.parent if self.file_path else None
        self._preview.show_markdown(self.editor.text_content, base_directory)
