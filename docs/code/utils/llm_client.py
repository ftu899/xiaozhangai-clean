"""Unified LLM API client — supports DeepSeek and Claude."""

import os
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "deepseek").lower()

if PROVIDER == "deepseek":
    API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    MODEL = "deepseek-chat"
elif PROVIDER == "anthropic":
    API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    BASE_URL = "https://api.anthropic.com"
    MODEL = "claude-sonnet-4-20250514"
else:
    API_KEY = ""
    BASE_URL = ""
    MODEL = ""

MAX_RETRIES = 2
RETRY_DELAY = 2  # seconds


def call_llm(system_prompt: str, user_message: str, temperature: float = 0.7) -> str:
    """Call the LLM and return the response text."""
    if not API_KEY or API_KEY.startswith("your_"):
        return _mock_response(system_prompt, user_message)

    if PROVIDER == "deepseek":
        return _call_deepseek(system_prompt, user_message, temperature)
    elif PROVIDER == "anthropic":
        return _call_claude(system_prompt, user_message, temperature)
    else:
        return f"[错误] 不支持的LLM_PROVIDER: {PROVIDER}"


def _call_deepseek(system_prompt: str, user_message: str, temperature: float) -> str:
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "temperature": temperature,
    }

    last_error = ""
    for attempt in range(1 + MAX_RETRIES):
        try:
            resp = requests.post(
                f"{BASE_URL}/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=60,
            )
            if resp.status_code < 500:
                resp.raise_for_status()
                return resp.json()["choices"][0]["message"]["content"]
            # 5xx: server error, retry
            last_error = f"服务器错误 ({resp.status_code})"
        except requests.HTTPError:
            # 4xx errors, don't retry
            return f"[LLM调用失败] 请求参数有误，请检查 API Key 或模型配置"
        except requests.ConnectionError:
            last_error = "网络连接失败，无法访问 API 服务"
        except requests.Timeout:
            last_error = "请求超时，API 服务响应过慢"
        except Exception as e:
            last_error = f"未知错误"

        if attempt < MAX_RETRIES:
            time.sleep(RETRY_DELAY)

    return f"[LLM调用失败] {last_error}，已重试 {MAX_RETRIES} 次"


def _call_claude(system_prompt: str, user_message: str, temperature: float) -> str:
    headers = {
        "x-api-key": API_KEY,
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01",
    }
    payload = {
        "model": MODEL,
        "max_tokens": 2048,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_message}],
        "temperature": temperature,
    }

    last_error = ""
    for attempt in range(1 + MAX_RETRIES):
        try:
            resp = requests.post(
                f"{BASE_URL}/v1/messages",
                headers=headers,
                json=payload,
                timeout=60,
            )
            if resp.status_code < 500:
                resp.raise_for_status()
                return resp.json()["content"][0]["text"]
            last_error = f"服务器错误 ({resp.status_code})"
        except requests.HTTPError:
            return f"[LLM调用失败] 请求参数有误，请检查 API Key 或模型配置"
        except requests.ConnectionError:
            last_error = "网络连接失败，无法访问 API 服务"
        except requests.Timeout:
            last_error = "请求超时，API 服务响应过慢"
        except Exception as e:
            last_error = "未知错误"

        if attempt < MAX_RETRIES:
            time.sleep(RETRY_DELAY)

    return f"[LLM调用失败] {last_error}，已重试 {MAX_RETRIES} 次"


def _mock_response(system_prompt: str, user_message: str) -> str:
    """Return a mock response when no API key is configured, so the app is always runnable."""
    return (
        "（演示模式 — 请配置 .env 中的 API Key 以启用 AI 推荐）\n\n"
        "系统已为您准备好推荐框架。在真实模式下，AI 会根据您的个性化标签生成详细建议。\n"
        "当前请参考预设数据和本地知识库进行规划。"
    )
