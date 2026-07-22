from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from routers import auth, google_auth, users
from utils.db_helper import connect_to_db, get_settings

load_dotenv()

db_connection = None
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global db_connection
    await google_auth.init_oauth()
    db_connection = connect_to_db(settings)
    print(f"✓ Database connected to {settings.MYSQL_DATABASE}")
    print("✓ OAuth initialized")
    yield
    if db_connection:
        db_connection.close()
        print("✓ Database connection closed")


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie="session",
    max_age=3600,
    same_site="lax",
    https_only=False,
    path="/",
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(google_auth.router)


@app.get("/")
def index():
    return "Hello to Google Auth Server"
