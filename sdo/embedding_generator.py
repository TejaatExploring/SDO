"""
Embedding Generator Module
Generates vector embeddings for document content using local models
"""
import logging
from typing import Optional, List
import numpy as np
import warnings

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

# Suppress verbose library logging
logging.getLogger('sentence_transformers').setLevel(logging.WARNING)
logging.getLogger('transformers').setLevel(logging.ERROR)
logging.getLogger('huggingface_hub').setLevel(logging.ERROR)
logging.getLogger('httpx').setLevel(logging.ERROR)

# Suppress warnings from model loading
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', message='.*position_ids.*')

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Generates vector embeddings using local models"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedding generator
        
        Args:
            model_name: Name of the sentence-transformers model
        """
        if SentenceTransformer is None:
            logger.error("sentence-transformers not installed")
            raise ImportError("sentence-transformers package is required")
        
        self.model_name = model_name
        
        try:
            logger.info(f"Loading embedding model: {model_name}")
            self.model = SentenceTransformer(model_name, device='cpu')
            self.model.to('cpu')  # Ensure CPU usage for 8GB RAM systems
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading embedding model: {e}")
            raise
    
    def generate_embedding(self, text: str) -> Optional[np.ndarray]:
        """
        Generate embedding for text
        
        Args:
            text: Text to embed
            
        Returns:
            Numpy array of embeddings or None if failed
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for embedding")
            return None
        
        try:
            # Generate embedding (show_progress_bar=False to suppress output)
            embedding = self.model.encode(text, convert_to_numpy=True, show_progress_bar=False)
            
            # Normalize for cosine similarity
            embedding = embedding / np.linalg.norm(embedding)
            
            logger.debug(f"Generated embedding of shape {embedding.shape}")
            return embedding
            
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None
    
    def generate_batch_embeddings(self, texts: List[str]) -> Optional[np.ndarray]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            Numpy array of embeddings or None if failed
        """
        if not texts:
            logger.warning("Empty text list provided")
            return None
        
        try:
            # Filter out empty texts
            valid_texts = [t for t in texts if t and t.strip()]
            
            if not valid_texts:
                logger.warning("No valid texts after filtering")
                return None
            
            # Generate embeddings (show_progress_bar=False to suppress output)
            embeddings = self.model.encode(valid_texts, convert_to_numpy=True, show_progress_bar=False)
            
            # Normalize for cosine similarity
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            embeddings = embeddings / norms
            
            logger.debug(f"Generated {len(embeddings)} embeddings")
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            return None
    
    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings produced by this model
        
        Returns:
            Embedding dimension
        """
        return self.model.get_sentence_embedding_dimension()
