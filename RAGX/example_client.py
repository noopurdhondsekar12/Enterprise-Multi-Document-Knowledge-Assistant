"""
RAGX Client Example - Demonstrates how to use the API programmatically.
"""

import requests
import json
from typing import Optional
import uuid


class RAGXClient:
    """Python client for RAGX API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize RAGX client.
        
        Args:
            base_url: Base URL of RAGX API
        """
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.session_id = str(uuid.uuid4())
        self.session = requests.Session()
    
    def upload_document(self, file_path: str) -> dict:
        """
        Upload a PDF document.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Upload response
        """
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = self.session.post(
                f"{self.api_url}/upload",
                files=files
            )
        
        return response.json()
    
    def query(
        self,
        question: str,
        top_k: int = 5,
        use_reranking: bool = True
    ) -> dict:
        """
        Query the RAG system.
        
        Args:
            question: Question to ask
            top_k: Number of top results
            use_reranking: Whether to use reranking
            
        Returns:
            Query response with answer and citations
        """
        payload = {
            "session_id": self.session_id,
            "question": question,
            "top_k": top_k,
            "use_reranking": use_reranking
        }
        
        response = self.session.post(
            f"{self.api_url}/query",
            json=payload
        )
        
        return response.json()
    
    def stream_query(
        self,
        question: str,
        top_k: int = 5,
        use_reranking: bool = True
    ):
        """
        Stream query response.
        
        Args:
            question: Question to ask
            top_k: Number of top results
            use_reranking: Whether to use reranking
            
        Yields:
            Response tokens as they're generated
        """
        payload = {
            "session_id": self.session_id,
            "question": question,
            "top_k": top_k,
            "use_reranking": use_reranking
        }
        
        response = self.session.post(
            f"{self.api_url}/query-stream",
            json=payload,
            stream=True
        )
        
        for line in response.iter_lines():
            if line:
                yield line.decode('utf-8')
    
    def get_collection_info(self) -> dict:
        """Get information about the document collection."""
        response = self.session.get(f"{self.api_url}/collection-info")
        return response.json()
    
    def submit_feedback(
        self,
        message_index: int,
        rating: int,
        feedback_text: Optional[str] = None
    ) -> dict:
        """
        Submit feedback on a response.
        
        Args:
            message_index: Index of the message
            rating: Rating (1-5)
            feedback_text: Optional feedback text
            
        Returns:
            Feedback submission response
        """
        params = {
            "session_id": self.session_id,
            "message_index": message_index,
            "rating": rating,
            "feedback_text": feedback_text
        }
        
        response = self.session.post(
            f"{self.api_url}/feedback",
            params=params
        )
        
        return response.json()


def main():
    """Example usage of RAGX client."""
    
    print("🤖 RAGX Client Example")
    print("=" * 50)
    print()
    
    # Initialize client
    client = RAGXClient()
    
    print(f"📌 Session ID: {client.session_id}")
    print()
    
    # Example 1: Upload a document
    print("1️⃣  Uploading document...")
    try:
        # This would use an actual PDF file
        # result = client.upload_document("path/to/document.pdf")
        # print(f"✓ Uploaded: {result['file_name']}")
        # print(f"  Pages: {result['pages']}, Chunks: {result['chunks']}")
        print("   (Skipped - no PDF file provided)")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    
    # Example 2: Get collection info
    print("2️⃣  Checking collection...")
    try:
        info = client.get_collection_info()
        print(f"✓ Collection info: {json.dumps(info, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    
    # Example 3: Query the system
    print("3️⃣  Querying RAG system...")
    try:
        response = client.query(
            "What is the main security requirement?",
            top_k=5,
            use_reranking=True
        )
        print(f"✓ Answer: {response['answer'][:100]}...")
        print(f"  Citations: {len(response['citations'])} sources")
        for i, citation in enumerate(response['citations'][:3], 1):
            print(f"    [{i}] {citation['file']} (Page {citation['page']})")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    
    # Example 4: Submit feedback
    print("4️⃣  Submitting feedback...")
    try:
        feedback_result = client.submit_feedback(
            message_index=0,
            rating=5,
            feedback_text="Great answer!"
        )
        print(f"✓ Feedback submitted: {json.dumps(feedback_result)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    print("=" * 50)
    print("✅ Example completed!")


if __name__ == "__main__":
    main()
