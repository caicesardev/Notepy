import unittest
from pathlib import Path

from src.models.theme import Theme
from src.models.theme_colors import DARK_COLORS, LIGHT_COLORS, PAPER_COLORS
from src.services.recent_files import MAX_RECENT_FILES, add_recent_file, remove_recent_file
from src.services.text_statistics import count_words
from src.services.text_transforms import remove_duplicate_lines, sort_lines, to_title_case, trim_trailing_spaces
from src.services.zoom import MAX_ZOOM_PERCENT, MIN_POINT_SIZE, MIN_ZOOM_PERCENT, clamp_zoom, zoomed_point_size
from src.windows.document_prompts import with_default_suffix

MIN_TEXT_CONTRAST = 4.5


def relative_luminance(color: str) -> float:
    channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    red, green, blue = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(first: str, second: str) -> float:
    darker, lighter = sorted((relative_luminance(first), relative_luminance(second)))
    return (lighter + 0.05) / (darker + 0.05)


class ZoomTest(unittest.TestCase):
    def test_clamps_zoom_to_supported_range(self) -> None:
        self.assertEqual(clamp_zoom(0), MIN_ZOOM_PERCENT)
        self.assertEqual(clamp_zoom(150), 150)
        self.assertEqual(clamp_zoom(9000), MAX_ZOOM_PERCENT)

    def test_scales_point_size(self) -> None:
        self.assertEqual(zoomed_point_size(12, 150), 18)
        self.assertEqual(zoomed_point_size(6, 10), MIN_POINT_SIZE)


class RecentFilesTest(unittest.TestCase):
    def test_moves_reopened_file_to_top(self) -> None:
        recent = [Path("a.txt"), Path("b.txt")]
        self.assertEqual(add_recent_file(recent, Path("b.txt")), [Path("b.txt"), Path("a.txt")])

    def test_limits_history_length(self) -> None:
        recent = [Path(f"{index}.txt") for index in range(MAX_RECENT_FILES)]
        updated = add_recent_file(recent, Path("new.txt"))
        self.assertEqual(len(updated), MAX_RECENT_FILES)
        self.assertEqual(updated[0], Path("new.txt"))

    def test_removes_file(self) -> None:
        self.assertEqual(remove_recent_file([Path("a.txt"), Path("b.txt")], Path("a.txt")), [Path("b.txt")])


class TextTransformsTest(unittest.TestCase):
    def test_capitalizes_words_with_apostrophes(self) -> None:
        self.assertEqual(to_title_case("it's l’élan DE otoño"), "It's L’élan De Otoño")

    def test_sorts_lines_ignoring_case(self) -> None:
        self.assertEqual(sort_lines("b\nA\nc"), "A\nb\nc")

    def test_removes_duplicates_keeping_order(self) -> None:
        self.assertEqual(remove_duplicate_lines("b\na\nb"), "b\na")

    def test_trims_trailing_spaces(self) -> None:
        self.assertEqual(trim_trailing_spaces("  a \t\nb  "), "  a\nb")

    def test_counts_words(self) -> None:
        self.assertEqual(count_words(" one  two\nthree "), 3)

    def test_counts_each_chinese_or_japanese_character(self) -> None:
        self.assertEqual(count_words("归还两本书。"), 5)
        self.assertEqual(count_words("Python で書く"), 4)


class FileNamesTest(unittest.TestCase):
    def test_adds_suffix_only_when_missing(self) -> None:
        self.assertEqual(with_default_suffix(Path("note"), ".txt"), Path("note.txt"))
        self.assertEqual(with_default_suffix(Path("note.md"), ".txt"), Path("note.md"))
        self.assertEqual(with_default_suffix(Path("note"), ""), Path("note"))


class ThemeTest(unittest.TestCase):
    def test_falls_back_to_system_theme(self) -> None:
        self.assertIs(Theme.from_key("dark"), Theme.DARK)
        self.assertIs(Theme.from_key("unknown"), Theme.SYSTEM)

    def test_text_is_readable_in_every_theme(self) -> None:
        for colors in (LIGHT_COLORS, DARK_COLORS, PAPER_COLORS):
            pairs = {
                "text on base": (colors.text, colors.base),
                "text on selection": (colors.text, colors.selection),
                "text on match": (colors.text, colors.match),
                "text on current match": (colors.text, colors.current_match),
                "muted on window": (colors.muted, colors.window),
                "muted on base": (colors.muted, colors.base),
                "accent text on accent": (colors.accent_text, colors.accent),
            }
            for name, (foreground, background) in pairs.items():
                with self.subTest(pair=name, background=background):
                    self.assertGreaterEqual(contrast(foreground, background), MIN_TEXT_CONTRAST)


if __name__ == "__main__":
    unittest.main()
