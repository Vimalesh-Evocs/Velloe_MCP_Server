from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.sql import func

from app.config.database import Base


class KnowledgePage(Base):

    __tablename__ = "knowledge_pages"

    id = Column(Integer, primary_key=True)

    page_title = Column(String(255))

    slug = Column(String(255), unique=True)

    page_category = Column(String(100))

    content = Column(Text)

    source = Column(String(255))

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )