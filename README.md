# The Archive

The Archive is a comprehensive document search and management system designed to ingest, index, and retrieve information from various document formats. It leverages vector embeddings for semantic search capabilities, ensuring accurate and context-aware result retrieval.

## Architecture

The application follows a modern client-server architecture:

- **Frontend**: Built with React and TypeScript, utilizing Vite for build tooling. It provides a responsive user interface for document management and search operations.
- **Backend**: Developed with FastAPI (Python), offering high-performance RESTful endpoints.
- **Vector Database**: Integrates with Qdrant for efficient vector similarity search.
- **Data Processing**: Utilizes libraries such as PyMuPDF and python-docx for parsing and extracting text from documents.

## Features

- **Semantic Search**: Search through documents using natural language queries.
- **Document Ingestion**: Support for PDF and DOCX file formats.
- **Authentication**: Secure user access using JWT (JSON Web Tokens).
- **Modern Interface**: Clean and intuitive UI built with React.

## Getting Started

### Prerequisites

- Node.js (v18 or higher)
- Python (v3.10 or higher)
- Qdrant instance (local or cloud)

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   Copy `.env.example` to `.env` and update the values as needed.

5. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to the root directory (if not already there):
   ```bash
   cd ..
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```


