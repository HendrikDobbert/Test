from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any
from datetime import datetime

# --- Base and Create Schemas ---

class ArticleBase(BaseModel):
    article_url: str
    initial_title: Optional[str] = None

class ArticleCreate(ArticleBase):
    pass

class ArticleUpdate(BaseModel):
    article_url: Optional[str] = None
    initial_title: Optional[str] = None

class EditorBase(BaseModel):
    editor_name: Optional[str] = None
    editor_email: str

class EditorCreate(EditorBase):
    pass

class ArticleSnapshotBase(BaseModel):
    snapshot_type: str
    full_html_content: str

class ArticleSnapshotCreate(ArticleSnapshotBase):
    pass

class ArticleComponentBase(BaseModel):
    component_type: str
    position_index: int
    original_text: Optional[str] = None
    chosen_text: Optional[str] = None
    editor_action: Optional[str] = None
    based_on_suggestion_id: Optional[int] = None
    editor_interaction_duration: Optional[int] = None
    llm_suggestions: Optional[Any] = None
    llm_metadata: Optional[Any] = None

class ArticleComponentCreate(ArticleComponentBase):
    pass

class RepublishingEventBase(BaseModel):
    event_timestamp: Optional[datetime] = None
    gsc_snapshot_before: Optional[Any] = None
    gsc_snapshot_after: Optional[Any] = None
    performance_delta: Optional[Any] = None
    overall_outcome_label: Optional[str] = None

class RepublishingEventCreate(RepublishingEventBase):
    article_id: int
    editor_id: int

class RepublishingEventUpdate(BaseModel):
    gsc_snapshot_before: Optional[Any] = None
    gsc_snapshot_after: Optional[Any] = None
    performance_delta: Optional[Any] = None
    overall_outcome_label: Optional[str] = None


# --- Full Schemas for API Responses (with relationships) ---

class Article(ArticleBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class Editor(EditorBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class ArticleSnapshot(ArticleSnapshotBase):
    id: int
    event_id: int
    model_config = ConfigDict(from_attributes=True)

class ArticleComponent(ArticleComponentBase):
    id: int
    event_id: int
    model_config = ConfigDict(from_attributes=True)

class RepublishingEvent(RepublishingEventBase):
    id: int
    article_id: int
    editor_id: int
    article: Article
    editor: Editor
    snapshots: List[ArticleSnapshot] = []
    components: List[ArticleComponent] = []
    model_config = ConfigDict(from_attributes=True)

class ArticleWithEvents(Article):
    republishing_events: List[RepublishingEvent] = []

class EditorWithEvents(Editor):
    republishing_events: List[RepublishingEvent] = []


# --- Schemas for AI/Analysis endpoints ---

class HTMLContent(BaseModel):
    html: str

class ExtractedComponent(BaseModel):
    component_type: str
    position_index: int
    original_text: str

class SuggestionRequest(BaseModel):
    text: str
    component_type: str

class SuggestionResponse(BaseModel):
    suggestions: List[str]
