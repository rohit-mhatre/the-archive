from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    content = Column(Text, nullable=True)  # Extracted text
    file_type = Column(String(50))  # pdf, txt, docx, image
    file_size = Column(Integer)  # bytes
    upload_date = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, index=True)  # Simplified, no foreign key for now

    # Relationships
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    chunk_text = Column(Text, nullable=False)
    chunk_index = Column(Integer)  # Order in document
    vector_id = Column(String(100))  # Qdrant point ID
    score = Column(Float, default=0.0)  # For ranking

    document = relationship("Document", back_populates="chunks")
