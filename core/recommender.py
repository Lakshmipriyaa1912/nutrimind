import random
from data.indian_meals import indian_meals
from core.user_profile import user_profile

NON_VEG_WORDS = ("chicken", "fish", "egg")


def filter_meals(user_input):
    allergies = [a.strip().lower() for a in user_input["allergies"] if a.strip()]
    disliked = [d.lower() for d in user_profile["ingredient_preferences"]["disliked"]]

    filtered = []
    for meal in indian_meals:
        ingredients = [str(i).lower() for i in meal["ingredients"]]

        if user_input["vegetarian"] and any(
            word in ing for ing in ingredients for word in NON_VEG_WORDS
        ):
            continue
        if any(allergy in ing for ing in ingredients for allergy in allergies):
            continue
        if any(ing in disliked for ing in ingredients):
            continue
        filtered.append(meal)
    return filtered


def suggest_alternate(meal_type, excluded_recipe, user_input=None):
    if user_input:
        pool = filter_meals(user_input)
    else:
        pool = indian_meals
    alternatives = [
        m for m in pool
        if m["meal_type"] == meal_type and m["recipe"] != excluded_recipe
    ]
    return random.choice(alternatives) if alternatives else None


def recommend_meal(meal_type="Breakfast"):
    options = [m for m in indian_meals if m["meal_type"] == meal_type]
    return random.choice(options) if options else None
