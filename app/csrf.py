import secrets

from fastapi import Request

CSRF_SESSION_KEY = "csrf_token"

class CsrfError(Exception):
    """СSRF_TOKEN отсутствует или не совпадает с токеном сессии"""

def get_csrf_token(request: Request) -> str:
    """вернуть CSRF-token сессии или создать его при необходимости"""
    token = request.session.get(CSRF_SESSION_KEY)
    if not isinstance(token, str) or not token:
        token = secrets.token_urlsafe(32)
        request.session[CSRF_SESSION_KEY] = token
    return token

def validate_csrf(request: Request, token: str | None) -> None:
    """Сверяет токен из формы с токеном сессии"""
    expected = request.session.get(CSRF_SESSION_KEY)
    if not isinstance(expected, str) or not token:
        raise CsrfError()
    if not secrets.compare_digest(token, expected):
        raise CsrfError()
    