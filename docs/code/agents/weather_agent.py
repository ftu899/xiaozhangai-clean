"""Weather sub-agent — real-time weather, clothing/tool recommendations, bad-weather itinerary adjustment."""

from utils.llm_client import call_llm
from utils.weather_api import get_weather


SYSTEM_PROMPT = """你是一个专业的天气旅行顾问。根据天气数据，为用户提供：
1. 实时天气概况（温度、湿度、风速、天气描述）
2. 穿衣推荐（上衣、下装、外套、鞋子、配件）
3. 携带工具建议（雨伞、防晒霜、墨镜、帽子等）
4. 如果天气恶劣，给出行程调整方案（室内备选景点、时间调整建议）

请用简洁清晰的中文回答，分点列出。"""


def run(user_tags: dict, context: dict) -> str:
    """Query weather for the destination and return recommendations."""
    city = context.get("destination", "北京")
    weather = get_weather(city)

    if "error" in weather:
        return f"⚠️ 天气查询失败：{weather['error']}"

    w = weather["current"]
    forecast = weather.get("forecast", [])
    mock_note = "（演示数据）" if weather.get("_mock") else ""

    weather_summary = (
        f"目的地：{city} {mock_note}\n"
        f"当前温度：{w['temp']}°C（体感 {w['feels_like']}°C）\n"
        f"湿度：{w['humidity']}%\n"
        f"天气：{w['description']}\n"
        f"风速：{w['wind_speed']} m/s\n"
    )
    if forecast:
        weather_summary += "\n未来几天预报：\n"
        for f in forecast:
            weather_summary += f"  {f['date']}：{', '.join(f['descriptions'])}，{f['temp_min']}°C ~ {f['temp_max']}°C\n"

    tags_summary = _format_tags(user_tags)
    start_date = context.get("start_date", "未指定")
    end_date = context.get("end_date", "未指定")
    user_message = (
        f"{weather_summary}\n"
        f"旅行日期：{start_date} 至 {end_date}\n"
        f"用户标签：\n{tags_summary}\n"
        f"旅行目的地：{city}\n"
        f"请给出穿衣建议、工具建议和恶劣天气应对方案。"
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
