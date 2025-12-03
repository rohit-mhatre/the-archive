from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Dict, Any
from ..database import get_db
from ..services.embeddings import EmbeddingService
from ..services.vector_store import VectorStore
from ..models.document import Document
from ..config import settings
from ..schemas import SearchResponse, SearchResultItem, RelevantChunk, HealthCheckResponse, ServiceStatus

router = APIRouter()

@router.get("/search", response_model=SearchResponse)
async def semantic_search(
    query: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of results"),
    db: Session = Depends(get_db)
):
    """
    Semantic search across all documents

    Process:
    1. Generate query embedding
    2. Search vector DB for similar chunks
    3. Aggregate results by document
    4. Return top matches with confidence scores
    """
    if not query or not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        # Generate query embedding
        embedder = EmbeddingService(
            model=settings.embedding_model,
            base_url=settings.ollama_base_url
        )

        query_vector = embedder.generate_embedding(query)
        if not query_vector:
            raise HTTPException(status_code=503, detail="Embedding service unavailable")

        # Search vector database
        vector_store = VectorStore(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
            collection_name=settings.qdrant_collection
        )

        results = vector_store.search(
            query_vector=query_vector,
            limit=limit * 3,  # Get more, then aggregate
            score_threshold=0.5  # Lower threshold to get more results
        )

        if not results:
            return SearchResponse(
                query=query,
                results=[],
                total_found=0,
                message="No relevant documents found"
            )

        # Aggregate by document (multiple chunks per doc)
        document_scores = {}
        for result in results:
            doc_id = result["document_id"]
            if doc_id not in document_scores:
                document_scores[doc_id] = {
                    "score": result["score"],
                    "chunks": []
                }
            document_scores[doc_id]["chunks"].append(
                RelevantChunk(
                    text=result["chunk_text"],
                    score=result["score"],
                    chunk_index=result["chunk_index"]
                )
            )

        # Get document details from DB
        final_results = []
        for doc_id, data in sorted(
            document_scores.items(),
            key=lambda x: x[1]["score"],
            reverse=True
        )[:limit]:
            document = db.query(Document).filter(Document.id == doc_id).first()
            if document:
                final_results.append(
                    SearchResultItem(
                        document_id=doc_id,
                        title=document.title,
                        score=data["score"],
                        file_type=document.file_type or "unknown",
                        upload_date=document.upload_date.isoformat() if document.upload_date else None,
                        relevant_chunks=sorted(data["chunks"], key=lambda x: x.score, reverse=True)[:3]  # Top 3 chunks
                    )
                )

        return SearchResponse(
            query=query,
            results=final_results,
            total_found=len(final_results)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.get("/health/services", response_model=HealthCheckResponse)
async def check_services():
    """Check the health of all services"""
    services_status = {}

    # Check Ollama
    try:
        embedder = EmbeddingService()
        services_status["ollama"] = embedder.health_check()
    except:
        services_status["ollama"] = False

    # Check Qdrant
    try:
        vector_store = VectorStore()
        services_status["qdrant"] = vector_store.health_check()
    except:
        services_status["qdrant"] = False

    # Check database
    try:
        db = next(get_db())
        db.execute(text("SELECT 1"))
        services_status["database"] = True
    except:
        services_status["database"] = False

    return HealthCheckResponse(
        services=ServiceStatus(**services_status),
        all_healthy=all(services_status.values())
    )
