from PySide6.QtCore import QEvent, QSize, Qt, Signal
from PySide6.QtGui import QMouseEvent, QShortcut
from PySide6.QtWidgets import QHBoxLayout, QStackedWidget, QTabBar, QToolButton, QVBoxLayout, QWidget

from src.models.theme_colors import ThemeColors
from src.services.icons import themed_icon
from src.widgets.document_view import DocumentView

MODIFIED_MARK = "●"
MIN_BAR_WIDTH = 80
MAX_LABEL_WIDTH = 170
BAR_MARGINS = (8, 4, 8, 0)


class ShrinkableTabBar(QTabBar):
    def minimumSizeHint(self) -> QSize:
        return QSize(MIN_BAR_WIDTH, super().minimumSizeHint().height())


class DocumentTabs(QWidget):
    current_changed = Signal()
    close_requested = Signal(object)
    new_tab_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._views: list[DocumentView] = []
        self._tool_buttons: dict[QToolButton, str] = {}
        self._bar = ShrinkableTabBar(self, movable=True, tabsClosable=True, documentMode=True, expanding=False)
        self._bar.setElideMode(Qt.TextElideMode.ElideNone)
        self._bar.setDrawBase(False)
        self._bar.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._stack = QStackedWidget(self)
        self._bar_layout = QHBoxLayout()
        self._bar_layout.setContentsMargins(*BAR_MARGINS)
        self._bar_layout.setSpacing(2)
        self._bar_layout.addWidget(self._bar)
        self._new_tab_button = self.add_tool_button("add")
        self._bar_layout.addStretch(1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addLayout(self._bar_layout)
        layout.addWidget(self._stack, 1)
        self._bar.currentChanged.connect(self._show_view)
        self._bar.tabMoved.connect(self._move_view)
        self._bar.tabCloseRequested.connect(lambda index: self.close_requested.emit(self._views[index]))
        self._new_tab_button.clicked.connect(self.new_tab_requested)
        QShortcut("Ctrl+Tab", self, lambda: self.select_neighbour(1))
        QShortcut("Ctrl+Shift+Tab", self, lambda: self.select_neighbour(-1))
        self._bar.installEventFilter(self)
        self._retranslate()

    @property
    def views(self) -> list[DocumentView]:
        return list(self._views)

    @property
    def current_view(self) -> DocumentView:
        return self._views[self._bar.currentIndex()]

    def add_tool_button(self, icon_name: str) -> QToolButton:
        button = QToolButton(self)
        button.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self._tool_buttons[button] = icon_name
        self._bar_layout.addWidget(button)
        return button

    def add_view(self, view: DocumentView) -> None:
        self._views.append(view)
        self._stack.addWidget(view)
        self._bar.addTab("")
        self.select_view(view)

    def remove_view(self, view: DocumentView) -> None:
        index = self._views.index(view)
        self._views.remove(view)
        self._stack.removeWidget(view)
        self._bar.removeTab(index)
        self._show_view(self._bar.currentIndex())
        view.deleteLater()

    def select_view(self, view: DocumentView) -> None:
        self._bar.setCurrentIndex(self._views.index(view))

    def select_neighbour(self, offset: int) -> None:
        self._bar.setCurrentIndex((self._bar.currentIndex() + offset) % len(self._views))

    def show_view_state(self, view: DocumentView, name: str) -> None:
        index = self._views.index(view)
        short_name = self._bar.fontMetrics().elidedText(name, Qt.TextElideMode.ElideMiddle, MAX_LABEL_WIDTH)
        label = f"{MODIFIED_MARK} {short_name}" if view.is_modified else short_name
        self._bar.setTabText(index, label.replace("&", "&&"))
        self._bar.setTabToolTip(index, str(view.file_path or name))

    def set_colors(self, colors: ThemeColors) -> None:
        for button, icon_name in self._tool_buttons.items():
            button.setIcon(themed_icon(icon_name, colors.text))

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self._retranslate()
        super().changeEvent(event)

    def eventFilter(self, watched: QWidget, event: QEvent) -> bool:
        if isinstance(event, QMouseEvent) and event.type() == QEvent.Type.MouseButtonRelease:
            index = self._bar.tabAt(event.position().toPoint())
            if event.button() == Qt.MouseButton.MiddleButton and index >= 0:
                self.close_requested.emit(self._views[index])
                return True
        return super().eventFilter(watched, event)

    def _show_view(self, index: int) -> None:
        if index < 0 or self._bar.count() != len(self._views):
            return
        self._stack.setCurrentWidget(self._views[index])
        self._views[index].setFocus()
        self.current_changed.emit()

    def _move_view(self, origin: int, destination: int) -> None:
        self._views.insert(destination, self._views.pop(origin))

    def _retranslate(self) -> None:
        self._new_tab_button.setToolTip(self.tr("New tab"))
        self._new_tab_button.setAccessibleName(self.tr("New tab"))
