
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

import src.crud as crud
import src.utils as utils
from src.db import get_session
from src.schemas import UserCreate, UserResponse, Token

auth_router = APIRouter(prefix='/auth', tags=['auth'])


@auth_router.post('/token', response_model=Token)
async def login(
    oauth2_spec: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Token:
    
    user = await crud.get_user_by_email(email=oauth2_spec.username, session=session)
    if not user: 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Invalid username or pasword')
    if not utils.verify_password(oauth2_spec.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid email or password')
    access_token =  utils.generate_jwt(
        {
            'sub': str(user.id), 
            'email': str(user.email)
        }
    )
    return Token(access_token=access_token, token_type='Bearer')

@auth_router.post('/signup', response_model=UserResponse)
async def signup(
    user_data: UserCreate, 
    session: Annotated[AsyncSession, Depends(get_session)]
):
    hashed_password = utils.hash_password(user_data.password)
    try:
       user = await crud.create_user(user_data.email, hashed_password, session, username=user_data.username)
    except IntegrityError:
        raise HTTPException(detail='User already exists', status_code=400) 
    return user
