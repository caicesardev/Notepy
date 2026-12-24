import os
import unittest
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from src.models.language import Language
from src.models.line_ending import LineEnding
from src.models.text_encoding import TextEncoding
from src.models.theme import Theme
from src.models.theme_colors import PAPER_COLORS
from src.services.localization import LanguageManager
from src.services.theming import ThemeManager
from src.windows.document_prompts import SaveDecision
from src.windows.window_manager import WindowManager
from qt_test_case import QtTestCase


class PromptsStub:
    def __init__(self) -> None:
        self.decision = SaveDecision.CANCEL
        self.save_path: Path | None = None
        self.accepts = True
        self.errors: list[Path] = []

    def choose_save_path(self, *_: object) -> Path | None:
        return self.save_path

    def choose_pdf_path(self, *_: object) -> Path | None:
        return self.save_path

    def ask_to_save(self, _: str) -> SaveDecision:
        return self.decision

    def confirm_reload(self, *_: object) -> bool:
        return self.accepts

    def confirm_switch_to_utf8(self, _: str) -> bool:
        return self.accepts

    def show_open_error(self, path: Path, _: OSError) -> None:
        self.errors.append(path)

    show_save_error = show_open_error


class MainWindowTest(QtTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.preferences.language = Language.ENGLISH
        self.theme_manager = ThemeManager(self.application)
        self.addCleanup(self.theme_manager.deleteLater)
        self.language_manager = LanguageManager(self.application)
        self.addCleanup(self.language_manager.apply, Language.ENGLISH)
        self.manager = WindowManager(self.preferences, self.theme_manager, self.language_manager)
        self.window = self.manager.open_window()
        self.prompts = PromptsStub()
        self.window._prompts = self.prompts
        self.addCleanup(self.close_windows)

    def close_windows(self) -> None:
        self.prompts.decision = SaveDecision.DISCARD
        for window in self.manager.windows:
            window.close()
        self.application.processEvents()

    @property
    def editor(self):
        return self.window.tabs.current_view.editor

    @property
    def tab_names(self) -> list[str]:
        bar = self.window.tabs._bar
        return [bar.tabText(index) for index in range(bar.count())]

    def test_reuses_blank_tab_and_focuses_open_files(self) -> None:
        first, second = self.write_file("a.txt"), self.write_file("b.txt")
        self.window.open_path(first)
        self.window.open_path(second)
        self.window.open_path(first)
        self.assertEqual(self.tab_names, ["a.txt", "b.txt"])
        self.assertEqual(self.window.tabs.current_view.file_path, first)

    def test_marks_modified_documents_until_undone(self) -> None:
        self.window.open_path(self.write_file("a.txt"))
        self.editor.insertPlainText("x")
        self.assertEqual(self.tab_names, ["● a.txt"])
        self.assertTrue(self.window.isWindowModified())
        self.editor.undo()
        self.assertEqual(self.tab_names, ["a.txt"])

    def test_saves_with_chosen_format(self) -> None:
        path = self.write_file("a.txt", b"one\r\ntwo")
        self.window.open_path(path)
        self.window._set_line_ending(LineEnding.UNIX)
        self.assertTrue(self.window.tabs.current_view.is_modified)
        self.window.action_save.trigger()
        self.assertEqual(path.read_bytes(), b"one\ntwo")
        self.assertFalse(self.window.tabs.current_view.is_modified)

    def test_offers_utf8_instead_of_losing_characters(self) -> None:
        path = self.write_file("a.txt", "café".encode("cp1252"))
        self.window.open_path(path)
        self.editor.insertPlainText("→")
        self.prompts.accepts = False
        self.assertFalse(self.window.save_document(self.window.tabs.current_view))
        self.assertEqual(path.read_bytes(), "café".encode("cp1252"))
        self.prompts.accepts = True
        self.assertTrue(self.window.save_document(self.window.tabs.current_view))
        self.assertEqual(path.read_bytes().decode("utf-8"), "→café")
        self.assertIs(self.window.tabs.current_view.file_format.encoding, TextEncoding.UTF8)

    def test_cancelling_keeps_the_window_open(self) -> None:
        self.editor.insertPlainText("draft")
        self.assertFalse(self.window.close())
        self.prompts.decision = SaveDecision.SAVE
        self.assertFalse(self.window.close())
        self.prompts.save_path = self.directory / "draft.txt"
        self.assertTrue(self.window.close())
        self.assertEqual(self.prompts.save_path.read_bytes(), b"draft")

    def test_closing_the_last_document_leaves_a_blank_tab(self) -> None:
        path = self.write_file("a.txt")
        self.window.open_path(path)
        self.window.action_close_tab.trigger()
        self.assertEqual(self.tab_names, ["Untitled"])
        self.window.action_reopen_tab.trigger()
        self.assertEqual(self.tab_names, ["a.txt"])

    def test_moving_tabs_keeps_their_documents(self) -> None:
        for name in ("a.txt", "b.txt", "c.txt"):
            self.window.open_path(self.write_file(name))
        self.window.tabs._bar.moveTab(0, 2)
        self.assertEqual([view.file_path.name for view in self.window.tabs.views], ["b.txt", "c.txt", "a.txt"])
        self.window.tabs._bar.setCurrentIndex(0)
        self.assertEqual(self.window.tabs.current_view.file_path.name, "b.txt")

    def test_is_ready_to_type_in_every_new_tab(self) -> None:
        self.window.activateWindow()
        QTest.qWaitForWindowActive(self.window)
        self.assertTrue(self.editor.hasFocus())
        self.window.action_new_tab.trigger()
        self.assertTrue(self.editor.hasFocus())
        self.window.open_path(self.write_file("a.txt"))
        self.assertTrue(self.editor.hasFocus())

    def test_switches_tabs_with_the_keyboard(self) -> None:
        for name in ("a.txt", "b.txt"):
            self.window.open_path(self.write_file(name))
        self.window.activateWindow()
        QTest.qWaitForWindowActive(self.window)
        QTest.keyClick(self.editor, Qt.Key.Key_Tab, Qt.KeyboardModifier.ControlModifier)
        self.assertEqual(self.window.tabs.current_view.file_path.name, "a.txt")
        self.assertEqual(self.editor.text_content, "content")
        modifiers = Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier
        QTest.keyClick(self.editor, Qt.Key.Key_Backtab, modifiers)
        self.assertEqual(self.window.tabs.current_view.file_path.name, "b.txt")

    def test_reports_missing_files_without_opening_tabs(self) -> None:
        missing = self.directory / "missing.txt"
        self.assertFalse(self.window.open_path(missing))
        self.assertEqual(self.prompts.errors, [missing])
        self.assertEqual(self.tab_names, ["Untitled"])

    def test_restores_the_previous_session(self) -> None:
        paths = [self.write_file("a.txt"), self.write_file("b.txt")]
        for path in paths:
            self.window.open_path(path)
        self.window.tabs.select_view(self.window.tabs.views[0])
        self.window.close()
        self.application.processEvents()
        self.manager.start([])
        window = self.manager.windows[-1]
        self.assertEqual([view.file_path for view in window.tabs.views], paths)
        self.assertEqual(window.tabs.current_view.file_path, paths[0])

    def test_reloads_files_changed_by_other_programs(self) -> None:
        path = self.write_file("a.txt", b"old")
        self.window.open_path(path)
        path.write_bytes(b"new")
        os.utime(path, ns=(1, 1))
        self.window._check_disk_changes()
        self.assertEqual(self.editor.text_content, "new")

    def test_finds_and_replaces_from_the_bar(self) -> None:
        self.editor.setPlainText("one two one")
        self.window.action_replace.trigger()
        bar = self.window.find_bar
        bar.find_edit.setText("one")
        self.assertEqual(bar.result_label.text(), "1 of 2")
        bar.next_button.click()
        self.assertEqual(bar.result_label.text(), "2 of 2")
        bar.replace_edit.setText("1")
        bar.replace_button.click()
        self.assertEqual(self.editor.text_content, "one two 1")
        bar.replace_all_button.click()
        self.assertEqual(self.editor.text_content, "1 two 1")
        self.assertEqual(bar.result_label.text(), "No results")

    def test_reports_invalid_expressions(self) -> None:
        self.window.action_find.trigger()
        self.window.find_bar.regex_button.setChecked(True)
        self.window.find_bar.find_edit.setText("(")
        self.assertEqual(self.window.find_bar.result_label.text(), "Invalid expression")
        self.assertFalse(self.window.find_bar.next_button.isEnabled())

    def test_shares_zoom_between_tabs(self) -> None:
        self.window.action_new_tab.trigger()
        self.window.action_zoom_in.trigger()
        self.window.action_new_tab.trigger()
        self.assertEqual({view.editor.zoom_percent for view in self.window.tabs.views}, {110})

    def test_changes_language_and_theme_live(self) -> None:
        self.preferences.language = Language.SPANISH
        self.preferences.theme = Theme.PAPER
        self.window.preferences_changed.emit()
        self.application.processEvents()
        self.assertEqual(self.window.file_menu.title(), "&Archivo")
        self.assertEqual(self.tab_names, ["Sin título"])
        self.assertEqual(self.theme_manager.colors, PAPER_COLORS)
        self.assertEqual(self.editor._colors, PAPER_COLORS)

    def test_exports_pdf(self) -> None:
        self.editor.setPlainText("# Title")
        self.window.action_markdown_preview.setChecked(True)
        self.prompts.save_path = self.directory / "note.pdf"
        self.window.action_export_pdf.trigger()
        self.assertTrue(self.prompts.save_path.read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
