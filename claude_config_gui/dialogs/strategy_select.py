# -*- coding: utf-8 -*-
"""策略选择对话框 — 选择、新建、编辑、删除策略"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QRadioButton, QScrollArea, QWidget, QButtonGroup, QMessageBox
)
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont

from ..config import (
    load_strategies, save_strategies, get_all_rules_flat, DEFAULT_STRATEGIES
)
from .strategy_edit import CustomStrategyDialog


class StrategyDialog(QDialog):
    """策略选择对话框，支持选择、新建、编辑、删除策略"""

    strategy_selected = Signal(str)  # 发送选中的 strategy_id

    def __init__(self, categories, selected_id="recommended", parent=None):
        super().__init__(parent)
        self.categories = categories
        self.setWindowTitle("选择推荐策略")
        self.setMinimumSize(580, 520)
        self.resize(600, 560)
        self.strategies = load_strategies()
        self._selected_id = selected_id  # 上次选中的策略 ID

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # 标题行
        title_layout = QHBoxLayout()
        title = QLabel("选择推荐策略")
        title_font = QFont()
        title_font.setPointSize(13)
        title_font.setBold(True)
        title.setFont(title_font)
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)

        # 策略列表区域（可滚动）
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setSpacing(8)
        self.scroll_layout.setContentsMargins(4, 4, 4, 4)
        self.scroll.setWidget(self.scroll_content)
        layout.addWidget(self.scroll, 1)

        # 底部按钮
        btn_layout = QHBoxLayout()

        btn_add = QPushButton("➕ 新建策略")
        btn_add.setStyleSheet("background: #e3f2fd; padding: 6px 14px;")
        btn_add.clicked.connect(self._on_add)
        btn_layout.addWidget(btn_add)

        btn_reset = QPushButton("🔄 恢复默认")
        btn_reset.setStyleSheet("background: #fff3e0; padding: 6px 14px;")
        btn_reset.clicked.connect(self._on_reset)
        btn_layout.addWidget(btn_reset)

        btn_layout.addStretch()

        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)

        btn_ok = QPushButton("应用策略")
        btn_ok.setStyleSheet("background: #4caf50; color: white; padding: 6px 20px; font-weight: bold;")
        btn_ok.clicked.connect(self._on_ok)
        btn_layout.addWidget(btn_ok)

        layout.addLayout(btn_layout)
        self._refresh_list()

    def _get_all_rules_flat(self):
        """获取扁平化的规则列表"""
        return get_all_rules_flat(self.categories)

    def _refresh_list(self):
        """刷新策略列表显示"""
        # 清空旧内容
        while self.scroll_layout.count():
            item = self.scroll_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self.radio_buttons = []
        # 使用 QButtonGroup 实现互斥（所有单选按钮只能选一个）
        self._btn_group = QButtonGroup(self)
        self._btn_group.setExclusive(True)

        for i, strategy in enumerate(self.strategies):
            row = QWidget()
            row.setStyleSheet("background: #f9f9f9; border: 1px solid #e0e0e0; border-radius: 6px;")
            row_layout = QVBoxLayout(row)
            row_layout.setContentsMargins(10, 6, 10, 6)
            row_layout.setSpacing(2)

            # 第一行：单选按钮 + 名称 + 规则数 + 编辑/删除按钮
            top = QHBoxLayout()
            rb = QRadioButton(strategy["name"])
            rb_font = QFont()
            rb_font.setPointSize(11)
            rb_font.setBold(True)
            rb.setFont(rb_font)
            top.addWidget(rb)
            top.addStretch()

            count_label = QLabel(f"{len(strategy['ids'])} 条")
            count_label.setStyleSheet("color: #999; font-size: 10px;")
            top.addWidget(count_label)

            # 编辑按钮
            btn_edit = QPushButton("✏️")
            btn_edit.setFixedSize(28, 28)
            btn_edit.setStyleSheet("border: none; font-size: 12px;")
            btn_edit.setToolTip("编辑此策略")
            btn_edit.clicked.connect(lambda checked, idx=i: self._on_edit(idx))
            top.addWidget(btn_edit)

            # 删除按钮
            btn_del = QPushButton("🗑")
            btn_del.setFixedSize(28, 28)
            btn_del.setStyleSheet("border: none; font-size: 12px;")
            btn_del.setToolTip("删除此策略")
            btn_del.clicked.connect(lambda checked, idx=i: self._on_delete(idx))
            top.addWidget(btn_del)

            row_layout.addLayout(top)

            # 描述
            desc = QLabel(strategy["desc"])
            desc.setStyleSheet("color: #666; font-size: 10px; padding-left: 24px;")
            row_layout.addWidget(desc)

            self.scroll_layout.addWidget(row)
            self.radio_buttons.append(rb)
            # 将单选按钮加入 ButtonGroup 实现互斥
            self._btn_group.addButton(rb, i)

            # 默认选中上次选中的策略
            if strategy["id"] == self._selected_id:
                rb.setChecked(True)

        self.scroll_layout.addStretch()

    def _on_add(self):
        """新建策略"""
        dlg = CustomStrategyDialog(self._get_all_rules_flat(), parent=self)
        if dlg.exec() == QDialog.Accepted and dlg.result_strategy:
            self.strategies.append(dlg.result_strategy)
            save_strategies(self.strategies)
            self._refresh_list()

    def _on_edit(self, idx):
        """编辑已有策略"""
        dlg = CustomStrategyDialog(
            self._get_all_rules_flat(),
            existing_strategy=self.strategies[idx],
            parent=self
        )
        if dlg.exec() == QDialog.Accepted and dlg.result_strategy:
            dlg.result_strategy["id"] = self.strategies[idx]["id"]  # 保留原 ID
            self.strategies[idx] = dlg.result_strategy
            save_strategies(self.strategies)
            self._refresh_list()

    def _on_delete(self, idx):
        """删除策略（需确认）"""
        name = self.strategies[idx]["name"]
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除策略「{name}」吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.strategies.pop(idx)
            save_strategies(self.strategies)
            self._refresh_list()

    def _on_reset(self):
        """恢复默认策略"""
        reply = QMessageBox.question(
            self, "确认恢复", "恢复默认策略将覆盖所有自定义策略，确定吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.strategies = []
            for s in DEFAULT_STRATEGIES:
                s2 = dict(s)
                s2["ids"] = set(s2["ids"])
                self.strategies.append(s2)
            save_strategies(self.strategies)
            self._refresh_list()

    def _on_ok(self):
        """点击应用时发送选中的策略 ID"""
        for i, rb in enumerate(self.radio_buttons):
            if rb.isChecked():
                self._selected_id = self.strategies[i]["id"]
                self.strategy_selected.emit(self.strategies[i]["id"])
                break
        self.accept()

    def get_selected_id(self):
        """返回当前选中的策略 ID"""
        return self._selected_id
