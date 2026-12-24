from pathlib import Path

from PySide6.QtCore import QByteArray, QSettings
from PySide6.QtGui import QFont

from constants import APP_NAME
from src.models.language import Language
from src.models.theme import Theme

DEFAULT_FONT_FAMILY = "Consolas"
DEFAULT_FONT_POINT_SIZE = 11
DEFAULT_TAB_WIDTH = 4

LANGUAGE_KEY = "general/language"
RESTORE_SESSION_KEY = "general/restore_session"
THEME_KEY = "appearance/theme"
FONT_KEY = "editor/font"
TAB_WIDTH_KEY = "editor/tab_width"
WORD_WRAP_KEY = "editor/word_wrap"
LINE_NUMBERS_KEY = "editor/line_numbers"
STATUS_BAR_VISIBLE_KEY = "window/status_bar_visible"
WINDOW_GEOMETRY_KEY = "window/geometry"
RECENT_FILES_KEY = "files/recent"
SESSION_FILES_KEY = "session/files"
SESSION_ACTIVE_FILE_KEY = "session/active_file"


class Preferences:
    def __init__(self, settings: QSettings | None = None) -> None:
        self._settings = settings or QSettings(APP_NAME, "Preferences")

    @property
    def language(self) -> Language | None:
        return Language.from_code(str(self._settings.value(LANGUAGE_KEY, "")))

    @language.setter
    def language(self, language: Language | None) -> None:
        self._settings.setValue(LANGUAGE_KEY, language.code if language else "")

    @property
    def restore_session(self) -> bool:
        return self._flag(RESTORE_SESSION_KEY, default=True)

    @restore_session.setter
    def restore_session(self, enabled: bool) -> None:
        self._settings.setValue(RESTORE_SESSION_KEY, enabled)

    @property
    def theme(self) -> Theme:
        return Theme.from_key(str(self._settings.value(THEME_KEY, Theme.SYSTEM.key)))

    @theme.setter
    def theme(self, theme: Theme) -> None:
        self._settings.setValue(THEME_KEY, theme.key)

    @property
    def font(self) -> QFont:
        font = QFont(DEFAULT_FONT_FAMILY, DEFAULT_FONT_POINT_SIZE)
        stored = str(self._settings.value(FONT_KEY, "") or "")
        if stored:
            font.fromString(stored)
        return font

    @font.setter
    def font(self, font: QFont) -> None:
        self._settings.setValue(FONT_KEY, font.toString())

    @property
    def tab_width(self) -> int:
        return int(self._settings.value(TAB_WIDTH_KEY, DEFAULT_TAB_WIDTH, type=int))

    @tab_width.setter
    def tab_width(self, width: int) -> None:
        self._settings.setValue(TAB_WIDTH_KEY, width)

    @property
    def word_wrap(self) -> bool:
        return self._flag(WORD_WRAP_KEY, default=True)

    @word_wrap.setter
    def word_wrap(self, enabled: bool) -> None:
        self._settings.setValue(WORD_WRAP_KEY, enabled)

    @property
    def line_numbers(self) -> bool:
        return self._flag(LINE_NUMBERS_KEY, default=True)

    @line_numbers.setter
    def line_numbers(self, enabled: bool) -> None:
        self._settings.setValue(LINE_NUMBERS_KEY, enabled)

    @property
    def status_bar_visible(self) -> bool:
        return self._flag(STATUS_BAR_VISIBLE_KEY, default=True)

    @status_bar_visible.setter
    def status_bar_visible(self, visible: bool) -> None:
        self._settings.setValue(STATUS_BAR_VISIBLE_KEY, visible)

    @property
    def window_geometry(self) -> QByteArray | None:
        geometry = self._settings.value(WINDOW_GEOMETRY_KEY)
        return geometry if isinstance(geometry, QByteArray) else None

    @window_geometry.setter
    def window_geometry(self, geometry: QByteArray) -> None:
        self._settings.setValue(WINDOW_GEOMETRY_KEY, geometry)

    @property
    def recent_files(self) -> list[Path]:
        return self._paths(RECENT_FILES_KEY)

    @recent_files.setter
    def recent_files(self, paths: list[Path]) -> None:
        self._settings.setValue(RECENT_FILES_KEY, [str(path) for path in paths])

    @property
    def session_files(self) -> list[Path]:
        return self._paths(SESSION_FILES_KEY)

    @session_files.setter
    def session_files(self, paths: list[Path]) -> None:
        self._settings.setValue(SESSION_FILES_KEY, [str(path) for path in paths])

    @property
    def session_active_file(self) -> Path | None:
        stored = str(self._settings.value(SESSION_ACTIVE_FILE_KEY, "") or "")
        return Path(stored) if stored else None

    @session_active_file.setter
    def session_active_file(self, path: Path | None) -> None:
        self._settings.setValue(SESSION_ACTIVE_FILE_KEY, str(path) if path else "")

    def _flag(self, key: str, default: bool) -> bool:
        return bool(self._settings.value(key, default, type=bool))

    def _paths(self, key: str) -> list[Path]:
        return [Path(path) for path in self._settings.value(key, [], type=list) or []]
