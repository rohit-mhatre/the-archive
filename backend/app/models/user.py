from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from .document import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    hashed_password = Column(String(255))
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    # documents = relationship("Document", back_populates="user")  # Commented out for simplicity
