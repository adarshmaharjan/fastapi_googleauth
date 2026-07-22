from typing import Annotated

from fastapi import APIRouter, Depends

from utils.db_helper import connect_to_db, get_settings
from utils.schema import User
from utils.config import Settings

from .auth import get_current_active_user

router = APIRouter()


@router.get("/users/me")
async def get_current_user(
    current_user: Annotated[User, Depends(get_current_active_user)]
):
    """Get current authenticated user's information"""
    return {"user": current_user}


@router.get("/users/public")
async def get_public_users(
    settings: Annotated[Settings, Depends(get_settings)]
):
    """Get list of all users (public endpoint)"""
    conn = connect_to_db(settings)
    cursor = conn.cursor(dictionary=True)

    query = "SELECT username, email FROM users;"
    cursor.execute(query)
    users = cursor.fetchall()

    cursor.close()
    conn.close()

    return {"users": users}


@router.get("/users/me/profile")
async def get_user_profile(
    current_user: Annotated[User, Depends(get_current_active_user)],
    settings: Annotated[Settings, Depends(get_settings)]
):
    """Get detailed profile of current authenticated user"""
    conn = connect_to_db(settings)
    cursor = conn.cursor(dictionary=True)

    query = "SELECT username, email FROM users WHERE username = %s;"
    cursor.execute(query, (current_user.username,))
    user_data = cursor.fetchone()

    cursor.close()
    conn.close()

    return {"profile": user_data if user_data else current_user}
