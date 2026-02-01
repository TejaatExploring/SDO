"""
Explainability Logger Module
Generates human-readable explanations for all system actions
"""
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

from .semantic_profiler import SemanticProfile
from .decision_engine import Decision, DecisionType
from .action_executor import ActionResult


logger = logging.getLogger(__name__)


class ExplainabilityLogger:
    """Logs human-readable explanations for system actions"""
    
    def __init__(self, log_directory: Path):
        """
        Initialize explainability logger
        
        Args:
            log_directory: Directory for log files
        """
        self.log_directory = Path(log_directory)
        self.log_directory.mkdir(parents=True, exist_ok=True)
        
        # Create log files
        self.human_log_path = self.log_directory / "decisions.log"
        self.json_log_path = self.log_directory / "decisions.json"
        
        logger.info(f"Explainability logger initialized at {log_directory}")
    
    def log_processing(
        self,
        filename: str,
        file_path: Path,
        text_preview: str,
        profile: Optional[SemanticProfile],
        decision: Optional[Decision],
        action_result: Optional[ActionResult],
        error: Optional[str] = None
    ):
        """
        Log complete processing pipeline for a file
        
        Args:
            filename: Original filename
            file_path: Full file path
            text_preview: Preview of extracted text
            profile: Semantic profile (if generated)
            decision: Organization decision (if made)
            action_result: Result of action (if executed)
            error: Error message (if any)
        """
        timestamp = datetime.now()
        
        # Build human-readable log entry
        human_entry = self._build_human_log(
            timestamp, filename, file_path, text_preview,
            profile, decision, action_result, error
        )
        
        # Build structured JSON log entry
        json_entry = self._build_json_log(
            timestamp, filename, file_path, text_preview,
            profile, decision, action_result, error
        )
        
        # Write to files
        self._write_human_log(human_entry)
        self._write_json_log(json_entry)
    
    def _build_human_log(
        self,
        timestamp: datetime,
        filename: str,
        file_path: Path,
        text_preview: str,
        profile: Optional[SemanticProfile],
        decision: Optional[Decision],
        action_result: Optional[ActionResult],
        error: Optional[str]
    ) -> str:
        """Build human-readable log entry"""
        lines = [
            "=" * 80,
            f"TIMESTAMP: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"FILE: {filename}",
            f"PATH: {file_path}",
            ""
        ]
        
        # Text preview
        if text_preview:
            lines.append("TEXT PREVIEW:")
            lines.append(f"  {text_preview[:200]}...")
            lines.append("")
        
        # Profile information
        if profile:
            lines.append("SEMANTIC ANALYSIS:")
            lines.append(f"  Document Type: {profile.document_type}")
            lines.append(f"  Entities: {', '.join(profile.entities) if profile.entities else 'None'}")
            lines.append(f"  Time Reference: {profile.time_reference or 'None'}")
            lines.append(f"  Importance: {profile.importance_level}")
            lines.append(f"  Recurrence: {profile.recurrence_pattern or 'None'}")
            lines.append(f"  Confidence: {profile.confidence_score:.2f}")
            lines.append(f"  Suggested Category: {profile.suggested_category}")
            lines.append(f"  Reasoning: {profile.reasoning}")
            lines.append("")
        
        # Decision information
        if decision:
            lines.append("DECISION:")
            lines.append(f"  Type: {decision.decision_type.value}")
            lines.append(f"  Category: {decision.category}")
            lines.append(f"  Confidence: {decision.confidence:.2f}")
            lines.append(f"  Target Path: {decision.target_path}")
            lines.append(f"  Reasoning: {decision.reasoning}")
            lines.append("")
        
        # Action result
        if action_result:
            lines.append("ACTION:")
            status = "SUCCESS" if action_result.success else "FAILED"
            lines.append(f"  Status: {status}")
            lines.append(f"  Message: {action_result.message}")
            if action_result.destination_path:
                lines.append(f"  Destination: {action_result.destination_path}")
            if action_result.error:
                lines.append(f"  Error: {action_result.error}")
            lines.append("")
        
        # Error
        if error:
            lines.append("ERROR:")
            lines.append(f"  {error}")
            lines.append("")
        
        lines.append("=" * 80)
        lines.append("")
        
        return "\n".join(lines)
    
    def _build_json_log(
        self,
        timestamp: datetime,
        filename: str,
        file_path: Path,
        text_preview: str,
        profile: Optional[SemanticProfile],
        decision: Optional[Decision],
        action_result: Optional[ActionResult],
        error: Optional[str]
    ) -> Dict[str, Any]:
        """Build structured JSON log entry"""
        entry = {
            'timestamp': timestamp.isoformat(),
            'filename': filename,
            'file_path': str(file_path),
            'text_preview': text_preview[:200] if text_preview else None
        }
        
        if profile:
            entry['semantic_profile'] = profile.to_dict()
        
        if decision:
            entry['decision'] = {
                'type': decision.decision_type.value,
                'category': decision.category,
                'confidence': decision.confidence,
                'target_path': str(decision.target_path),
                'reasoning': decision.reasoning
            }
        
        if action_result:
            entry['action'] = {
                'success': action_result.success,
                'message': action_result.message,
                'destination_path': str(action_result.destination_path) if action_result.destination_path else None,
                'error': action_result.error
            }
        
        if error:
            entry['error'] = error
        
        return entry
    
    def _write_human_log(self, entry: str):
        """Write human-readable log entry"""
        try:
            with open(self.human_log_path, 'a', encoding='utf-8') as f:
                f.write(entry)
        except Exception as e:
            logger.error(f"Error writing human log: {e}")
    
    def _write_json_log(self, entry: Dict[str, Any]):
        """Write JSON log entry"""
        try:
            with open(self.json_log_path, 'a', encoding='utf-8') as f:
                json.dump(entry, f, ensure_ascii=False)
                f.write('\n')
        except Exception as e:
            logger.error(f"Error writing JSON log: {e}")
    
    def get_recent_logs(self, count: int = 10) -> list:
        """
        Get recent log entries
        
        Args:
            count: Number of recent entries to return
            
        Returns:
            List of log entries (as dicts)
        """
        try:
            if not self.json_log_path.exists():
                return []
            
            entries = []
            with open(self.json_log_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        entries.append(json.loads(line))
            
            # Return most recent entries
            return entries[-count:]
            
        except Exception as e:
            logger.error(f"Error reading logs: {e}")
            return []
    
    def generate_summary_report(self) -> str:
        """
        Generate summary report of all processing
        
        Returns:
            Human-readable summary report
        """
        try:
            entries = self.get_recent_logs(count=1000)  # Get all recent
            
            if not entries:
                return "No processing history available."
            
            # Calculate statistics
            total = len(entries)
            successful = sum(1 for e in entries if e.get('action', {}).get('success', False))
            failed = sum(1 for e in entries if e.get('action', {}).get('success') == False)
            
            # Count by decision type
            decision_counts = {}
            for e in entries:
                dtype = e.get('decision', {}).get('type', 'unknown')
                decision_counts[dtype] = decision_counts.get(dtype, 0) + 1
            
            # Count by category
            category_counts = {}
            for e in entries:
                cat = e.get('decision', {}).get('category', 'Unknown')
                category_counts[cat] = category_counts.get(cat, 0) + 1
            
            # Build report
            lines = [
                "=" * 80,
                "SDO PROCESSING SUMMARY",
                "=" * 80,
                f"Total files processed: {total}",
                f"Successful actions: {successful}",
                f"Failed actions: {failed}",
                "",
                "DECISIONS BY TYPE:",
            ]
            
            for dtype, count in sorted(decision_counts.items()):
                lines.append(f"  {dtype}: {count}")
            
            lines.append("")
            lines.append("TOP CATEGORIES:")
            
            for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
                lines.append(f"  {cat}: {count}")
            
            lines.append("=" * 80)
            
            return "\n".join(lines)
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return f"Error generating summary: {e}"
