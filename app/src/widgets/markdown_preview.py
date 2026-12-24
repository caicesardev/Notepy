from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices, QTextDocument
from PySide6.QtWidgets import QTextBrowser, QWidget

from src.models.theme_colors import LIGHT_COLORS, ThemeColors
from src.services.markdown_style import style_markdown_document

SAFE_LINK_SCHEMES = ("http", "https", "mailto")
DOCUMENT_MARGIN = 20


class MarkdownPreview(QTextBrowser):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._base_directory: Path | None = None
        self._colors = LIGHT_COLORS
        self.setFrameShape(QTextBrowser.Shape.NoFrame)
        self.setOpenLinks(False)
        self.anchorClicked.connect(self._open_link)

    def set_colors(self, colors: ThemeColors) -> None:
        self._colors = colors

    def show_markdown(self, text: str, base_directory: Path | None) -> None:
        self._base_directory = base_directory
        scroll_position = self.verticalScrollBar().value()
        self.document().setMarkdown(text, QTextDocument.MarkdownFeature.MarkdownDialectGitHub)
        self.document().setDocumentMargin(DOCUMENT_MARGIN)
        style_markdown_document(self.document(), self._colors)
        self.verticalScrollBar().setValue(scroll_position)

    def loadResource(self, resource_type: int, url: QUrl) -> object:
        image = local_image_path(url, self._base_directory)
        if resource_type == QTextDocument.ResourceType.ImageResource.value and image:
            return image.read_bytes()
        return None

    def _open_link(self, url: QUrl) -> None:
        if url.scheme().lower() in SAFE_LINK_SCHEMES:
            QDesktopServices.openUrl(url)
        elif url.hasFragment() and url.isRelative():
            self.scrollToAnchor(url.fragment())


def local_image_path(url: QUrl, base_directory: Path | None) -> Path | None:
    if base_directory is None or not url.isRelative() or url.host():
        return None
    relative_path = Path(url.path())
    if relative_path.is_absolute() or relative_path.drive or ".." in relative_path.parts:
        return None
    image = base_directory / relative_path
    return image if image.is_file() else None
