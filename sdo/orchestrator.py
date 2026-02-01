"""
Main Orchestrator for Semantic Desktop Organizer (SDO)
Coordinates all modules and manages the file processing pipeline
"""
import logging
from pathlib import Path
from typing import Optional

from .config import Config, get_config
from .content_reader import ContentReader
from .semantic_profiler import SemanticProfiler
from .embedding_generator import EmbeddingGenerator
from .knowledge_memory import KnowledgeMemory
from .decision_engine import DecisionEngine, DecisionType
from .action_executor import ActionExecutor
from .explainability_logger import ExplainabilityLogger
from .feedback_handler import FeedbackHandler
from .file_watcher import FileWatcher


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SDOOrchestrator:
    """Main orchestrator for the SDO system"""
    
    def __init__(self, config: Optional[Config] = None, dry_run: bool = False):
        """
        Initialize SDO orchestrator
        
        Args:
            config: Configuration object (uses default if None)
            dry_run: If True, simulate actions without executing them
        """
        # Load configuration
        self.config = config or get_config()
        self.dry_run = dry_run
        
        logger.info("=" * 80)
        logger.info("Initializing Semantic Desktop Organizer (SDO)")
        logger.info("=" * 80)
        
        # Initialize modules
        try:
            self._initialize_modules()
            logger.info("All modules initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize modules: {e}")
            raise
    
    def _initialize_modules(self):
        """Initialize all SDO modules"""
        # Content Reader
        logger.info("Initializing Content Reader...")
        self.content_reader = ContentReader(
            max_length=self.config.max_text_length
        )
        
        # Semantic Profiler (LLM)
        logger.info("Initializing Semantic Profiler...")
        self.semantic_profiler = SemanticProfiler(
            model_name=self.config.ollama_model,
            host=self.config.ollama_host
        )
        
        # Embedding Generator
        logger.info("Initializing Embedding Generator...")
        self.embedding_generator = EmbeddingGenerator(
            model_name=self.config.embedding_model
        )
        
        # Knowledge Memory (Vector Store)
        logger.info("Initializing Knowledge Memory...")
        self.knowledge_memory = KnowledgeMemory(
            store_path=self.config.vector_store_path,
            dimension=self.embedding_generator.get_embedding_dimension()
        )
        
        # Decision Engine
        logger.info("Initializing Decision Engine...")
        self.decision_engine = DecisionEngine(
            output_base_path=self.config.output_base_directory,
            confidence_threshold_auto=self.config.confidence_threshold_auto,
            confidence_threshold_review=self.config.confidence_threshold_review
        )
        
        # Action Executor
        logger.info("Initializing Action Executor...")
        self.action_executor = ActionExecutor(dry_run=self.dry_run)
        
        # Explainability Logger
        logger.info("Initializing Explainability Logger...")
        self.explainability_logger = ExplainabilityLogger(
            log_directory=self.config.logs_directory
        )
        
        # Feedback Handler
        logger.info("Initializing Feedback Handler...")
        self.feedback_handler = FeedbackHandler(
            feedback_file=self.config.logs_directory / "feedback.json"
        )
        
        # File Watcher (will be started separately)
        self.file_watcher = None
    
    def process_file(self, file_path: Path) -> bool:
        """
        Process a single file through the complete pipeline
        
        Args:
            file_path: Path to file to process
            
        Returns:
            True if processing succeeded, False otherwise
        """
        logger.info(f"Processing file: {file_path.name}")
        
        error = None
        text = None
        profile = None
        decision = None
        action_result = None
        
        try:
            # Step 1: Read file content
            logger.debug("Step 1: Reading file content...")
            text = self.content_reader.read_file(file_path)
            
            if not text:
                error = "Failed to extract text from file"
                logger.warning(error)
                self._log_processing(file_path, text, profile, decision, action_result, error)
                return False
            
            logger.debug(f"Extracted {len(text)} characters")
            
            # Step 2: Generate semantic profile
            logger.debug("Step 2: Generating semantic profile...")
            profile = self.semantic_profiler.analyze(text, file_path.name)
            
            if not profile:
                error = "Failed to generate semantic profile"
                logger.warning(error)
                self._log_processing(file_path, text, profile, decision, action_result, error)
                return False
            
            # Step 3: Generate embedding
            logger.debug("Step 3: Generating embedding...")
            embedding = self.embedding_generator.generate_embedding(text)
            
            if embedding is None:
                logger.warning("Failed to generate embedding, continuing anyway")
            
            # Step 4: Search for similar documents
            logger.debug("Step 4: Searching for similar documents...")
            similar_docs = []
            if embedding is not None:
                similar_docs = self.knowledge_memory.search_similar(embedding, top_k=5)
                if similar_docs:
                    logger.info(f"Found {len(similar_docs)} similar documents")
            
            # Step 5: Apply learned feedback corrections
            logger.debug("Step 5: Applying learned corrections...")
            adjusted_category, adjusted_confidence = self.feedback_handler.apply_learned_corrections(
                profile.suggested_category,
                profile.confidence_score
            )
            profile.suggested_category = adjusted_category
            profile.confidence_score = adjusted_confidence
            
            # Step 6: Make decision
            logger.debug("Step 6: Making organization decision...")
            decision = self.decision_engine.make_decision(profile, file_path.name)
            
            # Adjust decision based on similar documents
            if similar_docs:
                decision = self.decision_engine.update_decision_for_similar_docs(
                    decision, similar_docs
                )
            
            # Step 7: Execute action (if auto-organize)
            if decision.decision_type == DecisionType.AUTO_ORGANIZE:
                logger.debug("Step 7: Executing auto-organize action...")
                action_result = self.action_executor.move_file(
                    file_path,
                    decision.target_path
                )
                
                if action_result.success:
                    logger.info(f"Successfully organized: {file_path.name} -> {decision.category}")
                else:
                    logger.error(f"Failed to organize file: {action_result.error}")
            
            elif decision.decision_type == DecisionType.USER_CONFIRMATION:
                logger.info(f"File needs user confirmation: {file_path.name}")
                # In a real implementation, this would trigger UI notification
            
            else:  # NEEDS_REVIEW
                logger.info(f"File needs review: {file_path.name}")
            
            # Step 8: Store in knowledge memory
            if embedding is not None:
                logger.debug("Step 8: Storing in knowledge memory...")
                self.knowledge_memory.add_document(
                    embedding=embedding,
                    file_path=str(file_path),
                    filename=file_path.name,
                    text_preview=text[:500],
                    semantic_profile=profile.to_dict()
                )
            
            # Step 9: Log everything
            self._log_processing(file_path, text, profile, decision, action_result, error)
            
            return True
            
        except Exception as e:
            error = f"Unexpected error: {str(e)}"
            logger.error(error, exc_info=True)
            self._log_processing(file_path, text, profile, decision, action_result, error)
            return False
    
    def _log_processing(self, file_path, text, profile, decision, action_result, error):
        """Log processing to explainability logger"""
        try:
            self.explainability_logger.log_processing(
                filename=file_path.name,
                file_path=file_path,
                text_preview=text[:200] if text else None,
                profile=profile,
                decision=decision,
                action_result=action_result,
                error=error
            )
        except Exception as e:
            logger.error(f"Error logging processing: {e}")
    
    def start_watching(self, process_existing: bool = False):
        """
        Start watching the configured directory
        
        Args:
            process_existing: If True, process existing files before watching
        """
        logger.info("=" * 80)
        logger.info("Starting SDO File Watcher")
        logger.info(f"Watch Directory: {self.config.watch_directory}")
        logger.info(f"Output Directory: {self.config.output_base_directory}")
        logger.info("=" * 80)
        
        # Create file watcher
        self.file_watcher = FileWatcher(
            watch_directory=self.config.watch_directory,
            callback=self.process_file,
            supported_extensions=set(self.config.supported_extensions),
            debounce_seconds=2.0,
            check_interval=self.config.check_interval_seconds
        )
        
        # Process existing files if requested
        if process_existing:
            logger.info("Processing existing files...")
            self.file_watcher.process_existing_files()
        
        # Start watching
        logger.info("Starting file monitoring... (Press Ctrl+C to stop)")
        try:
            self.file_watcher.start()
        except KeyboardInterrupt:
            logger.info("Received stop signal")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the orchestrator"""
        logger.info("Stopping SDO...")
        
        if self.file_watcher:
            self.file_watcher.stop()
        
        logger.info("SDO stopped")
    
    def get_stats(self) -> dict:
        """
        Get system statistics
        
        Returns:
            Dictionary with statistics
        """
        stats = {
            'knowledge_base': self.knowledge_memory.get_stats(),
            'feedback': {
                'total_corrections': len(self.feedback_handler.feedback_history),
                'learned_corrections': len(self.feedback_handler.category_corrections),
                'confidence_adjustments': len(self.feedback_handler.confidence_adjustments)
            }
        }
        
        return stats
    
    def generate_report(self) -> str:
        """
        Generate comprehensive system report
        
        Returns:
            Human-readable report
        """
        lines = [
            "=" * 80,
            "SEMANTIC DESKTOP ORGANIZER - SYSTEM REPORT",
            "=" * 80,
            "",
            "CONFIGURATION:",
            f"  Watch Directory: {self.config.watch_directory}",
            f"  Output Directory: {self.config.output_base_directory}",
            f"  LLM Model: {self.config.ollama_model}",
            f"  Embedding Model: {self.config.embedding_model}",
            f"  Auto-organize threshold: {self.config.confidence_threshold_auto}",
            f"  Review threshold: {self.config.confidence_threshold_review}",
            "",
        ]
        
        # Knowledge base stats
        kb_stats = self.knowledge_memory.get_stats()
        lines.append("KNOWLEDGE BASE:")
        lines.append(f"  Total documents: {kb_stats['total_documents']}")
        lines.append(f"  Embedding dimension: {kb_stats['index_dimension']}")
        
        if kb_stats['categories']:
            lines.append("  Categories:")
            for cat, count in sorted(kb_stats['categories'].items(), key=lambda x: x[1], reverse=True)[:10]:
                lines.append(f"    {cat}: {count}")
        
        lines.append("")
        
        # Feedback summary
        lines.append(self.feedback_handler.get_feedback_summary())
        lines.append("")
        
        # Processing summary
        lines.append(self.explainability_logger.generate_summary_report())
        
        return "\n".join(lines)
