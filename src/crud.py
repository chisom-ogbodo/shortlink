import json
from typing import Any

from sqlalchemy import distinct, func, select, update, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

import src.utils as utils
from src.db import redis_client
from src.models import UrlClicks, User, Urls
from src.schemas import UrlClicks as Clicks

# User Related functions


async def create_user(
    email: str, hashed_password: str, session: AsyncSession, username: str | None = None
) -> User:
    new_user = User(email=email, password=hashed_password, username=username)
    session.add(new_user)
    await session.commit()
    return new_user


async def get_user_by_email(email: str, session: AsyncSession):
    query = select(User).where(User.email == email)
    result = await session.execute(query)
    return result.scalar()


async def get_users(session: AsyncSession):
    query = select(User).options(selectinload(User.urls))
    result = await session.scalars(query)
    return result.all()


async def update_user(user_id: int, session: AsyncSession):
    query = update(User).where(User.id == user_id)
    result = await session.execute(query)


async def delete_user(email: str, session: AsyncSession):
    query = delete(User).where(User.email == email)
    result = await session.execute(query)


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


# async def get_clicks(user_id: int, user: User):

#     update(Urls).values(Urls.clicks)

# Url Related functions


async def create_short_url(url: str, user_id: int, session: AsyncSession) -> Urls:
    new_url = Urls(original_url=url, user_id=user_id)
    session.add(new_url)
    await session.flush()
    base62_code = utils.base10_to_base62(new_url.id)
    new_url.short_code = base62_code
    return new_url
    # return base62_code


async def get_user_url(user_id: int, short_code: str, session: AsyncSession):

    query = (
        select(Urls).where(Urls.user_id == user_id).where(Urls.short_code == short_code)
    )
    result = await session.scalar(query)
    return result


async def get_url_by_short_code(short_code: str, session: AsyncSession) -> Urls | None:

    stmt = select(Urls).where(Urls.short_code == short_code)
    result = await session.execute(stmt)
    return result.scalar()


async def get_original_url(
    user_id: int, original_url: str, session: AsyncSession
) -> str | None:

    query = (
        select(Urls.original_url)
        .where(Urls.user_id == user_id)
        .where(Urls.original_url == original_url)
    )
    result = await session.execute(query)
    return result.scalar()


async def get_all_urls(user_id: int, session: AsyncSession):
    query = select(Urls).where(Urls.user_id == user_id)
    result = await session.scalars(query)
    return result.all()


async def delete_url(user_id: int, short_code: str, session: AsyncSession):
    query = (
        delete(Urls)
        .where(Urls.user_id == user_id)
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
