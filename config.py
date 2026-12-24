
import os

from dotenv import load_dotenv

load_dotenv()

# Application credentials.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

# Google OAuth configuration.
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")

# Authentication configuration.
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Validate required configuration.
if not isinstance(GEMINI_API_KEY, str) or not GEMINI_API_KEY.strip():
    raise RuntimeError(
        "GEMINI_API_KEY is missing. "
        "Please configure it in your environment."
    )

if not isinstance(JWT_SECRET_KEY, str) or not JWT_SECRET_KEY.strip():
    raise RuntimeError(
        "JWT_SECRET_KEY is missing. "
        "Please configure a stronger secret."
    )

if len(JWT_SECRET_KEY.encode("utf-8")) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be at least 32 bytes long. "
        "Please configure a stronger secret."
    )

if GOOGLE_CLIENT_ID:
    GOOGLE_CLIENT_ID = GOOGLE_CLIENT_ID.strip()
