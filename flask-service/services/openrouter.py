import os
import sys
import requests
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class OpenRouterService:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        # Initialize sentence-transformers for free local embeddings
        self.embedding_model = None
        self._model_loading = False
        # Load model in background thread to avoid blocking Flask startup
        import threading
        threading.Thread(target=self._init_embedding_model, daemon=True).start()
    
    def _init_embedding_model(self):
        """Initialize the local embedding model."""
        if self._model_loading:
            return
        self._model_loading = True
        try:
            logger.info("Attempting to import sentence_transformers...")
            from sentence_transformers import SentenceTransformer
            # Using a lightweight, free model that works well for similarity search
            # all-MiniLM-L6-v2 is fast, small, and produces 384-dimensional embeddings
            # For 1536 dimensions (to match OpenAI), use all-mpnet-base-v2 or similar
            logger.info("Loading embedding model 'all-MiniLM-L6-v2' (this may take a minute on first run)...")
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Embedding model loaded successfully!")
            logger.info(f"Model device: {self.embedding_model.device}")
            logger.info(f"Model max sequence length: {self.embedding_model.max_seq_length}")
        except ImportError as e:
            logger.error(f"sentence-transformers not installed: {str(e)}")
            logger.error("Install with: pip install sentence-transformers")
            self.embedding_model = None
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            logger.error(f"Error loading embedding model: {str(e)}\n{error_trace}")
            self.embedding_model = None
        finally:
            self._model_loading = False
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding using local sentence-transformers model (free).
        Returns a 384-dimensional vector (all-MiniLM-L6-v2) or 1536-dim if using all-mpnet-base-v2.
        """
        # If model is still loading, wait a bit
        if self._model_loading:
            import time
            logger.info("Waiting for embedding model to finish loading...")
            max_wait = 300  # 5 minutes max wait
            waited = 0
            while self._model_loading and waited < max_wait:
                time.sleep(1)
                waited += 1
            if self._model_loading:
                logger.error("Embedding model loading timed out.")
                return None
        
        if self.embedding_model is None:
            logger.error("Embedding model not available. Model failed to load during initialization.")
            logger.error("Check earlier logs for model loading errors.")
            return None
        
        try:
            logger.debug(f"Encoding text of length {len(text)} characters")
            # Generate embedding
            embedding = self.embedding_model.encode(text, convert_to_numpy=True)
            logger.debug(f"Generated embedding vector of shape {embedding.shape}")
            # Convert to list and normalize to match OpenAI's format expectations
            embedding_list = embedding.tolist()
            logger.debug(f"Converted to list, length: {len(embedding_list)}")
            return embedding_list
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            logger.error(f"Error generating embedding: {str(e)}\n{error_trace}")
            return None
    
    def generate_completion(self, prompt: str, model: str = "minimax/minimax-m2:free") -> Optional[str]:
        """
        Generate text completion using OpenRouter API.
        Uses a free model by default (llama-3.2-3b-instruct:free).
        Other free options: "google/gemma-2-2b-it:free", "microsoft/phi-3-mini-128k-instruct:free"
        """
        if not self.api_key or self.api_key == "dummy":
            logger.warning("OpenRouter API key not set. Cannot generate LLM completion.")
            return None
        
        try:
            url = f"{self.base_url}/chat/completions"
            payload = {
                "model": model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 500
            }
            
            response = requests.post(url, json=payload, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            if "choices" in data and len(data["choices"]) > 0:
                return data["choices"][0]["message"]["content"].strip()
            
            return None
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            logger.error(f"Error generating completion: {str(e)}\n{error_trace}")
            return None

