from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.config.database import Base


class ProductFeature(Base):

    __tablename__ = "product_features"

    id = Column(Integer, primary_key=True)

    product_id = Column(
        Integer,
        ForeignKey("products.id")
    )

    feature_name = Column(String(200))

    feature_description = Column(Text)

    product = relationship(
        "Product",
        back_populates="features"
    )