import string
from typing import Any

from src.config import settings


BASE62_CHARS = string.ascii_letters + string.digits


def base62_to_base10(characters: str) -> int:
    total = 0
    for character in characters:
        total = total * 62 + BASE62_CHARS.index(character)
    return total

def base10_to_base62(num: int, offset: int = 238_327) -> str:

    BASE62_CHARS = string.digits + string.ascii_lowercase + string.ascii_uppercase
    code = []
    num += offset
    while num:
        num, mod = divmod(num, 62)
        code.append(BASE62_CHARS[mod])
    return "".join(code) or '0'



def parse_models(data) -> dict[str, Any]:
    result: dict[str, Any] = {}
    if not data:
        return result
    for i in data:
        result[i[0]] = i[1]
    return result
