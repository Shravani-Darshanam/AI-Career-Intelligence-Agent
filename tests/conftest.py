
import atexit
import os
import sys
import tempfile
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Test-only credentials. Never use these in production.
os.environ["JWT_SECRET_KEY"] = (
    "pytest-only-secret-key-never-use-in-production"
)
os.environ["GEMINI_API_KEY"] = "pytest-dummy-api-key"

# Redirect SQLite initialization to a temporary test database.
import database

fd, test_database_path = tempfile.mkstemp(
    prefix="career_agent_test_",
    suffix=".db"
)
os.close(fd)

database.DATABASE_PATH = Path(test_database_path)

# Clean up the temporary database when pytest exits.
atexit.register(
    lambda: Path(test_database_path).unlink(missing_ok=True)
)


# Reset rate-limit counters between tests.
@pytest.fixture(autouse=True)
def reset_rate_limits():
    from rate_limiter import limiter

    limiter.reset()

    yield

    limiter.reset()
