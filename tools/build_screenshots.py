import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

PROJECT_DIRECTORY = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIRECTORY / "app"))

from PySide6.QtCore import QEventLoop, QPointF, QRectF, QSettings, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QIcon, QImage, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QApplication, QDialog, QWidget

from main import create_application
from src.models.language import Language
from src.models.theme import Theme
from src.models.theme_colors import ThemeColors
from src.services.localization import LanguageManager
from src.services.theming import ThemeManager
from src.settings.preferences import Preferences
from src.windows.main_window import MainWindow
from src.windows.settings_dialog import SettingsDialog
from src.windows.window_manager import WindowManager

OUTPUT_DIRECTORY = PROJECT_DIRECTORY / "res" / "screenshots"
PIXEL_RATIO = 2
WINDOW_SIZE = QSize(980, 600)
LANGUAGE_WINDOW_SIZE = QSize(640, 330)
PADDING = 64
TILE_GAP = 40
TITLE_BAR_HEIGHT = 34
CORNER_RADIUS = 9
SHADOW_DEPTH = 34
REPAINT_DELAY_MS = 350

YELLOW = "#FFD84D"
INK = "#2A48C6"
DEEP_INK = "#1B2A78"
MIST = "#D9DFF2"

TRIP_NOTES = """# Weekend in Lisbon

Train leaves on **Friday at 18:30**, platform 4.

## Before leaving

- [x] Buy train tickets
- [x] Book the hotel
- [ ] Download offline maps

## Plan

| Day | Morning | Afternoon |
|---|---|---|
| Saturday | Alfama | Belém |
| Sunday | Sintra | Cascais |

> Take an umbrella, just in case.
"""

SERVER_LOG = """2026-12-01 09:14:02 INFO  Server started on port 8080
2026-12-01 09:14:05 INFO  Connected to database
2026-12-01 09:21:47 WARN  Slow query: 1240 ms
2026-12-01 09:22:10 INFO  Backup finished
2026-12-01 09:35:33 WARN  Slow query: 2310 ms
2026-12-01 09:41:58 ERROR Request timed out after 30000 ms
2026-12-01 09:42:00 INFO  Retrying request
2026-12-01 09:42:01 INFO  Request completed in 85 ms
2026-12-01 10:03:19 WARN  Slow query: 1875 ms
"""

SHOPPING_LIST = """Saturday market

Tomatoes, basil and two lemons
Sourdough bread
Coffee beans (medium roast)
Flowers for Ana

Dinner at eight, call Marcos about dessert.
"""

LANGUAGE_TILES = [
    (Language.SPANISH, Theme.LIGHT, "Llamar a la biblioteca antes del jueves.\nDevolver los dos libros de cocina.\n"),
    (Language.JAPANESE, Theme.DARK, "木曜日までに図書館へ電話する。\n料理の本を二冊返す。\n"),
    (Language.GERMAN, Theme.DARK, "Vor Donnerstag die Bücherei anrufen.\nBeide Kochbücher zurückgeben.\n"),
    (Language.CHINESE, Theme.LIGHT, "星期四之前给图书馆打电话。\n归还两本烹饪书。\n"),
]


class Studio:
    def __init__(self, application: QApplication, directory: Path) -> None:
        self._directory = directory
        settings = QSettings(str(directory / "preferences.ini"), QSettings.Format.IniFormat)
        self.preferences = Preferences(settings)
        self.preferences.language = Language.ENGLISH
        self.preferences.restore_session = False
        self._theme_manager = ThemeManager(application)
        self._manager = WindowManager(self.preferences, self._theme_manager, LanguageManager(application))

    @property
    def colors(self) -> ThemeColors:
        return self._theme_manager.colors

    @contextmanager
    def window(self, theme: Theme, language: Language, size: QSize) -> Iterator[MainWindow]:
        self.preferences.theme = theme
        self.preferences.language = language
        self._manager.start([])
        window = self._manager.windows[-1]
        window.preferences_changed.emit()
        window.resize(size)
        yield window
        window.close()

    def write_document(self, name: str, content: str) -> Path:
        path = self._directory / name
        path.write_text(content, encoding="utf-8")
        return path

    def photograph(self, widget: QWidget) -> QImage:
        wait_for_repaint()
        content = widget.grab()
        size = content.deviceIndependentSize()
        framed = create_canvas(QSize(round(size.width()), round(size.height()) + TITLE_BAR_HEIGHT), "transparent")
        painter = create_painter(framed)
        outline = QPainterPath()
        outline.addRoundedRect(QRectF(QPointF(), framed.deviceIndependentSize()), CORNER_RADIUS, CORNER_RADIUS)
        painter.setClipPath(outline)
        painter.fillPath(outline, QColor(self.colors.window))
        painter.drawPixmap(QPointF(0, TITLE_BAR_HEIGHT), content)
        draw_title(painter, size.width(), widget.windowTitle().replace("[*]", ""), self.colors)
        draw_close_button(painter, size.width() - 24)
        if not isinstance(widget, QDialog):
            draw_resize_buttons(painter, size.width() - 112, size.width() - 68)
        painter.end()
        return framed


def wait_for_repaint() -> None:
    loop = QEventLoop()
    QTimer.singleShot(REPAINT_DELAY_MS, loop.quit)
    loop.exec()


def create_canvas(size: QSize, background: str) -> QImage:
    canvas = QImage(size * PIXEL_RATIO, QImage.Format.Format_RGBA64_Premultiplied)
    canvas.setDevicePixelRatio(PIXEL_RATIO)
    canvas.fill(QColor(background))
    return canvas


def create_painter(canvas: QImage) -> QPainter:
    painter = QPainter(canvas)
    painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
    return painter


def draw_title(painter: QPainter, width: float, title: str, colors: ThemeColors) -> None:
    QIcon(":/logo/notepy.png").paint(painter, 12, 9, 16, 16)
    painter.setPen(QColor(colors.text))
    painter.setFont(QFont("Segoe UI", 9))
    painter.drawText(QRectF(38, 0, width - 200, TITLE_BAR_HEIGHT), Qt.AlignmentFlag.AlignVCenter, title)
    painter.setPen(QPen(QColor(colors.text), 1))


def draw_resize_buttons(painter: QPainter, minimize: float, maximize: float) -> None:
    middle = TITLE_BAR_HEIGHT / 2
    painter.drawLine(QPointF(minimize - 5, middle), QPointF(minimize + 5, middle))
    painter.drawRoundedRect(QRectF(maximize - 5, middle - 5, 10, 10), 1.5, 1.5)


def draw_close_button(painter: QPainter, close: float) -> None:
    middle = TITLE_BAR_HEIGHT / 2
    painter.drawLine(QPointF(close - 5, middle - 5), QPointF(close + 5, middle + 5))
    painter.drawLine(QPointF(close - 5, middle + 5), QPointF(close + 5, middle - 5))


def draw_with_shadow(painter: QPainter, picture: QImage, position: QPointF) -> None:
    area = QRectF(position, picture.deviceIndependentSize())
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(10, 16, 48, 2))
    for spread in range(SHADOW_DEPTH, 0, -1):
        shadow = area.adjusted(-spread, -spread, spread, spread).translated(0, SHADOW_DEPTH / 3)
        painter.drawRoundedRect(shadow, CORNER_RADIUS + spread, CORNER_RADIUS + spread)
    painter.drawImage(position, picture)


def save_composition(name: str, background: str, size: QSize, pictures: list[tuple[QImage, QPointF]]) -> None:
    canvas = create_canvas(size, background)
    painter = create_painter(canvas)
    for picture, position in pictures:
        draw_with_shadow(painter, picture, position)
    painter.end()
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    canvas.convertToFormat(QImage.Format.Format_RGB888).save(str(OUTPUT_DIRECTORY / f"{name}.png"))


def save_single(name: str, background: str, picture: QImage) -> None:
    size = picture.deviceIndependentSize().toSize() + QSize(2 * PADDING, 2 * PADDING)
    save_composition(name, background, size, [(picture, QPointF(PADDING, PADDING))])


def capture_markdown(studio: Studio) -> None:
    with studio.window(Theme.LIGHT, Language.ENGLISH, WINDOW_SIZE) as window:
        window.open_path(studio.write_document("shopping.txt", SHOPPING_LIST))
        window.open_path(studio.write_document("lisbon.md", TRIP_NOTES))
        window.action_markdown_preview.setChecked(True)
        save_single("markdown-preview", YELLOW, studio.photograph(window))


def capture_search(studio: Studio) -> None:
    with studio.window(Theme.DARK, Language.ENGLISH, WINDOW_SIZE) as window:
        window.open_path(studio.write_document("lisbon.md", TRIP_NOTES))
        window.open_path(studio.write_document("server.log", SERVER_LOG))
        window.action_replace.trigger()
        window.find_bar.regex_button.setChecked(True)
        window.find_bar.find_edit.setText(r"query: (\d+) ms")
        window.find_bar.replace_edit.setText(r"query took \1 ms")
        save_single("find-replace", INK, studio.photograph(window))


def capture_legal_pad(studio: Studio) -> None:
    with studio.window(Theme.PAPER, Language.ENGLISH, WINDOW_SIZE) as window:
        window.open_path(studio.write_document("shopping.txt", SHOPPING_LIST))
        window.tabs.current_view.editor.go_to_line(8)
        editor_picture = studio.photograph(window)
        dialog = SettingsDialog(studio.preferences, window)
        dialog.show()
        dialog_picture = studio.photograph(dialog)
        dialog.close()
    size = editor_picture.deviceIndependentSize().toSize() + QSize(2 * PADDING, 2 * PADDING)
    dialog_size = dialog_picture.deviceIndependentSize()
    dialog_position = QPointF(size.width() - dialog_size.width() - PADDING / 2, size.height() - dialog_size.height() - PADDING / 2)
    pictures = [(editor_picture, QPointF(PADDING, PADDING)), (dialog_picture, dialog_position)]
    save_composition("legal-pad", DEEP_INK, size, pictures)


def capture_languages(studio: Studio) -> None:
    pictures = []
    for index, (language, theme, note) in enumerate(LANGUAGE_TILES):
        with studio.window(theme, language, LANGUAGE_WINDOW_SIZE) as window:
            window.tabs.current_view.editor.insertPlainText(note)
            window.action_replace.trigger()
            picture = studio.photograph(window)
            window.tabs.current_view.editor.undo()
        tile = picture.deviceIndependentSize()
        column, row = index % 2, index // 2
        position = QPointF(PADDING + column * (tile.width() + TILE_GAP), PADDING + row * (tile.height() + TILE_GAP))
        pictures.append((picture, position))
    size = QSize(
        round(2 * PADDING + 2 * tile.width() + TILE_GAP),
        round(2 * PADDING + 2 * tile.height() + TILE_GAP),
    )
    save_composition("languages", MIST, size, pictures)


def main() -> None:
    application = create_application(sys.argv[:1])
    application.setQuitOnLastWindowClosed(False)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
        studio = Studio(application, Path(directory))
        capture_markdown(studio)
        capture_search(studio)
        capture_legal_pad(studio)
        capture_languages(studio)


if __name__ == "__main__":
    main()
