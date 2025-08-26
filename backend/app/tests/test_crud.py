import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from backend.app.models import Base
from backend.app import crud, schemas, models

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """
    Fixture to create a new database session for each test function.
    Creates all tables, yields a session, then drops all tables.
    """
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_create_article(db_session: Session):
    article_in = schemas.ArticleCreate(
        article_url="https://example.com/test-article",
        initial_title="Test Article Title"
    )
    db_article = crud.create_article(db=db_session, article=article_in)

    assert db_article.id is not None
    assert db_article.article_url == "https://example.com/test-article"
    assert db_article.initial_title == "Test Article Title"

def test_get_article(db_session: Session):
    article_in = schemas.ArticleCreate(
        article_url="https://example.com/test-get-article",
        initial_title="Test Get Article"
    )
    created_article = crud.create_article(db=db_session, article=article_in)

    retrieved_article = crud.get_article(db=db_session, article_id=created_article.id)

    assert retrieved_article is not None
    assert retrieved_article.id == created_article.id
    assert retrieved_article.article_url == "https://example.com/test-get-article"

def test_get_articles(db_session: Session):
    article1 = schemas.ArticleCreate(article_url="https://example.com/1", initial_title="Title 1")
    article2 = schemas.ArticleCreate(article_url="https://example.com/2", initial_title="Title 2")
    crud.create_article(db=db_session, article=article1)
    crud.create_article(db=db_session, article=article2)

    articles = crud.get_articles(db=db_session)
    assert len(articles) == 2
    assert articles[0].article_url == "https://example.com/1"
    assert articles[1].article_url == "https://example.com/2"

def test_update_article(db_session: Session):
    article_in = schemas.ArticleCreate(
        article_url="https://example.com/original-url",
        initial_title="Original Title"
    )
    created_article = crud.create_article(db=db_session, article=article_in)

    article_update_data = schemas.ArticleUpdate(initial_title="Updated Title")

    updated_article = crud.update_article(
        db=db_session,
        article_id=created_article.id,
        article=article_update_data
    )

    assert updated_article is not None
    assert updated_article.id == created_article.id
    assert updated_article.initial_title == "Updated Title"
    # The URL should not have changed
    assert updated_article.article_url == "https://example.com/original-url"

# --- Editor Tests ---

def test_create_editor(db_session: Session):
    editor_in = schemas.EditorCreate(
        editor_name="Test Editor",
        editor_email="test.editor@example.com"
    )
    db_editor = crud.create_editor(db=db_session, editor=editor_in)

    assert db_editor.id is not None
    assert db_editor.editor_name == "Test Editor"
    assert db_editor.editor_email == "test.editor@example.com"

def test_get_editor(db_session: Session):
    editor_in = schemas.EditorCreate(editor_name="Jane Doe", editor_email="jane.doe@example.com")
    created_editor = crud.create_editor(db=db_session, editor=editor_in)

    retrieved_editor = crud.get_editor(db=db_session, editor_id=created_editor.id)

    assert retrieved_editor is not None
    assert retrieved_editor.id == created_editor.id
    assert retrieved_editor.editor_email == "jane.doe@example.com"

def test_get_editor_by_email(db_session: Session):
    editor_in = schemas.EditorCreate(editor_name="John Smith", editor_email="john.smith@example.com")
    crud.create_editor(db=db_session, editor=editor_in)

    retrieved_editor = crud.get_editor_by_email(db=db_session, email="john.smith@example.com")

    assert retrieved_editor is not None
    assert retrieved_editor.editor_name == "John Smith"

def test_get_editors(db_session: Session):
    editor1 = schemas.EditorCreate(editor_name="Editor 1", editor_email="e1@example.com")
    editor2 = schemas.EditorCreate(editor_name="Editor 2", editor_email="e2@example.com")
    crud.create_editor(db=db_session, editor=editor1)
    crud.create_editor(db=db_session, editor=editor2)

    editors = crud.get_editors(db=db_session)
    assert len(editors) == 2
    assert editors[0].editor_name == "Editor 1"
    assert editors[1].editor_name == "Editor 2"

# --- Event Tests ---

def test_create_republishing_event(db_session: Session):
    # 1. Create dependencies (Article and Editor)
    article_in = schemas.ArticleCreate(article_url="https://example.com/event-test", initial_title="Event Test")
    db_article = crud.create_article(db=db_session, article=article_in)
    editor_in = schemas.EditorCreate(editor_name="Event Editor", editor_email="event.editor@example.com")
    db_editor = crud.create_editor(db=db_session, editor=editor_in)

    # 2. Create the event
    event_in = schemas.RepublishingEventCreate(
        article_id=db_article.id,
        editor_id=db_editor.id,
    )
    db_event = crud.create_republishing_event(db=db_session, event=event_in)

    # 3. Assertions
    assert db_event.id is not None
    assert db_event.article_id == db_article.id
    assert db_event.editor_id == db_editor.id
    assert db_event.event_timestamp is not None

def test_get_republishing_event(db_session: Session):
    article_in = schemas.ArticleCreate(article_url="https://example.com/get-event", initial_title="Get Event")
    db_article = crud.create_article(db=db_session, article=article_in)
    editor_in = schemas.EditorCreate(editor_name="Get Editor", editor_email="get.editor@example.com")
    db_editor = crud.create_editor(db=db_session, editor=editor_in)
    event_in = schemas.RepublishingEventCreate(article_id=db_article.id, editor_id=db_editor.id)
    created_event = crud.create_republishing_event(db=db_session, event=event_in)

    retrieved_event = crud.get_republishing_event(db=db_session, event_id=created_event.id)

    assert retrieved_event is not None
    assert retrieved_event.id == created_event.id
    assert retrieved_event.article.initial_title == "Get Event"

def test_update_republishing_event(db_session: Session):
    article_in = schemas.ArticleCreate(article_url="https://example.com/update-event", initial_title="Update Event")
    db_article = crud.create_article(db=db_session, article=article_in)
    editor_in = schemas.EditorCreate(editor_name="Update Editor", editor_email="update.editor@example.com")
    db_editor = crud.create_editor(db=db_session, editor=editor_in)
    event_in = schemas.RepublishingEventCreate(article_id=db_article.id, editor_id=db_editor.id)
    created_event = crud.create_republishing_event(db=db_session, event=event_in)

    update_data = schemas.RepublishingEventUpdate(
        overall_outcome_label="good",
        performance_delta={"clicks": 100}
    )

    updated_event = crud.update_republishing_event(
        db=db_session, event_id=created_event.id, event=update_data
    )

    assert updated_event is not None
    assert updated_event.overall_outcome_label == "good"
    assert updated_event.performance_delta == {"clicks": 100}
