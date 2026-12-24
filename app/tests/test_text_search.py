import unittest

from src.models.search_options import SearchOptions
from src.models.text_match import TextMatch
from src.services.text_search import (
    InvalidSearchPattern,
    find_matches,
    next_match_index,
    previous_match_index,
    replace_matches,
    replacement_for,
)

TEXT = "Hola mundo\nhola Mundo\nholanda"


class FindMatchesTest(unittest.TestCase):
    def test_ignores_case_by_default(self) -> None:
        self.assertEqual(len(find_matches(TEXT, SearchOptions("hola"))), 3)

    def test_respects_case(self) -> None:
        self.assertEqual(find_matches(TEXT, SearchOptions("Hola", case_sensitive=True)), [TextMatch(0, 4)])

    def test_skips_partial_words(self) -> None:
        self.assertEqual(len(find_matches(TEXT, SearchOptions("hola", whole_words=True))), 2)

    def test_treats_plain_text_literally(self) -> None:
        self.assertEqual(find_matches("a.b axb", SearchOptions("a.b")), [TextMatch(0, 3)])

    def test_supports_regular_expressions_per_line(self) -> None:
        self.assertEqual(len(find_matches(TEXT, SearchOptions(r"^hola", use_regex=True))), 3)

    def test_ignores_empty_searches_and_empty_matches(self) -> None:
        self.assertEqual(find_matches(TEXT, SearchOptions("")), [])
        self.assertEqual(find_matches(TEXT, SearchOptions("x*", use_regex=True)), [])

    def test_rejects_invalid_expressions(self) -> None:
        with self.assertRaises(InvalidSearchPattern):
            find_matches(TEXT, SearchOptions("(", use_regex=True))

    def test_reports_utf16_positions_after_emoji(self) -> None:
        self.assertEqual(find_matches("😀 nota", SearchOptions("nota")), [TextMatch(3, 7)])


class MatchNavigationTest(unittest.TestCase):
    MATCHES = [TextMatch(0, 4), TextMatch(10, 14), TextMatch(20, 24)]

    def test_wraps_forward(self) -> None:
        self.assertEqual(next_match_index(self.MATCHES, 4), 1)
        self.assertEqual(next_match_index(self.MATCHES, 24), 0)

    def test_wraps_backward(self) -> None:
        self.assertEqual(previous_match_index(self.MATCHES, 20), 1)
        self.assertEqual(previous_match_index(self.MATCHES, 0), 2)

    def test_has_no_index_without_matches(self) -> None:
        self.assertIsNone(next_match_index([], 0))
        self.assertIsNone(previous_match_index([], 0))


class ReplaceMatchesTest(unittest.TestCase):
    def test_replaces_every_match(self) -> None:
        self.assertEqual(replace_matches("a b a", SearchOptions("a"), "aa"), ("aa b aa", 2))

    def test_keeps_backslashes_in_plain_replacements(self) -> None:
        self.assertEqual(replace_matches("a", SearchOptions("a"), r"\1"), (r"\1", 1))

    def test_expands_groups(self) -> None:
        options = SearchOptions(r"(\w+)@(\w+)", use_regex=True)
        self.assertEqual(replace_matches("ana@casa", options, r"\2 \1"), ("casa ana", 1))
        self.assertEqual(replacement_for("ana@casa", TextMatch(0, 8), options, r"\2 \1"), "casa ana")

    def test_expands_single_match_using_surrounding_text(self) -> None:
        options = SearchOptions(r"(?<=x)(b)", use_regex=True)
        self.assertEqual(replacement_for("axb", TextMatch(2, 3), options, r"[\1]"), "[b]")

    def test_rejects_unknown_groups(self) -> None:
        with self.assertRaises(InvalidSearchPattern):
            replace_matches("a", SearchOptions("a", use_regex=True), r"\9")

    def test_preserves_emoji(self) -> None:
        self.assertEqual(replace_matches("😀 a", SearchOptions("a"), "🎉"), ("😀 🎉", 1))


if __name__ == "__main__":
    unittest.main()
