from fastapi import FastAPI
from app import database, models, api

# Create database tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Smart Airport Ride Pooling")

app.include_router(api.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Smart Airport Ride Pooling API"}
