import hmac
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from app.core.config import settings
from app.core.database import Database
from app.models import User

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/token")
hasher = PasswordHasher()
# Perform a password check even for unknown accounts.
dummy_hash = hasher.hash("unused")


def password_version(user: User) -> str:
    # Invalidate outstanding tokens on password reset without exposing the password hash.
    key = settings.SECRET_KEY.get_secret_value().encode()
    return hmac.digest(key, user.hashed_password.encode(), "sha256").hex()


def unauthorized() -> HTTPException:
    return HTTPException(
        401, "Invalid credentials", headers={"WWW-Authenticate": "Bearer"}
    )


@router.post("/token")
def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Database
):
    user = db.query(User).filter_by(email=form_data.username.strip().lower()).first()
    password_hash = (
        user.hashed_password if user and user.hashed_password else dummy_hash
    )
    try:
        hasher.verify(password_hash, form_data.password)
    except (InvalidHashError, VerificationError) as exc:
        raise unauthorized() from exc
    if not user or not user.is_active or not user.hashed_password:
        raise unauthorized()

    expires = datetime.now(UTC) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    token = jwt.encode(
        {"sub": str(user.id), "exp": expires, "pwd": password_version(user)},
        settings.SECRET_KEY.get_secret_value(),
        algorithm="HS256",
    )
    return {"access_token": token, "token_type": "bearer"}


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], db: Database
) -> User:
    try:
        claims = jwt.decode(
            token,
            settings.SECRET_KEY.get_secret_value(),
            algorithms=["HS256"],
            options={"require": ["exp", "sub", "pwd"]},
        )
        user_id = int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError) as exc:
        raise unauthorized() from exc

    user = db.get(User, user_id)
    if not user or not user.is_active or not user.hashed_password:
        raise unauthorized()
    if claims["pwd"] != password_version(user):
        raise unauthorized()
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
