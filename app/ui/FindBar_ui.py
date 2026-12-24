# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'FindBar.ui'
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
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QSizePolicy, QSpacerItem,
    QToolButton, QVBoxLayout, QWidget)

class Ui_FindBar(object):
    def setupUi(self, FindBar):
        if not FindBar.objectName():
            FindBar.setObjectName(u"FindBar")
        FindBar.resize(720, 90)
        self.bar_layout = QVBoxLayout(FindBar)
        self.bar_layout.setSpacing(6)
        self.bar_layout.setObjectName(u"bar_layout")
        self.bar_layout.setContentsMargins(10, 8, 10, 8)
        self.find_row = QWidget(FindBar)
        self.find_row.setObjectName(u"find_row")
        self.find_layout = QHBoxLayout(self.find_row)
        self.find_layout.setObjectName(u"find_layout")
        self.find_layout.setContentsMargins(0, 0, 0, 0)
        self.find_edit = QLineEdit(self.find_row)
        self.find_edit.setObjectName(u"find_edit")
        self.find_edit.setMinimumSize(QSize(220, 0))
        self.find_edit.setClearButtonEnabled(True)

        self.find_layout.addWidget(self.find_edit)

        self.case_button = QToolButton(self.find_row)
        self.case_button.setObjectName(u"case_button")
        self.case_button.setText(u"Aa")
        self.case_button.setCheckable(True)

        self.find_layout.addWidget(self.case_button)

        self.words_button = QToolButton(self.find_row)
        self.words_button.setObjectName(u"words_button")
        self.words_button.setText(u"ab|")
        self.words_button.setCheckable(True)

        self.find_layout.addWidget(self.words_button)

        self.regex_button = QToolButton(self.find_row)
        self.regex_button.setObjectName(u"regex_button")
        self.regex_button.setText(u".*")
        self.regex_button.setCheckable(True)

        self.find_layout.addWidget(self.regex_button)

        self.previous_button = QToolButton(self.find_row)
        self.previous_button.setObjectName(u"previous_button")

        self.find_layout.addWidget(self.previous_button)

        self.next_button = QToolButton(self.find_row)
        self.next_button.setObjectName(u"next_button")

        self.find_layout.addWidget(self.next_button)

        self.result_label = QLabel(self.find_row)
        self.result_label.setObjectName(u"result_label")

        self.find_layout.addWidget(self.result_label)

        self.find_spacer = QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.find_layout.addItem(self.find_spacer)

        self.close_button = QToolButton(self.find_row)
        self.close_button.setObjectName(u"close_button")

        self.find_layout.addWidget(self.close_button)


        self.bar_layout.addWidget(self.find_row)

        self.replace_row = QWidget(FindBar)
        self.replace_row.setObjectName(u"replace_row")
        self.replace_layout = QHBoxLayout(self.replace_row)
        self.replace_layout.setObjectName(u"replace_layout")
        self.replace_layout.setContentsMargins(0, 0, 0, 0)
        self.replace_edit = QLineEdit(self.replace_row)
        self.replace_edit.setObjectName(u"replace_edit")
        self.replace_edit.setMinimumSize(QSize(220, 0))
        self.replace_edit.setClearButtonEnabled(True)

        self.replace_layout.addWidget(self.replace_edit)

        self.replace_button = QPushButton(self.replace_row)
        self.replace_button.setObjectName(u"replace_button")

        self.replace_layout.addWidget(self.replace_button)

        self.replace_all_button = QPushButton(self.replace_row)
        self.replace_all_button.setObjectName(u"replace_all_button")

        self.replace_layout.addWidget(self.replace_all_button)

        self.replace_spacer = QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.replace_layout.addItem(self.replace_spacer)


        self.bar_layout.addWidget(self.replace_row)


        self.retranslateUi(FindBar)

        QMetaObject.connectSlotsByName(FindBar)
    # setupUi

    def retranslateUi(self, FindBar):
        self.find_edit.setPlaceholderText(QCoreApplication.translate("FindBar", u"Find", None))
#if QT_CONFIG(tooltip)
        self.case_button.setToolTip(QCoreApplication.translate("FindBar", u"Match case", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.words_button.setToolTip(QCoreApplication.translate("FindBar", u"Whole words", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.regex_button.setToolTip(QCoreApplication.translate("FindBar", u"Regular expression", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.previous_button.setToolTip(QCoreApplication.translate("FindBar", u"Previous match (Shift+Enter)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.next_button.setToolTip(QCoreApplication.translate("FindBar", u"Next match (Enter)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.close_button.setToolTip(QCoreApplication.translate("FindBar", u"Close (Esc)", None))
#endif // QT_CONFIG(tooltip)
        self.replace_edit.setPlaceholderText(QCoreApplication.translate("FindBar", u"Replace with", None))
        self.replace_button.setText(QCoreApplication.translate("FindBar", u"Replace", None))
        self.replace_all_button.setText(QCoreApplication.translate("FindBar", u"Replace all", None))
        pass
    # retranslateUi

