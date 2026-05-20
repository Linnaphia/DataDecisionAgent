"""Survival knowledge base for documentation generation.

Contains structured survival knowledge used by the Document Agent
to generate comprehensive survival manuals.
"""

# Knowledge domains for survival manual generation
KNOWLEDGE_DOMAINS: dict[str, dict] = {
    "medicine": {
        "name": "药物配置",
        "icon": "💊",
        "chapters": [
            "抗生素与抗感染药物",
            "止痛药与消炎药",
            "消化系统药物",
            "呼吸系统药物",
            "外用消毒与创伤处理",
            "慢性病维持药物",
            "药物储存与保质期管理",
        ],
    },
    "food_water": {
        "name": "食物与水",
        "icon": "🍚",
        "chapters": [
            "热量需求与营养配比",
            "长期储存食物选择",
            "可食用野生植物识别",
            "狩猎与陷阱制作",
            "净水方法与水源管理",
            "食物保存技术",
        ],
    },
    "equipment": {
        "name": "户外用具",
        "icon": "🔧",
        "chapters": [
            "切割工具选择与维护",
            "生火工具与技巧",
            "绳索与捆绑技术",
            "容器与烹饪器具",
            "照明与电源设备",
            "多功能工具推荐",
        ],
    },
    "shelter": {
        "name": "庇护所搭建",
        "icon": "🏠",
        "chapters": [
            "选址原则（地形/水源/风向）",
            "紧急庇护所（10分钟快速搭建）",
            "半永久庇护所结构",
            "保温与防水处理",
            "通风与排烟设计",
        ],
    },
    "first_aid": {
        "name": "急救技能",
        "icon": "🩹",
        "chapters": [
            "创伤止血与包扎",
            "骨折固定与搬运",
            "烧伤与冻伤处理",
            "心肺复苏（CPR）",
            "中毒与过敏反应",
            "脱水与热射病",
        ],
    },
    "navigation": {
        "name": "导航与通讯",
        "icon": "🧭",
        "chapters": [
            "地图与指南针使用",
            "自然导航（太阳/星星/地物）",
            "GPS与卫星通讯设备",
            "信号发送（火/烟/镜/地对空）",
            "路线规划与标记",
        ],
    },
    "self_defense": {
        "name": "自卫与安全",
        "icon": "🛡️",
        "chapters": [
            "威胁评估与规避策略",
            "简易防御工事",
            "非致命武器使用",
            "警报与预警系统",
            "团队安全协议",
        ],
    },
    "psychology": {
        "name": "心理韧性",
        "icon": "🧠",
        "chapters": [
            "危机心理阶段（否认→接受→行动）",
            "压力管理技巧",
            "团队领导与士气维护",
            "孤独应对策略",
            "决策疲劳预防",
        ],
    },
    "natural_disaster": {
        "name": "自然灾害应对",
        "icon": "🌪️",
        "chapters": [
            "地震应对与避险",
            "洪水与海啸逃生",
            "台风/飓风防护",
            "森林火灾逃生",
            "极端温度（酷热/严寒）",
        ],
    },
    "special_environment": {
        "name": "特殊环境生存",
        "icon": "🏔️",
        "chapters": [
            "沙漠环境生存",
            "极寒环境生存",
            "热带雨林生存",
            "海上生存",
            "城市废墟生存",
        ],
    },
}

# Emergency priority hierarchy (Rule of 3)
SURVIVAL_PRIORITY: list[dict] = [
    {"priority": 1, "item": "空气", "time_limit": "3分钟", "action": "确保呼吸通畅，远离有毒气体"},
    {"priority": 2, "item": "庇护所/体温", "time_limit": "3小时", "action": "防止失温/过热，搭建临时庇护所"},
    {"priority": 3, "item": "水", "time_limit": "3天", "action": "寻找水源，净化处理"},
    {"priority": 4, "item": "食物", "time_limit": "3周", "action": "定量配给，寻找可食用资源"},
    {"priority": 5, "item": "求救/通讯", "time_limit": "持续", "action": "建立信号系统，规划救援路线"},
]

# Essential survival kit checklist
ESSENTIAL_KIT: dict[str, list[dict]] = {
    "基础生存包": [
        {"item": "多功能刀", "weight_g": 200, "essential": True},
        {"item": "打火石/防水火柴", "weight_g": 80, "essential": True},
        {"item": "急救包(基础)", "weight_g": 300, "essential": True},
        {"item": "净水片(50片)", "weight_g": 50, "essential": True},
        {"item": "应急保温毯", "weight_g": 100, "essential": True},
        {"item": "550伞绳(15m)", "weight_g": 150, "essential": True},
        {"item": "指南针", "weight_g": 35, "essential": True},
        {"item": "手电筒(含备用电池)", "weight_g": 120, "essential": True},
        {"item": "信号镜", "weight_g": 40, "essential": False},
        {"item": "压缩食物(3天量)", "weight_g": 1800, "essential": True},
        {"item": "折叠水袋(2L)", "weight_g": 80, "essential": True},
        {"item": "雨披/应急雨衣", "weight_g": 250, "essential": False},
    ],
    "扩展装备": [
        {"item": "帐篷/睡袋", "weight_g": 3000, "essential": False},
        {"item": "炊具套装", "weight_g": 800, "essential": False},
        {"item": "钓鱼工具包", "weight_g": 200, "essential": False},
        {"item": "太阳能充电板", "weight_g": 500, "essential": False},
        {"item": "卫星通讯设备", "weight_g": 300, "essential": False},
        {"item": "地图(防水)", "weight_g": 100, "essential": False},
        {"item": "工兵铲", "weight_g": 1200, "essential": False},
        {"item": "备用衣物(保暖层)", "weight_g": 1000, "essential": False},
    ],
}

# Edible plant identification markers
EDIBLE_PLANT_MARKERS = [
    "白色乳汁 → 通常有毒，避免（蒲公英除外）",
    "伞形花序 → 需高度警惕（毒芹科），仅专家可采",
    "豆荚/荚果 → 多数安全，煮熟食用",
    "单生果实 → 多数安全（莓类除外：红色成簇需警惕）",
    "三叶复叶 → 避开（毒葛特征）",
    "刺/毛刺 → 通常可食用，去刺后处理",
    "根部有蒜味 → 安全（野生葱属）",
    "杏仁味 → 避开（氰化物信号）",
]
