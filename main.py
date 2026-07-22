from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from routers import auth, google_auth, users
from utils.db_helper import connect_to_db, get_settings

load_dotenv()

db_connection = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global db_connection
    settings = get_settings()
    db_connection = connect_to_db(settings)
    print(f"✓ Database connected to {settings.MYSQL_DATABASE}")
    yield
    if db_connection:
        db_connection.close()
        print("✓ Database connection closed")


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    SessionMiddleware, secret_key="26d60339a048e41b61a0f557e7212f554e943892e7c2e749bcbcfa1c427e67d7"
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(google_auth.router)


@app.get("/")
def index():
    return "Hello to Google Auth Server"
