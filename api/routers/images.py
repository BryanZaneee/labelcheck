"""Serve uploaded images and bundled demo labels without requiring a seed reset."""

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

import db
from readers.fake import expectations

router = APIRouter()
_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


@router.get("/images/{filename}")
def image(filename: str) -> FileResponse:
    if Path(filename).name != filename or "\\" in filename:
        raise HTTPException(status_code=404, detail="image not found")
    images = (db.data_dir() / "images").resolve()
    path = (images / filename).resolve()
    if not path.is_relative_to(images):
        raise HTTPException(status_code=404, detail="image not found")
    if not path.is_file() and filename in expectations():
        path = _FIXTURES / filename
    if not path.is_file() or path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(status_code=404, detail="image not found")
    return FileResponse(path)
