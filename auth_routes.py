
import re
import sqlite3

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, field_validator

from rate_limiter import limiter

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from config import ACCESS_TOKEN_EXPIRE_MINUTES
from database import (
    initialize_database,
    create_user,
    get_user_by_email,
    get_user_by_id,
)


router = APIRouter(prefix="/auth", tags=["Authentication"])

bearer_scheme = HTTPBearer(auto_error=False)


# ---------------- EMAIL VALIDATION ----------------

def normalize_and_validate_email(value: str) -> str:
    value = value.strip().lower()

    if not re.fullmatch(
        r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
        r"@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+",
        value
    ):
        raise ValueError("Please provide a valid email address.")

    return value


# ---------------- REQUEST MODELS ----------------

class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        return normalize_and_validate_email(value)


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        return normalize_and_validate_email(value)


# ---------------- AUTHENTICATED USER ----------------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_error

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = payload.get("sub")

        if not user_id:
            raise credentials_error

    except jwt.InvalidTokenError:
        raise credentials_error

    user = get_user_by_id(user_id)

    if not user:
        raise credentials_error

    return user


# ---------------- REGISTER ----------------

@router.post("/register", status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
def register(
    request: Request,
    payload: RegisterRequest
):
    initialize_database()

    hashed_password = hash_password(payload.password)

    try:
        user = create_user(
            email=payload.email,
            hashed_password=hashed_password,
        )

        return {
            "message": "Account created successfully.",
            "user": user,
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )


# ---------------- LOGIN ----------------

@router.post("/login")
@limiter.limit("5/minute")
def login(
    request: Request,
    payload: LoginRequest
):
    user = get_user_by_email(payload.email)

    if not user or not verify_password(
        payload.password,
        user["hashed_password"]
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user["id"])

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }


# ---------------- CURRENT USER ----------------

@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "user": current_user,
    }
