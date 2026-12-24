import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from main import create_application
from src.settings.preferences import Preferences

APPLICATION = QApplication.instance() or create_application(sys.argv[:1])


class QtTestCase(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.application = APPLICATION
        self.preferences = self.load_preferences()

    def load_preferences(self) -> Preferences:
        return Preferences(QSettings(str(self.directory / "preferences.ini"), QSettings.Format.IniFormat))

    def write_file(self, name: str, content: bytes = b"content") -> Path:
        path = self.directory / name
        path.write_bytes(content)
        return path
