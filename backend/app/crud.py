from sqlalchemy.orm import Session
from . import models, schemas
from datetime import datetime, UTC

def get_article(db: Session, article_id: int):
    return db.query(models.Article).filter(models.Article.id == article_id).first()

def get_article_by_url(db: Session, url: str):
    return db.query(models.Article).filter(models.Article.article_url == url).first()

def get_articles(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Article).offset(skip).limit(limit).all()

def create_article(db: Session, article: schemas.ArticleCreate):
    db_article = models.Article(
        article_url=article.article_url,
        initial_title=article.initial_title
    )
    db.add(db_article)
    db.commit()
    db.refresh(db_article)
    return db_article

def update_article(db: Session, article_id: int, article: schemas.ArticleUpdate):
    db_article = db.query(models.Article).filter(models.Article.id == article_id).first()
    if db_article:
        update_data = article.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_article, key, value)
        db.commit()
        db.refresh(db_article)
    return db_article

# Editor CRUD functions
def get_editor(db: Session, editor_id: int):
    return db.query(models.Editor).filter(models.Editor.id == editor_id).first()

def get_editor_by_email(db: Session, email: str):
    return db.query(models.Editor).filter(models.Editor.editor_email == email).first()

def get_editors(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Editor).offset(skip).limit(limit).all()

def create_editor(db: Session, editor: schemas.EditorCreate):
    db_editor = models.Editor(
        editor_name=editor.editor_name,
        editor_email=editor.editor_email
    )
    db.add(db_editor)
    db.commit()
    db.refresh(db_editor)
    return db_editor

# Event CRUD functions
def create_republishing_event(db: Session, event: schemas.RepublishingEventCreate):
    db_event = models.RepublishingEvent(
        article_id=event.article_id,
        editor_id=event.editor_id,
        event_timestamp=event.event_timestamp or datetime.now(UTC),
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def get_republishing_event(db: Session, event_id: int):
    return db.query(models.RepublishingEvent).filter(models.RepublishingEvent.id == event_id).first()

def update_republishing_event(db: Session, event_id: int, event: schemas.RepublishingEventUpdate):
    db_event = db.query(models.RepublishingEvent).filter(models.RepublishingEvent.id == event_id).first()
    if db_event:
        update_data = event.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_event, key, value)
        db.commit()
        db.refresh(db_event)
    return db_event
