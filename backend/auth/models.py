from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from ..config.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)

    categories = relationship("Category", back_populates="user")
    suppliers = relationship("Supplier", back_populates="user")
    products = relationship("Product", back_populates="user")
