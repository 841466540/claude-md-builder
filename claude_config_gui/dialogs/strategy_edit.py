# -*- coding: utf-8 -*-
"""策略编辑对话框 — 新建/编辑策略"""

import uuid

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QCheckBox, QScrollArea, QWidget, QMessageBox
)


class CustomStrategyDialog(QDialog):
    """新建/编辑策略的对话框"""

    def __init__(self, all_rules, existing_strategy=None, parent=None):
        super().__init__(parent)
        self.all_rules = all_rules  # [(cat_name, rid, name, desc), ...]
        self.result_strategy = None
        self.setWindowTitle("编辑策略" if existing_strategy else "新建策略")
        self.setFixedSize(540, 620)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # 策略名称
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("策略名称："))
        self.name_edit = QLineEdit()
        if existing_strategy:
            self.name_edit.setText(existing_strategy["name"])
        name_layout.addWidget(self.name_edit)
        layout.addLayout(name_layout)

        # 策略描述
        desc_layout = QHBoxLayout()
        desc_layout.addWidget(QLabel("策略描述："))
        self.desc_edit = QLineEdit()
        if existing_strategy:
            self.desc_edit.setText(existing_strategy["desc"])
        desc_layout.addWidget(self.desc_edit)
        layout.addLayout(desc_layout)

        layout.addWidget(QLabel("选择包含的规则（勾选需要的规则）："))

        # 可滚动的规则列表
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(420)

        rules_widget = QWidget()
        rules_layout = QVBoxLayout(rules_widget)
        rules_layout.setSpacing(2)

        self.rule_checkboxes = {}  # rid -> QCheckBox
        existing_ids = existing_strategy["ids"] if existing_strategy else set()

        for cat_name, rid, name, desc in self.all_rules:
            row = QWidget()
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(4, 2, 4, 2)

            cb = QCheckBox(f"[{cat_name}] {name}")
            cb.setChecked(rid in existing_ids)
            row_layout.addWidget(cb, 1)

            desc_label = QLabel(desc)
            desc_label.setStyleSheet("color: #999; font-size: 9px;")
            desc_label.setMaximumWidth(220)
            desc_label.setWordWrap(True)
            row_layout.addWidget(desc_label)

            rules_layout.addWidget(row)
            self.rule_checkboxes[rid] = cb

        rules_layout.addStretch()
        scroll.setWidget(rules_widget)
        layout.addWidget(scroll)

        # 快捷操作按钮
        quick_layout = QHBoxLayout()
        btn_quick_all = QPushButton("全选")
        btn_quick_all.clicked.connect(lambda: self._set_all(True))
        quick_layout.addWidget(btn_quick_all)

        btn_quick_none = QPushButton("全不选")
        btn_quick_none.clicked.connect(lambda: self._set_all(False))
        quick_layout.addWidget(btn_quick_none)

        quick_layout.addStretch()
        layout.addLayout(quick_layout)

        # 底部按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)

        btn_ok = QPushButton("保存策略")
        btn_ok.setStyleSheet("background: #4caf50; color: white; padding: 6px 20px; font-weight: bold;")
        btn_ok.clicked.connect(self._on_ok)
        btn_layout.addWidget(btn_ok)

        layout.addLayout(btn_layout)

    def _set_all(self, checked):
        """全选或全不选所有规则"""
        for cb in self.rule_checkboxes.values():
            cb.setChecked(checked)

    def _on_ok(self):
        """保存时验证并返回结果"""
        name = self.name_edit.text().strip()
        desc = self.desc_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "提示", "请输入策略名称")
            return

        selected_ids = {rid for rid, cb in self.rule_checkboxes.items() if cb.isChecked()}
        if not selected_ids:
            QMessageBox.warning(self, "提示", "请至少选择一条规则")
            return

        self.result_strategy = {
            "id": str(uuid.uuid4())[:8],
            "name": name,
            "desc": desc,
            "ids": selected_ids,
        }
        self.accept()
