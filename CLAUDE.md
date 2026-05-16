# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个 **CLAUDE.md 规则配置工具**，使用 PySide6 构建的桌面 GUI 应用。用户可以通过图形界面选择、自定义规则，并生成用于 Claude Code 的全局配置文件。

## 启动方式

```bash
python run.py
```

## 模块架构

```
claude_config_gui/
├── __init__.py              # 包入口
├── main.py                  # 程序入口（QApplication + 全局样式）
├── config.py                # 常量、默认数据、工具函数
├── widgets/
│   ├── rule_item.py         # 单条规则行控件（勾选框 + 编辑/删除按钮）
│   └── category_panel.py    # 分类面板（规则列表 + 新增/删除操作）
├── dialogs/
│   ├── rule_edit.py         # 规则编辑对话框（新增/编辑单条规则）
│   ├── strategy_edit.py     # 策略编辑对话框（新建/编辑策略，批量选规则）
│   └── strategy_select.py   # 策略选择对话框（选择/新建/编辑/删除策略，QButtonGroup 互斥）
└── main_window.py           # 主窗口（导航栏 + 规则区域 + 操作栏）
```

## 核心数据流

- **规则数据**：`config.py` 中的 `DEFAULT_CATEGORIES` 是默认数据，运行时从 `custom_rules.json` 加载（如果存在）
- **策略数据**：`config.py` 中的 `DEFAULT_STRATEGIES` 是默认数据，运行时从 `strategies.json` 加载（如果存在）
- **ID 生成规则**：每个分类有固定前缀（s/c/g/b/f/d/u/t/db/cm），新增规则时通过 `generate_next_rule_id()` 自动递增
- **持久化**：规则和策略的修改分别保存到 `custom_rules.json` 和 `strategies.json`

## 关键设计

- **分类 ID 前缀**：`CATEGORY_PREFIX` 字典定义了分类名到 ID 前缀的映射
- **策略互斥**：`StrategyDialog` 使用 `QButtonGroup.setExclusive(True)` 确保单选
- **选中状态持久化**：主窗口通过 `selected_strategy_id` 记录上次选中的策略，传给对话框构造函数
- **对话框通信**：通过 Signal/Slot 和 `dlg.exec()` + 结果属性传递数据（如 `dlg.result_rule`、`dlg.get_selected_id()`）

## 依赖

- Python 3.x
- PySide6（项目已安装 6.11.0）
