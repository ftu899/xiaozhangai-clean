"""
5 major personalization tag categories that drive all agent recommendations.
Feedback agent continuously refines these based on user ratings.
"""

# 1. Travel goal tags
TRAVEL_GOAL_TAGS = {
    "休闲度假": {"weight": 1.0, "description": "放松身心，慢节奏旅行"},
    "深度文化": {"weight": 1.0, "description": "博物馆、历史遗迹、文化体验"},
    "自然风光": {"weight": 1.0, "description": "山川湖泊、国家公园、户外景观"},
    "美食之旅": {"weight": 1.0, "description": "以品尝当地美食为核心"},
    "亲子游学": {"weight": 1.0, "description": "带孩子边玩边学"},
    "网红打卡": {"weight": 1.0, "description": "拍照出片、社交媒体分享"},
    "购物血拼": {"weight": 1.0, "description": "商圈购物、免税店"},
    "户外探险": {"weight": 1.0, "description": "徒步、潜水、攀岩等极限体验"},
}

# 2. Budget tags
BUDGET_TAGS = {
    "穷游背包客": {"daily_budget": "300元以下", "level": 1},
    "经济实惠": {"daily_budget": "300-800元", "level": 2},
    "舒适享受": {"daily_budget": "800-2000元", "level": 3},
    "轻奢体验": {"daily_budget": "2000-5000元", "level": 4},
    "豪华顶级": {"daily_budget": "5000元以上", "level": 5},
}

# 3. Travel style preference tags
STYLE_TAGS = {
    "特种兵式": {"description": "高效率，一天刷完所有景点"},
    "懒人模式": {"description": "睡到自然醒，随性游玩"},
    "早鸟计划": {"description": "早起出发，避开人流"},
    "夜猫子型": {"description": "偏爱夜间活动、夜市"},
    "自驾随心": {"description": "自驾游，路线自由"},
    "公共交通": {"description": "依赖公共交通出行"},
    "跟团省心": {"description": "喜欢跟团或半自助"},
    "独行侠": {"description": "独自旅行"},
    "情侣出游": {"description": "浪漫双人游"},
    "亲子带娃": {"description": "带小孩出行"},
    "银发养生": {"description": "老年人休闲养生"},
}

# 4. Special needs tags
SPECIAL_NEEDS_TAGS = {
    "无障碍需求": {"description": "轮椅通道、无障碍设施"},
    "清真饮食": {"description": "需要清真餐厅"},
    "素食主义": {"description": "素食或纯素食需求"},
    "过敏体质": {"description": "花粉/海鲜/坚果等过敏需避开"},
    "高反注意": {"description": "高原反应风险，需缓行和供氧"},
    "晕车体质": {"description": "需选平稳交通、备晕车药"},
    "儿童友好": {"description": "需儿童座椅、亲子设施"},
    "宠物同行": {"description": "携带宠物，需宠物友好场所"},
}

# 5. Avoidance / pitfall tags
AVOIDANCE_TAGS = {
    "拒绝排队": {"description": "避开需长时间排队的景点/餐厅"},
    "拒绝购物店": {"description": "避开强制购物或购物陷阱"},
    "拒绝拥挤": {"description": "避开人山人海的旺季景点"},
    "拒绝宰客": {"description": "避开宰客景点和餐厅"},
    "拒绝单一": {"description": "不喜欢重复类型的景点"},
    "拒绝早起": {"description": "不接受清晨出发"},
    "拒绝夜路": {"description": "避免夜间行车或活动"},
}

ALL_TAG_CATEGORIES = {
    "旅行目标": TRAVEL_GOAL_TAGS,
    "预算": BUDGET_TAGS,
    "出行偏好": STYLE_TAGS,
    "特殊需求": SPECIAL_NEEDS_TAGS,
    "避坑偏好": AVOIDANCE_TAGS,
}
