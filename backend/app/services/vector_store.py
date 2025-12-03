from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from typing import List, Dict, Optional, Any
import logging

logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self, host: str = "localhost", port: int = 6333, collection_name: str = "documents"):
        self.client = QdrantClient(host=host, port=port)
        self.collection_name = collection_name
        self._ensure_collection()

    def _ensure_collection(self):
        """Create collection if it doesn't exist"""
        try:
            # Check if collection exists
            self.client.get_collection(self.collection_name)
        except Exception:
            # Create collection if it doesn't exist
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=768,  # nomic-embed-text dimension
                    distance=Distance.COSINE
                )
            )
            logger.info(f"Created collection '{self.collection_name}'")

    def add_documents(
        self,
        ids: List[int],
        vectors: List[List[float]],
        payloads: List[Dict[str, Any]]
    ) -> bool:
        """
        Add document chunks to vector database

        Args:
            ids: Unique IDs for each chunk
            vectors: Embedding vectors
            payloads: Metadata (chunk_text, document_id, etc.)

        Returns:
            True if successful, False otherwise
        """
        try:
            points = [
                PointStruct(
                    id=id_,
                    vector=vector,
                    payload=payload
                )
                for id_, vector, payload in zip(ids, vectors, payloads)
            ]

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )

            logger.info(f"Added {len(points)} vectors to collection '{self.collection_name}'")
            return True

        except Exception as e:
            logger.error(f"Failed to add documents to vector store: {str(e)}")
            return False

    def search(
        self,
        query_vector: List[float],
        limit: int = 10,
        score_threshold: float = 0.6
    ) -> List[Dict[str, Any]]:
        """
        Semantic search for similar documents

        Args:
            query_vector: Embedding vector for the search query
            limit: Maximum number of results to return
            score_threshold: Minimum similarity score

        Returns:
            List of {id, score, payload} dicts
        """
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit,
                score_threshold=score_threshold
            )

            return [
                {
                    "id": hit.id,
                    "score": hit.score,
                    "chunk_text": hit.payload.get("chunk_text", ""),
                    "document_id": hit.payload.get("document_id", 0),
                    "chunk_index": hit.payload.get("chunk_index", 0)
                }
                for hit in results
            ]

        except Exception as e:
            logger.error(f"Failed to search vector store: {str(e)}")
            return []

    def delete_document(self, document_id: int) -> bool:
        """Delete all chunks for a document"""
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector={"document_id": document_id}
            )
            logger.info(f"Deleted vectors for document {document_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete document {document_id}: {str(e)}")
            return False

    def get_collection_info(self) -> Optional[Dict[str, Any]]:
        """Get information about the collection"""
        try:
            return self.client.get_collection(self.collection_name).dict()
        except Exception as e:
            logger.error(f"Failed to get collection info: {str(e)}")
            return None

    def health_check(self) -> bool:
        """Check if Qdrant service is available"""
        try:
            self.client.get_collections()
            return True
        except Exception:
            return False
