from datetime import datetime, timedelta, timezone
from typing import Annotated, Any, Literal, cast

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext

from utils.config import Settings
from utils.db_helper import connect_to_db, get_settings
from utils.schema import Token

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_schema = OAuth2PasswordBearer(tokenUrl="token")


router = APIRouter()


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str):
    return pwd_context.hash(password)


def get_user(
    email: str,
):
    conn = connect_to_db(settings=get_settings())
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM users WHERE email = %s;"
    cursor.execute(query, (email,))
    user = cursor.fetchone()
    cursor.close()
    return user


def authenticate_user(email: str, password: str):
    user = get_user(email)
    if not user:
        return False
    user_dict: dict[str, Any] = cast(dict[str, Any], user)
    if not verify_password(password, str(user_dict["hashed_password"])):
        return False
    return user_dict


def create_access_token(
    data: dict[str, Any],
    settings: Annotated[Settings, Depends(get_settings)],
    expires_delta: timedelta | None = None,
    auth_method: Literal["password", "google"] = "password",
):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire, "auth_method": auth_method})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    return encoded_jwt


async def get_current_user(
    settings: Annotated[Settings, Depends(get_settings)],
    token: Annotated[str, Depends(oauth2_schema)],
) -> dict[str, Any]:
    credential_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username = payload.get("sub")
        auth_method: str = payload.get("auth_method", "password")
        if username is None:
            raise credential_exception
        user = get_user(username)
        if user is None:
            raise credential_exception
        return {"user": user, "auth_method": auth_method}
    except InvalidTokenError:
        raise credential_exception


async def get_current_active_user(
    current_user_data: Annotated[
        dict[str, Any],
        Depends(get_current_user),
    ],
):
    user = current_user_data["user"]
    auth_method = current_user_data["auth_method"]

    if user["disabled"]:
        raise HTTPException(status_code=400, detail="Inactive user")

    return {"user": user, "auth_method": auth_method}


@router.post("/token")
async def login(
    form_data: Annotated[
        OAuth2PasswordRequestForm,
        Depends(),
    ],
    settings: Annotated[Settings, Depends(get_settings)],
) -> Token:
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
    )

    access_token = create_access_token(
        settings=settings, data={"sub": user["email"]}, expires_delta=access_token_expires
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
    )
