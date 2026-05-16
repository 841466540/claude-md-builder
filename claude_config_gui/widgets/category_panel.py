# -*- coding: utf-8 -*-
"""分类面板控件 — 单个分类下的所有规则，支持增删改"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QPushButton, QInputDialog, QMessageBox
)
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont

from .rule_item import RuleItem
from ..dialogs.rule_edit import RuleEditDialog
from ..config import save_rules


class CategoryPanel(QWidget):
    """单个分类的面板，包含该分类下所有规则，支持增删改"""

    rule_toggled = Signal(str, bool)   # 单条规则勾选变化
    rules_changed = Signal()           # 规则列表发生变化（增删改）

    def __init__(self, category, cat_index, categories, parent=None):
        super().__init__(parent)
        self.category = category
        self.cat_index = cat_index
        self.categories = categories  # 引用所有分类（用于新增时修改数据）
        self.rule_items = []  # 保存所有 RuleItem 引用

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        # 分类标题行
        header = QHBoxLayout()
        header.setContentsMargins(12, 8, 12, 4)

        title_text = f"{category['icon']}  {category['name']}"
        self.title_label = QLabel(title_text)
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
        header.addWidget(self.title_label)

        header.addStretch()

        # 已选数量标签
        self.count_label = QLabel(f"0 / {len(category['rules'])}")
        count_font = QFont()
        count_font.setPointSize(10)
        self.count_label.setFont(count_font)
        self.count_label.setStyleSheet("color: #666666;")
        header.addWidget(self.count_label)

        layout.addLayout(header)

        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #dddddd;")
        layout.addWidget(line)

        # 操作按钮行（新增规则 + 删除选中规则）
        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(8, 2, 8, 2)

        btn_add = QPushButton("➕ 新增规则")
        btn_add.setStyleSheet("text-align: left; padding: 4px 12px; color: #2196f3; border: none; background: transparent;")
        btn_add.clicked.connect(self._on_add_rule)
        btn_row.addWidget(btn_add)

        btn_row.addStretch()

        btn_del = QPushButton("🗑 删除选中规则")
        btn_del.setStyleSheet("text-align: left; padding: 4px 12px; color: #f44336; border: none; background: transparent;")
        btn_del.clicked.connect(self._on_delete_selected_rules)
        btn_row.addWidget(btn_del)

        layout.addLayout(btn_row)

        # 规则列表
        for rid, name, desc in category["rules"]:
            item = RuleItem(rid, name, desc)
            item.toggled.connect(self._on_rule_toggled)
            item.edited.connect(self._on_edit_rule)
            item.deleted.connect(self._on_delete_rule)
            layout.addWidget(item)
            self.rule_items.append(item)

        layout.addStretch()
        self._update_count()

    def _on_rule_toggled(self, rule_id, checked):
        """单条规则勾选变化时更新计数并转发信号"""
        self._update_count()
        self.rule_toggled.emit(rule_id, checked)

    def _update_count(self):
        """更新分类的已选数量显示"""
        on = sum(1 for item in self.rule_items if item.checkbox.isChecked())
        total = len(self.rule_items)
        self.count_label.setText(f"{on} / {total}")
        if on == total:
            self.count_label.setStyleSheet("color: #4caf50; font-weight: bold;")
        elif on == 0:
            self.count_label.setStyleSheet("color: #999999;")
        else:
            self.count_label.setStyleSheet("color: #ff9800;")

    def _find_rule_index(self, rule_id):
        """根据 rule_id 查找在分类中的索引"""
        for i, (rid, _, _) in enumerate(self.category["rules"]):
            if rid == rule_id:
                return i
        return -1

    # ============================================================
    # 新增规则
    # ============================================================
    def _on_add_rule(self):
        """新增规则"""
        dlg = RuleEditDialog(self.categories, self.category["name"], parent=self)
        if dlg.exec() != dlg.Accepted or not dlg.result_rule:
            return

        rid, name, desc = dlg.result_rule

        # 检查 ID 是否重复
        for cat in self.categories:
            for existing_rid, _, _ in cat["rules"]:
                if existing_rid == rid:
                    QMessageBox.warning(self, "提示", f"规则 ID '{rid}' 已存在")
                    return

        # 添加到当前分类
        self.category["rules"].append(dlg.result_rule)
        save_rules(self.categories)

        # 创建新的 RuleItem 并添加到界面
        item = RuleItem(rid, name, desc)
        item.toggled.connect(self._on_rule_toggled)
        item.edited.connect(self._on_edit_rule)
        item.deleted.connect(self._on_delete_rule)
        # 插入到 stretch 之前
        insert_pos = self.layout().count() - 1
        self.layout().insertWidget(insert_pos, item)
        self.rule_items.append(item)

        self._update_count()
        self.rules_changed.emit()

    # ============================================================
    # 编辑规则
    # ============================================================
    def _on_edit_rule(self, rule_id):
        """编辑规则"""
        idx = self._find_rule_index(rule_id)
        if idx < 0:
            return

        existing = self.category["rules"][idx]
        dlg = RuleEditDialog(self.categories, self.category["name"], existing_rule=existing, parent=self)
        if dlg.exec() != dlg.Accepted or not dlg.result_rule:
            return

        _, name, desc = dlg.result_rule
        # 更新数据
        self.category["rules"][idx] = dlg.result_rule
        save_rules(self.categories)

        # 更新界面显示
        item = self.rule_items[idx]
        labels = item.findChildren(QLabel)
        if len(labels) >= 2:
            labels[0].setText(name)
            labels[1].setText(desc)

        self.rules_changed.emit()

    # ============================================================
    # 删除规则
    # ============================================================
    def _on_delete_rule(self, rule_id):
        """删除单条规则（需确认）"""
        idx = self._find_rule_index(rule_id)
        if idx < 0:
            return

        name = self.category["rules"][idx][1]
        reply = QMessageBox.question(self, "确认删除", f"确定要删除规则「{name}」吗？",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.category["rules"].pop(idx)
            save_rules(self.categories)
            item = self.rule_items.pop(idx)
            item.deleteLater()
            self._update_count()
            self.rules_changed.emit()

    def _on_delete_selected_rules(self):
        """删除当前分类中所有已勾选的规则"""
        selected_ids = [item.rule_id for item in self.rule_items if item.checkbox.isChecked()]

        if not selected_ids:
            QMessageBox.information(self, "提示", "请先勾选要删除的规则")
            return

        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除选中的 {len(selected_ids)} 条规则吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        # 从后往前删除（避免索引变化）
        indices_to_delete = []
        for i, (rid, _, _) in enumerate(self.category["rules"]):
            if rid in selected_ids:
                indices_to_delete.append(i)

        for idx in reversed(indices_to_delete):
            self.category["rules"].pop(idx)
            item = self.rule_items.pop(idx)
            item.deleteLater()

        save_rules(self.categories)
        self._update_count()
        self.rules_changed.emit()

    # ============================================================
    # 外部调用方法
    # ============================================================
    def set_all(self, checked):
        """全选或全不选该分类"""
        for item in self.rule_items:
            item.set_checked(checked)

    def get_enabled_ids(self):
        """获取该分类下所有已选规则的 ID"""
        return {item.rule_id for item in self.rule_items if item.checkbox.isChecked()}
