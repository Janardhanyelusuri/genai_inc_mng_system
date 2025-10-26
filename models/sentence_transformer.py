import os
import requests

# Jina API configuration
JINA_API_KEY = os.getenv("JINA_API_KEY", "")
JINA_API_URL = "https://api.jina.ai/v1/embeddings"
JINA_MODEL = "jina-embeddings-v2-base-en"

class JinaEmbeddingsClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or JINA_API_KEY
        self.url = JINA_API_URL
        self.model = JINA_MODEL
        
        if not self.api_key:
            raise ValueError("JINA_API_KEY environment variable not set")
    
    def encode(self, texts):
        """
        Encode texts using Jina Embeddings API
        
        Args:
            texts: List of strings or single string
            
        Returns:
            List of embeddings
        """
        if isinstance(texts, str):
            texts = [texts]
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "input": texts
        }
        
        try:
            response = requests.post(self.url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            # Extract embeddings from response
            embeddings = [item["embedding"] for item in result["data"]]
            
            return embeddings
        except requests.exceptions.RequestException as e:
            print(f"Error calling Jina API: {e}")
            raise

def load_model():
    """
    Initialize Jina Embeddings client
    """
    print("Initializing Jina Embeddings API client")
    
    try:
        model = JinaEmbeddingsClient(api_key=JINA_API_KEY)
        print("✓ Jina Embeddings client initialized successfully")
        return model
    except ValueError as e:
        print(f"✗ Error: {e}")
        raise

# Initialize the model
model = load_model()