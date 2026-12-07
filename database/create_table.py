"""Run once by hand if you want:  python -m database.create_table
(The app also does this automatically on start-up.)"""
from database.db import init_db

if __name__ == "__main__":
    init_db()
    print("Tables are ready.")
