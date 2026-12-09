
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.database import Base, engine
from app.db import models

from app.api.document_routes import router as document_router
from app.api.chat_routes import router as chat_router
from app.api.booking_routes import router as booking_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Palmmind RAG Backend",
    description="A document-based question-answering API using RAG and interview booking.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(document_router)
app.include_router(chat_router)
app.include_router(booking_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Palmmind RAG Backend!",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
    }
