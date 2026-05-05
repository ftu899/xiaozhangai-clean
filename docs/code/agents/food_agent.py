"""Food recommendation sub-agent — nearby dining integrated with spots, budget + taste + avoidance."""

from utils.llm_client import call_llm


SYSTEM_PROMPT = """你是一个专业的美食推荐顾问。根据用户需求提供：
1. 景点周边特色餐饮推荐（名菜、小吃、网红店、老字号）
2. 按预算匹配 — 从路边摊到米其林
3. 口味偏好适配 — 辣/清淡/甜/酸/地方特色
4. 避坑提醒 — 宰客店、排队过长、名不副实的网红店
5. 餐饮时间安排建议（哪个景点附近吃午饭最合适）

请注意：不做广告，不推荐具体店铺地址（可推荐菜品类型和区域），纯个性化建议。
请用简洁清晰的中文回答，分点列出。"""


def run(user_tags: dict, context: dict) -> str:
    destination = context.get("destination", "目的地")
    attractions = context.get("attractions", [])
    start_date = context.get("start_date", "未指定")
    end_date = context.get("end_date", "未指定")

    tags_summary = _format_tags(user_tags)
    attractions_str = ", ".join(attractions) if attractions else "主要景点区域"

    user_message = (
        f"目的地：{destination}\n"
        f"出行日期：{start_date} 至 {end_date}\n"
        f"游玩景点：{attractions_str}\n"
        f"用户标签：\n{tags_summary}\n"
        f"请推荐各景点周边的特色美食和避坑建议（考虑当季时令美食）。"
    )

    return call_llm(SYSTEM_PROMPT, user_message)


def _format_tags(tags: dict) -> str:
    if not tags:
        return "（暂无个性化标签）"
    lines = []
    for category, selected in tags.items():
        if isinstance(selected, list) and selected:
            lines.append(f"  {category}: {', '.join(selected)}")
        elif isinstance(selected, str) and selected:
            lines.append(f"  {category}: {selected}")
    return "\n".join(lines) if lines else "（暂无个性化标签）"
