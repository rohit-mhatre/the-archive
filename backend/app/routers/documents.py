from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import os
import uuid
from ..database import get_db, SessionLocal
from ..services.document_processor import DocumentProcessor, chunk_text
from ..services.embeddings import EmbeddingService
from ..services.vector_store import VectorStore
from ..models.document import Document, DocumentChunk
from ..config import settings
from ..schemas import DocumentUploadResponse, DocumentListItem, DocumentDetail, DocumentDeleteResponse

router = APIRouter()

async def process_and_embed_document(document_id: int, file_content: bytes, filename: str):
    """Background task to process document and create embeddings"""
    # Create a new database session for this background task
    db = SessionLocal()

    try:
        # Process the document
        processor = DocumentProcessor()
        from io import BytesIO

        # We need to create a mock UploadFile since we have raw bytes
        class MockUploadFile:
            def __init__(self, content: bytes, filename: str):
                self.content = content
                self.filename = filename
                self.size = len(content)

            async def read(self):
                return self.content

            @property
            def content_type(self):
                ext = filename.split('.')[-1].lower()
                content_types = {
                    'pdf': 'application/pdf',
                    'txt': 'text/plain',
                    'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    'png': 'image/png',
                    'jpg': 'image/jpeg',
                    'jpeg': 'image/jpeg'
                }
                return content_types.get(ext, 'application/octet-stream')

        mock_file = MockUploadFile(file_content, filename)
        result = await processor.process_upload(mock_file)

        # Update document with extracted text
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.content = result["text"]
            document.file_type = result["file_type"]
            db.commit()

            # Create chunks
            chunks = chunk_text(result["text"])
            if not chunks:
                return

            # Generate embeddings for chunks
            embedder = EmbeddingService()
            embeddings = embedder.generate_batch_embeddings(chunks)

            # Prepare data for vector store - use integer IDs
            chunk_ids = [hash(f"{document_id}_{i}") & 0x7FFFFFFFFFFFFFFF for i in range(len(chunks))]
            vectors = [emb for emb in embeddings if emb is not None]
            payloads = [
                {
                    "document_id": document_id,
                    "chunk_text": chunk,
                    "chunk_index": idx,
                    "document_title": document.title
                }
                for idx, chunk in enumerate(chunks)
                if embeddings[idx] is not None
            ]

            # Filter out chunks without embeddings
            valid_chunks = [(i, chunk) for i, (chunk, emb) in enumerate(zip(chunks, embeddings)) if emb is not None]

            # Add chunks to database
            for idx, (chunk_idx, chunk_text) in enumerate(valid_chunks):
                chunk = DocumentChunk(
                    document_id=document_id,
                    chunk_text=chunk_text,
                    chunk_index=chunk_idx,
                    vector_id=str(chunk_ids[idx])  # Store as string for reference
                )
                db.add(chunk)

            db.commit()

            # Add to vector store
            if vectors and payloads:
                vector_store = VectorStore()
                success = vector_store.add_documents(
                    ids=chunk_ids[:len(vectors)],
                    vectors=vectors,
                    payloads=payloads
                )

                if success:
                    print(f"Successfully processed document {document_id} with {len(vectors)} chunks")
                else:
                    print(f"Failed to add vectors for document {document_id}")

    except Exception as e:
        print(f"Error processing document {document_id}: {str(e)}")
    finally:
        # Always close the session
        db.close()

@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process document
    - Extract text
    - Create chunks
    - Generate embeddings (in background)
    - Store in database and vector DB
    """
    # Validate file size
    file_content = await file.read()
    if len(file_content) > settings.max_file_size:
        raise HTTPException(status_code=413, detail=f"File too large. Maximum size: {settings.max_file_size} bytes")

    # Validate file extension
    file_ext = file.filename.split('.')[-1].lower() if '.' in file.filename else ''
    if f'.{file_ext}' not in settings.allowed_extensions:
        raise HTTPException(status_code=400, detail=f"Unsupported file type. Allowed: {settings.allowed_extensions}")

    try:
        # Save to database initially
        document = Document(
            title=file.filename,
            filename=file.filename,
            file_size=len(file_content),
            user_id=settings.default_user_id
        )
        db.add(document)
        db.commit()
        db.refresh(document)

        # Process in background (no longer pass db session)
        background_tasks.add_task(
            process_and_embed_document,
            document.id,
            file_content,
            file.filename
        )

        return DocumentUploadResponse(
            id=document.id,
            filename=file.filename,
            size=len(file_content),
            status="processing",
            message="Document uploaded and is being processed"
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/documents", response_model=List[DocumentListItem])
async def list_documents(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List all documents"""
    documents = db.query(Document).offset(skip).limit(limit).all()

    return [
        DocumentListItem(
            id=doc.id,
            title=doc.title,
            filename=doc.filename,
            file_type=doc.file_type,
            file_size=doc.file_size,
            upload_date=doc.upload_date.isoformat() if doc.upload_date else None,
            chunk_count=len(doc.chunks) if doc.chunks else 0
        )
        for doc in documents
    ]

@router.delete("/documents/{document_id}", response_model=DocumentDeleteResponse)
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Delete a document and its chunks"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        # Delete from vector store
        vector_store = VectorStore()
        vector_store.delete_document(document_id)

        # Delete from database (cascade will handle chunks)
        db.delete(document)
        db.commit()

        return DocumentDeleteResponse(message=f"Document {document_id} deleted successfully")

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")

@router.get("/documents/{document_id}", response_model=DocumentDetail)
async def get_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Get document details"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return DocumentDetail(
        id=document.id,
        title=document.title,
        filename=document.filename,
        content=document.content,
        file_type=document.file_type,
        file_size=document.file_size,
        upload_date=document.upload_date.isoformat() if document.upload_date else None,
        chunks=[
            DocumentChunkPreview(
                id=chunk.id,
                chunk_index=chunk.chunk_index,
                chunk_text=chunk.chunk_text[:200] + "..." if len(chunk.chunk_text) > 200 else chunk.chunk_text
            )
            for chunk in document.chunks[:5]  # First 5 chunks as preview
        ]
    )
