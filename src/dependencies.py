from typing import Annotated

import jwt as jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError

from src.config import settings


oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/auth/token')

def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> int:
    credential_error = HTTPException(
        detail='Invalid credentials',
        status_code=status.HTTP_401_UNAUTHORIZED,
        headers={'WWW-Authenticate': 'Bearer'}
    )
    try:
        payload = jwt.decode(token, key=settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str | None = payload.get('sub')
        if not user_id: 
            raise credential_error
    except InvalidTokenError:
        raise credential_error
    return int(user_id)
