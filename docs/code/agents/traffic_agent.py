"""Traffic sub-agent — inter-city + intra-city routing, personalized by budget/style/kids."""

from utils.llm_client import call_llm


SYSTEM_PROMPT = """你是一个专业的交通规划顾问。根据用户需求和标签，提供：
1. 跨城交通方案（飞机/高铁/汽车，比较时间、价格、舒适度）
2. 同城交通方案（地铁/公交/网约车/租车，考虑用户出行偏好）
3. 按预算匹配的最优方案
4. 个性化考量：带娃选亲子友好交通、懒人选最省心方案、高效型选最快速方案

请用简洁清晰的中文回答，分点列出各方案及推荐理由。"""


def run(user_tags: dict, context: dict) -> str:
    origin = context.get("origin", "出发地")
    destination = context.get("destination", "目的地")
    trip_days = context.get("trip_days", 3)
    start_date = context.get("start_date", "未指定")
    end_date = context.get("end_date", "未指定")

    tags_summary = _format_tags(user_tags)
    user_message = (
        f"出发地：{origin}\n"
        f"目的地：{destination}\n"
        f"出行日期：{start_date} 至 {end_date}（共 {trip_days} 天）\n"
        f"用户标签：\n{tags_summary}\n"
        f"请提供跨城交通和同城交通的详细规划方案。"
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
