import os
import tempfile

# Set before anything imports src, so tests never use a developer's .env.
os.environ.update(
    DATABASE_URL=f"sqlite:///{tempfile.mkdtemp()}/test.db",
    AGENT_API_KEY="agent-key",
    APPROVER_API_KEY="approver-key",
    MAX_TOKENS_PER_REQUEST="4000",
    APPROVAL_TIMEOUT_SECONDS="3600",
)

import pytest  # noqa: E402

from src.database.connection import engine, init_db  # noqa: E402
from src.database.models import Base  # noqa: E402


@pytest.fixture(autouse=True)
def database():
    init_db()
    yield
    Base.metadata.drop_all(engine)
