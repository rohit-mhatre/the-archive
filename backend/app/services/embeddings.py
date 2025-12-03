import requests
from typing import List, Optional
import time
import logging

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self, model: str = "nomic-embed-text", base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = model
        self.embedding_url = f"{base_url}/api/embeddings"

    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding vector for text using Ollama

        Returns:
            768-dimensional embedding vector or None if failed
        """
        if not text or not text.strip():
            return None

        try:
            response = requests.post(
                self.embedding_url,
                json={
                    "model": self.model,
                    "prompt": text.strip()
                },
                timeout=30  # 30 second timeout
            )
            response.raise_for_status()

            result = response.json()
            embedding = result.get("embedding")

            if not embedding:
                logger.error(f"No embedding returned from Ollama for text: {text[:50]}...")
                return None

            return embedding

        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to generate embedding: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error generating embedding: {str(e)}")
            return None

    def generate_batch_embeddings(self, texts: List[str]) -> List[Optional[List[float]]]:
        """Batch process embeddings for efficiency"""
        embeddings = []
        for text in texts:
            embedding = self.generate_embedding(text)
            embeddings.append(embedding)
            # Small delay to avoid overwhelming Ollama
            time.sleep(0.1)
        return embeddings

    def health_check(self) -> bool:
        """Check if Ollama service is available"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
