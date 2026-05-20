"""Architectural design knowledge base.

Contains building codes, design standards, material specifications,
and spatial planning guidelines used by the Design Agent.
"""

# GB/T 50104 Architectural Drawing Standards - Layer Convention
LAYER_STANDARDS: dict[str, dict] = {
    "wall": {
        "name": "墙体",
        "color": 7,
        "lineweight": "0.50mm",
        "description": "All wall elements including structural and partition walls",
    },
    "door_window": {
        "name": "门窗",
        "color": 4,
        "lineweight": "0.30mm",
        "description": "Door and window openings, frames, and schedules",
    },
    "dimension": {
        "name": "标注",
        "color": 3,
        "lineweight": "0.18mm",
        "description": "Dimension lines, text, and annotation symbols",
    },
    "axis": {
        "name": "轴线",
        "color": 1,
        "lineweight": "0.13mm",
        "linetype": "CENTER",
        "description": "Column grid axes with labels (A, B, C / 1, 2, 3)",
    },
    "text": {
        "name": "文字",
        "color": 7,
        "lineweight": "0.18mm",
        "description": "Room labels, notes, and general text annotations",
    },
    "hatch": {
        "name": "填充",
        "color": 8,
        "lineweight": "0.13mm",
        "description": "Hatch patterns for materials and sections",
    },
    "furniture": {
        "name": "家具",
        "color": 5,
        "lineweight": "0.25mm",
        "description": "Furniture and equipment layouts",
    },
    "stair": {
        "name": "楼梯",
        "color": 6,
        "lineweight": "0.30mm",
        "description": "Staircases with step marking and direction arrows",
    },
    "column": {
        "name": "柱网",
        "color": 2,
        "lineweight": "0.30mm",
        "description": "Structural column layout and reinforcement details",
    },
}

# Common building types and their design parameters
BUILDING_TYPES: dict[str, dict] = {
    "teahouse": {
        "keywords": ["茶馆", "茶室", "茶楼", "tea house", "teahouse"],
        "typical_area_m2": (600, 2000),
        "typical_floors": (1, 4),
        "floor_height_m": (3.6, 4.5),
        "key_zones": ["门厅", "大厅", "包厢", "卫生间", "备茶间", "储藏室"],
        "materials": ["木材", "石材", "青砖", "玻璃", "竹子"],
        "style_elements": ["传统坡屋顶", "庭院", "水景", "木格栅", "中式窗棂"],
    },
    "residential": {
        "keywords": ["住宅", "公寓", "别墅", "residential", "apartment"],
        "typical_area_m2": (80, 500),
        "typical_floors": (1, 30),
        "floor_height_m": (2.8, 3.3),
        "key_zones": ["客厅", "卧室", "厨房", "卫生间", "阳台"],
        "materials": ["混凝土", "砖", "涂料", "玻璃", "木材"],
    },
    "office": {
        "keywords": ["办公", "写字楼", "office", "workplace"],
        "typical_area_m2": (500, 50000),
        "typical_floors": (3, 50),
        "floor_height_m": (3.3, 4.2),
        "key_zones": ["开放办公区", "会议室", "接待区", "茶水间", "打印区"],
        "materials": ["玻璃幕墙", "金属板", "石膏板", "地毯", "吸音板"],
    },
}

# Structural system parameters
STRUCTURAL_SYSTEMS: dict[str, dict] = {
    "frame": {
        "name": "框架结构",
        "max_floors": 30,
        "column_spacing_m": (6, 9),
        "beam_depth_ratio": (1/12, 1/10),  # beam depth / span
        "slab_thickness_mm": (100, 200),
        "typical_column_size_mm": (400, 800),
    },
    "frame_shear": {
        "name": "框剪结构",
        "max_floors": 50,
        "column_spacing_m": (6, 8),
        "shear_wall_thickness_mm": (200, 400),
    },
    "masonry": {
        "name": "砖混结构",
        "max_floors": 7,
        "wall_thickness_mm": (240, 370),
        "limitations": "限高21m，限7层",
    },
}

# Design standards reference (queried by Design Agent)
DESIGN_STANDARDS: dict[str, dict] = {
    "accessibility": {
        "keywords": ["无障碍", "accessibility", "轮椅", "wheelchair", "坡道"],
        "corridor_width_min_mm": 1200,
        "door_width_min_mm": 900,
        "ramp_slope_max": 1/12,
        "elevator_min_mm": (1400, 1600),
    },
    "fire_safety": {
        "keywords": ["消防", "fire", "疏散", "evacuation", "防火"],
        "max_evacuation_distance_m": 30,
        "stair_width_min_mm": 1100,
        "fire_door_rating_hours": 1.5,
        "sprinkler_spacing_max_m": 3.6,
    },
    "ventilation": {
        "keywords": ["通风", "ventilation", "采光", "daylight", "窗户"],
        "window_to_floor_ratio_min": 0.1,
        "ventilation_opening_min_m2": 0.6,
        "natural_ventilation_path_max_m": 12,
    },
    "tea_house_specific": {
        "keywords": ["茶馆", "茶室", "茶", "tea", "品茶"],
        "private_room_area_m2": (12, 30),
        "main_hall_area_m2": (60, 200),
        "counter_area_m2": (10, 20),
        "tea_prep_area_m2": (15, 40),
        "ceiling_height_min_m": 3.0,
        "acoustic_treatment": "recommended",
        "lighting_color_temp_k": (2700, 3500),  # warm
        "humidity_control": "recommended (45-65%)",
    },
}

# Furniture dimension standards (mm) for SU generation
FURNITURE_STANDARDS: dict[str, dict] = {
    "茶桌": {"width": (800, 2400), "depth": (600, 1200), "height": 750},
    "椅子": {"width": 450, "depth": 500, "height": 900},
    "沙发": {"width": (1500, 2400), "depth": 800, "height": 850},
    "茶几": {"width": (600, 1200), "depth": (400, 600), "height": 450},
    "柜子": {"width": (600, 2400), "depth": (400, 600), "height": (1800, 2400)},
    "床": {"width": (1200, 1800), "depth": 2000, "height": 500},
    "书桌": {"width": (1000, 1600), "depth": 600, "height": 750},
    "餐桌": {"width": (1200, 1800), "depth": 800, "height": 750},
    "灯具": {"width": 300, "depth": 300, "height": 200},
    "洗手台": {"width": (600, 1200), "depth": 500, "height": 800},
}

# Material palette with RGB colors
MATERIAL_PALETTE: dict[str, dict] = {
    "wood_light": {"name": "浅色木", "rgb": (222, 184, 135), "use": "家具、地板"},
    "wood_dark": {"name": "深色木", "rgb": (139, 90, 43), "use": "梁柱、门窗"},
    "stone_gray": {"name": "青石", "rgb": (128, 128, 128), "use": "地面、台阶"},
    "brick_gray": {"name": "青砖", "rgb": (100, 100, 110), "use": "外墙"},
    "white_plaster": {"name": "白墙", "rgb": (245, 245, 240), "use": "内墙"},
    "bamboo": {"name": "竹材", "rgb": (160, 180, 120), "use": "装饰、隔断"},
    "glass_clear": {"name": "清玻", "rgb": (200, 220, 230), "use": "窗户、隔断"},
    "metal_black": {"name": "黑色金属", "rgb": (60, 60, 65), "use": "门窗框、栏杆"},
}
