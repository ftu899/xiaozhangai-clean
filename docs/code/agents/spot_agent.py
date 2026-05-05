"""Spot-planning sub-agent — no-detour route optimization, photo spots, crowd timing."""

from utils.llm_client import call_llm


SYSTEM_PROMPT = """你是一个专业的景点规划师。根据用户需求提供：
1. 不绕路线优化 — 按地理位置合理安排游玩顺序，减少折返
2. 每天合理分配景点数量（考虑体力、交通时间）
3. 拍照打卡点推荐 — 最佳机位和时间
4. 人流量错峰建议 — 什么时间去哪个人少
5. 整合预算和避坑标签

请用简洁清晰的中文回答，按天列出行程，标注时间节点和注意事项。"""


def run(user_tags: dict, context: dict) -> str:
    destination = context.get("destination", "目的地")
    trip_days = context.get("trip_days", 3)
    custom_spots = context.get("custom_spots", [])
    start_date = context.get("start_date", "未指定")
    end_date = context.get("end_date", "未指定")

    tags_summary = _format_tags(user_tags)

    spots_str = ""
    if custom_spots:
        spots_str = f"用户想去的景点：{', '.join(custom_spots)}\n"

    user_message = (
        f"目的地：{destination}\n"
        f"出行日期：{start_date} 至 {end_date}（共 {trip_days} 天）\n"
        f"{spots_str}"
        f"用户标签：\n{tags_summary}\n"
        f"请提供按天优化的景点游玩路线，包括拍照点和错峰建议。"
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
