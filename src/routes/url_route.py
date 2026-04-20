from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import PlainTextResponse, RedirectResponse
from sqlalchemy.exc import IntegrityError

from sqlalchemy.orm import Session

import src.crud as crud
import src.utils as utils
from src.dependencies import get_current_user
from src.db import get_session, redis_client
from src.exceptions import ShortCodeDecodeError
from src.schemas import UrlCreate

url_router = APIRouter(tags=['url'])

@url_router.post('/url', response_model=UrlCreate)
async def shorten_url(
    url: str,
    request: Request, 
    session=Depends(get_session),
    user_id=Depends(get_current_user)
):  
    try:
        short_code = crud.create_short_url(url, user_id, session)
    except IntegrityError:
        raise HTTPException(
            detail='Url already exists', 
            status_code=400,
        )
    short_url = f'{request.base_url}/{short_code}'
    return PlainTextResponse(short_url)
    

@url_router.get('/{short_code}', response_class=RedirectResponse, status_code=301)
async def retrieve_url(
    short_code: str, 
    session: Annotated[Session, Depends(get_session)]
):
    cached_url = redis_client.get(short_code)
    if cached_url: 
        return cached_url
    url_id = utils.base62_to_base10(short_code)
    original_url = crud.get_url(url_id, session)
    if original_url: 
        redis_client.setex(short_code, 3600, original_url)
        return original_url
    raise HTTPException(status_code=404, detail='URL Not Found')

