from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

from src.models.theme import Theme
from src.models.theme_colors import DARK_COLORS, LIGHT_COLORS, PAPER_COLORS, ThemeColors
from src.services.stylesheet import build_stylesheet

APPLICATION_STYLE = "Fusion"


class ThemeManager(QObject):
    colors_changed = Signal(object)

    def __init__(self, application: QApplication) -> None:
        super().__init__(application)
        self._application = application
        self._theme = Theme.SYSTEM
        self.colors = LIGHT_COLORS
        application.setStyle(APPLICATION_STYLE)
        application.styleHints().colorSchemeChanged.connect(self._refresh_colors)

    def apply(self, theme: Theme) -> None:
        self._theme = theme
        self._application.styleHints().setColorScheme(theme.color_scheme)
        self._refresh_colors()

    def _refresh_colors(self) -> None:
        self.colors = self._current_colors()
        self._application.setPalette(build_palette(self.colors))
        self._application.setStyleSheet(build_stylesheet(self.colors))
        self.colors_changed.emit(self.colors)

    def _current_colors(self) -> ThemeColors:
        if self._theme is Theme.PAPER:
            return PAPER_COLORS
        is_dark = self._application.styleHints().colorScheme() == Qt.ColorScheme.Dark
        return DARK_COLORS if is_dark else LIGHT_COLORS


def build_palette(colors: ThemeColors) -> QPalette:
    roles = {
        QPalette.ColorRole.Window: colors.window,
        QPalette.ColorRole.WindowText: colors.text,
        QPalette.ColorRole.Base: colors.base,
        QPalette.ColorRole.AlternateBase: colors.current_line,
        QPalette.ColorRole.Text: colors.text,
        QPalette.ColorRole.Button: colors.raised,
        QPalette.ColorRole.ButtonText: colors.text,
        QPalette.ColorRole.ToolTipBase: colors.raised,
        QPalette.ColorRole.ToolTipText: colors.text,
        QPalette.ColorRole.PlaceholderText: colors.muted,
        QPalette.ColorRole.Highlight: colors.selection,
        QPalette.ColorRole.HighlightedText: colors.text,
        QPalette.ColorRole.Accent: colors.accent,
        QPalette.ColorRole.Link: colors.accent,
    }
    palette = QPalette()
    for role, color in roles.items():
        palette.setColor(role, QColor(color))
    for role in (QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText, QPalette.ColorRole.WindowText):
        palette.setColor(QPalette.ColorGroup.Disabled, role, faded(colors.muted))
    return palette


def faded(color: str) -> QColor:
    result = QColor(color)
    result.setAlphaF(0.55)
    return result
