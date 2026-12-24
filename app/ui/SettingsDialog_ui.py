# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'SettingsDialog.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractButton, QApplication, QCheckBox, QComboBox,
    QDialog, QDialogButtonBox, QFontComboBox, QFormLayout,
    QFrame, QGroupBox, QLabel, QSizePolicy,
    QSpinBox, QVBoxLayout, QWidget)

class Ui_SettingsDialog(object):
    def setupUi(self, SettingsDialog):
        if not SettingsDialog.objectName():
            SettingsDialog.setObjectName(u"SettingsDialog")
        SettingsDialog.resize(460, 460)
        self.dialog_layout = QVBoxLayout(SettingsDialog)
        self.dialog_layout.setSpacing(14)
        self.dialog_layout.setObjectName(u"dialog_layout")
        self.dialog_layout.setContentsMargins(16, 16, 16, 16)
        self.general_group = QGroupBox(SettingsDialog)
        self.general_group.setObjectName(u"general_group")
        self.general_layout = QFormLayout(self.general_group)
        self.general_layout.setObjectName(u"general_layout")
        self.language_label = QLabel(self.general_group)
        self.language_label.setObjectName(u"language_label")

        self.general_layout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.language_label)

        self.language_combo = QComboBox(self.general_group)
        self.language_combo.setObjectName(u"language_combo")

        self.general_layout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.language_combo)

        self.theme_label = QLabel(self.general_group)
        self.theme_label.setObjectName(u"theme_label")

        self.general_layout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.theme_label)

        self.theme_combo = QComboBox(self.general_group)
        self.theme_combo.setObjectName(u"theme_combo")

        self.general_layout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.theme_combo)

        self.restore_session_check = QCheckBox(self.general_group)
        self.restore_session_check.setObjectName(u"restore_session_check")

        self.general_layout.setWidget(2, QFormLayout.ItemRole.SpanningRole, self.restore_session_check)


        self.dialog_layout.addWidget(self.general_group)

        self.editor_group = QGroupBox(SettingsDialog)
        self.editor_group.setObjectName(u"editor_group")
        self.editor_layout = QFormLayout(self.editor_group)
        self.editor_layout.setObjectName(u"editor_layout")
        self.family_label = QLabel(self.editor_group)
        self.family_label.setObjectName(u"family_label")

        self.editor_layout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.family_label)

        self.family_combo = QFontComboBox(self.editor_group)
        self.family_combo.setObjectName(u"family_combo")

        self.editor_layout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.family_combo)

        self.style_label = QLabel(self.editor_group)
        self.style_label.setObjectName(u"style_label")

        self.editor_layout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.style_label)

        self.style_combo = QComboBox(self.editor_group)
        self.style_combo.setObjectName(u"style_combo")

        self.editor_layout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.style_combo)

        self.size_label = QLabel(self.editor_group)
        self.size_label.setObjectName(u"size_label")

        self.editor_layout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.size_label)

        self.size_spin = QSpinBox(self.editor_group)
        self.size_spin.setObjectName(u"size_spin")
        self.size_spin.setMinimum(6)
        self.size_spin.setMaximum(96)

        self.editor_layout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.size_spin)

        self.tab_width_label = QLabel(self.editor_group)
        self.tab_width_label.setObjectName(u"tab_width_label")

        self.editor_layout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.tab_width_label)

        self.tab_width_spin = QSpinBox(self.editor_group)
        self.tab_width_spin.setObjectName(u"tab_width_spin")
        self.tab_width_spin.setMinimum(1)
        self.tab_width_spin.setMaximum(16)

        self.editor_layout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.tab_width_spin)

        self.preview_label = QLabel(self.editor_group)
        self.preview_label.setObjectName(u"preview_label")
        self.preview_label.setMinimumSize(QSize(0, 84))
        self.preview_label.setFrameShape(QFrame.Shape.StyledPanel)
        self.preview_label.setText(u"AaBbCc 0123 {}[] \u00e1\u00e9\u00f1\u00e7\u00fc\u00df")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.editor_layout.setWidget(4, QFormLayout.ItemRole.SpanningRole, self.preview_label)


        self.dialog_layout.addWidget(self.editor_group)

        self.button_box = QDialogButtonBox(SettingsDialog)
        self.button_box.setObjectName(u"button_box")
        self.button_box.setStandardButtons(QDialogButtonBox.StandardButton.Cancel|QDialogButtonBox.StandardButton.Ok)

        self.dialog_layout.addWidget(self.button_box)

#if QT_CONFIG(shortcut)
        self.language_label.setBuddy(self.language_combo)
        self.theme_label.setBuddy(self.theme_combo)
        self.family_label.setBuddy(self.family_combo)
        self.style_label.setBuddy(self.style_combo)
        self.size_label.setBuddy(self.size_spin)
        self.tab_width_label.setBuddy(self.tab_width_spin)
#endif // QT_CONFIG(shortcut)

        self.retranslateUi(SettingsDialog)

        QMetaObject.connectSlotsByName(SettingsDialog)
    # setupUi

    def retranslateUi(self, SettingsDialog):
        SettingsDialog.setWindowTitle(QCoreApplication.translate("SettingsDialog", u"Settings", None))
        self.general_group.setTitle(QCoreApplication.translate("SettingsDialog", u"General", None))
        self.language_label.setText(QCoreApplication.translate("SettingsDialog", u"&Language", None))
        self.theme_label.setText(QCoreApplication.translate("SettingsDialog", u"&Theme", None))
        self.restore_session_check.setText(QCoreApplication.translate("SettingsDialog", u"&Reopen the previous files on startup", None))
        self.editor_group.setTitle(QCoreApplication.translate("SettingsDialog", u"Editor", None))
        self.family_label.setText(QCoreApplication.translate("SettingsDialog", u"&Font", None))
        self.style_label.setText(QCoreApplication.translate("SettingsDialog", u"St&yle", None))
        self.size_label.setText(QCoreApplication.translate("SettingsDialog", u"&Size", None))
        self.tab_width_label.setText(QCoreApplication.translate("SettingsDialog", u"Tab &width", None))
    # retranslateUi

