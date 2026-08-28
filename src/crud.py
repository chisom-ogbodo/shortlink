import json
from typing import Any

from sqlalchemy import distinct, func, select, update, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

import src.utils as utils
from src.db import redis_client
from src.models import UrlClicks, Urls
from src.schemas import UrlClicks as Clicks



async def insert_into_analytics(
    data: dict,
    session: AsyncSession,
):
    new_analytics = UrlClicks(**data)
    session.add(new_analytics)
    await session.commit()


async def get_url_object(short_code: str, session: AsyncSession) -> Any | None:

    cached_url = redis_client.get(short_code)

    if not cached_url:  # Cache Miss
        url_object = await get_url_by_short_code(short_code, session)
        if url_object:
            url_dict = {
                "url_id": url_object.id,
                "original_url": url_object.original_url,
            }
            redis_client.setex(short_code, 3600, json.dumps(url_dict))
            return url_dict
        return
    return json.loads(cached_url)    # Cache Hit



async def create_short_url(url: str, session: AsyncSession) -> Urls:
    new_url = Urls(original_url=url)
    session.add(new_url)
    await session.flush()
    base62_code = utils.base10_to_base62(new_url.id)
    new_url.short_code = base62_code
    return new_url
    # return base62_code



async def get_url_by_short_code(short_code: str, session: AsyncSession) -> Urls | None:

    stmt = select(Urls).where(Urls.short_code == short_code)
    result = await session.execute(stmt)
    return result.scalar()


async def get_original_url(
    original_url: str, session: AsyncSession
) -> str | None:

    query = (
        select(Urls.original_url)
        .where(Urls.original_url == original_url)
    )
    result = await session.execute(query)
    return result.scalar()


async def delete_url(short_code: str, session: AsyncSession):
    query = (
        delete(Urls)
        .where(Urls.short_code == short_code)
        .returning(Urls.id)
    )
    result = await session.execute(query)
    return result.scalar()


async def increment_clicks(short_code: str, session: AsyncSession) -> None:
    query = (
        update(Urls).where(Urls.short_code == short_code).values(clicks=Urls.clicks + 1)
    )
    await session.execute(query)

    ### Analytics functions ###

async def get_total_clicks(short_code: str, session: AsyncSession):
    result = await session.execute(select(func.count('*')).where(
        UrlClicks.short_code == short_code
    ))
    return result.scalar()

async def get_unique_visitors(short_code: str, session: AsyncSession) -> int | None:
    query = select(func.count(distinct(UrlClicks.visitor_id))).where(
        UrlClicks.short_code == short_code
    )
    result  = await session.execute(query)
    return result.scalar()

async def get_referers(short_code: str, session: AsyncSession):
    query = select(UrlClicks.referer, func.count('*')).where(
        UrlClicks.short_code == short_code
    ).group_by(UrlClicks.referer)
    result = await session.execute(query)
    return result.all()

async def get_os(short_code: str, session: AsyncSession):
    query = select(UrlClicks.os_name, func.count('*')).where(
        UrlClicks.short_code == short_code
    ).group_by(UrlClicks.os_name)
    result = await session.execute(query)
    return result.all()

async def get_browsers(short_code: str, session:AsyncSession):
    query = select(UrlClicks.browser_name, func.count('*')).where(
        UrlClicks.short_code == short_code
    ).group_by(UrlClicks.browser_name)
    result = await session.execute(query)
    return result.all()

# async def get_user():
#  select(User)
