"""Hotel sub-agent — lodging near attractions, budget-matched, with pitfall warnings."""

from utils.llm_client import call_llm


SYSTEM_PROMPT = """你是一个专业的住宿推荐顾问。根据用户需求提供：
1. 景点附近住宿推荐（标注距离、步行/车程时间）
2. 预算匹配方案（从青旅到五星级，标注参考价格区间）
3. 避坑提醒（隔音差、位置偏、实际与宣传不符等常见问题）
4. 个性化考量：亲子选亲子房、独行选青旅/民宿、情侣选浪漫酒店

请注意：不做OTA交易，不推荐具体酒店名称（可推荐区域和类型），纯个性化建议。
请用简洁清晰的中文回答，分点列出。"""


def run(user_tags: dict, context: dict) -> str:
    destination = context.get("destination", "目的地")
    attractions = context.get("attractions", ["主要景点"])
    start_date = context.get("start_date", "未指定")
    end_date = context.get("end_date", "未指定")

    tags_summary = _format_tags(user_tags)
    attractions_str = ", ".join(attractions) if isinstance(attractions, list) else attractions

    user_message = (
        f"目的地：{destination}\n"
        f"入住日期：{start_date} 至 {end_date}\n"
        f"计划游玩的景点：{attractions_str}\n"
        f"用户标签：\n{tags_summary}\n"
        f"请推荐适合的住宿区域和类型，并给出避坑提醒。"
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
