# -*- coding: utf-8 -*-
"""主窗口模块"""

import os

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QTextEdit, QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from .config import (
    load_rules, save_rules, load_strategies, DEFAULT_CATEGORIES, RULES_FILE
)
from .widgets.category_panel import CategoryPanel
from .dialogs.strategy_select import StrategyDialog


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("CLAUDE.md 规则配置工具")
        self.setMinimumSize(960, 700)
        self.resize(1060, 760)

        # 加载数据
        self.categories = load_rules()  # 规则分类数据
        self.enabled_ids = set()        # 已选规则 ID
        self.category_panels = []       # 分类面板列表
        self.selected_strategy_id = "recommended"  # 上次选中的策略 ID

        self._build_ui()

    def _build_ui(self):
        """构建主界面"""
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # === 顶部工具栏 ===
        toolbar = QWidget()
        toolbar.setStyleSheet("background: #f5f5f5; border-bottom: 1px solid #ddd;")
        toolbar.setFixedHeight(56)
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(16, 0, 16, 0)

        title = QLabel("CLAUDE.md 规则配置")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        tb_layout.addWidget(title)

        tb_layout.addStretch()

        # 已选数量显示
        total_rules = sum(len(c["rules"]) for c in self.categories)
        self.total_label = QLabel(f"已选 0 / {total_rules}")
        total_font = QFont()
        total_font.setPointSize(11)
        self.total_label.setFont(total_font)
        self.total_label.setStyleSheet("color: #333; padding: 0 16px;")
        tb_layout.addWidget(self.total_label)

        main_layout.addWidget(toolbar)

        # === 中部：分类导航 + 规则区域 ===
        content = QWidget()
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # 左侧分类导航
        nav = QWidget()
        nav.setFixedWidth(190)
        nav.setStyleSheet("background: #fafafa; border-right: 1px solid #ddd;")
        nav_layout = QVBoxLayout(nav)
        nav_layout.setContentsMargins(0, 8, 0, 0)
        nav_layout.setSpacing(2)

        self.nav_buttons = []
        for i, cat in enumerate(self.categories):
            btn = QPushButton(f"{cat['icon']} {cat['name']}")
            btn.setFixedHeight(40)
            btn.setStyleSheet("""
                QPushButton {
                    border: none; text-align: left; padding-left: 16px;
                    font-size: 12px; background: transparent;
                }
                QPushButton:hover { background: #e8e8e8; }
                QPushButton:checked { background: #2196f3; color: white; }
            """)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=i: self._switch_category(idx))
            nav_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        nav_layout.addStretch()
        content_layout.addWidget(nav)

        # 右侧规则区域
        self.stack = QWidget()
        self.stack_layout = QVBoxLayout(self.stack)
        self.stack_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(self.stack)
        content_layout.addWidget(scroll, 1)

        main_layout.addWidget(content, 1)

        # === 底部操作栏 ===
        bottom = QWidget()
        bottom.setStyleSheet("background: #f5f5f5; border-top: 1px solid #ddd;")
        bottom.setFixedHeight(56)
        bt_layout = QHBoxLayout(bottom)
        bt_layout.setContentsMargins(16, 0, 16, 0)

        # 左侧快捷操作
        btn_cat_all = QPushButton("全选当前分类")
        btn_cat_all.clicked.connect(self._select_current_all)
        btn_cat_none = QPushButton("全不选当前分类")
        btn_cat_none.clicked.connect(self._select_current_none)
        bt_layout.addWidget(btn_cat_all)
        bt_layout.addWidget(btn_cat_none)

        bt_layout.addStretch()

        # 右侧全局操作
        btn_recommend = QPushButton("📋 推荐策略")
        btn_recommend.setStyleSheet("background: #fff3e0; padding: 6px 16px;")
        btn_recommend.clicked.connect(self._open_strategy_dialog)

        btn_reset = QPushButton("🔄 恢复默认规则")
        btn_reset.setStyleSheet("background: #fce4ec; padding: 6px 16px;")
        btn_reset.clicked.connect(self._on_reset_rules)

        btn_select_all = QPushButton("全选")
        btn_select_all.clicked.connect(self._select_all)

        btn_select_none = QPushButton("全不选")
        btn_select_none.clicked.connect(self._select_none)

        btn_preview = QPushButton("👁 预览")
        btn_preview.setStyleSheet("background: #e3f2fd; padding: 6px 16px;")
        btn_preview.clicked.connect(self._preview)

        btn_generate = QPushButton("💾 生成 CLAUDE.md")
        btn_generate.setStyleSheet("background: #4caf50; color: white; padding: 6px 20px; font-weight: bold;")
        btn_generate.clicked.connect(self._generate)

        bt_layout.addWidget(btn_recommend)
        bt_layout.addWidget(btn_reset)
        bt_layout.addWidget(btn_select_all)
        bt_layout.addWidget(btn_select_none)
        bt_layout.addWidget(btn_preview)
        bt_layout.addWidget(btn_generate)

        main_layout.addWidget(bottom)

        # 初始化分类面板
        self._init_panels()

    def _init_panels(self):
        """创建所有分类面板"""
        for i, cat in enumerate(self.categories):
            panel = CategoryPanel(cat, i, self.categories)
            panel.rule_toggled.connect(self._on_rule_toggled)
            panel.rules_changed.connect(self._on_rules_changed)
            panel.hide()
            self.stack_layout.addWidget(panel)
            self.category_panels.append(panel)

        if self.category_panels:
            self.category_panels[0].show()
            self.nav_buttons[0].setChecked(True)
        self._current_cat_idx = 0

    def _switch_category(self, idx):
        """切换左侧分类导航"""
        self.category_panels[self._current_cat_idx].hide()
        self.nav_buttons[self._current_cat_idx].setChecked(False)
        self._current_cat_idx = idx
        self.category_panels[idx].show()
        self.nav_buttons[idx].setChecked(True)

    def _on_rule_toggled(self, rule_id, checked):
        """单条规则勾选变化"""
        if checked:
            self.enabled_ids.add(rule_id)
        else:
            self.enabled_ids.discard(rule_id)
        self._update_total()

    def _on_rules_changed(self):
        """规则列表变化时更新总数"""
        total_rules = sum(len(c["rules"]) for c in self.categories)
        self.total_label.setText(f"已选 {len(self.enabled_ids)} / {total_rules}")

    def _update_total(self):
        """更新顶部已选数量"""
        total_rules = sum(len(c["rules"]) for c in self.categories)
        count = len(self.enabled_ids)
        self.total_label.setText(f"已选 {count} / {total_rules}")
        if count == 0:
            self.total_label.setStyleSheet("color: #999; padding: 0 16px;")
        elif count == total_rules:
            self.total_label.setStyleSheet("color: #4caf50; font-weight: bold; padding: 0 16px;")
        else:
            self.total_label.setStyleSheet("color: #333; padding: 0 16px;")

    def _select_current_all(self):
        """全选当前分类"""
        self.category_panels[self._current_cat_idx].set_all(True)
        for rid, _, _ in self.categories[self._current_cat_idx]["rules"]:
            self.enabled_ids.add(rid)
        self._update_total()

    def _select_current_none(self):
        """全不选当前分类"""
        self.category_panels[self._current_cat_idx].set_all(False)
        for rid, _, _ in self.categories[self._current_cat_idx]["rules"]:
            self.enabled_ids.discard(rid)
        self._update_total()

    def _select_all(self):
        """全选所有规则"""
        for panel in self.category_panels:
            panel.set_all(True)
        for cat in self.categories:
            for rid, _, _ in cat["rules"]:
                self.enabled_ids.add(rid)
        self._update_total()

    def _select_none(self):
        """全不选所有规则"""
        for panel in self.category_panels:
            panel.set_all(False)
        self.enabled_ids.clear()
        self._update_total()

    def _on_reset_rules(self):
        """恢复默认规则"""
        reply = QMessageBox.question(
            self, "确认恢复", "恢复默认规则将删除所有自定义规则，确定吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            # 删除自定义规则文件
            if os.path.exists(RULES_FILE):
                os.remove(RULES_FILE)
            # 重新加载默认规则
            self.categories = []
            for cat in DEFAULT_CATEGORIES:
                self.categories.append({
                    "name": cat["name"],
                    "icon": cat["icon"],
                    "rules": [list(r) for r in cat["rules"]],
                })

            # 重建面板
            for panel in self.category_panels:
                panel.deleteLater()
            self.category_panels.clear()
            self.enabled_ids.clear()

            self._init_panels()
            self._update_total()

    def _open_strategy_dialog(self):
        """打开策略选择对话框"""
        dlg = StrategyDialog(self.categories, self.selected_strategy_id, parent=self)
        dlg.strategy_selected.connect(self._apply_strategy_id)
        dlg.exec()
        self.selected_strategy_id = dlg.get_selected_id()

    def _apply_strategy_id(self, strategy_id):
        """应用策略（勾选对应规则）"""
        self.selected_strategy_id = strategy_id
        strategies = load_strategies()
        for s in strategies:
            if s["id"] == strategy_id:
                self._select_none()
                for panel in self.category_panels:
                    for item in panel.rule_items:
                        if item.rule_id in s["ids"]:
                            item.set_checked(True)
                            self.enabled_ids.add(item.rule_id)
                self._update_total()
                break

    def _build_content(self):
        """生成 CLAUDE.md 文件内容"""
        lines = ["# CLAUDE.md - 全局规则\n"]
        lines.append("> 由 claude_config_gui 自动生成\n")

        for cat in self.categories:
            selected = [(rid, name, desc) for rid, name, desc in cat["rules"]
                        if rid in self.enabled_ids]
            if not selected:
                continue
            lines.append(f"\n## {cat['icon']} {cat['name']}\n")
            for _, name, desc in selected:
                lines.append(f"- **{name}**：{desc}")

        lines.append("\n")
        return "\n".join(lines)

    def _preview(self):
        """预览生成的 CLAUDE.md"""
        content = self._build_content()
        dialog = QMainWindow(self)
        dialog.setWindowTitle("预览 CLAUDE.md")
        dialog.setMinimumSize(600, 500)

        text = QTextEdit()
        text.setReadOnly(True)
        text.setPlainText(content)
        text.setFont(QFont("Consolas", 10))
        dialog.setCentralWidget(text)
        dialog.show()
        self._preview_dialog = dialog  # 防止被垃圾回收

    def _generate(self):
        """保存 CLAUDE.md 到文件"""
        content = self._build_content()
        path, _ = QFileDialog.getSaveFileName(
            self, "保存 CLAUDE.md",
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "CLAUDE_generated.md"),
            "Markdown (*.md);;所有文件 (*)"
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            QMessageBox.information(self, "成功", f"已保存到:\n{path}")
