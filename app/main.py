from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app import models
from app.routers import stats
import time
import sqlalchemy

def wait_for_db():
    retries = 10
    while retries:
        try:
            with engine.connect():
                print("Database connected!")
                return
        except sqlalchemy.exc.OperationalError:
            retries -= 1
            print(f"Database not ready, retrying... ({retries} left)")
            time.sleep(2)
    raise Exception("Could not connect to database")

wait_for_db()
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="PatchTactics API",
    description="TFT unit performance tracking across patches",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stats.router)

@app.get("/")
def root():
    return {"message": "PatchTactics API is running"}