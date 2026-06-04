
import datetime
from ipaddress import ip_address

from pydantic import BaseModel, EmailStr, ConfigDict, HttpUrl
    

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

    # model_config = ConfigDict(from_attributes=True)


class UserInDB(UserCreate): 
    ...   

class UrlBase(BaseModel):
    original_url: str
    expires_at: datetime.datetime | None = None

class UrlCreate(UrlBase): 
    id: int
    user_id: int
    short_code: str
    clicks: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

class UrlResponse(BaseModel):
    short_code: str | None
    short_url: str
    clicks: int
    created_at: datetime.datetime
    expires_at: datetime.datetime | None = None

class UrlClicks(BaseModel):
    clicked_at: datetime.datetime
    ip_address: str
    user_agent: str
    device_type: str
    os_version: str
    country: str

class Token(BaseModel):
    access_token: str
    token_type: str

