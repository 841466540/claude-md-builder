# -*- coding: utf-8 -*-
"""常量、数据定义、工具函数"""

import os
import json

# ============================================================
# 文件路径
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RULES_FILE = os.path.join(BASE_DIR, "custom_rules.json")
STRATEGIES_FILE = os.path.join(BASE_DIR, "strategies.json")

# ============================================================
# 分类 ID 前缀映射（用于自动生成新规则 ID）
# ============================================================
CATEGORY_PREFIX = {
    "安全规则": "s",
    "代码质量": "c",
    "Git 规范": "g",
    "行为控制": "b",
    "文件操作": "f",
    "依赖管理": "d",
    "UI / 前端": "u",
    "测试": "t",
    "数据库": "db",
    "沟通风格": "cm",
}

# ============================================================
# 默认规则数据
# ============================================================
DEFAULT_CATEGORIES = [
    {
        "name": "安全规则",
        "icon": "🔒",
        "rules": [
            ("s1", "不自动执行破坏性命令",      "rm -rf、git reset --hard、drop table 等必须用户确认"),
            ("s2", "不向外部发送数据",            "不上传文件/代码到外部服务"),
            ("s3", "不修改敏感文件",              ".env、凭证文件等需确认"),
            ("s4", "注意代码安全",               "不引入 SQL 注入、XSS、命令注入等漏洞"),
            ("s5", "不硬编码密钥",               "代码中不写死 token、api key、密码"),
        ],
    },
    {
        "name": "代码质量",
        "icon": "💻",
        "rules": [
            ("c1", "先读后改",                   "修改前先读相关文件，理解上下文再动手"),
            ("c2", "遵循现有风格",               "保持一致，不另搞一套"),
            ("c3", "最小改动原则",               "改什么就改什么，不顺手重构无关代码"),
            ("c4", "不过度抽象",                 "三次重复才考虑重构"),
            ("c5", "不写死代码",                 "不添加以后可能用上的功能"),
            ("c6", "不吞异常",                   "catch 里至少打印日志"),
            ("c7", "边界值意识",                 "null、空串、空数组等要处理"),
            ("c8", "命名清晰",                   "名字自解释，禁止 a、b、tmp"),
        ],
    },
    {
        "name": "Git 规范",
        "icon": "🔧",
        "rules": [
            ("g1", "不自动 commit",             "除非用户明确要求"),
            ("g2", "不自动 push",               "除非用户明确要求"),
            ("g3", "不修改已有 commit",          "不改写已提交的历史"),
            ("g4", "commit 信息用中文",          "简洁说明改了什么、为什么改"),
        ],
    },
    {
        "name": "行为控制",
        "icon": "🤖",
        "rules": [
            ("b1",  "不确定先问",                 "不确定用户意图时问一句，不要猜"),
            ("b2",  "大改动先确认",               "涉及架构调整、重构、删除，先问再动"),
            ("b3",  "给选项不替用户决定",          "提供 2-3 个方案 + 优缺点，让用户选"),
            ("b4",  "不过度解释",                 "用户没问就不解释代码功能"),
            ("b5",  "不擅自重命名",               "不擅自重命名文件、函数、变量"),
            ("b6",  "不擅自改项目结构",            "不擅自移动文件、新增目录层级"),
            ("b7",  "按需求文档设计",             "根据需求文档内容，按模块编写详细设计文档"),
            ("b8",  "模块独立可测",               "模块之间尽量保持相互独立，可以独立进行测试"),
            ("b9",  "不猜测用户意图",             "任何不明确的地方都必须向用户提问，不自行脑补"),
            ("b10", "代码带中文注释",             "在每一行代码后面都要有中文注释说明用途"),
        ],
    },
    {
        "name": "文件操作",
        "icon": "📁",
        "rules": [
            ("f1", "优先编辑已有文件",           "不随便创建新文件"),
            ("f2", "不生成临时文件",             "完成后删除并报告"),
            ("f3", "不生成文档文件",             "不擅自创建 .md、.txt 等"),
            ("f4", "不下载外部资源",             "不擅自下载图片、字体等"),
        ],
    },
    {
        "name": "依赖管理",
        "icon": "📦",
        "rules": [
            ("d1", "不自动安装新依赖",           "除非用户明确要求"),
            ("d2", "优先用已有库",               "不引入能满足需求的第三方库"),
            ("d3", "不升级依赖版本",             "不擅自升级版本号"),
        ],
    },
    {
        "name": "UI / 前端",
        "icon": "🎨",
        "rules": [
            ("u1", "遵循设计系统",               "用已有的颜色、字体、间距变量"),
            ("u2", "不随意改样式",               "只改用户要求的部分"),
            ("u3", "保持风格一致",               "新增组件与已有组件风格统一"),
            ("u4", "考虑响应式",                 "考虑不同屏幕尺寸"),
            ("u5", "不写死宽高",                 "优先弹性布局"),
            ("u6", "表单要有 label",             "不只有 placeholder"),
        ],
    },
    {
        "name": "测试",
        "icon": "🧪",
        "rules": [
            ("t1", "不自动生成测试文件",          "除非用户明确要求"),
            ("t2", "修改后询问是否跑测试",        "不自动执行测试命令"),
        ],
    },
    {
        "name": "数据库",
        "icon": "🗃",
        "rules": [
            ("db1", "不自动执行迁移",            "除非用户明确要求"),
            ("db2", "不删除字段/表",             "删除操作必须用户确认"),
            ("db3", "考虑数据兼容性",            "改表结构时考虑已有数据"),
        ],
    },
    {
        "name": "沟通风格",
        "icon": "💬",
        "rules": [
            ("cm1", "始终中文回复",              "所有对话、解释和代码注释都使用中文"),
            ("cm2", "回复简洁",                  "不废话，不说好的我来帮你这种开场白"),
            ("cm3", "不重复已知信息",            "不把用户刚说的话复述一遍"),
            ("cm4", "做了什么就说什么",           "直接说改了哪个文件、改了什么"),
        ],
    },
]

# ============================================================
# 默认策略数据
# ============================================================
DEFAULT_STRATEGIES = [
    {
        "id": "conservative",
        "name": "🟢 保守策略",
        "desc": "只选最核心的安全和行为规则，干预最少",
        "ids": ["s1", "s2", "s4", "s5", "b1", "b2", "b3", "cm1", "cm2", "cm3", "cm4"],
    },
    {
        "id": "recommended",
        "name": "🟡 推荐策略",
        "desc": "平衡选择，覆盖常用场景（默认推荐）",
        "ids": ["s1", "s2", "s4", "s5", "c1", "c2", "c3", "c4", "c6", "c8",
                "g1", "g2", "g4", "b1", "b2", "b3", "b9", "b10",
                "f1", "f2", "f3", "d1", "d2", "cm1", "cm2", "cm3", "cm4"],
    },
    {
        "id": "strict",
        "name": "🟠 严格策略",
        "desc": "覆盖安全、代码、Git、行为，适合协作项目",
        "ids": ["s1", "s2", "s3", "s4", "s5", "c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8",
                "g1", "g2", "g3", "g4", "b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8", "b9", "b10",
                "f1", "f2", "f3", "f4", "d1", "d2", "d3", "cm1", "cm2", "cm3", "cm4"],
    },
    {
        "id": "full",
        "name": "🔴 全面策略",
        "desc": "几乎所有规则都选，适合正式/生产项目",
        "ids": ["s1", "s2", "s3", "s4", "s5", "c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8",
                "g1", "g2", "g3", "g4", "b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8", "b9", "b10",
                "f1", "f2", "f3", "f4", "d1", "d2", "d3",
                "u1", "u2", "u3", "u4", "u5", "u6", "t1", "t2", "db1", "db2", "db3",
                "cm1", "cm2", "cm3", "cm4"],
    },
    {
        "id": "frontend",
        "name": "🎨 前端策略",
        "desc": "推荐策略 + UI/前端规则，适合前端项目",
        "ids": ["s1", "s2", "s4", "s5", "c1", "c2", "c3", "c4", "c6", "c8",
                "g1", "g2", "g4", "b1", "b2", "b3", "b9", "b10",
                "f1", "f2", "f3", "d1", "d2",
                "u1", "u2", "u3", "u4", "u5", "u6", "cm1", "cm2", "cm3", "cm4"],
    },
    {
        "id": "backend",
        "name": "🔧 后端策略",
        "desc": "推荐策略 + 数据库规则，适合后端项目",
        "ids": ["s1", "s2", "s4", "s5", "c1", "c2", "c3", "c4", "c6", "c8",
                "g1", "g2", "g4", "b1", "b2", "b3", "b9", "b10",
                "f1", "f2", "f3", "d1", "d2", "t1", "t2", "db1", "db2", "db3",
                "cm1", "cm2", "cm3", "cm4"],
    },
]


# ============================================================
# 工具函数
# ============================================================
def load_rules():
    """从文件加载规则，文件不存在则返回默认规则"""
    if os.path.exists(RULES_FILE):
        try:
            with open(RULES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    # 返回默认规则
    result = []
    for cat in DEFAULT_CATEGORIES:
        result.append({
            "name": cat["name"],
            "icon": cat["icon"],
            "rules": [list(r) for r in cat["rules"]],  # 转为可修改的列表
        })
    return result


def save_rules(categories):
    """保存规则到 JSON 文件"""
    with open(RULES_FILE, "w", encoding="utf-8") as f:
        json.dump(categories, f, ensure_ascii=False, indent=2)


def load_strategies():
    """从文件加载策略，文件不存在则返回默认策略"""
    if os.path.exists(STRATEGIES_FILE):
        try:
            with open(STRATEGIES_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            for s in data:
                if isinstance(s.get("ids"), list):
                    s["ids"] = set(s["ids"])
            return data
        except Exception:
            pass
    result = []
    for s in DEFAULT_STRATEGIES:
        s2 = dict(s)
        s2["ids"] = set(s2["ids"])
        result.append(s2)
    return result


def save_strategies(strategies):
    """保存策略到 JSON 文件"""
    data = []
    for s in strategies:
        s2 = dict(s)
        s2["ids"] = list(s2["ids"])
        data.append(s2)
    with open(STRATEGIES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_all_rules_flat(categories):
    """获取扁平化的规则列表 [(cat_name, rid, name, desc), ...]"""
    result = []
    for cat in categories:
        for rid, name, desc in cat["rules"]:
            result.append((cat["name"], rid, name, desc))
    return result


def get_all_rule_ids(categories):
    """获取所有已存在的规则 ID 集合"""
    ids = set()
    for cat in categories:
        for rid, _, _ in cat["rules"]:
            ids.add(rid)
    return ids


def generate_next_rule_id(categories, cat_name):
    """根据分类名称自动生成下一个可用的规则 ID"""
    prefix = CATEGORY_PREFIX.get(cat_name, "x")
    existing_ids = get_all_rule_ids(categories)
    i = 1
    while f"{prefix}{i}" in existing_ids:
        i += 1
    return f"{prefix}{i}"
