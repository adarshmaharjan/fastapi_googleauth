from functools import lru_cache
from typing import Annotated, Any

import mysql.connector
from fastapi import Depends

from utils.config import Settings


@lru_cache
def get_settings() -> Settings:
    return Settings()


def connect_to_db(settings: Annotated[Settings, Depends(get_settings)]) -> Any:
    DB_CONFIG: dict[str, str | int] = {
        "host": settings.MYSQL_HOST,
        "port": settings.MYSQL_PORT,
        "user": settings.MYSQL_USER,
        "password": settings.MYSQL_PASSWORD,
        "database": settings.MYSQL_DATABASE,
    }

    print(DB_CONFIG)
    return mysql.connector.connect(**DB_CONFIG)
