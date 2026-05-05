"""
AI Travel Assistant — Main Agent + Vertical Sub-Agent Architecture.
Entry point: streamlit run main.py
"""

import streamlit as st
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, date, timedelta

from config.tags import ALL_TAG_CATEGORIES
from utils.data_utils import load_json, save_json
from agents.weather_agent import run as run_weather
from agents.traffic_agent import run as run_traffic
from agents.hotel_agent import run as run_hotel
from agents.spot_agent import run as run_spot
from agents.food_agent import run as run_food
from agents.feedback_agent import save_feedback, apply_tag_adjustments, get_feedback_stats


# ─── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(page_title="AI旅游助手", page_icon="✈️", layout="wide")
st.title("✈️ AI 个性化旅游助手")
st.caption("填写信息 → 一键生成 → 查看分类推荐 | 千人千策 | 纯个性化推荐")


# ─── Session init ────────────────────────────────────────────────────────────
if "user_tags" not in st.session_state:
    profile = load_json("user_profile.json")
    st.session_state.user_tags = {k: v for k, v in profile.items() if k != "trip_history"}
    st.session_state.trip_history = profile.get("trip_history", [])

if "trip_plan" not in st.session_state:
    trip_data = load_json("trip_plan.json")
    st.session_state.trip_plan = trip_data.get("current_trip", {})
    st.session_state.saved_trips = trip_data.get("saved_trips", [])
    st.session_state.favorites = trip_data.get("favorites", [])

if "start_date" not in st.session_state:
    st.session_state.start_date = date.today() + timedelta(days=1)
if "end_date" not in st.session_state:
    st.session_state.end_date = date.today() + timedelta(days=4)

if "generated_results" not in st.session_state:
    st.session_state.generated_results = {}

if "ratings" not in st.session_state:
    st.session_state.ratings = {}  # agent_key -> rating_value


# ─── Agent metadata ──────────────────────────────────────────────────────────
AGENT_META = {
    "weather":  ("🌤️", "天气穿衣建议"),
    "traffic":  ("🚗", "交通出行规划"),
    "hotel":    ("🏨", "住宿推荐"),
    "spot":     ("🗺️", "景点游玩路线"),
    "food":     ("🍜", "美食推荐"),
}

AGENT_RUNNERS = {
    "weather":  run_weather,
    "traffic":  run_traffic,
    "hotel":    run_hotel,
    "spot":     run_spot,
    "food":     run_food,
}

AGENT_ORDER = ["weather", "traffic", "hotel", "spot", "food"]


# ─── Build context from session state ────────────────────────────────────────
def build_context() -> dict:
    start = st.session_state.get("start_date", date.today() + timedelta(days=1))
    end = st.session_state.get("end_date", date.today() + timedelta(days=4))
    if isinstance(start, date):
        start = start.isoformat()
    if isinstance(end, date):
        end = end.isoformat()
    trip_days = st.session_state.get("trip_days", 3)
    return {
        "origin": st.session_state.get("origin", ""),
        "destination": st.session_state.get("destination", ""),
        "start_date": start,
        "end_date": end,
        "trip_days": trip_days,
        "attractions": st.session_state.get("attractions", []),
        "custom_spots": st.session_state.get("custom_spots", []),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN PAGE — Form
# ═══════════════════════════════════════════════════════════════════════════════

# ─── Row 1: Tags ─────────────────────────────────────────────────────────────
st.subheader("🏷️ 个性化标签")
tag_cols = st.columns(5)

for idx, (category, tags_dict) in enumerate(ALL_TAG_CATEGORIES.items()):
    with tag_cols[idx]:
        current = st.session_state.user_tags.get(category, [])

        if category == "预算":
            selected = st.selectbox(
                f"💰 {category}",
                options=list(tags_dict.keys()),
                index=list(tags_dict.keys()).index(current) if current in tags_dict else 2,
                key=f"tag_{category}",
            )
            st.session_state.user_tags[category] = selected
        else:
            if isinstance(current, str):
                current = [current] if current else []
            selected = st.multiselect(
                f"🏷️ {category}",
                options=list(tags_dict.keys()),
                default=[t for t in current if t in tags_dict],
                key=f"tag_{category}",
            )
            st.session_state.user_tags[category] = selected

# ─── Row 2: Trip info ────────────────────────────────────────────────────────
st.divider()
st.subheader("🗺️ 旅行信息")

info_col1, info_col2, info_col3, info_col4 = st.columns(4)

with info_col1:
    origin = st.text_input(
        "📍 出发城市",
        value=st.session_state.get("origin", ""),
        key="origin_input",
        placeholder="例如：北京",
    )
    if origin:
        st.session_state.origin = origin

with info_col2:
    destination = st.text_input(
        "🎯 目的地城市",
        value=st.session_state.get("destination", ""),
        key="dest_input",
        placeholder="例如：青岛",
    )
    if destination:
        st.session_state.destination = destination

with info_col3:
    start_date = st.date_input(
        "📅 出发日期",
        value=st.session_state.get("start_date", date.today() + timedelta(days=1)),
        min_value=date.today(),
        key="start_date_input",
    )
    st.session_state.start_date = start_date

with info_col4:
    end_date = st.date_input(
        "📅 返回日期",
        value=st.session_state.get("end_date", date.today() + timedelta(days=4)),
        min_value=start_date,
        key="end_date_input",
    )
    st.session_state.end_date = end_date

# Auto-compute trip days
trip_days = max(1, (end_date - start_date).days)
st.session_state.trip_days = trip_days
st.caption(f"📍 共计 **{trip_days}** 天行程")

custom_spots = st.text_area(
    "📍 想去哪些景点 / 有什么特殊需求（一行一个，可选）",
    value="\n".join(st.session_state.get("custom_spots", [])),
    key="spots_input",
    placeholder="例如：\n崂山\n栈桥\n想吃海鲜大餐",
    height=80,
)
st.session_state.custom_spots = [s.strip() for s in custom_spots.split("\n") if s.strip()]

# ─── Row 3: Generate button ──────────────────────────────────────────────────
st.divider()

gen_col1, gen_col2, gen_col3 = st.columns([1, 2, 1])
with gen_col2:
    if st.button("🚀 一键生成我的旅游助手方案", type="primary", use_container_width=True):
        dest = st.session_state.get("destination", "")
        if not dest:
            st.error("⚠️ 请先填写「目的地城市」！")
        else:
            context = build_context()
            tags = st.session_state.user_tags

            results = {}
            progress_text = "正在为您生成个性化旅游方案..."
            progress_bar = st.progress(0, text=progress_text)

            with ThreadPoolExecutor(max_workers=5) as executor:
                future_to_agent = {
                    executor.submit(AGENT_RUNNERS[agent_key], tags, context): agent_key
                    for agent_key in AGENT_ORDER
                }

                completed = 0
                for future in as_completed(future_to_agent):
                    agent_key = future_to_agent[future]
                    completed += 1
                    icon, name = AGENT_META[agent_key]
                    progress_bar.progress(
                        completed / len(AGENT_ORDER),
                        text=f"✅ {icon} {name} 完成 ({completed}/{len(AGENT_ORDER)})",
                    )
                    try:
                        results[agent_key] = future.result()
                    except Exception as e:
                        results[agent_key] = f"⚠️ 生成失败：{e}"

            progress_bar.progress(1.0, text="✅ 全部生成完成！")
            st.session_state.generated_results = results

            # Build trip plan for save/export
            full_text = ""
            for agent_key in AGENT_ORDER:
                icon, name = AGENT_META[agent_key]
                full_text += f"## {icon} {name}\n\n{results[agent_key]}\n\n---\n\n"

            trip_plan = {
                "created_at": datetime.now().isoformat(),
                "origin": context["origin"],
                "destination": context["destination"],
                "start_date": context["start_date"],
                "end_date": context["end_date"],
                "days": context["trip_days"],
                "tags": tags,
                "content": full_text,
            }
            st.session_state.trip_plan = trip_plan
            save_json("trip_plan.json", {
                "current_trip": trip_plan,
                "saved_trips": st.session_state.saved_trips,
                "favorites": st.session_state.favorites,
            })

            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN PAGE — Results
# ═══════════════════════════════════════════════════════════════════════════════

if st.session_state.generated_results:
    st.divider()
    st.subheader("📋 您的个性化旅游方案")

    for agent_key in AGENT_ORDER:
        icon, name = AGENT_META[agent_key]
        response = st.session_state.generated_results.get(agent_key, "")

        if not response:
            continue

        with st.expander(f"{icon} {name}", expanded=True):
            st.markdown(response)

            # Rating widget
            rating_key = f"rating_{agent_key}"
            if rating_key not in st.session_state.ratings:
                st.divider()
                st.caption("💬 这个建议对你有帮助吗？")

                star_cols = st.columns([1, 1, 1, 1, 1, 3])
                rating_value = None
                for j, col in enumerate(star_cols[:5]):
                    with col:
                        if st.button(f"{j+1}⭐", key=f"star_{agent_key}_{j}"):
                            rating_value = j + 1

                if rating_value:
                    st.session_state.ratings[rating_key] = rating_value

                    # Process feedback
                    result = save_feedback(
                        st.session_state.user_tags,
                        agent_key,
                        rating_value,
                        f"用户评分 {rating_value} 星",
                        build_context(),
                    )

                    # Apply tag adjustments
                    if result["adjustment"].get("tag_adjustments"):
                        adjusted = apply_tag_adjustments(
                            st.session_state.user_tags,
                            result["adjustment"]["tag_adjustments"],
                        )
                        st.session_state.user_tags = adjusted
                        profile = adjusted.copy()
                        profile["trip_history"] = st.session_state.trip_history
                        save_json("user_profile.json", profile)

                    st.success(f"感谢评分！{result['adjustment'].get('summary', '')}")
                    st.rerun()
            else:
                st.caption(f"已评分: {st.session_state.ratings[rating_key]}⭐")


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR — Auxiliary functions
# ═══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.header("💾 用户设置")

    if st.button("💾 保存个性化标签", use_container_width=True):
        profile = st.session_state.user_tags.copy()
        profile["trip_history"] = st.session_state.trip_history
        save_json("user_profile.json", profile)
        st.success("标签已保存!")

    st.divider()
    st.header("📊 反馈统计")

    stats = get_feedback_stats()
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("总反馈数", stats["total"])
    with col_b:
        st.metric("平均评分", f"{stats['avg_rating']} ⭐")
    if stats["by_agent"]:
        with st.expander("各Agent评分"):
            for agent, avg in stats["by_agent"].items():
                icon, name = AGENT_META.get(agent, ("", agent))
                st.write(f"{icon} {name}: {avg} ⭐")

    st.divider()
    st.header("📋 行程管理")

    col_save, col_fav = st.columns(2)

    with col_save:
        if st.button("💾 保存行程", use_container_width=True):
            if st.session_state.trip_plan:
                st.session_state.saved_trips.append(st.session_state.trip_plan)
                save_json("trip_plan.json", {
                    "current_trip": st.session_state.trip_plan,
                    "saved_trips": st.session_state.saved_trips,
                    "favorites": st.session_state.favorites,
                })
                st.success("行程已保存!")
            else:
                st.warning("暂无行程，请先生成")

    with col_fav:
        if st.button("⭐ 收藏", use_container_width=True):
            if st.session_state.trip_plan:
                fav = {
                    "timestamp": datetime.now().isoformat(),
                    "destination": st.session_state.get("destination", ""),
                    "content": st.session_state.trip_plan.get("content", "")[:500],
                }
                st.session_state.favorites.append(fav)
                save_json("trip_plan.json", {
                    "current_trip": st.session_state.trip_plan,
                    "saved_trips": st.session_state.saved_trips,
                    "favorites": st.session_state.favorites,
                })
                st.success("已收藏!")
            else:
                st.warning("暂无内容可收藏")

    if st.session_state.trip_plan:
        json_str = json.dumps(st.session_state.trip_plan, ensure_ascii=False, indent=2)
        st.download_button(
            "📤 导出 JSON",
            json_str,
            file_name=f"trip_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
            mime="application/json",
            use_container_width=True,
        )

    st.divider()
    st.header("📂 历史记录")

    tab1, tab2 = st.tabs(["已保存行程", "收藏夹"])

    with tab1:
        if st.session_state.saved_trips:
            for idx, trip in enumerate(st.session_state.saved_trips):
                dest = trip.get('destination', '未知')
                sd = trip.get('start_date', '')[:10]
                ed = trip.get('end_date', '')[:10]
                title = f"📌 {dest}"
                if sd and ed:
                    title += f" ({sd} → {ed})"
                else:
                    title += f" — {trip.get('created_at', '')[:10]}"
                with st.expander(title):
                    # Show full trip content, not just first 300 chars
                    content = trip.get("content", "（空）")
                    st.markdown(content)
                    if st.button("🗑️ 删除", key=f"del_trip_{idx}"):
                        st.session_state.saved_trips.pop(idx)
                        save_json("trip_plan.json", {
                            "current_trip": st.session_state.trip_plan,
                            "saved_trips": st.session_state.saved_trips,
                            "favorites": st.session_state.favorites,
                        })
                        st.rerun()
        else:
            st.info("暂无已保存的行程")

    with tab2:
        if st.session_state.favorites:
            for idx, fav in enumerate(st.session_state.favorites):
                with st.expander(f"⭐ {fav.get('destination', '未知')} — {fav.get('timestamp', '')[:10]}"):
                    st.markdown(fav.get("content", ""))
                    if st.button("🗑️ 删除", key=f"del_fav_{idx}"):
                        st.session_state.favorites.pop(idx)
                        save_json("trip_plan.json", {
                            "current_trip": st.session_state.trip_plan,
                            "saved_trips": st.session_state.saved_trips,
                            "favorites": st.session_state.favorites,
                        })
                        st.rerun()
        else:
            st.info("暂无收藏内容")

    st.divider()
    st.caption("技术栈：Streamlit + DeepSeek/Claude + 本地JSON存储")
    st.caption("纯个性化推荐 | 无广告 | 无OTA交易")
