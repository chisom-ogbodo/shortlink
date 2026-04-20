

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status


import src.crud as crud
from src.dependencies import get_current_user
from src.db import get_session

user_router = APIRouter(tags=['users'])

@user_router.get('/users')
async def get_users():
    ...

@user_router.get('/users/me')
async def get_me(user=Depends(get_current_user)):
    return user

@user_router.put('/users')
async def modify_user():
    ...

