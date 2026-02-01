"""
Knowledge Memory Module
Stores and retrieves document embeddings using FAISS vector database
"""
import json
import logging
import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

import numpy as np

try:
    import faiss
except ImportError:
    faiss = None


logger = logging.getLogger(__name__)


class DocumentMetadata:
    """Metadata for a stored document"""
    
    def __init__(
        self,
        file_path: str,
        filename: str,
        text_preview: str,
        semantic_profile: Dict[str, Any],
        timestamp: datetime
    ):
        self.file_path = file_path
        self.filename = filename
        self.text_preview = text_preview
        self.semantic_profile = semantic_profile
        self.timestamp = timestamp
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'file_path': self.file_path,
            'filename': self.filename,
            'text_preview': self.text_preview,
            'semantic_profile': self.semantic_profile,
            'timestamp': self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DocumentMetadata':
        """Create from dictionary"""
        return cls(
            file_path=data['file_path'],
            filename=data['filename'],
            text_preview=data['text_preview'],
            semantic_profile=data['semantic_profile'],
            timestamp=datetime.fromisoformat(data['timestamp'])
        )


class KnowledgeMemory:
    """Vector database for document embeddings and metadata"""
    
    def __init__(self, store_path: Path, dimension: int = 384):
        """
        Initialize knowledge memory
        
        Args:
            store_path: Path to store vector database
            dimension: Embedding dimension
        """
        if faiss is None:
            logger.error("faiss not installed")
            raise ImportError("faiss-cpu package is required")
        
        self.store_path = Path(store_path)
        self.dimension = dimension
        
        self.index_path = self.store_path / "index.faiss"
        self.metadata_path = self.store_path / "metadata.pkl"
        
        # Create index
        self.index = None
        self.metadata: List[DocumentMetadata] = []
        
        # Load or create index
        self._load_or_create_index()
    
    def _load_or_create_index(self):
        """Load existing index or create new one"""
        if self.index_path.exists() and self.metadata_path.exists():
            try:
                self.index = faiss.read_index(str(self.index_path))
                
                with open(self.metadata_path, 'rb') as f:
                    metadata_dicts = pickle.load(f)
                    self.metadata = [DocumentMetadata.from_dict(d) for d in metadata_dicts]
                
                logger.info(f"Loaded existing index with {len(self.metadata)} documents")
            except Exception as e:
                logger.error(f"Error loading index: {e}")
                self._create_new_index()
        else:
            self._create_new_index()
    
    def _create_new_index(self):
        """Create new FAISS index"""
        # Use L2 distance (we'll normalize vectors for cosine similarity)
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
        logger.info(f"Created new FAISS index with dimension {self.dimension}")
    
    def add_document(
        self,
        embedding: np.ndarray,
        file_path: str,
        filename: str,
        text_preview: str,
        semantic_profile: Dict[str, Any]
    ) -> int:
        """
        Add document to memory
        
        Args:
            embedding: Document embedding vector
            file_path: Full path to file
            filename: Original filename
            text_preview: Preview of document text
            semantic_profile: Semantic profile dictionary
            
        Returns:
            Document ID (index in database)
        """
        try:
            # Ensure embedding is 2D array
            if embedding.ndim == 1:
                embedding = embedding.reshape(1, -1)
            
            # Add to FAISS index
            self.index.add(embedding.astype(np.float32))
            
            # Add metadata
            metadata = DocumentMetadata(
                file_path=file_path,
                filename=filename,
                text_preview=text_preview[:500],  # Limit preview length
                semantic_profile=semantic_profile,
                timestamp=datetime.now()
            )
            self.metadata.append(metadata)
            
            doc_id = len(self.metadata) - 1
            logger.info(f"Added document {filename} with ID {doc_id}")
            
            # Save index
            self._save_index()
            
            return doc_id
            
        except Exception as e:
            logger.error(f"Error adding document: {e}")
            return -1
    
    def search_similar(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5
    ) -> List[Tuple[int, float, DocumentMetadata]]:
        """
        Search for similar documents
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            
        Returns:
            List of (doc_id, distance, metadata) tuples
        """
        try:
            if len(self.metadata) == 0:
                logger.info("No documents in memory")
                return []
            
            # Ensure embedding is 2D array
            if query_embedding.ndim == 1:
                query_embedding = query_embedding.reshape(1, -1)
            
            # Search
            distances, indices = self.index.search(
                query_embedding.astype(np.float32),
                min(top_k, len(self.metadata))
            )
            
            # Build results
            results = []
            for dist, idx in zip(distances[0], indices[0]):
                if idx < len(self.metadata):
                    results.append((int(idx), float(dist), self.metadata[idx]))
            
            logger.debug(f"Found {len(results)} similar documents")
            return results
            
        except Exception as e:
            logger.error(f"Error searching: {e}")
            return []
    
    def get_document_by_path(self, file_path: str) -> Optional[Tuple[int, DocumentMetadata]]:
        """
        Find document by file path
        
        Args:
            file_path: Path to search for
            
        Returns:
            (doc_id, metadata) or None
        """
        for idx, metadata in enumerate(self.metadata):
            if metadata.file_path == file_path:
                return (idx, metadata)
        return None
    
    def get_all_documents(self) -> List[Tuple[int, DocumentMetadata]]:
        """
        Get all documents in memory
        
        Returns:
            List of (doc_id, metadata) tuples
        """
        return [(idx, meta) for idx, meta in enumerate(self.metadata)]
    
    def _save_index(self):
        """Save index and metadata to disk"""
        try:
            # Create directory if needed
            self.store_path.mkdir(parents=True, exist_ok=True)
            
            # Save FAISS index
            faiss.write_index(self.index, str(self.index_path))
            
            # Save metadata
            metadata_dicts = [m.to_dict() for m in self.metadata]
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(metadata_dicts, f)
            
            logger.debug("Saved index and metadata")
            
        except Exception as e:
            logger.error(f"Error saving index: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the knowledge base
        
        Returns:
            Dictionary with statistics
        """
        return {
            'total_documents': len(self.metadata),
            'index_dimension': self.dimension,
            'categories': self._get_category_counts()
        }
    
    def _get_category_counts(self) -> Dict[str, int]:
        """Count documents by category"""
        counts = {}
        for metadata in self.metadata:
            category = metadata.semantic_profile.get('suggested_category', 'Unknown')
            counts[category] = counts.get(category, 0) + 1
        return counts
