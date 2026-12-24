import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

import resources_rc
from constants import APP_ICON, APP_NAME, VERSION
from src.services.localization import LanguageManager
from src.services.theming import ThemeManager
from src.settings.preferences import Preferences
from src.windows.window_manager import WindowManager


def create_application(arguments: list[str]) -> QApplication:
    resources_rc.qInitResources()
    application = QApplication(arguments)
    application.setApplicationName(APP_NAME)
    application.setApplicationVersion(VERSION)
    application.setWindowIcon(QIcon(APP_ICON))
    return application


def main() -> None:
    application = create_application(sys.argv)
    window_manager = WindowManager(Preferences(), ThemeManager(application), LanguageManager(application))
    window_manager.start([Path(argument) for argument in application.arguments()[1:]])
    sys.exit(application.exec())


if __name__ == "__main__":
    main()
