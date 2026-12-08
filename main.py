import os

from flask import Flask, render_template, request, redirect, session
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

from core.llm_agent import generate_meal_plan
from core.user_profile import update_profile, user_profile, log_habit
from core.recommender import suggest_alternate
from database.db import get_connection, init_db

app = Flask(__name__)
# Set SECRET_KEY in your hosting dashboard (any long random text).
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

# Create tables on start-up (does nothing if they already exist)
try:
    init_db()
except Exception as e:
    print("Could not initialise database:", e)


# ----------------- LOGIN -----------------
@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        connection = cursor = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE user_name = %s", (username,))
            user = cursor.fetchone()

            if user and check_password_hash(user["password"], password):
                session["username"] = username
                session["user_id"] = user["user_id"]
                return redirect("/dashboard")
            error = "Invalid username or password"
        except Error as e:
            error = e
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()

    return render_template("login.html", error=error)


# ----------------- SIGNUP -----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    success = None

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm = request.form.get("confirm")

        if password != confirm:
            error = "❌ Passwords do not match"
        elif not username or not password:
            error = "⚠️ Please fill all fields"
        else:
            connection = cursor = None
            try:
                connection = get_connection()
                cursor = connection.cursor()
                cursor.execute(
                    "INSERT INTO users (user_name, password) VALUES (%s, %s)",
                    (username, generate_password_hash(password)),
                )
                connection.commit()
                success = f"✅ Account created successfully for {username}!"
            except Error as e:
                error = "That username may already exist." if getattr(e, "errno", None) == 1062 else e
            finally:
                if cursor:
                    cursor.close()
                if connection and connection.is_connected():
                    connection.close()

    return render_template("signup.html", error=error, success=success)


# ----------------- DASHBOARD -----------------
@app.route("/dashboard")
def dashboard():
    username = session.get("username", "Guest")
    return render_template("dashboard.html", username=username)


# ----------------- MEAL PLANNER -----------------
@app.route("/meal-planner", methods=["GET", "POST"])
def meal_planner():
    if request.method == "POST":
        user_input = {
            "age": int(request.form.get("age")),
            "gender": request.form.get("gender"),
            "height": request.form.get("height"),
            "weight": request.form.get("weight"),
            "calories": int(request.form.get("calories")),
            "conditions": request.form.get("conditions").split(","),
            "vegetarian": (request.form.get("vegetarian") or "").strip().lower() == "yes",
            "allergies": request.form.get("allergies").split(","),
        }

        plan = generate_meal_plan(user_input)
        session["meal_plan"] = plan

        return render_template("meal_plan_results.html", plan=plan)

    return render_template("meal_planner.html")


# ----------------- MEAL FEEDBACK -----------------
@app.route("/meal-feedback", methods=["POST"])
def meal_feedback():
    meal_type = request.form.get("meal_type")
    recipe = request.form.get("recipe")
    feedback = request.form.get("feedback")

    plan = session.get("meal_plan", {})
    meal_obj = plan.get(meal_type, {"recipe": recipe})
    update_profile(meal_obj, feedback)

    alt = None
    if feedback == "dislike":
        alt = suggest_alternate(meal_type, recipe)

    return render_template(
        "meal_plan_results.html",
        plan=plan,
        user_profile=user_profile,
        alt=alt,
        feedback=feedback,
        disliked_meal=meal_type,
    )


# ----------------- ACCEPT ALTERNATE -----------------
@app.route("/accept-alternate", methods=["POST"])
def accept_alternate():
    meal_type = request.form.get("meal_type")
    recipe = request.form.get("recipe")
    calories = request.form.get("calories")

    plan = session.get("meal_plan", {})
    plan[meal_type] = {"recipe": recipe, "calories": int(calories)}
    session["meal_plan"] = plan

    return render_template("meal_plan_results.html", plan=plan)


# ----------------- HABIT TRACKING -----------------
@app.route("/habit-tracking", methods=["GET", "POST"])
def habit_tracking():
    if request.method == "POST":
        water = int(request.form.get("water"))
        sleep = float(request.form.get("sleep"))
        exercise = int(request.form.get("exercise"))
        sugar = int(request.form.get("sugar"))

        user_id = session.get("user_id")
        if not user_id:
            return redirect("/")
        streaks = log_habit(user_id, exercise, water, sugar, sleep)

        tips = []
        if sleep < 7:
            tips.append("💡 Try to get 7–8 hours of sleep for better recovery.")
        if water >= 2000:
            tips.append("💡 You're consistent with hydration 👏 Keep it up!")
        if exercise < 30:
            tips.append("💡 Add at least 30 mins of exercise daily for better health.")
        if sugar > 2:
            tips.append("💡 Reduce sugar intake to maintain energy balance.")

        return render_template("habit_results.html", streaks=streaks, tips=tips)

    return render_template("habit_tracking.html")


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
