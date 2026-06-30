from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.config.database import Base


class Product(Base):

    __tablename__ = "products"

    id = Column(Integer, primary_key=True)

    product_name = Column(String(200), unique=True)

    category = Column(String(150))

    description = Column(Text)

    business_problem = Column(Text)

    target_users = Column(Text)

    status = Column(String(50))

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )

    features = relationship(
        "ProductFeature",
        back_populates="product",
        cascade="all, delete"
    )