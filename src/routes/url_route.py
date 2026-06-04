from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import PlainTextResponse, RedirectResponse, Response
from sqlalchemy.exc import IntegrityError

from sqlalchemy.orm import Session

import src.crud as crud
from src.dependencies import get_current_user
from src.db import get_session, redis_client
from src.schemas import UrlBase, UrlCreate, UrlResponse

url_router = APIRouter(tags=['links'])

@url_router.post('/links', response_model=UrlResponse)
async def shorten_url(
    data: UrlBase,
    request: Request, 
    session=Depends(get_session),
    user_id=Depends(get_current_user)
):  
    try:
        new_url = crud.create_short_url(data.original_url, user_id, session)
    except IntegrityError:
        raise HTTPException(
            detail='Url already exists',
            status_code=400,
        )
    short_url = f'{request.base_url}{new_url.short_code}'
  
    new_url.short_url = short_url   # type: ignore
    return new_url


@url_router.get('/favicon.ico', include_in_schema=False)
async def get_favicon():
    return Response(status_code=204)
    

@url_router.get('/{short_code}', response_class=RedirectResponse, status_code=302)
async def retrieve_url(
    short_code: str, 
    request: Request,
    session: Annotated[Session, Depends(get_session)]
):
  
    if not str(request.url).startswith(str(request.base_url)):
        raise HTTPException(detail='Unknown Url', status_code=404)
   
    cached_url = redis_client.get(short_code)
    if cached_url: 
        return cached_url
   
    long_url = crud.get_url(short_code, session)
    if long_url: 
        redis_client.setex(short_code, 3600, long_url)
        return long_url
    raise HTTPException(status_code=404, detail='URL Not Found')
       


