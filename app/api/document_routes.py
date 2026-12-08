
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    HTTPException,
    Depends,
)
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.document_ingestion_service import ingest_document


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    chunking_strategy: str = Form("recursive"),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required.",
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in {".pdf", ".txt"}:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported.",
        )

    if chunking_strategy not in {"fixed", "recursive"}:
        raise HTTPException(
            status_code=400,
            detail="Strategy must be fixed or recursive.",
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty.",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 10 MB limit.",
        )

    safe_filename = f"{uuid4()}{extension}"
    file_path = UPLOAD_DIR / safe_filename

    try:
        file_path.write_bytes(content)

        result = ingest_document(
            file_path=str(file_path),
            filename=Path(file.filename).name,
            chunking_strategy=chunking_strategy,
            db=db,
        )

        return {
            "message": "Document uploaded and indexed successfully.",
            **result,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed. Check the server logs.",
        )

    finally:
        if file_path.exists():
            file_path.unlink()

        await file.close()
