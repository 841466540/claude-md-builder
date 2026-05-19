# CLAUDE.md 规则配置工具
<img width="1062" height="792" alt="Image" src="https://github.com/user-attachments/assets/3a46bc44-34ba-467a-a5e7-9ac7f68bb222" />
图形化界面，用于自定义 Claude Code 的全局规则（CLAUDE.md），支持选择、编辑、新增、删除规则，并可一键生成配置文件。

## 功能

- **10 个规则分类**：安全、代码质量、Git、行为控制、文件操作、依赖管理、UI/前端、测试、数据库、沟通风格
- **6 种内置策略**：保守、推荐、严格、全面、前端、后端，一键批量勾选
- **自定义规则**：新增、编辑、删除单条规则，ID 按分类自动递增
- **策略管理**：创建、编辑、删除自定义策略
- **预览 & 生成**：实时预览，导出为 CLAUDE.md 文件
- **持久化**：规则和策略分别保存到 JSON 文件

## 运行环境

- Python 3.8+
- PySide6 >= 6.0

## 安装 & 启动

```bash
pip install -r requirements.txt
python run.py
```

## 项目结构

```
claude_config_gui/
├── __init__.py              # 包入口
├── main.py                  # 程序入口（QApplication + 全局样式）
├── config.py                # 常量、默认规则/策略数据、工具函数
├── widgets/
│   ├── rule_item.py         # 单条规则行控件
│   └── category_panel.py    # 分类面板（规则列表 + 增删操作）
├── dialogs/
│   ├── rule_edit.py         # 规则编辑对话框
│   ├── strategy_edit.py     # 策略编辑对话框
│   └── strategy_select.py   # 策略选择对话框
└── main_window.py           # 主窗口（导航栏 + 规则区域 + 操作栏）
```

## 使用说明

1. 左侧点击分类切换，右侧显示该分类下的规则
2. 勾选/取消勾选单条规则
3. 点击「推荐策略」快速批量选择
4. 每个规则行有编辑 ✏️ 和删除 🗑 按钮
5. 每个分类有「新增规则」和「删除选中规则」按钮
6. 底部工具栏支持全选/全不选、预览、生成 CLAUDE.md
7. 点击「恢复默认规则」可清除所有自定义修改
