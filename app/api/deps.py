from typing import Generator
from sqlalchemy.orm import Session
from app.db.session import get_session


def get_db() -> Generator[Session, None, None]:
    with get_session() as session:
        yield session
