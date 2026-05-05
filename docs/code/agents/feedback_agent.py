"""Feedback sub-agent — 1-5 star scoring, auto-correct user tags, closed-loop preference learning."""

import json
import os
from datetime import datetime
from utils.llm_client import call_llm
from utils.data_utils import load_json, save_json, update_json


SYSTEM_PROMPT = """你是一个偏好学习系统。根据用户对旅游推荐结果的评分和反馈，
分析用户的真实偏好，并建议调整哪些个性化标签（增加、删除或修改权重）。

输入包含：
- 用户当前的标签
- 本次推荐的领域（天气/交通/住宿/景点/餐饮）
- 用户评分（1-5星）和文字反馈

请输出以下格式的JSON（不要输出其他内容）：
{
  "analysis": "对用户反馈的简短分析",
  "tag_adjustments": [
    {"action": "add", "category": "类别名", "tag": "标签名"},
    {"action": "remove", "category": "类别名", "tag": "标签名"},
    {"action": "weight_change", "category": "类别名", "tag": "标签名", "new_weight": 0.8}
  ],
  "summary": "一句话总结本次偏好学习结果"
}
"""


def save_feedback(
    user_tags: dict,
    agent_name: str,
    rating: int,
    comment: str,
    context: dict,
) -> dict:
    """Record a feedback entry and adjust user tags based on LLM analysis."""
    # Save feedback entry
    feedback_data = load_json("feedback.json")
    if not isinstance(feedback_data, list):
        feedback_data = []

    entry = {
        "timestamp": datetime.now().isoformat(),
        "agent": agent_name,
        "rating": rating,
        "comment": comment,
        "context": context,
    }
    feedback_data.append(entry)
    save_json("feedback.json", feedback_data)

    # Let LLM analyze and suggest tag adjustments
    tags_summary = _format_tags(user_tags)
    user_message = (
        f"当前用户标签：\n{tags_summary}\n\n"
        f"推荐领域：{agent_name}\n"
        f"用户评分：{'⭐' * rating} ({rating}/5)\n"
        f"用户反馈：{comment}\n"
        f"旅行上下文：出发地={context.get('origin', '')}, 目的地={context.get('destination', '')}"
    )

    response = call_llm(SYSTEM_PROMPT, user_message, temperature=0.3)

    # Try to parse LLM response as JSON for tag adjustments
    try:
        adjustment = json.loads(response)
    except json.JSONDecodeError:
        adjustment = {
            "analysis": "无法解析LLM调整建议",
            "tag_adjustments": [],
            "summary": response[:200],
        }

    return {
        "entry": entry,
        "adjustment": adjustment,
    }


def apply_tag_adjustments(user_tags: dict, adjustments: list) -> dict:
    """Apply suggested tag adjustments to the user profile. Returns updated tags."""
    updated = {k: (list(v) if isinstance(v, list) else v) for k, v in user_tags.items()}

    for adj in adjustments:
        action = adj.get("action")
        category = adj.get("category")
        tag = adj.get("tag")

        if action == "add":
            if category not in updated:
                updated[category] = []
            if tag not in updated[category]:
                updated[category].append(tag)

        elif action == "remove":
            if category in updated and isinstance(updated[category], list):
                if tag in updated[category]:
                    updated[category].remove(tag)

        elif action == "weight_change":
            # Weights stored separately in the profile
            pass

    return updated


def get_feedback_stats() -> dict:
    """Return summary statistics from all feedback."""
    feedback_data = load_json("feedback.json")
    if not isinstance(feedback_data, list) or not feedback_data:
        return {"total": 0, "avg_rating": 0, "by_agent": {}}

    ratings = [f["rating"] for f in feedback_data]
    by_agent = {}
    for f in feedback_data:
        agent = f.get("agent", "unknown")
        if agent not in by_agent:
            by_agent[agent] = []
        by_agent[agent].append(f["rating"])

    return {
        "total": len(feedback_data),
        "avg_rating": round(sum(ratings) / len(ratings), 2),
        "by_agent": {k: round(sum(v) / len(v), 2) for k, v in by_agent.items()},
    }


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
