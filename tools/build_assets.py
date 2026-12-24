import os
import struct
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
APP_DIRECTORY = PROJECT_ROOT / "app"
UI_DIRECTORY = APP_DIRECTORY / "ui"
TRANSLATIONS_DIRECTORY = APP_DIRECTORY / "translations"
LOGO_DIRECTORY = PROJECT_ROOT / "res" / "logo"
SCRIPTS_DIRECTORY = Path(sys.executable).parent

SMALL_ICON_SIZES = (16, 20, 24, 32)
LARGE_ICON_SIZES = (48, 64, 128, 256)
LOGO_PNG_SIZE = 512
ICO_HEADER = struct.Struct("<HHH")
ICO_ENTRY = struct.Struct("<BBBBHHII")


def run_qt_tool(name: str, *arguments: Path | str) -> None:
    subprocess.run([SCRIPTS_DIRECTORY / name, *arguments], cwd=APP_DIRECTORY, check=True)


def render_png(svg_path: Path, size: int) -> bytes:
    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    QSvgRenderer(str(svg_path)).render(painter)
    painter.end()
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(data)


def pack_ico(png_by_size: dict[int, bytes]) -> bytes:
    offset = ICO_HEADER.size + ICO_ENTRY.size * len(png_by_size)
    entries = b""
    for size, png in png_by_size.items():
        entries += ICO_ENTRY.pack(size % 256, size % 256, 0, 0, 1, 32, len(png), offset)
        offset += len(png)
    return ICO_HEADER.pack(0, 1, len(png_by_size)) + entries + b"".join(png_by_size.values())


def build_logo() -> None:
    logo = LOGO_DIRECTORY / "notepy.svg"
    small_logo = LOGO_DIRECTORY / "notepy-small.svg"
    images = {size: render_png(small_logo, size) for size in SMALL_ICON_SIZES}
    images |= {size: render_png(logo, size) for size in LARGE_ICON_SIZES}
    (LOGO_DIRECTORY / "notepy.ico").write_bytes(pack_ico(images))
    (LOGO_DIRECTORY / "notepy.png").write_bytes(render_png(logo, LOGO_PNG_SIZE))


def build_translations() -> None:
    sources = sorted((APP_DIRECTORY / "src").rglob("*.py")) + sorted(UI_DIRECTORY.glob("*.ui"))
    for translation in sorted(TRANSLATIONS_DIRECTORY.glob("*.ts")):
        run_qt_tool("pyside6-lupdate", *sources, "-no-obsolete", "-locations", "none", "-source-language", "en", "-ts", translation)
        run_qt_tool("pyside6-lrelease", translation)


def build_user_interfaces() -> None:
    for ui_file in sorted(UI_DIRECTORY.glob("*.ui")):
        run_qt_tool("pyside6-uic", ui_file, "-o", UI_DIRECTORY / f"{ui_file.stem}_ui.py")


def build_resources() -> None:
    run_qt_tool("pyside6-rcc", "resources.qrc", "-o", "resources_rc.py")


def main() -> None:
    application = QGuiApplication(sys.argv)
    build_logo()
    build_translations()
    build_user_interfaces()
    build_resources()
    application.quit()


if __name__ == "__main__":
    main()
