from src.models.theme_colors import ThemeColors


def build_stylesheet(colors: ThemeColors) -> str:
    return f"""
QMenuBar {{ background: {colors.window}; padding: 3px 6px; }}
QMenuBar::item {{ padding: 5px 10px; border-radius: 5px; background: transparent; }}
QMenuBar::item:selected {{ background: {colors.hover}; }}

QMenu {{ background: {colors.raised}; border: 1px solid {colors.border}; padding: 5px; }}
QMenu::item {{ padding: 6px 28px 6px 26px; border-radius: 5px; }}
QMenu::item:selected {{ background: {colors.hover}; }}
QMenu::item:disabled {{ color: {colors.muted}; }}
QMenu::separator {{ height: 1px; background: {colors.border}; margin: 5px 8px; }}
QMenu::indicator {{ left: 8px; width: 12px; height: 12px; }}

QToolTip {{ background: {colors.raised}; color: {colors.text}; border: 1px solid {colors.border}; padding: 4px 6px; }}

QTabBar {{ background: transparent; }}
QTabBar::tab {{
    background: transparent;
    color: {colors.muted};
    border-top-left-radius: 7px;
    border-top-right-radius: 7px;
    padding: 7px 6px 8px 14px;
    margin-right: 2px;
    min-width: 70px;
}}
QTabBar::tab:hover:!selected {{ background: {colors.hover}; color: {colors.text}; }}
QTabBar::tab:selected {{ background: {colors.base}; color: {colors.text}; }}
QTabBar::tear {{ width: 0; border: none; }}
QTabBar::close-button {{ image: url(:/icons/tab-close.svg); border-radius: 4px; margin-right: 5px; }}
QTabBar::close-button:hover {{ background: {colors.border}; }}

QToolButton {{ border: none; border-radius: 5px; padding: 5px; background: transparent; }}
QToolButton:hover {{ background: {colors.hover}; }}
QToolButton:focus {{ background: {colors.hover}; }}
QToolButton:checked {{ background: {colors.selection}; }}
QToolButton::menu-indicator {{ image: none; }}

DocumentStatusBar QToolButton {{ color: {colors.muted}; padding: 3px 9px; }}
DocumentStatusBar QToolButton:hover {{ color: {colors.text}; }}
QStatusBar {{ background: {colors.window}; color: {colors.muted}; }}
QStatusBar::item {{ border: none; }}

FindBar {{ background: {colors.window}; border-top: 1px solid {colors.border}; }}
FindBar QLineEdit {{
    background: {colors.base};
    border: 1px solid {colors.border};
    border-radius: 5px;
    padding: 5px 8px;
    selection-background-color: {colors.selection};
}}
FindBar QLineEdit:focus {{ border-color: {colors.accent}; }}
FindBar QToolButton:checked {{ background: {colors.accent}; color: {colors.accent_text}; }}

QPushButton {{
    background: {colors.raised};
    border: 1px solid {colors.border};
    border-radius: 5px;
    padding: 6px 14px;
}}
QPushButton:hover {{ background: {colors.hover}; }}
QPushButton:focus {{ border-color: {colors.accent}; }}
QPushButton:default {{ background: {colors.accent}; border-color: {colors.accent}; color: {colors.accent_text}; }}
QPushButton:disabled {{ color: {colors.muted}; }}

QGroupBox {{
    background: {colors.base};
    border: 1px solid {colors.border};
    border-radius: 8px;
    margin-top: 26px;
    padding: 8px;
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 2px; padding: 3px 0; }}
SettingsDialog #preview_label {{
    background: {colors.window};
    border: none;
    border-radius: 6px;
}}

QSplitter::handle {{ background: {colors.border}; }}

QScrollBar {{ background: transparent; border: none; }}
QScrollBar:vertical {{ width: 12px; }}
QScrollBar:horizontal {{ height: 12px; }}
QScrollBar::handle {{ background: {colors.border}; border-radius: 4px; margin: 2px; }}
QScrollBar::handle:vertical {{ min-height: 32px; }}
QScrollBar::handle:horizontal {{ min-width: 32px; }}
QScrollBar::handle:hover {{ background: {colors.muted}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
"""
