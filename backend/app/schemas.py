from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# Search Schemas
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Search query")
    limit: int = Field(10, ge=1, le=100, description="Maximum number of results")


class RelevantChunk(BaseModel):
    text: str
    score: float
    chunk_index: int


class SearchResultItem(BaseModel):
    document_id: int
    title: str
    score: float
    file_type: str
    upload_date: Optional[str]
    relevant_chunks: List[RelevantChunk]


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResultItem]
    total_found: int
    message: Optional[str] = None


# Document Schemas
class DocumentUploadResponse(BaseModel):
    id: int
    filename: str
    size: int
    status: str
    message: str


class DocumentListItem(BaseModel):
    id: int
    title: str
    filename: str
    file_type: Optional[str]
    file_size: int
    upload_date: Optional[str]
    chunk_count: int


class DocumentChunkPreview(BaseModel):
    id: int
    chunk_index: int
    chunk_text: str


class DocumentDetail(BaseModel):
    id: int
    title: str
    filename: str
    content: Optional[str]
    file_type: Optional[str]
    file_size: int
    upload_date: Optional[str]
    chunks: List[DocumentChunkPreview]


class DocumentDeleteResponse(BaseModel):
    message: str


# Health Check Schemas
class ServiceStatus(BaseModel):
    ollama: bool
    qdrant: bool
    database: bool


class HealthCheckResponse(BaseModel):
    services: ServiceStatus
    all_healthy: bool
