"""
Configuration management for SDO
"""
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv


class Config:
    """Central configuration management"""
    
    def __init__(self, env_file: Optional[str] = None):
        """
        Initialize configuration
        
        Args:
            env_file: Path to .env file (optional)
        """
        if env_file and os.path.exists(env_file):
            load_dotenv(env_file)
        else:
            load_dotenv()  # Load from default .env location
        
        # Directories
        self.watch_directory = Path(os.getenv(
            'WATCH_DIRECTORY', 
            str(Path.home() / 'Downloads')
        ))
        self.output_base_directory = Path(os.getenv(
            'OUTPUT_BASE_DIRECTORY',
            str(Path.home() / 'Documents' / 'Organized')
        ))
        self.logs_directory = Path(os.getenv(
            'LOGS_DIRECTORY',
            'logs'
        ))
        self.vector_store_path = Path(os.getenv(
            'VECTOR_STORE_PATH',
            'vector_store'
        ))
        
        # LLM Configuration
        self.ollama_model = os.getenv('OLLAMA_MODEL', 'llama2')
        self.ollama_host = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
        
        # Embedding Configuration
        self.embedding_model = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
        
        # Processing Configuration
        self.max_text_length = int(os.getenv('MAX_TEXT_LENGTH', '1000'))
        self.confidence_threshold_auto = float(os.getenv('CONFIDENCE_THRESHOLD_AUTO', '0.85'))
        self.confidence_threshold_review = float(os.getenv('CONFIDENCE_THRESHOLD_REVIEW', '0.60'))
        
        # Performance
        self.check_interval_seconds = int(os.getenv('CHECK_INTERVAL_SECONDS', '5'))
        
        # Supported file types
        self.supported_extensions = ['.pdf', '.docx', '.txt']
        
        # Ensure directories exist
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories if they don't exist"""
        self.output_base_directory.mkdir(parents=True, exist_ok=True)
        self.logs_directory.mkdir(parents=True, exist_ok=True)
        self.vector_store_path.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories for organized files
        (self.output_base_directory / 'auto_organized').mkdir(exist_ok=True)
        (self.output_base_directory / 'needs_review').mkdir(exist_ok=True)
        (self.output_base_directory / 'low_confidence').mkdir(exist_ok=True)
    
    def is_supported_file(self, file_path: Path) -> bool:
        """
        Check if file type is supported
        
        Args:
            file_path: Path to file
            
        Returns:
            True if file type is supported
        """
        return file_path.suffix.lower() in self.supported_extensions
    
    def __repr__(self) -> str:
        return f"Config(watch={self.watch_directory}, model={self.ollama_model})"


# Global config instance
_config: Optional[Config] = None


def get_config(env_file: Optional[str] = None) -> Config:
    """
    Get or create global config instance
    
    Args:
        env_file: Path to .env file (optional)
        
    Returns:
        Config instance
    """
    global _config
    if _config is None:
        _config = Config(env_file)
    return _config
