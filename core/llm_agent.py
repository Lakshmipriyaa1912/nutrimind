import json
import os
import random

from google import genai
from google.genai import types

from core.recommender import filter_meals

MODEL = "gemini-3.7-flash"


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
    3. Output should be JSON only, with no markdown.
    """

    key = os.environ.get("LLM_API_KEY")
    if not key:
        print("LLM_API_KEY is not set - using random fallback plan")
        return _fallback_plan(meals)

    try:
        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        return _parse_json(response.text)
    except Exception as e:
        print("LLM failed, using fallback:", e)
        return _fallback_plan(meals)
