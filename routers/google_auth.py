from datetime import timedelta
from typing import Annotated, Any, cast

from authlib.integrations.starlette_client import OAuth
from fastapi import APIRouter, Depends, Request

from routers.auth import create_access_token
from utils.config import Settings
from utils.db_helper import get_settings

router = APIRouter()


oauth = OAuth()
settings = get_settings()

oauth.register(  # type: ignore
    name="google",
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    authorize_url="https://accounts.google.com/o/oauth2/auth",
    authorize_params={"scope": "openid email profile"},
    access_token_url="https://oauth2.googleapis.com/token",
    client_kwargs={"scope": "openid email profile"},
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
)


@router.get("/auth/google")
async def auth_google(request: Request) -> Any:
    return await oauth.google.authorize_redirect(  # type: ignore
        request, redirect_uri="http://localhost:8060/auth/google/callback"
    )


@router.get("/auth/google/callback")
async def google_callback(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, Any]:
    try:
        token = cast(
            dict[str, Any],
            await oauth.google.authorize_access_token(request),  # type: ignore
        )
        user_info = token.get("userinfo", {})
        username = user_info.get("email")
        access_token = create_access_token(
            settings=settings,
            data={"sub": username},
            expires_delta=timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
            ),
            auth_method="google",
        )
        return {"access_token": access_token, "token": token}
    except Exception as e:
        import traceback

        print("Error:", traceback.format_exc())
        return {"error": str(e)}
