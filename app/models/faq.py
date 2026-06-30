from sqlalchemy import Column, Integer, String, Text

from app.config.database import Base


class FAQ(Base):

    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True)

    question = Column(Text, nullable=False)

    answer = Column(Text, nullable=False)

    category = Column(String(100))