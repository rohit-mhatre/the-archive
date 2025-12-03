# AI Search Engine Backend

FastAPI backend for the AI-powered semantic search engine.

## Features

- **Document Processing**: Extract text from PDF, DOCX, TXT, and images (OCR)
- **Semantic Search**: Vector-based search using Ollama embeddings
- **Vector Database**: Qdrant for high-performance similarity search
- **REST API**: Clean REST endpoints for frontend integration

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp env.example .env
   # Edit .env with your settings
   ```

3. **Start Ollama (required for embeddings):**
   ```bash
   # Install Ollama: https://ollama.ai
   ollama pull nomic-embed-text
   ollama serve
   ```

4. **Start Qdrant (required for vector storage):**
   ```bash
   docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant
   ```

5. **Run the backend:**
   ```bash
   python run.py
   ```

The API will be available at `http://localhost:8000`

## API Endpoints

- `POST /api/search` - Semantic search
- `POST /api/documents/upload` - Upload document
- `GET /api/documents` - List documents
- `GET /api/health` - Health check

## Architecture

- **Document Processing**: Extract text → chunk → embed → store
- **Search**: Query → embed → vector search → aggregate results
- **Storage**: SQLite for metadata, Qdrant for vectors
