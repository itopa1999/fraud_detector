"""Main FastAPI application for fraud detection."""
from fastapi import FastAPI
from app.database import Base, engine
from app.models import Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Fraud Detector API", version="1.0.0")


@app.get("/")
async def root():
    return {"message": "Fraud Detector API is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
