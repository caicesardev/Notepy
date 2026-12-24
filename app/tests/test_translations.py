import re
import unittest
import xml.etree.ElementTree as ElementTree
from collections import Counter
from pathlib import Path

from src.models.language import Language

APP_DIRECTORY = Path(__file__).resolve().parent.parent
PLACEHOLDER = re.compile(r"\{\w+\}")
MNEMONIC = re.compile(r"&(\w)")


def load_messages(language: Language) -> dict[tuple[str, str], str]:
    root = ElementTree.parse(APP_DIRECTORY / "translations" / f"notepy_{language.code}.ts")
    return {
        (context.findtext("name"), message.findtext("source")): message.findtext("translation")
        for context in root.iter("context")
        for message in context.iter("message")
    }


def menu_action_texts() -> dict[str, list[str]]:
    root = ElementTree.parse(APP_DIRECTORY / "ui" / "MainWindow.ui")
    texts = {action.get("name"): action.findtext("property[@name='text']/string") for action in root.iter("action")}
    menus = {menu.get("name"): menu for menu in root.iter("widget") if menu.get("class") == "QMenu"}
    texts |= {name: menu.findtext("property[@name='title']/string") for name, menu in menus.items()}
    return {
        name: [texts[item.get("name")] for item in menu.findall("addaction") if item.get("name") != "separator"]
        for name, menu in menus.items()
    }


class TranslationsTest(unittest.TestCase):
    TRANSLATED = [language for language in Language if language is not Language.ENGLISH]

    def test_every_message_is_translated_with_its_placeholders(self) -> None:
        for language in self.TRANSLATED:
            for (_, source), translation in load_messages(language).items():
                with self.subTest(language=language.code, source=source):
                    self.assertTrue(translation)
                    self.assertCountEqual(PLACEHOLDER.findall(translation), PLACEHOLDER.findall(source))

    def test_menu_mnemonics_are_unique(self) -> None:
        for language in Language:
            messages = {} if language is Language.ENGLISH else load_messages(language)
            for menu, sources in menu_action_texts().items():
                texts = [messages.get(("MainWindow", source), source) for source in sources]
                letters = Counter(letter.lower() for text in texts for letter in MNEMONIC.findall(text))
                with self.subTest(language=language.code, menu=menu):
                    self.assertEqual([letter for letter, count in letters.items() if count > 1], [])


class LanguageTest(unittest.TestCase):
    def test_matches_regional_variants(self) -> None:
        self.assertIs(Language.best_match(["es-MX"]), Language.SPANISH)
        self.assertIs(Language.best_match(["pt-PT"]), Language.PORTUGUESE)
        self.assertIs(Language.best_match(["zh-Hans-CN"]), Language.CHINESE)

    def test_prefers_first_supported_language(self) -> None:
        self.assertIs(Language.best_match(["nl-NL", "de-DE", "en-US"]), Language.GERMAN)
        self.assertIs(Language.best_match(["nl-NL"]), Language.ENGLISH)


if __name__ == "__main__":
    unittest.main()
