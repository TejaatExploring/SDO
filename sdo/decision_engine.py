"""
Decision Engine Module
Determines actions based on confidence scores and semantic profiles
"""
import logging
from typing import Tuple, Optional
from enum import Enum
from pathlib import Path

from .semantic_profiler import SemanticProfile


logger = logging.getLogger(__name__)


class DecisionType(Enum):
    """Types of decisions that can be made"""
    AUTO_ORGANIZE = "auto_organize"
    USER_CONFIRMATION = "user_confirmation"
    NEEDS_REVIEW = "needs_review"
    IGNORE = "ignore"


class Decision:
    """Represents a decision about file organization"""
    
    def __init__(
        self,
        decision_type: DecisionType,
        target_path: Optional[Path],
        category: str,
        confidence: float,
        reasoning: str
    ):
        self.decision_type = decision_type
        self.target_path = target_path
        self.category = category
        self.confidence = confidence
        self.reasoning = reasoning
    
    def __repr__(self) -> str:
        return f"Decision({self.decision_type.value}, {self.category}, {self.confidence:.2f})"


class DecisionEngine:
    """Makes organization decisions based on semantic profiles"""
    
    def __init__(
        self,
        output_base_path: Path,
        confidence_threshold_auto: float = 0.85,
        confidence_threshold_review: float = 0.60
    ):
        """
        Initialize decision engine
        
        Args:
            output_base_path: Base directory for organized files
            confidence_threshold_auto: Minimum confidence for automatic organization
            confidence_threshold_review: Minimum confidence for user confirmation
        """
        self.output_base_path = Path(output_base_path)
        self.confidence_threshold_auto = confidence_threshold_auto
        self.confidence_threshold_review = confidence_threshold_review
        
        logger.info(
            f"Decision engine initialized (auto≥{confidence_threshold_auto}, "
            f"review≥{confidence_threshold_review})"
        )
    
    def make_decision(
        self,
        profile: SemanticProfile,
        original_filename: str
    ) -> Decision:
        """
        Make organization decision based on semantic profile
        
        Args:
            profile: Semantic profile of document
            original_filename: Original filename
            
        Returns:
            Decision object
        """
        confidence = profile.confidence_score
        
        # Determine decision type based on confidence
        if confidence >= self.confidence_threshold_auto:
            decision_type = DecisionType.AUTO_ORGANIZE
            target_folder = "auto_organized"
            reasoning = f"High confidence ({confidence:.2f}) - automatic organization"
            
        elif confidence >= self.confidence_threshold_review:
            decision_type = DecisionType.USER_CONFIRMATION
            target_folder = "auto_organized"  # Will move here after confirmation
            reasoning = f"Medium confidence ({confidence:.2f}) - user confirmation needed"
            
        else:
            decision_type = DecisionType.NEEDS_REVIEW
            target_folder = "low_confidence"
            reasoning = f"Low confidence ({confidence:.2f}) - needs manual review"
        
        # Build target path
        target_path = self._build_target_path(
            profile.suggested_category,
            original_filename,
            target_folder
        )
        
        decision = Decision(
            decision_type=decision_type,
            target_path=target_path,
            category=profile.suggested_category,
            confidence=confidence,
            reasoning=reasoning
        )
        
        logger.info(f"Decision: {decision}")
        return decision
    
    def _build_target_path(
        self,
        category: str,
        filename: str,
        base_folder: str
    ) -> Path:
        """
        Build target path for file organization
        
        Args:
            category: Category path (e.g., "Finance/Tax/2024")
            filename: Original filename
            base_folder: Base folder (auto_organized, needs_review, etc.)
            
        Returns:
            Full target path
        """
        # Start with base path and folder
        target_path = self.output_base_path / base_folder
        
        # Add category subdirectories
        if category and category != "Uncategorized":
            # Split category by / and create subdirectories
            category_parts = category.split('/')
            for part in category_parts:
                # Sanitize directory names
                safe_part = self._sanitize_path_component(part)
                if safe_part:
                    target_path = target_path / safe_part
        
        # Add filename
        target_path = target_path / filename
        
        return target_path
    
    def _sanitize_path_component(self, component: str) -> str:
        """
        Sanitize a path component (folder or filename)
        
        Args:
            component: Path component to sanitize
            
        Returns:
            Sanitized component
        """
        # Remove or replace invalid characters for Windows/Unix
        invalid_chars = '<>:"|?*'
        sanitized = component
        
        for char in invalid_chars:
            sanitized = sanitized.replace(char, '_')
        
        # Remove leading/trailing spaces and dots
        sanitized = sanitized.strip('. ')
        
        return sanitized
    
    def update_decision_for_similar_docs(
        self,
        decision: Decision,
        similar_docs: list
    ) -> Decision:
        """
        Adjust decision based on similar documents in memory
        
        Args:
            decision: Original decision
            similar_docs: List of similar documents from knowledge base
            
        Returns:
            Updated decision
        """
        if not similar_docs:
            return decision
        
        # Check if similar documents agree on category
        categories = {}
        for _, distance, metadata in similar_docs[:3]:  # Top 3 similar docs
            cat = metadata.semantic_profile.get('suggested_category', 'Unknown')
            categories[cat] = categories.get(cat, 0) + 1
        
        if categories:
            most_common_category = max(categories, key=categories.get)
            
            # If most similar docs agree and differ from our decision
            if (categories[most_common_category] >= 2 and 
                most_common_category != decision.category):
                
                logger.info(
                    f"Similar documents suggest category: {most_common_category} "
                    f"(vs {decision.category})"
                )
                
                # Boost confidence slightly
                new_confidence = min(1.0, decision.confidence + 0.1)
                
                # Update decision
                decision.confidence = new_confidence
                decision.category = most_common_category
                decision.target_path = self._build_target_path(
                    most_common_category,
                    decision.target_path.name,
                    "auto_organized" if new_confidence >= self.confidence_threshold_auto else "needs_review"
                )
                decision.reasoning += f" | Similar docs suggest: {most_common_category}"
        
        return decision
