from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from src.models.language import Language

FALLBACK_FONT_FAMILIES = {
    QLocale.Language.Japanese: "Yu Gothic UI",
    QLocale.Language.Chinese: "Microsoft YaHei UI",
}


class LanguageManager:
    def __init__(self, application: QApplication) -> None:
        self._application = application
        self._translators: list[QTranslator] = []

    def apply(self, language: Language | None) -> None:
        self._remove_translators()
        selected = language or Language.best_match(QLocale.system().uiLanguages())
        QLocale.setDefault(QLocale(selected.code))
        self._application.setFont(with_language_fallback(self._application.font()))
        qt_translations = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
        self._install(f"{qt_translations}/qtbase_{selected.code}.qm")
        self._install(f":/translations/notepy_{selected.code}.qm")

    def _install(self, file_name: str) -> None:
        translator = QTranslator(self._application)
        if translator.load(file_name):
            self._application.installTranslator(translator)
            self._translators.append(translator)

    def _remove_translators(self) -> None:
        for translator in self._translators:
            self._application.removeTranslator(translator)
        self._translators.clear()


def with_language_fallback(font: QFont) -> QFont:
    localized_font = QFont(font)
    fallback_family = FALLBACK_FONT_FAMILIES.get(QLocale().language())
    localized_font.setFamilies([font.family(), fallback_family] if fallback_family else [font.family()])
    return localized_font
