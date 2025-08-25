import json
from fastapi import APIRouter, HTTPException
from typing import List
from bs4 import BeautifulSoup
import google.generativeai as genai

from .. import schemas
from ..config import settings

router = APIRouter(
    prefix="/api",
    tags=["analysis"],
)

try:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-pro')
except Exception as e:
    # Handle cases where API key is not set up, but don't crash the app
    model = None
    print(f"Could not configure Gemini AI. Error: {e}")

@router.post("/analyze-html", response_model=List[schemas.ExtractedComponent])
def analyze_html(payload: schemas.HTMLContent):
    soup = BeautifulSoup(payload.html, 'lxml')
    components = []
    index = 0

    # Extract Title (H1)
    h1_tag = soup.find('h1')
    if h1_tag:
        components.append(schemas.ExtractedComponent(
            component_type='Titel',
            position_index=index,
            original_text=h1_tag.get_text(strip=True)
        ))
        index += 1

    # Extract Subtitles (H2, H3, H4)
    for subtitle_tag in soup.find_all(['h2', 'h3', 'h4']):
        components.append(schemas.ExtractedComponent(
            component_type='Zwischentitel',
            position_index=index,
            original_text=subtitle_tag.get_text(strip=True)
        ))
        index += 1

    # Extract Image Captions (figcaption)
    for caption_tag in soup.find_all('figcaption'):
        components.append(schemas.ExtractedComponent(
            component_type='Bildzeile',
            position_index=index,
            original_text=caption_tag.get_text(strip=True)
        ))
        index += 1

    return components

@router.post("/generate-suggestions", response_model=schemas.SuggestionResponse)
def generate_suggestions(payload: schemas.SuggestionRequest):
    if not model:
        raise HTTPException(status_code=503, detail="AI service is not configured or available.")

    prompt = f"""
    Generate exactly 3 alternative versions for the following component of a web article.
    Component Type: {payload.component_type}
    Original Text: {payload.text}

    Return your response as a valid JSON object with a single key "suggestions" which is an array of 3 strings.
    Example response format:
    {{
      "suggestions": [
        "Alternative version 1",
        "Alternative version 2",
        "Alternative version 3"
      ]
    }}
    """

    try:
        response = model.generate_content(prompt)

        cleaned_text = response.text.strip().replace('```json', '').replace('```', '').strip()

        response_data = json.loads(cleaned_text)
        suggestions = response_data.get("suggestions", [])

        if not isinstance(suggestions, list) or not suggestions:
            raise HTTPException(status_code=500, detail="Failed to parse valid suggestions from AI response.")

        return schemas.SuggestionResponse(suggestions=suggestions)

    except Exception as e:
        print(f"Error during AI suggestion generation: {e}")
        raise HTTPException(status_code=500, detail=f"An error occurred with the AI service.")
