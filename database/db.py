import time

import mysql.connector
from config import get_db_config


def get_connection():
    """Try up to 3 times, because the network to the cloud DB can be flaky."""
    last_error = None
    for attempt in range(3):
        try:
            return mysql.connector.connect(**get_db_config())
        except mysql.connector.Error as e:
            last_error = e
            time.sleep(1)
    raise last_error


def init_db():
    """Create the tables if they do not exist yet (safe to run many times)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INT AUTO_INCREMENT PRIMARY KEY,
            user_name VARCHAR(100) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS streaks (
            user_id INT PRIMARY KEY,
            exercise_streak INT NOT NULL DEFAULT 0,
            water_streak INT NOT NULL DEFAULT 0,
            sugar_streak INT NOT NULL DEFAULT 0,
            sleep_streak INT NOT NULL DEFAULT 0,
            last_logged DATE NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        )
    """)
    conn.commit()
    cur.close()
    conn.close()