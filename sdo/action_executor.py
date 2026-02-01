"""
Action Executor Module
Safely executes file operations (move, rename) with conflict handling
"""
import logging
import shutil
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime


logger = logging.getLogger(__name__)


class ActionResult:
    """Result of an action execution"""
    
    def __init__(
        self,
        success: bool,
        source_path: Path,
        destination_path: Optional[Path],
        message: str,
        error: Optional[str] = None
    ):
        self.success = success
        self.source_path = source_path
        self.destination_path = destination_path
        self.message = message
        self.error = error
        self.timestamp = datetime.now()
    
    def __repr__(self) -> str:
        status = "SUCCESS" if self.success else "FAILED"
        return f"ActionResult({status}: {self.message})"


class ActionExecutor:
    """Executes file organization actions safely"""
    
    def __init__(self, dry_run: bool = False):
        """
        Initialize action executor
        
        Args:
            dry_run: If True, simulate actions without executing them
        """
        self.dry_run = dry_run
        logger.info(f"Action executor initialized (dry_run={dry_run})")
    
    def move_file(
        self,
        source_path: Path,
        target_path: Path,
        create_dirs: bool = True
    ) -> ActionResult:
        """
        Move file to target location
        
        Args:
            source_path: Source file path
            target_path: Target file path
            create_dirs: Create parent directories if they don't exist
            
        Returns:
            ActionResult
        """
        try:
            # Validate source
            if not source_path.exists():
                return ActionResult(
                    success=False,
                    source_path=source_path,
                    destination_path=None,
                    message="Source file does not exist",
                    error="FileNotFoundError"
                )
            
            if not source_path.is_file():
                return ActionResult(
                    success=False,
                    source_path=source_path,
                    destination_path=None,
                    message="Source is not a file",
                    error="InvalidSourceError"
                )
            
            # Handle target conflicts
            final_target = self._resolve_conflicts(target_path)
            
            # Create parent directories
            if create_dirs:
                final_target.parent.mkdir(parents=True, exist_ok=True)
            
            # Execute move
            if self.dry_run:
                logger.info(f"[DRY RUN] Would move: {source_path} -> {final_target}")
                return ActionResult(
                    success=True,
                    source_path=source_path,
                    destination_path=final_target,
                    message=f"Dry run: would move to {final_target}"
                )
            else:
                shutil.move(str(source_path), str(final_target))
                logger.info(f"Moved: {source_path.name} -> {final_target}")
                
                return ActionResult(
                    success=True,
                    source_path=source_path,
                    destination_path=final_target,
                    message=f"File moved successfully to {final_target}"
                )
                
        except PermissionError as e:
            logger.error(f"Permission denied: {e}")
            return ActionResult(
                success=False,
                source_path=source_path,
                destination_path=target_path,
                message="Permission denied",
                error=str(e)
            )
        except Exception as e:
            logger.error(f"Error moving file: {e}")
            return ActionResult(
                success=False,
                source_path=source_path,
                destination_path=target_path,
                message="Unexpected error during move",
                error=str(e)
            )
    
    def _resolve_conflicts(self, target_path: Path) -> Path:
        """
        Resolve filename conflicts by adding counter
        
        Args:
            target_path: Desired target path
            
        Returns:
            Available target path (may have counter added)
        """
        if not target_path.exists():
            return target_path
        
        # File exists, add counter
        stem = target_path.stem
        suffix = target_path.suffix
        parent = target_path.parent
        
        counter = 1
        while True:
            new_name = f"{stem}_{counter}{suffix}"
            new_path = parent / new_name
            
            if not new_path.exists():
                logger.info(f"Resolved conflict: {target_path.name} -> {new_name}")
                return new_path
            
            counter += 1
            
            # Safety limit
            if counter > 1000:
                # Append timestamp as fallback
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                new_name = f"{stem}_{timestamp}{suffix}"
                return parent / new_name
    
    def copy_file(
        self,
        source_path: Path,
        target_path: Path,
        create_dirs: bool = True
    ) -> ActionResult:
        """
        Copy file to target location (for backup purposes)
        
        Args:
            source_path: Source file path
            target_path: Target file path
            create_dirs: Create parent directories if they don't exist
            
        Returns:
            ActionResult
        """
        try:
            # Validate source
            if not source_path.exists():
                return ActionResult(
                    success=False,
                    source_path=source_path,
                    destination_path=None,
                    message="Source file does not exist",
                    error="FileNotFoundError"
                )
            
            # Handle conflicts
            final_target = self._resolve_conflicts(target_path)
            
            # Create directories
            if create_dirs:
                final_target.parent.mkdir(parents=True, exist_ok=True)
            
            # Execute copy
            if self.dry_run:
                logger.info(f"[DRY RUN] Would copy: {source_path} -> {final_target}")
                return ActionResult(
                    success=True,
                    source_path=source_path,
                    destination_path=final_target,
                    message=f"Dry run: would copy to {final_target}"
                )
            else:
                shutil.copy2(str(source_path), str(final_target))
                logger.info(f"Copied: {source_path.name} -> {final_target}")
                
                return ActionResult(
                    success=True,
                    source_path=source_path,
                    destination_path=final_target,
                    message=f"File copied successfully to {final_target}"
                )
                
        except Exception as e:
            logger.error(f"Error copying file: {e}")
            return ActionResult(
                success=False,
                source_path=source_path,
                destination_path=target_path,
                message="Error during copy",
                error=str(e)
            )
    
    def create_directory(self, directory_path: Path) -> ActionResult:
        """
        Create directory if it doesn't exist
        
        Args:
            directory_path: Directory to create
            
        Returns:
            ActionResult
        """
        try:
            if directory_path.exists():
                return ActionResult(
                    success=True,
                    source_path=directory_path,
                    destination_path=directory_path,
                    message="Directory already exists"
                )
            
            if self.dry_run:
                logger.info(f"[DRY RUN] Would create directory: {directory_path}")
                return ActionResult(
                    success=True,
                    source_path=directory_path,
                    destination_path=directory_path,
                    message=f"Dry run: would create {directory_path}"
                )
            else:
                directory_path.mkdir(parents=True, exist_ok=True)
                logger.info(f"Created directory: {directory_path}")
                
                return ActionResult(
                    success=True,
                    source_path=directory_path,
                    destination_path=directory_path,
                    message=f"Directory created: {directory_path}"
                )
                
        except Exception as e:
            logger.error(f"Error creating directory: {e}")
            return ActionResult(
                success=False,
                source_path=directory_path,
                destination_path=None,
                message="Error creating directory",
                error=str(e)
            )
