import datetime
from database.db import get_connection
from datetime import date, timedelta

user_profile = {
    "liked_meals": [],
    "disliked_meals": [],
    "ingredient_preferences": {"liked": [], "disliked": []},
    "habits": {"water": [], "sleep": [], "exercise": [], "sugar": []},
    "streaks": {"water": 0, "sleep": 0, "exercise": 0, "sugar": 0}
}

def update_profile(meal, feedback):
    """Update user preferences (no ingredients)."""
    recipe_name = meal.get("recipe", "Unknown")

    if feedback == "like" and recipe_name not in user_profile["liked_meals"]:
        user_profile["liked_meals"].append(recipe_name)

    elif feedback == "dislike" and recipe_name not in user_profile["disliked_meals"]:
        user_profile["disliked_meals"].append(recipe_name)

# --- Habit Goals ---
goals = {
    "water": 2000,    # ml
    "sleep": 7,       # hours
    "exercise": 30,   # minutes
    "sugar": 2        # items (lower is better)
}

def log_habit(user_id, exercise, water, sugar, sleep):
# def log_habit(habit_type, value):
    # today = str(datetime.date.today())
    # user_profile["habits"][habit_type].append({"date": today, "value": value})
    # update_streak(habit_type, value)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    today = date.today()
    yesterday = today - timedelta(days=1)

    # Step 1: Fetch current streak data
    cursor.execute("SELECT * FROM streaks WHERE user_id = %s", (user_id,))
    record = cursor.fetchone()

    # Step 2: Initialize if user has no record yet
    if not record:
        record = {
            "exercise_streak": 0,
            "water_streak": 0,
            "sugar_streak": 0,
            "sleep_streak": 0,
            "last_logged": None
        }
        cursor.execute("INSERT INTO streaks (user_id) VALUES (%s)", (user_id,))
        conn.commit()

    # Step 3: Reset all streaks if the user missed a day
    missed_day = record["last_logged"] and record["last_logged"] < yesterday
    if missed_day:
        record.update({
            "exercise_streak": 0,
            "water_streak": 0,
            "sugar_streak": 0,
            "sleep_streak": 0
        })

    # Step 4: Compare today’s data with goals
    habits = {
        "exercise": exercise,
        "water": water,
        "sugar": sugar,
        "sleep": sleep
    }

    for habit, value in habits.items():
        if habit == "sugar":
            success = value <= goals[habit]
        else:
            success = value >= goals[habit]

        # Increment or reset per habit
        if success:
            record[f"{habit}_streak"] += 1
        else:
            record[f"{habit}_streak"] = 0

    # Step 5: Update record in DB
    cursor.execute("""
        UPDATE streaks
        SET exercise_streak = %s,
            water_streak = %s,
            sugar_streak = %s,
            sleep_streak = %s,
            last_logged = %s
        WHERE user_id = %s
    """, (
        record["exercise_streak"],
        record["water_streak"],
        record["sugar_streak"],
        record["sleep_streak"],
        today,
        user_id
    ))

    conn.commit()

    # --- Close Connection ---
    cursor.close()
    conn.close()

    # Step 6: Return the updated streaks as a dictionary
    return {
        "exercise": record["exercise_streak"],
        "water": record["water_streak"],
        "sugar": record["sugar_streak"],
        "sleep": record["sleep_streak"]
    }


# def update_streak(habit_type, value):
#     goals = {"water": 2000, "sleep": 7, "exercise": 30, "sugar": 2}
#     if habit_type == "sugar":
#         success = value <= goals[habit_type]
#     else:
#         success = value >= goals[habit_type]
#     if success:
#         user_profile["streaks"][habit_type] += 1
#     else:
#         user_profile["streaks"][habit_type] = 0