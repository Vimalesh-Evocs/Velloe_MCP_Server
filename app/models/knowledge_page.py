from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text
from sqlalchemy import TIMESTAMP

from sqlalchemy.sql import func

from app.config.database import Base


class KnowledgePage(Base):

    __tablename__ = "knowledge_pages"

    id = Column(Integer, primary_key=True)

    title = Column(String)

    slug = Column(String)

    page_category = Column(String)

    content = Column(Text)

    source = Column(String)

    # NEW

    url = Column(Text)

    content_hash = Column(String(64))

    scraped_at = Column(TIMESTAMP)

    last_updated = Column(
        TIMESTAMP,
        server_default=func.now(),
        onupdate=func.now()
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )