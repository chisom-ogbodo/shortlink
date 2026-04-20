
import datetime

from pydantic import BaseModel, EmailStr
    

class UserCreate(BaseModel):
    username: str | None = None
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    username: str | None = None
    is_active: bool 
    is_verified: bool 
    created_at: datetime.datetime


class UserInDB(UserCreate): 
    ...   

class UrlCreate(BaseModel):
    url: str

class Token(BaseModel):
    access_token: str
    token_type: str

