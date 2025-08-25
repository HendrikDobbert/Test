from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    TIMESTAMP,
    JSON,
    SmallInteger,
    VARCHAR,
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class Article(Base):
    __tablename__ = "Articles"
    id = Column(Integer, primary_key=True, autoincrement=True)
    article_url = Column(Text, unique=True, nullable=False)
    initial_title = Column(Text)

    republishing_events = relationship("RepublishingEvent", back_populates="article")


class Editor(Base):
    __tablename__ = "Editors"
    id = Column(Integer, primary_key=True, autoincrement=True)
    editor_name = Column(VARCHAR(255))
    editor_email = Column(VARCHAR(255), unique=True, nullable=False)

    republishing_events = relationship("RepublishingEvent", back_populates="editor")


class RepublishingEvent(Base):
    __tablename__ = "RepublishingEvents"
    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(Integer, ForeignKey("Articles.id"), nullable=False)
    editor_id = Column(Integer, ForeignKey("Editors.id"), nullable=False)
    event_timestamp = Column(TIMESTAMP(timezone=True))
    gsc_snapshot_before = Column(JSON)
    gsc_snapshot_after = Column(JSON)
    performance_delta = Column(JSON)
    overall_outcome_label = Column(VARCHAR(50))

    article = relationship("Article", back_populates="republishing_events")
    editor = relationship("Editor", back_populates="republishing_events")
    snapshots = relationship("ArticleSnapshot", back_populates="event")
    components = relationship("ArticleComponent", back_populates="event")


class ArticleSnapshot(Base):
    __tablename__ = "ArticleSnapshots"
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey("RepublishingEvents.id"), nullable=False)
    snapshot_type = Column(VARCHAR(50))  # 'before' or 'after'
    full_html_content = Column(Text)

    event = relationship("RepublishingEvent", back_populates="snapshots")


class ArticleComponent(Base):
    __tablename__ = "ArticleComponents"
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey("RepublishingEvents.id"), nullable=False)
    component_type = Column(VARCHAR(100))  # 'Titel', 'Zwischentitel', 'Bildzeile'
    position_index = Column(SmallInteger)
    original_text = Column(Text)
    chosen_text = Column(Text)
    editor_action = Column(VARCHAR(50))  # 'llm_accepted', 'modified_llm', 'self_written'
    based_on_suggestion_id = Column(SmallInteger)
    editor_interaction_duration = Column(Integer)
    llm_suggestions = Column(JSON)
    llm_metadata = Column(JSON)

    event = relationship("RepublishingEvent", back_populates="components")
