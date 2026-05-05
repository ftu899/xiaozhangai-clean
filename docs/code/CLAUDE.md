# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run main.py

# Run a single agent in isolation
python -c "from agents.weather_agent import run; print(run({}, {'destination': '北京'}))"
```

No tests or linting configured yet.

## Architecture

**Main Agent pattern** — `main.py` is both the Streamlit UI and the central dispatcher:
1. Intent recognition via keyword matching (`INTENT_KEYWORDS` dict maps keywords → agent key)
2. Routes to one of 5 functional sub-agents
3. For "complete plan" requests, chains all agents sequentially and saves the result as `trip_plan`

All agent interface is a single `run(user_tags: dict, context: dict) -> str` function. This makes swapping or upgrading an agent a drop-in operation.

### Sub-agents (`agents/`)

Each agent calls `call_llm()` with a domain-specific system prompt, passing formatted user tags and trip context. They are stateless — all state lives in Streamlit session and JSON files.

- `weather_agent.py` — calls `get_weather()` first, then feeds weather data + tags to LLM for clothing/tool/bad-weather advice
- `traffic_agent.py` — inter-city + intra-city planning, personalized by budget and travel style
- `hotel_agent.py` — lodging near attractions, budget-matched, pitfall warnings
- `spot_agent.py` — multi-day route optimization, photo spots, crowd timing
- `food_agent.py` — nearby dining integrated with spots, taste + budget + avoidance
- `feedback_agent.py` — records 1-5 star ratings to `feedback.json`, calls LLM to suggest tag adjustments, returns structured JSON; `apply_tag_adjustments()` applies those changes to user profile

### Utilities (`utils/`)

- `llm_client.py` — `call_llm(system_prompt, user_message, temperature)` abstracts DeepSeek vs Claude. Falls back to mock response when no API key is configured, so the app always runs.
- `data_utils.py` — `load_json` / `save_json` / `update_json` for the `data/` directory
- `weather_api.py` — `get_weather(city)` returns current + 5-day forecast. Falls back to mock data without an API key.

### Tags (`config/tags.py`)

Five tag categories as nested dicts: `TRAVEL_GOAL_TAGS`, `BUDGET_TAGS`, `STYLE_TAGS`, `SPECIAL_NEEDS_TAGS`, `AVOIDANCE_TAGS`. Budget is rendered as a selectbox (single choice), others as multiselect. Tags persist in `data/user_profile.json` and drive all agent recommendations.

### Data flow

```
User input → intent recognition → dispatch_agent() → sub-agent run() → call_llm() → response
                                                                              ↑
                              User tags (session_state ← user_profile.json)  |
                              Trip context (origin, destination, days)       |
                                                                              ↓
                         Feedback rating → feedback_agent.save_feedback() → tag adjustment → save_json
```

### Streamlit session state keys

- `user_tags` — dict of 5 tag categories
- `messages` — chat history list of `{"role", "content", "agent_key"?}`
- `trip_plan` — current unsaved trip; `saved_trips` list; `favorites` list
- `origin`, `destination`, `trip_days`, `custom_spots` — trip context

## Key constraints (from README §8)

- All features work offline (local JSON via `data_utils.py`)
- No OTA transactions, no ads — pure personalization
- App must run without API keys — mock fallbacks in `llm_client.py` and `weather_api.py`
- Feedback loop: ratings → tag auto-correction → progressively better recommendations
