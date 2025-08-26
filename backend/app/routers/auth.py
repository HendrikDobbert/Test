from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.config import Config
from authlib.integrations.starlette_client import OAuth

from .. import crud, schemas
from ..config import settings
from ..database import get_db

router = APIRouter(
    prefix="/api/auth",
    tags=["authentication"],
)

# Configure Authlib
# Authlib expects its config in a specific way, so we create a Starlette-compatible config
config_data = {
    'GOOGLE_CLIENT_ID': settings.GOOGLE_CLIENT_ID,
    'GOOGLE_CLIENT_SECRET': settings.GOOGLE_CLIENT_SECRET
}
starlette_config = Config(environ=config_data)
oauth = OAuth(starlette_config)

oauth.register(
    name='google',
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

@router.get('/google/login')
async def login(request: Request):
    """
    Redirects the user to Google's authentication page.
    """
    # The 'redirect_uri' must match one of the authorized redirect URIs
    # configured in the Google Cloud Console.
    redirect_uri = request.url_for('auth_callback')
    return await oauth.google.authorize_redirect(request, str(redirect_uri))


@router.get('/google/callback', name='auth_callback')
async def auth_callback(request: Request, db: Session = Depends(get_db)):
    """
    Handles the callback from Google after successful authentication.
    """
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Could not authorize access token: {e}")

    user_info = token.get('userinfo')
    if not user_info or not user_info.get('email'):
        raise HTTPException(status_code=400, detail="Could not retrieve user information from Google.")

    email = user_info.get('email')
    editor = crud.get_editor_by_email(db, email=email)

    if not editor:
        new_editor_data = schemas.EditorCreate(
            editor_email=email,
            editor_name=user_info.get('name') or user_info.get('given_name') or "Unknown"
        )
        editor = crud.create_editor(db, editor=new_editor_data)

    # In a real application, you would typically create a session or JWT token here
    # and return it to the client to be used for authenticated requests.
    # For now, we'll just return a success message and the editor's details.
    return {"message": "Login successful", "editor": editor}
