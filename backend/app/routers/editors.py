from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .. import crud, models, schemas
from ..database import get_db

router = APIRouter(
    prefix="/api/editors",
    tags=["editors"],
)

@router.post("/", response_model=schemas.Editor)
def create_editor(editor: schemas.EditorCreate, db: Session = Depends(get_db)):
    db_editor = crud.get_editor_by_email(db, email=editor.editor_email)
    if db_editor:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_editor(db=db, editor=editor)

@router.get("/", response_model=List[schemas.Editor])
def read_editors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    editors = crud.get_editors(db, skip=skip, limit=limit)
    return editors
