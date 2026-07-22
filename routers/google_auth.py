from datetime import timedelta
from typing import Annotated, Any, cast

from authlib.integrations.starlette_client import OAuth
from fastapi import APIRouter, Depends, Request

from routers.auth import create_access_token
from utils.config import Settings
from utils.db_helper import get_settings

router = APIRouter()
oauth = OAuth()


async def init_oauth() -> None:
    settings = get_settings()

    async def update_token(token: dict[str, Any], refresh_token: str | None = None, access_token: str | None = None) -> None:
        pass

    oauth.register(
        name="google",
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        authorize_url="https://accounts.google.com/o/oauth2/auth",
        authorize_params={"scope": "openid email profile"},
        access_token_url="https://oauth2.googleapis.com/token",
        client_kwargs={"scope": "openid email profile"},
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        update_token=update_token,
    )


@router.get("/test-session")
async def test_session(request: Request) -> dict[str, Any]:
    request.session["test"] = "session_works"
    return {"session_set": request.session}


@router.get("/test-session/check")
async def test_session_check(request: Request) -> dict[str, Any]:
    return {"session_retrieved": dict(request.session)}


@router.get("/auth/google")
async def auth_google(request: Request) -> Any:
    # Note: authorize_redirect automatically handles state storage in session
    redirect_response = await oauth.google.authorize_redirect(  # type: ignore
        request, redirect_uri="http://localhost:8060/auth/google/callback"
    )
    return redirect_response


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

        error_trace = traceback.format_exc()
        print("[/auth/google/callback] Error:", error_trace)
        return {"error": str(e), "details": error_trace}
