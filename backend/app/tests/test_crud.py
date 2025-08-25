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
