from enum import Enum, auto
from pathlib import Path

from PySide6.QtCore import QObject, QStandardPaths
from PySide6.QtWidgets import QFileDialog, QMessageBox, QWidget

from constants import APP_NAME

TEXT_SUFFIX = ".txt"
MARKDOWN_SUFFIX = ".md"
PDF_SUFFIX = ".pdf"


class SaveDecision(Enum):
    SAVE = auto()
    DISCARD = auto()
    CANCEL = auto()


class DocumentPrompts(QObject):
    def __init__(self, window: QWidget) -> None:
        super().__init__(window)
        self._window = window

    def choose_files_to_open(self, directory: Path | None) -> list[Path]:
        start = str(directory or documents_directory())
        filters = ";;".join((self.tr("All files (*)"), self._text_filter(), self._markdown_filter()))
        names, _ = QFileDialog.getOpenFileNames(self._window, self.tr("Open"), start, filters)
        return [Path(name) for name in names]

    def choose_save_path(self, current_path: Path | None, document_name: str) -> Path | None:
        suggestion = current_path or documents_directory() / f"{document_name}{TEXT_SUFFIX}"
        filters = ";;".join((self._text_filter(), self._markdown_filter(), self.tr("All files (*)")))
        name, selected_filter = QFileDialog.getSaveFileName(
            self._window, self.tr("Save as"), str(suggestion), filters, self._filter_for(suggestion)
        )
        if not name:
            return None
        suffixes = {self._text_filter(): TEXT_SUFFIX, self._markdown_filter(): MARKDOWN_SUFFIX}
        return with_default_suffix(Path(name), suffixes.get(selected_filter, ""))

    def choose_pdf_path(self, current_path: Path | None, document_name: str) -> Path | None:
        directory = current_path.parent if current_path else documents_directory()
        suggestion = directory / f"{Path(document_name).stem}{PDF_SUFFIX}"
        name, _ = QFileDialog.getSaveFileName(
            self._window, self.tr("Export to PDF"), str(suggestion), self.tr("PDF documents (*.pdf)")
        )
        return with_default_suffix(Path(name), PDF_SUFFIX) if name else None

    def ask_to_save(self, document_name: str) -> SaveDecision:
        box = self._question(self.tr("Do you want to save the changes to “{name}”?").format(name=document_name))
        save_button = box.addButton(self.tr("Save"), QMessageBox.ButtonRole.AcceptRole)
        discard_button = box.addButton(self.tr("Don't save"), QMessageBox.ButtonRole.DestructiveRole)
        box.setEscapeButton(box.addButton(self.tr("Cancel"), QMessageBox.ButtonRole.RejectRole))
        box.setDefaultButton(save_button)
        box.exec()
        decisions = {save_button: SaveDecision.SAVE, discard_button: SaveDecision.DISCARD}
        return decisions.get(box.clickedButton(), SaveDecision.CANCEL)

    def confirm_reload(self, document_name: str, loses_changes: bool) -> bool:
        message = self.tr("“{name}” was changed by another program.").format(name=document_name)
        warning = self.tr("Your unsaved changes will be lost if you reload it.") if loses_changes else ""
        return self._confirm(message, warning, self.tr("Reload"), self.tr("Keep this version"))

    def confirm_switch_to_utf8(self, encoding_label: str) -> bool:
        message = self.tr("The text has characters that {encoding} cannot store.").format(encoding=encoding_label)
        return self._confirm(message, "", self.tr("Save as UTF-8"), self.tr("Cancel"))

    def show_open_error(self, path: Path, error: OSError) -> None:
        self._show_error(self.tr("“{name}” could not be opened.").format(name=path), error)

    def show_save_error(self, path: Path, error: OSError) -> None:
        self._show_error(self.tr("“{name}” could not be saved.").format(name=path), error)

    def _confirm(self, message: str, details: str, accept_text: str, reject_text: str) -> bool:
        box = self._question(message)
        box.setInformativeText(details)
        accept_button = box.addButton(accept_text, QMessageBox.ButtonRole.AcceptRole)
        box.setEscapeButton(box.addButton(reject_text, QMessageBox.ButtonRole.RejectRole))
        box.setDefaultButton(accept_button)
        box.exec()
        return box.clickedButton() is accept_button

    def _question(self, message: str) -> QMessageBox:
        box = QMessageBox(self._window)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(APP_NAME)
        box.setText(message)
        return box

    def _show_error(self, message: str, error: OSError) -> None:
        QMessageBox.critical(self._window, APP_NAME, f"{message}\n\n{error.strerror or error}")

    def _filter_for(self, path: Path) -> str:
        filters = {TEXT_SUFFIX: self._text_filter(), MARKDOWN_SUFFIX: self._markdown_filter()}
        return filters.get(path.suffix.lower(), self.tr("All files (*)"))

    def _text_filter(self) -> str:
        return self.tr("Text documents (*.txt)")

    def _markdown_filter(self) -> str:
        return self.tr("Markdown documents (*.md)")


def documents_directory() -> Path:
    return Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DocumentsLocation))


def with_default_suffix(path: Path, suffix: str) -> Path:
    return path if path.suffix or not suffix else path.with_suffix(suffix)
