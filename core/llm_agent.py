import json
import os
import random

import requests

from core.recommender import filter_meals

API_URL = "https://router.huggingface.co/v1/chat/completions"
MODEL = "deepseek-ai/DeepSeek-V3.2-Exp:novita"


def _fallback_plan(meals):
    """Random plan used when the AI fails or returns something unusable."""
    plan = {}
    for meal_type in ("Breakfast", "Lunch", "Dinner"):
        options = [m for m in meals if m["meal_type"] == meal_type]
        plan[meal_type] = random.choice(options) if options else {"recipe": "No meal found", "calories": 0}
    return plan


def _parse_json(text):
    """Turn the AI reply into a dict (also handles ```json fences)."""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


def generate_meal_plan(user_input):
    meals = filter_meals(user_input)

    prompt = f"""
    You are a meal planning assistant. Select exactly 1 Breakfast, 1 Lunch, and 1 Dinner
    from this dataset:
    {meals}

    The user profile is: {user_input}.
    1. Return valid JSON with keys: Breakfast, Lunch, Dinner.
    2. Each entry must include recipe, meal_type and calories only.
    3. CRITICAL: Do not include any markdown e.g(```json , ```)
    4. Output should be a json only.
    """

    token = os.environ.get("HF_TOKEN")
    if not token:
        print("HF_TOKEN is not set - using random fallback plan")
        return _fallback_plan(meals)

    try:
        response = requests.post(
            API_URL,
            headers={"Authorization": f"Bearer {token}"},
            json={"messages": [{"role": "user", "content": prompt}], "model": MODEL},
            timeout=60,
        ).json()
        content = response["choices"][0]["message"]["content"]
        return _parse_json(content)
    except Exception as e:
        print("LLM failed, using fallback:", e)
        return _fallback_plan(meals)
