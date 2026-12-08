import os
from google import genai

client = genai.Client(api_key=os.environ["LLM_API_KEY"])

def recommend_meals(goal, diet, allergies, calories):
    prompt = f"""You are a nutrition assistant.
Suggest a one-day meal plan (breakfast, lunch, dinner, snack).
Goal: {goal}
Diet: {diet}
Allergies: {allergies}
Daily calories: {calories}
Give each meal with approximate calories and a short reason."""

    response = client.models.generate_content(
        model="gemini-3.7-flash",
        contents=prompt,
    )
    return response.text
