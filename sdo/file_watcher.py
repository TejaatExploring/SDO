"""
File Watcher Module
Monitors directories for file creation and modification events
"""
import logging
import time
from pathlib import Path
from typing import Callable, Set
from datetime import datetime, timedelta

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileModifiedEvent
except ImportError:
    Observer = None
    FileSystemEventHandler = None


logger = logging.getLogger(__name__)


class FileEventHandler(FileSystemEventHandler):
    """Handles file system events"""
    
    def __init__(
        self,
        callback: Callable[[Path], None],
        supported_extensions: Set[str],
        debounce_seconds: float = 2.0
    ):
        """
        Initialize event handler
        
        Args:
            callback: Function to call when a file is ready to process
            supported_extensions: Set of supported file extensions (e.g., {'.pdf', '.txt'})
            debounce_seconds: Wait time after modification before processing
        """
        super().__init__()
        self.callback = callback
        self.supported_extensions = supported_extensions
        self.debounce_seconds = debounce_seconds
        
        # Track file modification times to debounce
        self.pending_files: dict = {}  # file_path -> last_modified_time
        self.processed_files: Set[Path] = set()  # Recently processed files
    
    def on_created(self, event):
        """Handle file creation event"""
        if event.is_directory:
            return
        
        file_path = Path(event.src_path)
        self._handle_file_event(file_path)
    
    def on_modified(self, event):
        """Handle file modification event"""
        if event.is_directory:
            return
        
        file_path = Path(event.src_path)
        self._handle_file_event(file_path)
    
    def _handle_file_event(self, file_path: Path):
        """Handle a file event with debouncing"""
        # Check if file type is supported
        if file_path.suffix.lower() not in self.supported_extensions:
            return
        
        # Ignore temporary files
        if self._is_temporary_file(file_path):
            return
        
        # Update pending files
        self.pending_files[file_path] = datetime.now()
        logger.debug(f"File event: {file_path.name}")
    
    def _is_temporary_file(self, file_path: Path) -> bool:
        """Check if file is a temporary or partial download"""
        name = file_path.name.lower()
        
        # Common temporary file patterns
        temp_patterns = [
            '.tmp', '.temp', '.crdownload', '.part',
            '~$', '.download'
        ]
        
        for pattern in temp_patterns:
            if pattern in name:
                return True
        
        return False
    
    def check_pending_files(self):
        """Check pending files and process those that are stable"""
        now = datetime.now()
        ready_files = []
        
        for file_path, last_modified in list(self.pending_files.items()):
            # Check if file is stable (no modifications for debounce_seconds)
            if (now - last_modified).total_seconds() >= self.debounce_seconds:
                # Check if file still exists
                if file_path.exists() and file_path not in self.processed_files:
                    ready_files.append(file_path)
                    self.processed_files.add(file_path)
                
                # Remove from pending
                del self.pending_files[file_path]
        
        # Process ready files
        for file_path in ready_files:
            try:
                logger.info(f"Processing ready file: {file_path.name}")
                self.callback(file_path)
            except Exception as e:
                logger.error(f"Error in callback for {file_path}: {e}")
    
    def clear_processed_cache(self, max_age_hours: int = 24):
        """Clear old entries from processed files cache"""
        # This is a simple set, so we'll just clear it periodically
        # In production, you might want to track timestamps
        if len(self.processed_files) > 1000:
            logger.info("Clearing processed files cache")
            self.processed_files.clear()


class FileWatcher:
    """Watches directories for file changes"""
    
    def __init__(
        self,
        watch_directory: Path,
        callback: Callable[[Path], None],
        supported_extensions: Set[str],
        debounce_seconds: float = 2.0,
        check_interval: float = 1.0
    ):
        """
        Initialize file watcher
        
        Args:
            watch_directory: Directory to watch
            callback: Function to call when file is ready to process
            supported_extensions: Set of supported file extensions
            debounce_seconds: Wait time after modification before processing
            check_interval: How often to check for stable files (seconds)
        """
        if Observer is None:
            logger.error("watchdog library not installed")
            raise ImportError("watchdog package is required")
        
        self.watch_directory = Path(watch_directory)
        self.callback = callback
        self.check_interval = check_interval
        
        # Create event handler
        self.event_handler = FileEventHandler(
            callback=callback,
            supported_extensions=supported_extensions,
            debounce_seconds=debounce_seconds
        )
        
        # Create observer
        self.observer = Observer()
        self.observer.schedule(
            self.event_handler,
            str(self.watch_directory),
            recursive=False
        )
        
        self.running = False
        
        logger.info(f"File watcher initialized for {watch_directory}")
    
    def start(self):
        """Start watching directory"""
        if not self.watch_directory.exists():
            logger.error(f"Watch directory does not exist: {self.watch_directory}")
            raise FileNotFoundError(f"Directory not found: {self.watch_directory}")
        
        logger.info(f"Starting file watcher on {self.watch_directory}")
        self.observer.start()
        self.running = True
        
        # Start checking loop
        try:
            while self.running:
                time.sleep(self.check_interval)
                self.event_handler.check_pending_files()
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        finally:
            self.stop()
    
    def stop(self):
        """Stop watching directory"""
        if self.running:
            logger.info("Stopping file watcher")
            self.running = False
            self.observer.stop()
            self.observer.join(timeout=5)
    
    def process_existing_files(self):
        """Process existing files in watch directory (one-time scan)"""
        logger.info(f"Scanning existing files in {self.watch_directory}")
        
        count = 0
        for file_path in self.watch_directory.iterdir():
            if file_path.is_file():
                if file_path.suffix.lower() in self.event_handler.supported_extensions:
                    if not self.event_handler._is_temporary_file(file_path):
                        try:
                            logger.info(f"Processing existing file: {file_path.name}")
                            self.callback(file_path)
                            count += 1
                        except Exception as e:
                            logger.error(f"Error processing {file_path}: {e}")
        
        logger.info(f"Processed {count} existing files")
