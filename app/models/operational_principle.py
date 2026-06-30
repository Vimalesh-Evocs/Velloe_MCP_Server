from sqlalchemy import Column, Integer, String, Text

from app.config.database import Base


class OperationalPrinciple(Base):

    __tablename__ = "operational_principles"

    id = Column(Integer, primary_key=True)

    principle_title = Column(String(200))

    description = Column(Text)