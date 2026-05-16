#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CLAUDE.md 规则配置工具 — 程序入口"""

import sys

from PySide6.QtWidgets import QApplication

from .main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet("""
        QMainWindow { background: #ffffff; }
        QPushButton { border: 1px solid #ccc; border-radius: 4px; padding: 6px 14px; }
        QPushButton:hover { border-color: #999; background: #f0f0f0; }
        QCheckBox { spacing: 4px; }
        QScrollArea { border: none; }
    """)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
