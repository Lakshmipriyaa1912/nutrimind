import random
from data.indian_meals import indian_meals
from core.user_profile import user_profile

def filter_meals(user_input):
    filtered = []
    for meal in indian_meals:
        if user_input["vegetarian"] and any(ing in ["Chicken", "Fish", "Eggs"] for ing in meal["ingredients"]):
            continue
        if any(allergy.strip() in meal["ingredients"] for allergy in user_input["allergies"] if allergy.strip()):
            continue
        if any(ing in user_profile["ingredient_preferences"]["disliked"] for ing in meal["ingredients"]):
            continue
        filtered.append(meal)
    return filtered

def suggest_alternate(meal_type, excluded_recipe):
    alternatives = [m for m in indian_meals if m["meal_type"] == meal_type and m["recipe"] != excluded_recipe]
    return random.choice(alternatives) if alternatives else None
# ...existing code...

def recommend_meal(meal_type="Breakfast"):
    options = [m for m in indian_meals if m["meal_type"] == meal_type]
    return random.choice(options) if options else None