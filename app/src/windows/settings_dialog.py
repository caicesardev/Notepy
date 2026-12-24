from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QDialog, QWidget

from src.models.language import Language
from src.models.theme import Theme
from src.settings.preferences import Preferences
from ui.SettingsDialog_ui import Ui_SettingsDialog

REGULAR_STYLE = "Regular"


class SettingsDialog(QDialog, Ui_SettingsDialog):
    def __init__(self, preferences: Preferences, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setupUi(self)
        self._preferences = preferences
        self._populate_languages()
        self._populate_themes()
        self._load_preferences()
        self._connect_signals()

    def accept(self) -> None:
        self._preferences.language = Language.from_code(self.language_combo.currentData())
        self._preferences.theme = Theme.from_key(self.theme_combo.currentData())
        self._preferences.restore_session = self.restore_session_check.isChecked()
        self._preferences.font = self._selected_font()
        self._preferences.tab_width = self.tab_width_spin.value()
        super().accept()

    def _populate_languages(self) -> None:
        self.language_combo.addItem(self.tr("System language"), "")
        for language in Language:
            self.language_combo.addItem(language.native_name, language.code)

    def _populate_themes(self) -> None:
        self.theme_combo.addItem(self.tr("Use system setting"), Theme.SYSTEM.key)
        self.theme_combo.addItem(self.tr("Light"), Theme.LIGHT.key)
        self.theme_combo.addItem(self.tr("Dark"), Theme.DARK.key)
        self.theme_combo.addItem(self.tr("Legal pad"), Theme.PAPER.key)

    def _load_preferences(self) -> None:
        language = self._preferences.language
        self.language_combo.setCurrentIndex(self.language_combo.findData(language.code if language else ""))
        self.theme_combo.setCurrentIndex(self.theme_combo.findData(self._preferences.theme.key))
        self.restore_session_check.setChecked(self._preferences.restore_session)
        self.tab_width_spin.setValue(self._preferences.tab_width)
        font = self._preferences.font
        self.family_combo.setCurrentFont(font)
        self._populate_styles(font.family(), QFontDatabase.styleString(font))
        self.size_spin.setValue(round(font.pointSizeF()))
        self._refresh_preview()

    def _connect_signals(self) -> None:
        self.family_combo.currentFontChanged.connect(self._on_family_changed)
        self.style_combo.currentTextChanged.connect(self._refresh_preview)
        self.size_spin.valueChanged.connect(self._refresh_preview)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)

    def _on_family_changed(self, font: QFont) -> None:
        self._populate_styles(font.family(), self.style_combo.currentText())
        self._refresh_preview()

    def _populate_styles(self, family: str, preferred_style: str) -> None:
        styles = QFontDatabase.styles(family) or [REGULAR_STYLE]
        self.style_combo.blockSignals(True)
        self.style_combo.clear()
        self.style_combo.addItems(styles)
        self.style_combo.setCurrentText(preferred_style if preferred_style in styles else self._default_style(styles))
        self.style_combo.blockSignals(False)

    @staticmethod
    def _default_style(styles: list[str]) -> str:
        return REGULAR_STYLE if REGULAR_STYLE in styles else styles[0]

    def _refresh_preview(self) -> None:
        self.preview_label.setFont(self._selected_font())

    def _selected_font(self) -> QFont:
        family = self.family_combo.currentFont().family()
        return QFontDatabase.font(family, self.style_combo.currentText(), self.size_spin.value())
