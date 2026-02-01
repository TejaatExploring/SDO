"""
User Feedback Handler Module
Captures and learns from user corrections to improve future decisions
"""
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List


logger = logging.getLogger(__name__)


class FeedbackEntry:
    """Represents user feedback on a classification"""
    
    def __init__(
        self,
        original_file: str,
        original_category: str,
        corrected_category: str,
        original_confidence: float,
        feedback_type: str,
        timestamp: datetime
    ):
        self.original_file = original_file
        self.original_category = original_category
        self.corrected_category = corrected_category
        self.original_confidence = original_confidence
        self.feedback_type = feedback_type  # 'move_back', 'manual_move', 'explicit'
        self.timestamp = timestamp
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'original_file': self.original_file,
            'original_category': self.original_category,
            'corrected_category': self.corrected_category,
            'original_confidence': self.original_confidence,
            'feedback_type': self.feedback_type,
            'timestamp': self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'FeedbackEntry':
        """Create from dictionary"""
        return cls(
            original_file=data['original_file'],
            original_category=data['original_category'],
            corrected_category=data['corrected_category'],
            original_confidence=data['original_confidence'],
            feedback_type=data['feedback_type'],
            timestamp=datetime.fromisoformat(data['timestamp'])
        )


class FeedbackHandler:
    """Handles user feedback and adjusts system behavior"""
    
    def __init__(self, feedback_file: Path):
        """
        Initialize feedback handler
        
        Args:
            feedback_file: Path to feedback storage file
        """
        self.feedback_file = Path(feedback_file)
        self.feedback_file.parent.mkdir(parents=True, exist_ok=True)
        
        self.feedback_history: List[FeedbackEntry] = []
        self.category_corrections: Dict[str, str] = {}  # original -> preferred
        self.confidence_adjustments: Dict[str, float] = {}  # category -> adjustment
        
        self._load_feedback()
        logger.info(f"Feedback handler initialized with {len(self.feedback_history)} entries")
    
    def _load_feedback(self):
        """Load feedback history from file"""
        if not self.feedback_file.exists():
            return
        
        try:
            with open(self.feedback_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                for entry_dict in data.get('feedback', []):
                    entry = FeedbackEntry.from_dict(entry_dict)
                    self.feedback_history.append(entry)
                
                self.category_corrections = data.get('category_corrections', {})
                self.confidence_adjustments = data.get('confidence_adjustments', {})
                
                logger.info(f"Loaded {len(self.feedback_history)} feedback entries")
                
        except Exception as e:
            logger.error(f"Error loading feedback: {e}")
    
    def _save_feedback(self):
        """Save feedback history to file"""
        try:
            data = {
                'feedback': [e.to_dict() for e in self.feedback_history],
                'category_corrections': self.category_corrections,
                'confidence_adjustments': self.confidence_adjustments
            }
            
            with open(self.feedback_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
            logger.debug("Saved feedback history")
            
        except Exception as e:
            logger.error(f"Error saving feedback: {e}")
    
    def record_correction(
        self,
        original_file: str,
        original_category: str,
        corrected_category: str,
        original_confidence: float,
        feedback_type: str = 'manual_move'
    ):
        """
        Record a user correction
        
        Args:
            original_file: Original filename
            original_category: System's original categorization
            corrected_category: User's corrected categorization
            original_confidence: Original confidence score
            feedback_type: Type of feedback ('move_back', 'manual_move', 'explicit')
        """
        entry = FeedbackEntry(
            original_file=original_file,
            original_category=original_category,
            corrected_category=corrected_category,
            original_confidence=original_confidence,
            feedback_type=feedback_type,
            timestamp=datetime.now()
        )
        
        self.feedback_history.append(entry)
        
        # Update correction patterns
        self._update_patterns(entry)
        
        # Save to disk
        self._save_feedback()
        
        logger.info(f"Recorded feedback: {original_category} -> {corrected_category}")
    
    def _update_patterns(self, entry: FeedbackEntry):
        """Update learned patterns based on feedback"""
        # Track category corrections
        if entry.original_category != entry.corrected_category:
            # Count occurrences of this correction
            correction_key = f"{entry.original_category}→{entry.corrected_category}"
            
            # If this correction appears multiple times, store it
            similar_corrections = [
                e for e in self.feedback_history
                if e.original_category == entry.original_category
                and e.corrected_category == entry.corrected_category
            ]
            
            if len(similar_corrections) >= 2:
                self.category_corrections[entry.original_category] = entry.corrected_category
                logger.info(f"Learned correction: {entry.original_category} -> {entry.corrected_category}")
        
        # Adjust confidence for categories with frequent corrections
        category_corrections = [
            e for e in self.feedback_history
            if e.original_category == entry.original_category
        ]
        
        if len(category_corrections) >= 3:
            # Lower confidence for this category
            avg_confidence = sum(e.original_confidence for e in category_corrections) / len(category_corrections)
            adjustment = -0.1  # Reduce confidence by 10%
            self.confidence_adjustments[entry.original_category] = adjustment
            logger.info(f"Adjusted confidence for {entry.original_category}: {adjustment}")
    
    def apply_learned_corrections(self, category: str, confidence: float) -> tuple:
        """
        Apply learned corrections to a proposed categorization
        
        Args:
            category: Proposed category
            confidence: Proposed confidence score
            
        Returns:
            (adjusted_category, adjusted_confidence)
        """
        adjusted_category = category
        adjusted_confidence = confidence
        
        # Apply category correction if learned
        if category in self.category_corrections:
            adjusted_category = self.category_corrections[category]
            logger.info(f"Applied learned correction: {category} -> {adjusted_category}")
        
        # Apply confidence adjustment if learned
        if category in self.confidence_adjustments:
            adjustment = self.confidence_adjustments[category]
            adjusted_confidence = max(0.0, min(1.0, confidence + adjustment))
            logger.info(f"Applied confidence adjustment: {confidence:.2f} -> {adjusted_confidence:.2f}")
        
        return adjusted_category, adjusted_confidence
    
    def get_feedback_summary(self) -> str:
        """
        Get summary of feedback history
        
        Returns:
            Human-readable summary
        """
        if not self.feedback_history:
            return "No feedback recorded yet."
        
        lines = [
            "FEEDBACK SUMMARY",
            "=" * 60,
            f"Total corrections: {len(self.feedback_history)}",
            ""
        ]
        
        # Count by feedback type
        type_counts = {}
        for entry in self.feedback_history:
            type_counts[entry.feedback_type] = type_counts.get(entry.feedback_type, 0) + 1
        
        lines.append("By type:")
        for ftype, count in sorted(type_counts.items()):
            lines.append(f"  {ftype}: {count}")
        
        lines.append("")
        
        # Learned corrections
        if self.category_corrections:
            lines.append("Learned category corrections:")
            for orig, corrected in self.category_corrections.items():
                lines.append(f"  {orig} → {corrected}")
        else:
            lines.append("No category corrections learned yet.")
        
        lines.append("")
        
        # Confidence adjustments
        if self.confidence_adjustments:
            lines.append("Confidence adjustments:")
            for category, adjustment in self.confidence_adjustments.items():
                lines.append(f"  {category}: {adjustment:+.2f}")
        else:
            lines.append("No confidence adjustments yet.")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    def get_recent_corrections(self, count: int = 10) -> List[FeedbackEntry]:
        """
        Get recent feedback entries
        
        Args:
            count: Number of recent entries
            
        Returns:
            List of recent FeedbackEntry objects
        """
        return self.feedback_history[-count:]
