
from typing import Annotated

from sqlalchemy import select, update
from sqlalchemy.orm import Session

import src.utils as utils
from src.db import get_session as session
from src.models import User, Urls

    # User Related functions

def create_user(email: str, hashed_password: str, session: Session, username: str | None = None):
    new_user = User(email=email, password=hashed_password, username=username)
    session.add(new_user)
    session.commit()
    return new_user
    
    
def get_user_by_email(email: str, session: Annotated[Session, session]):
    query = select(User).where(User.email == email)
    return session.execute(query).scalar()

def get_users():
    ...

def update_user():
    ...

def delete_user():
    ...

# def get_clicks(user_id: int, user: User):

#     update(Urls).values(Urls.clicks)

    # Url Realted functions

def create_short_url(url: str, user_id: int, session: Session):
    new_url = Urls(url=url, user_id=user_id)
    session.add(new_url)
    session.flush()
    base62_code = utils.base10_to_base62(new_url.id)
    new_url.short_code = base62_code

    return base62_code
    

def get_url(short_code: str, session: Session):
   
    stmt = select(Urls.url).where(Urls.short_code == short_code)
    long_url = session.execute(stmt).scalar()
    return long_url

# def get_user():
#     select(User)