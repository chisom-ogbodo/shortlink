from datetime import datetime, timezone
from typing import Annotated, Any
import hashlib
import uuid
import time

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Path, Request, Response, status
from fastapi.responses import RedirectResponse
import ua_parser

from sqlalchemy.ext.asyncio import AsyncSession

import src.crud as crud
import src.utils as utils
from src.dependencies import get_current_user
from src.db import get_session
from src.schemas import UrlBase, UrlCreate, UrlClicks, UrlResponse

url_router = APIRouter(tags=["links"])


@url_router.get("/links", response_model=list[UrlResponse])
async def list_urls(
    user_id: Annotated[int, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    try:
        urls = await crud.get_all_urls(int(user_id), session)
        return urls  # [f'{url.short_url}={request.base_url}/{url.short_code}' for url in urls]
    except:
        raise


@url_router.post("/links", response_model=UrlResponse)
async def shorten_url(
    data: UrlBase,
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    user_id: Annotated[int, Depends(get_current_user)],
):
    existing = await crud.get_original_url(user_id, data.original_url, session)
    if existing:
        raise HTTPException(
            detail="Url already exists",
            status_code=400,
        )
    new_url = await crud.create_short_url(str(data.original_url), user_id, session)
    short_url = f"{request.base_url}{new_url.short_code}"

    new_url.short_url = short_url
    return new_url


@url_router.get("/links/{short_code}", response_model=UrlResponse)
async def get_url_by_id(
    short_code: str,
    user_id: Annotated[int, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    link = await crud.get_user_url(user_id, short_code, session)
    if not link:
        raise HTTPException(
            detail="URL Not Found", status_code=status.HTTP_404_NOT_FOUND
        )
    return link


@url_router.delete("/links/{short_code}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_url_by_id(
    short_code: Annotated[str, Path()],
    user_id: Annotated[int, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    deleted = await crud.delete_url(int(user_id), short_code, session)
    if not deleted:
        raise HTTPException(
            detail="URL not found", status_code=status.HTTP_404_NOT_FOUND
        )
    return None


@url_router.get("/links/{short_code}/stats", response_model=UrlClicks)
async def get_url_stats(
    short_code: str,
    user_id: Annotated[int, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    unique_visitors  = await crud.get_unique_visitors(short_code, session)
    operating_systems = await crud.get_os(short_code, session)
    browsers = await crud.get_browsers(short_code, session)
    referer = await crud.get_referers(short_code, session)
    total_clicks = await crud.get_total_clicks(short_code, session)
    return {
        "short_code": short_code,
        "total_clicks": total_clicks,
        "unique_visitors": unique_visitors,
        "operating_systems": utils.parse_models(operating_systems),
        "browsers": utils.parse_models(browsers),
        "referers": utils.parse_models(referer)
    }

@url_router.get("/{short_code}", response_class=RedirectResponse, status_code=302)
async def retrieve_url(
    short_code: str,
    background_tasks: BackgroundTasks,
    request: Request,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> RedirectResponse:
    client_ip = request.client.host  # type: ignore
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()
    if not str(request.url).startswith(str(request.base_url)):
        raise HTTPException(detail="Unknown URL", status_code=404)
    visitor_id = request.cookies.get("visitor_id")
    is_new_visitor = False
    user_agent = request.headers.get("user-agent", "")
    if not visitor_id:
        is_new_visitor = True
        fingerprint = f"{client_ip}|{user_agent}"
        visitor_id = hashlib.sha256(fingerprint.encode('utf-8')).hexdigest()  #str(uuid.uuid4())
        response.set_cookie(
            "visitor_id",
            value=visitor_id,
            expires=31536000,  # One Year
            secure=True,
            httponly=True,
            samesite="lax",
        )
    url_dict = await crud.get_url_object(short_code, session)
    if url_dict:
        referer = request.headers.get("referer", "")
        parsed_user_agent = ua_parser.parse(user_agent)
        data = {
            "url_id": url_dict.get("url_id"),
            "short_code": short_code,
            "referer": referer,
            "visitor_id": visitor_id,
            "os_name": parsed_user_agent.os.family if parsed_user_agent.os else None,
            "browser_name": parsed_user_agent.user_agent.family if parsed_user_agent.user_agent else None,
            "ip_address": client_ip,
            "is_new_visitor": is_new_visitor,
            # 'os': '',
            # 'clicked_at':
        }
        background_tasks.add_task(crud.increment_clicks, short_code, session)
        background_tasks.add_task(crud.insert_into_analytics, data, session)
        return url_dict.get("original_url")
    raise HTTPException(status_code=404, detail="URL Not Found")
