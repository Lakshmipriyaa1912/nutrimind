import os


def get_db_config():
    """Read MySQL settings from environment variables.

    Works with our own names (DB_HOST ...) and with Railway's MySQL names
    (MYSQLHOST ...), so you can use whichever your host provides.
    """
    return {
        "host": os.environ.get("DB_HOST") or os.environ.get("MYSQLHOST", "localhost"),
        "user": os.environ.get("DB_USER") or os.environ.get("MYSQLUSER", "root"),
        "password": os.environ.get("DB_PASSWORD") or os.environ.get("MYSQLPASSWORD", ""),
        "database": os.environ.get("DB_NAME") or os.environ.get("MYSQLDATABASE", "LLM_PROJECT"),
        "port": int(os.environ.get("DB_PORT") or os.environ.get("MYSQLPORT", 3306)),
        "connection_timeout": 15,
                "use_pure": True,
    }  