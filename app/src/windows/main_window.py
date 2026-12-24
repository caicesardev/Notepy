import platform
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime
from functools import cached_property, partial
from pathlib import Path

import PySide6
from PySide6.QtCore import QEvent, QLocale, Qt, QTimer, Signal
from PySide6.QtGui import QCloseEvent, QGuiApplication, QTextDocument
from PySide6.QtPrintSupport import QAbstractPrintDialog, QPageSetupDialog, QPrintDialog, QPrinter
from PySide6.QtWidgets import QApplication, QInputDialog, QMainWindow, QMessageBox, QWidget

from constants import APP_NAME, REPOSITORY_URL, VERSION
from src.models.line_ending import LineEnding
from src.models.text_encoding import TextEncoding
from src.models.theme_colors import ThemeColors
from src.services.localization import with_language_fallback
from src.services.printing import build_printable_document, export_pdf
from src.services.recent_files import add_recent_file, is_same_path, remove_recent_file
from src.services.text_codec import UnencodableTextError
from src.services.text_statistics import count_words
from src.services.text_transforms import remove_duplicate_lines, sort_lines, to_title_case, trim_trailing_spaces
from src.settings.preferences import Preferences
from src.widgets.document_view import DocumentView
from src.widgets.text_editor import TextEditor
from src.windows.document_prompts import DocumentPrompts, SaveDecision
from src.windows.search_controller import SearchController
from src.windows.settings_dialog import SettingsDialog
from ui.MainWindow_ui import Ui_MainWindow

WORD_COUNT_DELAY_MS = 200


class MainWindow(QMainWindow, Ui_MainWindow):
    new_window_requested = Signal()
    preferences_changed = Signal()

    def __init__(self, preferences: Preferences, colors: ThemeColors, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setupUi(self)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self._preferences = preferences
        self._colors = colors
        self._zoom_percent = 100
        self._word_count = 0
        self._closed_files: list[Path] = []
        self._prompts = DocumentPrompts(self)
        self._word_count_timer = QTimer(self, singleShot=True, interval=WORD_COUNT_DELAY_MS)
        self._word_count_timer.timeout.connect(self._refresh_word_count)
        self.find_bar.hide()
        self._search_button = self.tabs.add_tool_button("search")
        self._preview_button = self.tabs.add_tool_button("preview")
        self._settings_button = self.tabs.add_tool_button("settings")
        self._add_document()
        self._search = SearchController(self.find_bar, self._editor)
        self._connect_tabs()
        self._connect_file_actions()
        self._connect_edit_actions()
        self._connect_text_actions()
        self._connect_view_actions()
        self._connect_help_actions()
        self._connect_status_bar()
        self._restore_geometry()
        self.apply_preferences()
        self.apply_colors(colors)
        self._retranslate_tool_buttons()
        self._show_current_document()

    def apply_preferences(self) -> None:
        for action, enabled in (
            (self.action_word_wrap, self._preferences.word_wrap),
            (self.action_line_numbers, self._preferences.line_numbers),
            (self.action_status_bar, self._preferences.status_bar_visible),
        ):
            action.setChecked(enabled)
        self.status_bar.setVisible(self._preferences.status_bar_visible)
        for view in self.tabs.views:
            self._configure_editor(view.editor)

    def apply_colors(self, colors: ThemeColors) -> None:
        self._colors = colors
        self.tabs.set_colors(colors)
        self.find_bar.set_colors(colors)
        for view in self.tabs.views:
            view.set_colors(colors)

    def open_path(self, path: Path) -> bool:
        already_open = self._find_open_document(path)
        if already_open:
            self.tabs.select_view(already_open)
            return True
        view = self._view if self._view.is_blank else self._create_view()
        try:
            view.load(path)
        except OSError as error:
            if view is not self._view:
                view.deleteLater()
            self._forget_recent_file(path)
            self._prompts.show_open_error(path, error)
            return False
        if view is not self._view:
            self._attach_view(view)
        self._remember_recent_file(view.file_path)
        self._show_current_document()
        return True

    def restore_session(self) -> None:
        for path in self._preferences.session_files:
            if path.is_file():
                self.open_path(path)
        active_file = self._preferences.session_active_file
        active_view = self._find_open_document(active_file) if active_file else None
        if active_view:
            self.tabs.select_view(active_view)

    def save_document(self, view: DocumentView) -> bool:
        if view.file_path is None:
            return self.save_document_as(view)
        return self._write_document(view, view.file_path)

    def save_document_as(self, view: DocumentView) -> bool:
        path = self._prompts.choose_save_path(view.file_path, self._document_name(view))
        return path is not None and self._write_document(view, path)

    def close_document(self, view: DocumentView) -> None:
        if not self._confirm_close(view):
            return
        if view.file_path:
            self._closed_files.append(view.file_path)
        if len(self.tabs.views) > 1:
            self.tabs.remove_view(view)
        elif view.is_blank:
            self.close()
        else:
            self._add_document()
            self.tabs.remove_view(view)

    def closeEvent(self, event: QCloseEvent) -> None:
        if not all(self._confirm_close(view) for view in self.tabs.views):
            event.ignore()
            return
        self.setWindowState(self.windowState() & ~Qt.WindowState.WindowFullScreen)
        self._preferences.window_geometry = self.saveGeometry()
        self._preferences.session_files = [view.file_path for view in self.tabs.views if view.file_path]
        self._preferences.session_active_file = self._view.file_path
        event.accept()

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslateUi(self)
            self._retranslate_tool_buttons()
            for view in self.tabs.views:
                self._show_document_state(view)
        elif event.type() == QEvent.Type.ActivationChange and self.isActiveWindow():
            QTimer.singleShot(0, self, self._check_disk_changes)
        super().changeEvent(event)

    @property
    def _view(self) -> DocumentView:
        return self.tabs.current_view

    @property
    def _editor(self) -> TextEditor:
        return self._view.editor

    @cached_property
    def _printer(self) -> QPrinter:
        return QPrinter(QPrinter.PrinterMode.HighResolution)

    def _document_name(self, view: DocumentView) -> str:
        return view.file_path.name if view.file_path else self.tr("Untitled")

    def _create_view(self) -> DocumentView:
        view = DocumentView()
        editor = view.editor
        self._configure_editor(editor)
        view.set_colors(self._colors)
        editor.set_zoom(self._zoom_percent)
        view.state_changed.connect(partial(self._show_document_state, view))
        editor.zoom_changed.connect(self._set_zoom)
        editor.files_dropped.connect(self._open_paths)
        editor.cursorPositionChanged.connect(self._show_cursor_position)
        editor.selectionChanged.connect(self._show_counts)
        editor.textChanged.connect(self._schedule_word_count)
        for signal in (editor.undoAvailable, editor.redoAvailable, editor.copyAvailable):
            signal.connect(self._refresh_edit_actions)
        return view

    def _attach_view(self, view: DocumentView) -> None:
        self.tabs.add_view(view)
        self._show_document_state(view)

    def _add_document(self) -> None:
        self._attach_view(self._create_view())

    def _configure_editor(self, editor: TextEditor) -> None:
        editor.set_base_font(with_language_fallback(self._preferences.font))
        editor.set_tab_width(self._preferences.tab_width)
        editor.set_word_wrap(self._preferences.word_wrap)
        editor.set_line_numbers_visible(self._preferences.line_numbers)

    def _connect_tabs(self) -> None:
        self.tabs.current_changed.connect(self._show_current_document)
        self.tabs.close_requested.connect(self.close_document)
        self.tabs.new_tab_requested.connect(self._open_new_tab)
        self._search_button.clicked.connect(self.action_find.trigger)
        self._preview_button.setCheckable(True)
        self._preview_button.clicked.connect(self.action_markdown_preview.trigger)
        self._settings_button.clicked.connect(self.action_settings.trigger)

    def _connect_file_actions(self) -> None:
        self.action_new_tab.triggered.connect(self._open_new_tab)
        self.action_new_window.triggered.connect(self.new_window_requested)
        self.action_open.triggered.connect(self._choose_files_to_open)
        self.recent_files_menu.aboutToShow.connect(self._populate_recent_files_menu)
        self.action_reopen_tab.triggered.connect(self._reopen_closed_file)
        self.file_menu.aboutToShow.connect(self._refresh_file_actions)
        self.action_save.triggered.connect(lambda: self.save_document(self._view))
        self.action_save_as.triggered.connect(lambda: self.save_document_as(self._view))
        self.action_save_all.triggered.connect(self._save_all_documents)
        self.action_export_pdf.triggered.connect(self._export_pdf)
        self.action_page_setup.triggered.connect(self._open_page_setup)
        self.action_print.triggered.connect(self._print_document)
        self.action_settings.triggered.connect(self._open_settings)
        self.action_close_tab.triggered.connect(lambda: self.close_document(self._view))
        self.action_exit.triggered.connect(self.close)

    def _connect_edit_actions(self) -> None:
        self.action_undo.triggered.connect(lambda: self._editor.undo())
        self.action_redo.triggered.connect(lambda: self._editor.redo())
        self.action_cut.triggered.connect(lambda: self._editor.cut())
        self.action_copy.triggered.connect(lambda: self._editor.copy())
        self.action_paste.triggered.connect(lambda: self._editor.paste())
        self.action_delete.triggered.connect(lambda: self._editor.delete_forward())
        self.action_find.triggered.connect(lambda: self._search.open_bar(replace_mode=False))
        self.action_find_next.triggered.connect(lambda: self._search.find(backward=False))
        self.action_find_previous.triggered.connect(lambda: self._search.find(backward=True))
        self.action_replace.triggered.connect(lambda: self._search.open_bar(replace_mode=True))
        self.action_go_to_line.triggered.connect(self._go_to_line)
        self.action_select_all.triggered.connect(lambda: self._editor.selectAll())
        self.action_insert_date_time.triggered.connect(self._insert_date_time)
        QGuiApplication.clipboard().dataChanged.connect(self._refresh_edit_actions)

    def _connect_text_actions(self) -> None:
        self._connect_selection_transform(self.action_uppercase.triggered, str.upper)
        self._connect_selection_transform(self.action_lowercase.triggered, str.lower)
        self._connect_selection_transform(self.action_title_case.triggered, to_title_case)
        self._connect_lines_transform(self.action_sort_lines.triggered, sort_lines)
        self._connect_lines_transform(self.action_remove_duplicates.triggered, remove_duplicate_lines)
        self._connect_lines_transform(self.action_trim_spaces.triggered, trim_trailing_spaces)
        self.action_duplicate_line.triggered.connect(lambda: self._editor.duplicate_lines())
        self.action_move_line_up.triggered.connect(lambda: self._editor.move_lines_up())
        self.action_move_line_down.triggered.connect(lambda: self._editor.move_lines_down())
        self.action_delete_line.triggered.connect(lambda: self._editor.delete_lines())

    def _connect_selection_transform(self, triggered: Signal, transform: Callable[[str], str]) -> None:
        triggered.connect(lambda: self._editor.transform_selection(transform))

    def _connect_lines_transform(self, triggered: Signal, transform: Callable[[str], str]) -> None:
        triggered.connect(lambda: self._editor.transform_lines(transform))

    def _connect_view_actions(self) -> None:
        self.action_markdown_preview.toggled.connect(self._set_preview_visible)
        self.action_zoom_in.triggered.connect(lambda: self._editor.zoom_in())
        self.action_zoom_out.triggered.connect(lambda: self._editor.zoom_out())
        self.action_reset_zoom.triggered.connect(lambda: self._editor.reset_zoom())
        self.action_word_wrap.toggled.connect(self._set_word_wrap)
        self.action_line_numbers.toggled.connect(self._set_line_numbers_visible)
        self.action_status_bar.toggled.connect(self._set_status_bar_visible)
        self.action_full_screen.toggled.connect(self._set_full_screen)

    def _connect_help_actions(self) -> None:
        self.action_about.triggered.connect(self._show_about)
        self.action_about_qt.triggered.connect(QApplication.aboutQt)

    def _connect_status_bar(self) -> None:
        self.status_bar.go_to_line_requested.connect(self._go_to_line)
        self.status_bar.reset_zoom_requested.connect(self.action_reset_zoom.trigger)
        self.status_bar.line_ending_selected.connect(self._set_line_ending)
        self.status_bar.encoding_selected.connect(self._set_encoding)

    def _open_new_tab(self) -> None:
        self._add_document()
        self._editor.setFocus()

    def _choose_files_to_open(self) -> None:
        directory = self._view.file_path.parent if self._view.file_path else None
        self._open_paths(self._prompts.choose_files_to_open(directory))

    def _open_paths(self, paths: list[Path]) -> None:
        for path in paths:
            self.open_path(path)

    def _reopen_closed_file(self) -> None:
        if self._closed_files:
            self.open_path(self._closed_files.pop())

    def _find_open_document(self, path: Path) -> DocumentView | None:
        return next((view for view in self.tabs.views if view.file_path and is_same_path(view.file_path, path)), None)

    def _write_document(self, view: DocumentView, path: Path) -> bool:
        try:
            view.save(path)
        except UnencodableTextError as error:
            if not self._prompts.confirm_switch_to_utf8(str(error)):
                return False
            view.set_file_format(replace(view.file_format, encoding=TextEncoding.UTF8))
            return self._write_document(view, path)
        except OSError as error:
            self._prompts.show_save_error(path, error)
            return False
        self._remember_recent_file(view.file_path)
        return True

    def _save_all_documents(self) -> None:
        for view in self.tabs.views:
            if view.is_modified and not self.save_document(view):
                return

    def _confirm_close(self, view: DocumentView) -> bool:
        if not view.is_modified:
            return True
        self.tabs.select_view(view)
        decision = self._prompts.ask_to_save(self._document_name(view))
        if decision is SaveDecision.SAVE:
            return self.save_document(view)
        return decision is SaveDecision.DISCARD

    def _check_disk_changes(self) -> None:
        view = self._view
        if not self.isVisible() or not view.has_changed_on_disk():
            return
        view.acknowledge_disk_changes()
        if self._prompts.confirm_reload(self._document_name(view), view.is_modified):
            self._reload_document(view)

    def _reload_document(self, view: DocumentView) -> None:
        line = view.editor.cursor_line
        try:
            view.load(view.file_path)
        except OSError as error:
            self._prompts.show_open_error(view.file_path, error)
            return
        view.editor.go_to_line(min(line, view.editor.line_count))

    def _show_current_document(self) -> None:
        self._search.set_editor(self._editor)
        self.action_markdown_preview.setChecked(self._view.is_preview_visible)
        self._preview_button.setChecked(self._view.is_preview_visible)
        self._show_document_state(self._view)
        self._show_cursor_position()
        self._refresh_word_count()
        self._refresh_edit_actions()
        self._check_disk_changes()

    def _show_document_state(self, view: DocumentView) -> None:
        if view not in self.tabs.views:
            return
        self.tabs.show_view_state(view, self._document_name(view))
        if view is self._view:
            self.setWindowTitle(f"{self._document_name(view)}[*] - {APP_NAME}")
            self.setWindowModified(view.is_modified)
            self.status_bar.show_file_format(view.file_format)

    def _show_cursor_position(self) -> None:
        self.status_bar.show_cursor_position(self._editor.cursor_line, self._editor.cursor_column)

    def _schedule_word_count(self) -> None:
        self._show_counts()
        self._word_count_timer.start()

    def _refresh_word_count(self) -> None:
        self._word_count = count_words(self._editor.text_content)
        self._show_counts()

    def _show_counts(self) -> None:
        editor = self._editor
        self.status_bar.show_counts(self._word_count, editor.character_count, editor.selected_character_count)

    def _refresh_file_actions(self) -> None:
        self.action_save_all.setEnabled(any(view.is_modified for view in self.tabs.views))
        self.recent_files_menu.setEnabled(bool(self._preferences.recent_files))

    def _refresh_edit_actions(self) -> None:
        document = self._editor.document()
        has_selection = self._editor.textCursor().hasSelection()
        self.action_undo.setEnabled(document.isUndoAvailable())
        self.action_redo.setEnabled(document.isRedoAvailable())
        self.action_paste.setEnabled(self._editor.canPaste())
        for action in (self.action_cut, self.action_copy, self.action_delete):
            action.setEnabled(has_selection)

    def _populate_recent_files_menu(self) -> None:
        self.recent_files_menu.clear()
        for position, path in enumerate(self._preferences.recent_files, start=1):
            action = self.recent_files_menu.addAction(f"&{position} {str(path).replace('&', '&&')}")
            action.triggered.connect(partial(self.open_path, path))
        self.recent_files_menu.addSeparator()
        self.recent_files_menu.addAction(self.tr("&Clear list"), self._clear_recent_files)

    def _remember_recent_file(self, path: Path) -> None:
        self._preferences.recent_files = add_recent_file(self._preferences.recent_files, path)

    def _forget_recent_file(self, path: Path) -> None:
        self._preferences.recent_files = remove_recent_file(self._preferences.recent_files, path)

    def _clear_recent_files(self) -> None:
        self._preferences.recent_files = []

    def _printable_document(self, text: str) -> QTextDocument:
        return build_printable_document(text, self._editor.base_font, self._view.is_preview_visible)

    def _export_pdf(self) -> None:
        path = self._prompts.choose_pdf_path(self._view.file_path, self._document_name(self._view))
        if path is None:
            return
        try:
            export_pdf(self._printable_document(self._editor.text_content), path, self._printer.pageLayout())
        except OSError as error:
            self._prompts.show_save_error(path, error)

    def _open_page_setup(self) -> None:
        QPageSetupDialog(self._printer, self).exec()

    def _print_document(self) -> None:
        dialog = QPrintDialog(self._printer, self)
        selection_option = QAbstractPrintDialog.PrintDialogOption.PrintSelection
        dialog.setOption(selection_option, self._editor.textCursor().hasSelection())
        if not dialog.exec():
            return
        prints_selection = self._printer.printRange() == QPrinter.PrintRange.Selection
        text = self._editor.selected_text if prints_selection else self._editor.text_content
        self._printer.setDocName(self._document_name(self._view))
        self._printable_document(text).print_(self._printer)

    def _go_to_line(self) -> None:
        line_number, accepted = QInputDialog.getInt(
            self,
            self.tr("Go to line"),
            self.tr("Line number (1 - {last}):").format(last=self._editor.line_count),
            self._editor.cursor_line,
            1,
            self._editor.line_count,
        )
        if accepted:
            self._editor.go_to_line(line_number)
            self._editor.setFocus()

    def _insert_date_time(self) -> None:
        self._editor.insertPlainText(QLocale().toString(datetime.now(), QLocale.FormatType.ShortFormat))

    def _set_zoom(self, percent: int) -> None:
        self._zoom_percent = percent
        self.status_bar.show_zoom(percent)
        for view in self.tabs.views:
            view.editor.set_zoom(percent)

    def _set_line_ending(self, line_ending: LineEnding) -> None:
        self._view.set_file_format(replace(self._view.file_format, line_ending=line_ending))

    def _set_encoding(self, encoding: TextEncoding) -> None:
        self._view.set_file_format(replace(self._view.file_format, encoding=encoding))

    def _set_preview_visible(self, visible: bool) -> None:
        self._preview_button.setChecked(visible)
        if visible != self._view.is_preview_visible:
            self._view.set_preview_visible(visible)

    def _set_word_wrap(self, enabled: bool) -> None:
        self._preferences.word_wrap = enabled
        for view in self.tabs.views:
            view.editor.set_word_wrap(enabled)

    def _set_line_numbers_visible(self, visible: bool) -> None:
        self._preferences.line_numbers = visible
        for view in self.tabs.views:
            view.editor.set_line_numbers_visible(visible)

    def _set_status_bar_visible(self, visible: bool) -> None:
        self._preferences.status_bar_visible = visible
        self.status_bar.setVisible(visible)

    def _set_full_screen(self, enabled: bool) -> None:
        full_screen = Qt.WindowState.WindowFullScreen
        self.setWindowState(self.windowState() | full_screen if enabled else self.windowState() & ~full_screen)

    def _open_settings(self) -> None:
        if SettingsDialog(self._preferences, self).exec():
            self.preferences_changed.emit()

    def _show_about(self) -> None:
        description = self.tr("A simple, fast notepad for notes, text and Markdown files.")
        QMessageBox.about(
            self,
            self.tr("About Notepy"),
            f"<h2>{APP_NAME} {VERSION}</h2><p>{description}</p>"
            f"<p>Python {platform.python_version()} · PySide6 {PySide6.__version__}</p>"
            f'<p><a href="{REPOSITORY_URL}">{REPOSITORY_URL}</a></p>',
        )

    def _retranslate_tool_buttons(self) -> None:
        for button, action in (
            (self._search_button, self.action_find),
            (self._preview_button, self.action_markdown_preview),
            (self._settings_button, self.action_settings),
        ):
            button.setToolTip(action.toolTip())
            button.setAccessibleName(action.toolTip())

    def _restore_geometry(self) -> None:
        geometry = self._preferences.window_geometry
        if geometry is not None:
            self.restoreGeometry(geometry)
