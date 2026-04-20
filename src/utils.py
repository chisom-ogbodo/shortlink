import string
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from src.config import settings

password_hash = PasswordHash.recommended()

BASE62_CHARS = string.ascii_letters + string.digits   #'0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def base62_to_base10(characters: str) -> int:
    total = 0
    for character in characters:
        total = total * 62 + BASE62_CHARS.index(character)
    return total

def base10_to_base62(num: int) -> str:
    l = []
    while num > 0:
        num, mod = divmod(num, 62)
        l.append(BASE62_CHARS[mod])
    return ''.join(l[::-1]) or '0'

def generate_jwt(data: dict, expires: timedelta | None = None) -> str:
    token_data = data.copy()
    if expires:
        time_to_expire = datetime.now(timezone.utc) + expires
    else:
        time_to_expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(token_data | {'expires': str(time_to_expire)}, key=settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    



