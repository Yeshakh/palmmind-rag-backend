
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.database import Base, engine
from app.db import models
from app.api.document_routes import router as document_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables when the application starts.
    Base.metadata.create_all(bind=engine)

    yield


app = FastAPI(
    title="Palmmind RAG Backend",
    description="A document-based question-answering API using RAG.",
    version="1.0.0",
    lifespan=lifespan,
)

# Register document upload endpoints.
app.include_router(document_router)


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
