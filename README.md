# NutriMind – AI Meal Planner & Habit Tracker

A Flask web app that creates a daily Indian meal plan (breakfast, lunch, dinner) using an LLM,
learns from like/dislike feedback, and tracks daily habits (water, sleep, exercise, sugar) with streaks.

## Tech stack
- **Frontend:** HTML templates (`templates/`) + CSS (`static/`)
- **Backend:** Python / Flask (`main.py`, `core/`, `database/`)
- **Database:** MySQL
- **AI:** DeepSeek via Hugging Face Inference API

## Project structure
```
main.py            Flask app and routes
config.py          Reads settings from environment variables
core/              LLM agent, recommender, user profile and habit logic
database/          MySQL connection and table creation
data/              Indian meals dataset
templates/         HTML pages (frontend)
static/            CSS files (frontend)
```

## Run locally
1. `pip install -r requirements.txt`
2. Create a MySQL database named `LLM_PROJECT`
3. Copy `.env.example` to `.env`, fill in your values, and load them
   (or set them as environment variables in your terminal)
4. `python main.py` and open http://127.0.0.1:5000

Tables are created automatically on first start.

## Deploy (Railway)
1. Push this repo to GitHub
2. Railway → New Project → Deploy from GitHub repo
3. Add a MySQL service and link its variables to the app
4. Add variables `HF_TOKEN` and `SECRET_KEY` to the app
5. Railway uses the `Procfile` to start the app
