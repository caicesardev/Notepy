from PySide6.QtCore import QFile, QIODevice, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

ICON_SIZE = 20
ICON_SCALE = 3


def themed_icon(name: str, color: str) -> QIcon:
    source = QFile(f":/icons/{name}.svg")
    source.open(QIODevice.OpenModeFlag.ReadOnly)
    svg = bytes(source.readAll()).replace(b"currentColor", color.encode())
    source.close()
    pixmap = QPixmap(ICON_SIZE * ICON_SCALE, ICON_SIZE * ICON_SCALE)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    QSvgRenderer(svg).render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(ICON_SCALE)
    return QIcon(pixmap)
