from pathlib import Path

from PySide6.QtCore import QPoint

from src.models.theme_colors import ThemeColors
from src.services.localization import LanguageManager
from src.services.theming import ThemeManager
from src.settings.preferences import Preferences
from src.windows.main_window import MainWindow

CASCADE_OFFSET = QPoint(30, 30)


class WindowManager:
    def __init__(
        self, preferences: Preferences, theme_manager: ThemeManager, language_manager: LanguageManager
    ) -> None:
        self._preferences = preferences
        self._theme_manager = theme_manager
        self._language_manager = language_manager
        self._windows: list[MainWindow] = []
        theme_manager.colors_changed.connect(self._apply_colors)
        self._apply_appearance()

    @property
    def windows(self) -> list[MainWindow]:
        return list(self._windows)

    def start(self, paths: list[Path]) -> None:
        window = self.open_window()
        if not paths and self._preferences.restore_session:
            window.restore_session()
        for path in paths:
            window.open_path(path)

    def open_window(self) -> MainWindow:
        window = MainWindow(self._preferences, self._theme_manager.colors)
        if self._windows:
            window.move(self._windows[-1].pos() + CASCADE_OFFSET)
        window.new_window_requested.connect(self.open_window)
        window.preferences_changed.connect(self._apply_preferences)
        window.destroyed.connect(lambda: self._windows.remove(window))
        self._windows.append(window)
        window.show()
        return window

    def _apply_preferences(self) -> None:
        self._apply_appearance()
        for window in self._windows:
            window.apply_preferences()

    def _apply_appearance(self) -> None:
        self._language_manager.apply(self._preferences.language)
        self._theme_manager.apply(self._preferences.theme)

    def _apply_colors(self, colors: ThemeColors) -> None:
        for window in self._windows:
            window.apply_colors(colors)
