#!/usr/bin/env python3
"""
AI Search Engine Demo Script
This script demonstrates the full functionality of the AI search engine.
"""

import time
import requests
import json
from pathlib import Path

class SearchEngineDemo:
    def __init__(self, backend_url="http://localhost:8000"):
        self.backend_url = backend_url
        self.api_url = f"{backend_url}/api"

    def check_health(self):
        """Check if all services are healthy"""
        print("🔍 Checking service health...")
        try:
            response = requests.get(f"{self.api_url}/health/services", timeout=10)
            if response.status_code == 200:
                health = response.json()
                print("✅ Service Health Status:")
                for service, status in health['services'].items():
                    status_icon = "✅" if status else "❌"
                    print(f"   {service}: {status_icon}")
                return health['all_healthy']
            else:
                print("❌ Health check failed")
                return False
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return False

    def upload_sample_documents(self):
        """Upload sample documents for demonstration"""
        print("\n📤 Uploading sample documents...")

        # Create sample documents if they don't exist
        samples_dir = Path("sample_documents")
        samples_dir.mkdir(exist_ok=True)

        # Sample text document
        txt_content = """
        Artificial Intelligence and Machine Learning

        Artificial Intelligence (AI) refers to the simulation of human intelligence in machines
        that are programmed to think like humans and mimic their actions. Machine Learning (ML)
        is a subset of AI that provides systems the ability to automatically learn and improve
        from experience without being explicitly programmed.

        Key concepts in AI include:
        - Neural Networks: Inspired by biological neural networks
        - Deep Learning: Uses multiple layers of neural networks
        - Natural Language Processing: Enables computers to understand human language
        - Computer Vision: Allows machines to interpret visual information

        The field of AI has seen tremendous growth in recent years, with applications in
        healthcare, finance, transportation, and many other industries.
        """

        txt_file = samples_dir / "ai_overview.txt"
        txt_file.write_text(txt_content)

        # Upload the document
        try:
            with open(txt_file, 'rb') as f:
                files = {'file': ('ai_overview.txt', f, 'text/plain')}
                response = requests.post(f"{self.api_url}/documents/upload", files=files, timeout=30)

            if response.status_code == 200:
                result = response.json()
                print(f"✅ Uploaded: {result['filename']} (ID: {result['id']})")
                print(f"   Status: {result['status']}")
                return result['id']
            else:
                print(f"❌ Upload failed: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ Upload error: {e}")
            return None

    def wait_for_processing(self, document_id, max_wait=60):
        """Wait for document processing to complete"""
        print(f"⏳ Waiting for document {document_id} to be processed...")

        start_time = time.time()
        while time.time() - start_time < max_wait:
            try:
                response = requests.get(f"{self.api_url}/documents/{document_id}", timeout=10)
                if response.status_code == 200:
                    doc = response.json()
                    if doc.get('content'):  # Document has been processed
                        print(f"✅ Document {document_id} processed successfully")
                        print(f"   Chunks created: {len(doc.get('chunks', []))}")
                        return True
                else:
                    print(f"❌ Failed to check document status: {response.status_code}")
                    return False
            except Exception as e:
                print(f"❌ Error checking document: {e}")
                return False

            time.sleep(2)  # Wait 2 seconds before checking again

        print(f"❌ Document processing timed out after {max_wait} seconds")
        return False

    def perform_searches(self):
        """Perform sample searches to demonstrate functionality"""
        print("\n🔍 Performing semantic searches...")

        queries = [
            "artificial intelligence definition",
            "machine learning applications",
            "neural networks explanation",
            "AI in healthcare"
        ]

        for query in queries:
            print(f"\nSearching for: '{query}'")
            try:
                response = requests.post(
                    f"{self.api_url}/search",
                    json={"query": query, "limit": 5},
                    timeout=15
                )

                if response.status_code == 200:
                    results = response.json()
                    print(f"✅ Found {results['total_found']} results")

                    for i, result in enumerate(results['results'][:3], 1):  # Show top 3
                        print(f"   {i}. {result['title']} ({result['score']:.1%} match)")
                        if result['relevant_chunks']:
                            snippet = result['relevant_chunks'][0]['text'][:100] + "..."
                            print(f"      \"{snippet}\"")
                else:
                    print(f"❌ Search failed: {response.status_code}")

            except Exception as e:
                print(f"❌ Search error: {e}")

            time.sleep(1)  # Brief pause between searches

    def run_demo(self):
        """Run the complete demonstration"""
        print("🎯 AI Search Engine Demo")
        print("=" * 40)

        # Step 1: Health Check
        if not self.check_health():
            print("\n❌ Services are not healthy. Please ensure:")
            print("   - Backend is running: cd backend && python run.py")
            print("   - Qdrant is running: docker-compose up -d qdrant")
            print("   - Ollama is running: ollama serve")
            return

        # Step 2: Upload Documents
        doc_id = self.upload_sample_documents()
        if not doc_id:
            print("\n❌ Document upload failed")
            return

        # Step 3: Wait for Processing
        if not self.wait_for_processing(doc_id):
            print("\n❌ Document processing failed")
            return

        # Step 4: Perform Searches
        self.perform_searches()

        print("\n🎉 Demo completed successfully!")
        print("\n💡 Try the web interface at: http://localhost:5173")
        print("💡 Upload more documents or try different search queries!")

def main():
    demo = SearchEngineDemo()
    demo.run_demo()

if __name__ == "__main__":
    main()
