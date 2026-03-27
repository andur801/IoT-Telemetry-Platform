from fastapi import FastAPI
from app.routers import users, devices, telemetry, auth
from app.workers.scheduler import start_scheduler
from sqlalchemy.exc import OperationalError
from contextlib import asynccontextmanager
from .database import engine, Base
from fastapi.staticfiles import StaticFiles
import os
import sys

#Initialization of the API, checks for .env file and database connection before starting the API and workers
if not os.path.exists(".env"):
    print("\033[91mFAIL\033[0m:\tMissing .env configuration file.")
    print("Create a .env file based on .env.example before starting the API.")
    sys.exit(1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
        print(f"{'\033[92m'}INFO{'\033[0m'}:\tDatabase connected successfully.")

        start_scheduler() # Start workers
    except OperationalError:
        print(f"{'\033[91m'}FAIL{'\033[0m'}:\tDatabase connection failed. Is Docker running?")

    yield


app = FastAPI(title="IoT Telemetry Platform", lifespan=lifespan)

app.include_router(users.router)
app.include_router(devices.router)
app.include_router(telemetry.router)
app.include_router(auth.router)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
static_path = os.path.join(BASE_DIR, "static")

app.mount("/static", StaticFiles(directory=static_path), name="static")