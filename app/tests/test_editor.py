import unittest

from PySide6.QtCore import QUrl
from PySide6.QtGui import QFont

from src.services.text_transforms import sort_lines
from src.services.zoom import MAX_ZOOM_PERCENT
from src.widgets.markdown_preview import local_image_path
from src.widgets.text_editor import TextEditor
from qt_test_case import QtTestCase


class TextEditorTest(QtTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.editor = TextEditor()
        self.editor.setPlainText("one\ntwo\nthree")

    def test_keeps_non_breaking_spaces(self) -> None:
        self.editor.setPlainText("10\u00a0€\nfin")
        self.assertEqual(self.editor.text_content, "10\u00a0€\nfin")

    def test_goes_to_line(self) -> None:
        self.editor.go_to_line(3)
        self.assertEqual((self.editor.cursor_line, self.editor.cursor_column), (3, 1))

    def test_ignores_lines_out_of_range(self) -> None:
        self.editor.go_to_line(2)
        self.editor.go_to_line(99)
        self.assertEqual(self.editor.cursor_line, 2)

    def test_zoom_scales_base_font(self) -> None:
        self.editor.set_base_font(QFont("Consolas", 10))
        self.editor.set_zoom(200)
        self.assertEqual(self.editor.font().pointSizeF(), 20)
        self.editor.reset_zoom()
        self.assertEqual(self.editor.font().pointSizeF(), 10)

    def test_zoom_emits_clamped_percent(self) -> None:
        emitted = []
        self.editor.zoom_changed.connect(emitted.append)
        self.editor.set_zoom(10_000)
        self.assertEqual(emitted, [MAX_ZOOM_PERCENT])

    def test_duplicates_line(self) -> None:
        self.editor.go_to_line(2)
        self.editor.duplicate_lines()
        self.assertEqual(self.editor.text_content, "one\ntwo\ntwo\nthree")

    def test_moves_lines_and_keeps_selection(self) -> None:
        self.editor.go_to_line(3)
        self.editor.move_lines_up()
        self.assertEqual(self.editor.text_content, "one\nthree\ntwo")
        self.assertEqual(self.editor.selected_text, "three")
        self.editor.move_lines_down()
        self.assertEqual(self.editor.text_content, "one\ntwo\nthree")
        self.assertEqual(self.editor.selected_text, "three")

    def test_does_not_move_lines_past_the_edges(self) -> None:
        self.editor.go_to_line(1)
        self.editor.move_lines_up()
        self.editor.go_to_line(3)
        self.editor.move_lines_down()
        self.assertEqual(self.editor.text_content, "one\ntwo\nthree")

    def test_deletes_first_last_and_only_line(self) -> None:
        self.editor.go_to_line(3)
        self.editor.delete_lines()
        self.assertEqual(self.editor.text_content, "one\ntwo")
        self.editor.go_to_line(1)
        self.editor.delete_lines()
        self.assertEqual(self.editor.text_content, "two")
        self.editor.delete_lines()
        self.assertEqual(self.editor.text_content, "")

    def test_transforms_selection_with_emoji(self) -> None:
        self.editor.setPlainText("😀 abc")
        self.editor.selectAll()
        self.editor.transform_selection(str.upper)
        self.assertEqual(self.editor.text_content, "😀 ABC")
        self.assertEqual(self.editor.selected_text, "😀 ABC")

    def test_transforms_word_under_cursor(self) -> None:
        self.editor.transform_selection(str.upper)
        self.assertEqual(self.editor.text_content, "ONE\ntwo\nthree")

    def test_sorts_whole_document_in_one_undo_step(self) -> None:
        self.editor.transform_lines(sort_lines)
        self.assertEqual(self.editor.text_content, "one\nthree\ntwo")
        self.editor.undo()
        self.assertEqual(self.editor.text_content, "one\ntwo\nthree")

    def test_sorts_only_selected_lines(self) -> None:
        self.editor.setPlainText("c\nb\na")
        self.editor.select_range(0, 4)
        self.editor.transform_lines(sort_lines)
        self.assertEqual(self.editor.text_content, "b\nc\na")


class MarkdownPreviewTest(QtTestCase):
    def test_loads_only_images_inside_the_document_directory(self) -> None:
        image = self.write_file("photo.png")
        self.assertEqual(local_image_path(QUrl("photo.png"), self.directory), image)
        for address in (
            "../photo.png",
            "//server/share/photo.png",
            r"\\server\share\photo.png",
            "https://example.com/photo.png",
            QUrl.fromLocalFile(str(image)).toString(),
        ):
            with self.subTest(address=address):
                self.assertIsNone(local_image_path(QUrl(address), self.directory))


if __name__ == "__main__":
    unittest.main()
