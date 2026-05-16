# -*- coding: utf-8 -*-
"""规则编辑对话框 — 新增/编辑单条规则"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox
)
from PySide6.QtGui import QFont

from ..config import generate_next_rule_id


class RuleEditDialog(QDialog):
    """新增/编辑规则的对话框"""

    def __init__(self, categories, cat_name="", existing_rule=None, parent=None):
        super().__init__(parent)
        self.categories = categories
        self.cat_name = cat_name
        self.result_rule = None  # (rule_id, name, desc)
        self.setWindowTitle("编辑规则" if existing_rule else "新增规则")
        self.setFixedSize(500, 340)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # 规则 ID（新增时自动生成且只读，编辑时只读）
        id_layout = QHBoxLayout()
        id_layout.addWidget(QLabel("规则 ID："))
        self.id_edit = QLineEdit()
        if existing_rule:
            self.id_edit.setText(existing_rule[0])
            self.id_edit.setReadOnly(True)
        else:
            # 新增时 ID 由分类自动生成
            self.id_edit.setReadOnly(True)
            self.id_edit.setStyleSheet("background: #f5f5f5; color: #666;")
            default_id = generate_next_rule_id(categories, cat_name)
            self.id_edit.setText(default_id)
        id_layout.addWidget(self.id_edit)

        # ID 刷新按钮（新增时可用）
        self.btn_refresh_id = QPushButton("🔄")
        self.btn_refresh_id.setFixedSize(28, 28)
        self.btn_refresh_id.setStyleSheet("border: none; font-size: 12px;")
        self.btn_refresh_id.setToolTip("重新生成 ID")
        self.btn_refresh_id.clicked.connect(self._on_refresh_id)
        if existing_rule:
            self.btn_refresh_id.hide()
        id_layout.addWidget(self.btn_refresh_id)
        layout.addLayout(id_layout)

        # 规则名称
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("规则名称："))
        self.name_edit = QLineEdit()
        if existing_rule:
            self.name_edit.setText(existing_rule[1])
        name_layout.addWidget(self.name_edit)
        layout.addLayout(name_layout)

        # 规则描述
        desc_layout = QHBoxLayout()
        desc_layout.addWidget(QLabel("规则描述："))
        self.desc_edit = QLineEdit()
        if existing_rule:
            self.desc_edit.setText(existing_rule[2])
        desc_layout.addWidget(self.desc_edit)
        layout.addLayout(desc_layout)

        # 所属分类（新增时可选择，编辑时不可改）
        cat_layout = QHBoxLayout()
        cat_layout.addWidget(QLabel("所属分类："))
        self.cat_combo = QComboBox()
        for cat in categories:
            self.cat_combo.addItem(f"{cat['icon']} {cat['name']}", cat["name"])
        # 默认选中当前分类
        if cat_name:
            index = self.cat_combo.findData(cat_name)
            if index >= 0:
                self.cat_combo.setCurrentIndex(index)
        # 切换分类时自动更新 ID
        if not existing_rule:
            self.cat_combo.currentTextChanged.connect(self._on_category_changed)
        else:
            self.cat_combo.setEnabled(False)
        cat_layout.addWidget(self.cat_combo)
        layout.addLayout(cat_layout)

        layout.addStretch()

        # 底部按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)

        btn_ok = QPushButton("保存")
        btn_ok.setStyleSheet("background: #4caf50; color: white; padding: 6px 20px; font-weight: bold;")
        btn_ok.clicked.connect(self._on_ok)
        btn_layout.addWidget(btn_ok)

        layout.addLayout(btn_layout)

    def _on_category_changed(self, text):
        """切换分类时自动更新 ID"""
        cat_name = text.split(" ", 1)[1] if " " in text else text
        new_id = generate_next_rule_id(self.categories, cat_name)
        self.id_edit.setText(new_id)

    def _on_refresh_id(self):
        """手动刷新 ID"""
        cat_name = self.cat_combo.currentData()
        if cat_name:
            new_id = generate_next_rule_id(self.categories, cat_name)
            self.id_edit.setText(new_id)

    def _on_ok(self):
        """保存时验证并返回结果"""
        rid = self.id_edit.text().strip()
        name = self.name_edit.text().strip()
        desc = self.desc_edit.text().strip()

        if not rid or not name:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "提示", "规则 ID 和名称不能为空")
            return

        self.result_rule = (rid, name, desc)
        self.accept()
