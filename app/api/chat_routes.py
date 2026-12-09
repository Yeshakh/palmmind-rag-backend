
from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import chat


router = APIRouter(
    prefix="/api/v1/chat",
    tags=["Chat"],
)


@router.post("/", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest) -> ChatResponse:
    """
    Accept a user message and return an AI-generated RAG response.
    """

    try:
        result = chat(
            session_id=request.session_id,
            message=request.message,
        )

        return ChatResponse(**result)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your chat request.",
        ) from error
