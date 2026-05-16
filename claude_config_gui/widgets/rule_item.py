# -*- coding: utf-8 -*-
"""规则行控件 — 单条规则的显示和操作"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QCheckBox
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont


class RuleItem(QWidget):
    """单条规则的行控件，包含勾选框、名称、描述、编辑和删除按钮"""

    toggled = Signal(str, bool)   # 勾选状态变化：rule_id, checked
    edited = Signal(str)          # 请求编辑：rule_id
    deleted = Signal(str)         # 请求删除：rule_id

    def __init__(self, rule_id, name, desc, parent=None):
        super().__init__(parent)
        self.rule_id = rule_id  # 保存规则 ID

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        # 勾选框
        self.checkbox = QCheckBox()
        self.checkbox.setFixedWidth(24)
        layout.addWidget(self.checkbox)

        # 文字区域（名称 + 描述）
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        name_label = QLabel(name)
        name_font = QFont()
        name_font.setPointSize(10)
        name_font.setBold(True)
        name_label.setFont(name_font)
        text_layout.addWidget(name_label)

        desc_label = QLabel(desc)
        desc_font = QFont()
        desc_font.setPointSize(9)
        desc_label.setFont(desc_font)
        desc_label.setStyleSheet("color: #888888;")
        text_layout.addWidget(desc_label)

        layout.addLayout(text_layout, 1)

        # 编辑按钮
        btn_edit = QPushButton("✏️")
        btn_edit.setFixedSize(28, 28)
        btn_edit.setStyleSheet("border: none; font-size: 12px;")
        btn_edit.setToolTip("编辑此规则")
        btn_edit.clicked.connect(lambda: self.edited.emit(self.rule_id))
        layout.addWidget(btn_edit)

        # 删除按钮
        btn_del = QPushButton("🗑")
        btn_del.setFixedSize(28, 28)
        btn_del.setStyleSheet("border: none; font-size: 12px;")
        btn_del.setToolTip("删除此规则")
        btn_del.clicked.connect(lambda: self.deleted.emit(self.rule_id))
        layout.addWidget(btn_del)

        self.checkbox.toggled.connect(self._on_toggle)

    def _on_toggle(self):
        """勾选状态变化时发送信号"""
        self.toggled.emit(self.rule_id, self.checkbox.isChecked())

    def set_checked(self, checked):
        """外部设置勾选状态（不触发信号）"""
        self.checkbox.blockSignals(True)
        self.checkbox.setChecked(checked)
        self.checkbox.blockSignals(False)
