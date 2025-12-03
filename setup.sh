#!/bin/bash

# AI Search Engine Setup Script
# This script sets up the complete AI-powered search engine stack

set -e

echo "🚀 AI Search Engine Setup"
echo "=========================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "${BLUE}Checking prerequisites...${NC}"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js is not installed. Please install Node.js 18+ first.${NC}"
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed. Please install Python 3.8+ first.${NC}"
    exit 1
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"

# Setup Frontend
echo -e "${BLUE}Setting up Frontend...${NC}"
npm install
echo -e "${GREEN}✅ Frontend dependencies installed${NC}"

# Setup Backend
echo -e "${BLUE}Setting up Backend...${NC}"
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies (fast version without OCR)
pip install -r requirements.txt

echo -e "${YELLOW}Note: OCR capabilities not installed. For full image text extraction, run:${NC}"
echo -e "${YELLOW}  cd backend && pip install -r requirements-ocr.txt${NC}"

# Copy environment file
if [ ! -f .env ]; then
    cp env.example .env
    echo -e "${YELLOW}⚠️  Please edit backend/.env with your configuration${NC}"
fi

echo -e "${GREEN}✅ Backend dependencies installed${NC}"

# Setup Qdrant
echo -e "${BLUE}Setting up Qdrant...${NC}"
cd ..
docker-compose up -d qdrant

# Wait for Qdrant to be ready
echo -e "${BLUE}Waiting for Qdrant to be ready...${NC}"
sleep 10

# Check if Qdrant is running
if curl -f http://localhost:6333/health &> /dev/null; then
    echo -e "${GREEN}✅ Qdrant is running${NC}"
else
    echo -e "${RED}❌ Qdrant failed to start${NC}"
    exit 1
fi

# Setup Ollama (if available)
echo -e "${BLUE}Checking Ollama...${NC}"
if command -v ollama &> /dev/null; then
    echo -e "${BLUE}Setting up Ollama models...${NC}"

    # Check if model is already pulled
    if ! ollama list | grep -q nomic-embed-text; then
        echo -e "${BLUE}Pulling nomic-embed-text model...${NC}"
        ollama pull nomic-embed-text
    fi

    # Start Ollama server in background if not running
    if ! pgrep -f "ollama serve" > /dev/null; then
        echo -e "${BLUE}Starting Ollama server...${NC}"
        nohup ollama serve > ollama.log 2>&1 &
        sleep 5
    fi

    echo -e "${GREEN}✅ Ollama is ready${NC}"
else
    echo -e "${YELLOW}⚠️  Ollama not found. Please install from https://ollama.ai${NC}"
fi

echo ""
echo -e "${GREEN}🎉 Setup complete!${NC}"
echo ""
echo -e "${BLUE}To start the application:${NC}"
echo "1. Start the backend: cd backend && python run.py"
echo "2. Start the frontend: npm run dev"
echo ""
echo -e "${BLUE}Then visit: http://localhost:5173${NC}"
echo ""
echo -e "${YELLOW}Note: Make sure Ollama is running with 'ollama serve'${NC}"
