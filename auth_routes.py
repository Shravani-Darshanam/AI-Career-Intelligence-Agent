
import re
import secrets
import sqlite3

import jwt

from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import id_token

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

from config import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    GOOGLE_CLIENT_ID,
)

from database import (
    initialize_database,
    create_user,
    get_user_by_email,
    get_user_by_id,
    get_user_by_google_sub,
    create_google_user,
    link_google_account,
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


class GoogleLoginRequest(BaseModel):
    credential: str = Field(min_length=1, max_length=8192)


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


# ---------------- PASSWORD LOGIN ----------------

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


# ---------------- GOOGLE LOGIN ----------------

@router.post("/google")
@limiter.limit("10/minute")
def google_login(
    request: Request,
    payload: GoogleLoginRequest
):
    """
    Verify Google's ID token, find or create the CareerIQ user,
    and issue a CareerIQ access token.
    """

    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google sign-in is not configured.",
        )

    # Step 1: Verify the credential with Google.
    try:
        google_user = id_token.verify_oauth2_token(
            payload.credential,
            GoogleRequest(),
            GOOGLE_CLIENT_ID,
        )

    except (ValueError, GoogleAuthError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Google sign-in credential.",
        )

    # Step 2: Require a verified email and Google's stable user ID.
    google_sub = google_user.get("sub")
    google_email = google_user.get("email")
    email_verified = google_user.get("email_verified")

    if (
        not isinstance(google_sub, str)
        or not google_sub
        or not isinstance(google_email, str)
        or email_verified is not True
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google account email could not be verified.",
        )

    try:
        email = normalize_and_validate_email(google_email)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google returned an invalid email address.",
        )

    initialize_database()

    # Step 3: Check whether this Google account already exists.
    user = get_user_by_google_sub(google_sub)

    if user:
        access_token = create_access_token(user["id"])

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    # Step 4: Check whether a CareerIQ account already uses this email.
    existing_user = get_user_by_email(email)

    try:
        if existing_user:
            # Link only after Google's token and verified email
            # have been validated above.
            link_google_account(
                user_id=existing_user["id"],
                google_sub=google_sub,
            )

            user = existing_user

        else:
            # Google-only users receive a private random password hash.
            # This value is never returned to the browser.
            random_password = secrets.token_urlsafe(48)
            hashed_password = hash_password(random_password)

            user = create_google_user(
                email=email,
                hashed_password=hashed_password,
                google_sub=google_sub,
            )

    except sqlite3.IntegrityError:
        # Handle a possible simultaneous sign-in request.
        user = get_user_by_google_sub(google_sub)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This Google account could not be linked. "
                       "Please contact support.",
            )

    # Step 5: Issue the existing CareerIQ JWT.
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
