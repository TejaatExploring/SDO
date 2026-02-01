"""
Command Line Interface for Semantic Desktop Organizer (SDO)
Provides user interaction and control
"""
import sys
import argparse
from pathlib import Path

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    HAS_COLOR = True
except ImportError:
    HAS_COLOR = False
    # Fallback to no color
    class Fore:
        GREEN = YELLOW = RED = CYAN = BLUE = MAGENTA = ""
    class Style:
        BRIGHT = RESET_ALL = ""

from .orchestrator import SDOOrchestrator
from .config import get_config


def print_header():
    """Print application header"""
    print(Fore.CYAN + Style.BRIGHT + """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║        Semantic Desktop Organizer (SDO)                   ║
║        Privacy-First Local File Organization              ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
""" + Style.RESET_ALL)


def cmd_start(args):
    """Start SDO service"""
    print_header()
    print(f"{Fore.GREEN}Starting SDO service...")
    
    # Load config
    config = get_config(args.config if hasattr(args, 'config') else None)
    
    # Create orchestrator
    orchestrator = SDOOrchestrator(config=config, dry_run=args.dry_run)
    
    # Start watching
    orchestrator.start_watching(process_existing=args.process_existing)


def cmd_process(args):
    """Process a specific file or directory"""
    print_header()
    
    target = Path(args.path)
    
    if not target.exists():
        print(f"{Fore.RED}Error: Path does not exist: {target}")
        sys.exit(1)
    
    # Load config
    config = get_config(args.config if hasattr(args, 'config') else None)
    
    # Create orchestrator
    orchestrator = SDOOrchestrator(config=config, dry_run=args.dry_run)
    
    # Process file(s)
    if target.is_file():
        print(f"{Fore.CYAN}Processing file: {target}")
        success = orchestrator.process_file(target)
        
        if success:
            print(f"{Fore.GREEN}✓ File processed successfully")
        else:
            print(f"{Fore.RED}✗ File processing failed")
    
    elif target.is_dir():
        print(f"{Fore.CYAN}Processing directory: {target}")
        
        count_success = 0
        count_fail = 0
        
        for file_path in target.iterdir():
            if file_path.is_file() and config.is_supported_file(file_path):
                print(f"\n{Fore.YELLOW}Processing: {file_path.name}")
                
                if orchestrator.process_file(file_path):
                    count_success += 1
                    print(f"{Fore.GREEN}✓ Success")
                else:
                    count_fail += 1
                    print(f"{Fore.RED}✗ Failed")
        
        print(f"\n{Fore.CYAN}Summary: {count_success} succeeded, {count_fail} failed")


def cmd_stats(args):
    """Show system statistics"""
    print_header()
    
    # Load config
    config = get_config(args.config if hasattr(args, 'config') else None)
    
    # Create orchestrator
    orchestrator = SDOOrchestrator(config=config, dry_run=True)
    
    # Get stats
    print(f"{Fore.CYAN}Generating system statistics...\n")
    stats = orchestrator.get_stats()
    
    print(f"{Fore.YELLOW}Knowledge Base:")
    print(f"  Total documents: {stats['knowledge_base']['total_documents']}")
    print(f"  Embedding dimension: {stats['knowledge_base']['index_dimension']}")
    
    if stats['knowledge_base']['categories']:
        print(f"\n{Fore.YELLOW}Top Categories:")
        for cat, count in sorted(
            stats['knowledge_base']['categories'].items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]:
            print(f"  {cat}: {count}")
    
    print(f"\n{Fore.YELLOW}Feedback:")
    print(f"  Total corrections: {stats['feedback']['total_corrections']}")
    print(f"  Learned corrections: {stats['feedback']['learned_corrections']}")
    print(f"  Confidence adjustments: {stats['feedback']['confidence_adjustments']}")


def cmd_report(args):
    """Generate comprehensive report"""
    print_header()
    
    # Load config
    config = get_config(args.config if hasattr(args, 'config') else None)
    
    # Create orchestrator
    orchestrator = SDOOrchestrator(config=config, dry_run=True)
    
    # Generate report
    print(f"{Fore.CYAN}Generating comprehensive report...\n")
    report = orchestrator.generate_report()
    
    print(report)
    
    # Save to file if requested
    if args.output:
        output_path = Path(args.output)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n{Fore.GREEN}Report saved to: {output_path}")


def cmd_config(args):
    """Show current configuration"""
    print_header()
    
    # Load config
    config = get_config(args.config if hasattr(args, 'config') else None)
    
    print(f"{Fore.YELLOW}Current Configuration:")
    print(f"\n{Fore.CYAN}Directories:")
    print(f"  Watch: {config.watch_directory}")
    print(f"  Output: {config.output_base_directory}")
    print(f"  Logs: {config.logs_directory}")
    print(f"  Vector Store: {config.vector_store_path}")
    
    print(f"\n{Fore.CYAN}Models:")
    print(f"  LLM: {config.ollama_model}")
    print(f"  Ollama Host: {config.ollama_host}")
    print(f"  Embedding: {config.embedding_model}")
    
    print(f"\n{Fore.CYAN}Processing:")
    print(f"  Max text length: {config.max_text_length}")
    print(f"  Auto-organize threshold: {config.confidence_threshold_auto}")
    print(f"  Review threshold: {config.confidence_threshold_review}")
    print(f"  Check interval: {config.check_interval_seconds}s")
    
    print(f"\n{Fore.CYAN}Supported file types:")
    print(f"  {', '.join(config.supported_extensions)}")


def cmd_test(args):
    """Test system components"""
    print_header()
    
    print(f"{Fore.CYAN}Testing system components...\n")
    
    # Load config
    config = get_config(args.config if hasattr(args, 'config') else None)
    
    # Test 1: Check directories
    print(f"{Fore.YELLOW}1. Checking directories...")
    if config.watch_directory.exists():
        print(f"  {Fore.GREEN}✓ Watch directory exists: {config.watch_directory}")
    else:
        print(f"  {Fore.RED}✗ Watch directory not found: {config.watch_directory}")
    
    if config.output_base_directory.exists():
        print(f"  {Fore.GREEN}✓ Output directory exists: {config.output_base_directory}")
    else:
        print(f"  {Fore.YELLOW}⚠ Output directory will be created: {config.output_base_directory}")
    
    # Test 2: Test Ollama connection
    print(f"\n{Fore.YELLOW}2. Testing Ollama connection...")
    try:
        from .semantic_profiler import SemanticProfiler
        profiler = SemanticProfiler(config.ollama_model, config.ollama_host)
        print(f"  {Fore.GREEN}✓ Ollama connection OK")
    except Exception as e:
        print(f"  {Fore.RED}✗ Ollama connection failed: {e}")
    
    # Test 3: Test embedding model
    print(f"\n{Fore.YELLOW}3. Testing embedding model...")
    try:
        from .embedding_generator import EmbeddingGenerator
        embedder = EmbeddingGenerator(config.embedding_model)
        test_embedding = embedder.generate_embedding("test text")
        if test_embedding is not None:
            print(f"  {Fore.GREEN}✓ Embedding model OK (dimension: {embedder.get_embedding_dimension()})")
        else:
            print(f"  {Fore.RED}✗ Failed to generate test embedding")
    except Exception as e:
        print(f"  {Fore.RED}✗ Embedding model failed: {e}")
    
    # Test 4: Check dependencies
    print(f"\n{Fore.YELLOW}4. Checking dependencies...")
    dependencies = [
        ('watchdog', 'File monitoring'),
        ('PyPDF2', 'PDF reading'),
        ('docx', 'DOCX reading'),
        ('ollama', 'LLM interface'),
        ('sentence_transformers', 'Embeddings'),
        ('faiss', 'Vector database'),
    ]
    
    for module_name, description in dependencies:
        try:
            __import__(module_name)
            print(f"  {Fore.GREEN}✓ {description}: {module_name}")
        except ImportError:
            print(f"  {Fore.RED}✗ {description}: {module_name} not installed")
    
    print(f"\n{Fore.CYAN}Test complete!")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Semantic Desktop Organizer - Privacy-first local file organization',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  sdo start                    Start watching the default directory
  sdo start --process-existing Process existing files first
  sdo process /path/to/file    Process a specific file
  sdo stats                    Show system statistics
  sdo report                   Generate comprehensive report
  sdo config                   Show current configuration
  sdo test                     Test system components
        """
    )
    
    parser.add_argument('--config', help='Path to .env config file')
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Start command
    parser_start = subparsers.add_parser('start', help='Start SDO service')
    parser_start.add_argument('--process-existing', action='store_true',
                              help='Process existing files before watching')
    parser_start.add_argument('--dry-run', action='store_true',
                              help='Simulate actions without executing them')
    parser_start.set_defaults(func=cmd_start)
    
    # Process command
    parser_process = subparsers.add_parser('process', help='Process specific file or directory')
    parser_process.add_argument('path', help='Path to file or directory')
    parser_process.add_argument('--dry-run', action='store_true',
                                help='Simulate actions without executing them')
    parser_process.set_defaults(func=cmd_process)
    
    # Stats command
    parser_stats = subparsers.add_parser('stats', help='Show system statistics')
    parser_stats.set_defaults(func=cmd_stats)
    
    # Report command
    parser_report = subparsers.add_parser('report', help='Generate comprehensive report')
    parser_report.add_argument('--output', '-o', help='Save report to file')
    parser_report.set_defaults(func=cmd_report)
    
    # Config command
    parser_config = subparsers.add_parser('config', help='Show current configuration')
    parser_config.set_defaults(func=cmd_config)
    
    # Test command
    parser_test = subparsers.add_parser('test', help='Test system components')
    parser_test.set_defaults(func=cmd_test)
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    try:
        args.func(args)
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
