from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .. import crud, models, schemas
from ..database import get_db

router = APIRouter(
    prefix="/api/events",
    tags=["events"],
)

@router.post("/", response_model=schemas.RepublishingEvent)
def create_event(event: schemas.RepublishingEventCreate, db: Session = Depends(get_db)):
    # Check if article and editor exist
    db_article = crud.get_article(db, article_id=event.article_id)
    if not db_article:
        raise HTTPException(status_code=404, detail=f"Article with id {event.article_id} not found")

    db_editor = crud.get_editor(db, editor_id=event.editor_id)
    if not db_editor:
        raise HTTPException(status_code=404, detail=f"Editor with id {event.editor_id} not found")

    return crud.create_republishing_event(db=db, event=event)
