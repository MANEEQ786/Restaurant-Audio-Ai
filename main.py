import sys
import argparse
import logging
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).parent))

from config.settings import Config
from src.workflow_manager import WorkflowManager
from src.file_monitor import FileMonitor, start_monitoring


def setup_logging(log_level: str = "INFO", log_to_file: bool = True):
    handlers = [logging.StreamHandler(sys.stdout)]
    if log_to_file:
        Config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(Config.LOG_FILE))
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=Config.LOG_FORMAT,
        handlers=handlers
    )


def print_banner():
    banner = """
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║           🍽️  RESTAURANT AUDIO AI SYSTEM  🎵                     ║
║                                                                   ║
║        AI-Powered Audio Content Generation System                ║
║                                                                   ║
║     Using: Gemini API + Google Cloud Text-to-Speech              ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
"""
    print(banner)

def validate_setup() -> bool:
    print("\n🔍 Validating setup...")
    print("-" * 70)
    try:
        Config.validate()
        print("✅ Configuration validation passed")
        return True
    except ValueError as e:
        print(f"❌ Configuration validation failed:\n{str(e)}")
        print("\n💡 Please check your .env file and ensure all required variables are set.")
        return False


def command_process(args):
    print("\n🚀 Starting processing workflow...")
    print("=" * 70)
    try:
        workflow = WorkflowManager()
        
        if args.menu or args.all:
            print("\n🍽️  PROCESSING MENU")
            print("-" * 70)
            
            menu_file = args.menu_file if args.menu_file else None
            results = workflow.process_full_menu(
                menu_file=menu_file,
                generate_intros=not args.no_intros
            )
            
            print(f"\n✅ Menu processing complete!")
            print(f"   Items processed: {results['total_items_processed']}")
            print(f"   Items failed: {results['total_items_failed']}")
            print(f"   Audio files: {len(results['audio_files_generated'])}")
        
        if args.announcements or args.all:
            print("\n📢 PROCESSING ANNOUNCEMENTS")
            print("-" * 70)
            
            ann_file = args.announcements_file if args.announcements_file else None
            results = workflow.process_announcements(
                announcements_file=ann_file,
                active_only=not args.include_inactive
            )
            
            print(f"\n✅ Announcements processing complete!")
            print(f"   Processed: {results['processed']}")
            print(f"   Failed: {results['failed']}")
            print(f"   Audio files: {len(results['audio_files_generated'])}")
        
        print("\n" + "=" * 70)
        print("✅ PROCESSING COMPLETE")
        print("=" * 70)
        print(f"📂 Audio files saved to: {Config.OUTPUT_DIR}")
        print(f"📊 Logs saved to: {Config.LOGS_DIR}")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error during processing: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def command_monitor(args):
    print("\n👀 Starting autonomous file monitoring...")
    print("=" * 70)
    try:
        mode = "scheduled" if args.scheduled else "watch"
        
        start_monitoring(
            mode=mode,
            initial_process=not args.no_initial_process,
            check_interval=args.interval
        )
        
    except KeyboardInterrupt:
        print("\n\n🛑 Monitoring stopped by user")
    except Exception as e:
        print(f"\n❌ Error during monitoring: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def command_test(args):
    print("\n🧪 Running system tests...")
    print("=" * 70)
    all_passed = True
    
    if args.gemini or args.all:
        print("\n1️⃣  Testing Gemini API Connection")
        print("-" * 70)
        try:
            from src.gemini_processor import GeminiProcessor
            processor = GeminiProcessor()
            print("✅ Gemini API initialized successfully")
        except Exception as e:
            print(f"❌ Gemini API test failed: {str(e)}")
            all_passed = False
    
    if args.audio or args.all:
        print("\n2️⃣  Testing Audio Generation (gTTS)")
        print("-" * 70)
        try:
            from src.audio_generator import AudioGenerator
            generator = AudioGenerator()
            result = generator.test_audio_generation()
            if not result:
                all_passed = False
        except Exception as e:
            print(f"❌ Audio generation test failed: {str(e)}")
            all_passed = False
    
    print("\n" + "=" * 70)
    if all_passed:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print("=" * 70 + "\n")
    
    sys.exit(0 if all_passed else 1)


def command_info(args):
    print("\n📊 System Information")
    print("=" * 70)
    print("\n🔧 Configuration:")
    Config.print_config()
    
    from src.data_loader import DataLoader
    loader = DataLoader()
    
    if Config.MENU_FILE.exists():
        print("\n📋 Menu File:")
        menu_data = loader.load_menu()
        summary = loader.get_menu_summary(menu_data)
        print(f"   Restaurant: {summary['restaurant_name']}")
        print(f"   Categories: {summary['total_categories']}")
        print(f"   Total Items: {summary['total_items']}")
        print(f"   Last Updated: {summary['last_updated']}")
    
    if Config.ANNOUNCEMENTS_FILE.exists():
        print("\n📢 Announcements File:")
        ann_data = loader.load_announcements()
        summary = loader.get_announcements_summary(ann_data)
        print(f"   Total: {summary['total_announcements']}")
        print(f"   Active: {summary['active_announcements']}")
        print(f"   Last Updated: {summary['last_updated']}")
    
    menu_audio_count = len(list(Config.MENU_AUDIO_DIR.glob("*.mp3")))
    ann_audio_count = len(list(Config.ANNOUNCEMENTS_AUDIO_DIR.glob("*.mp3")))
    
    print("\n🎵 Generated Audio Files:")
    print(f"   Menu Audio: {menu_audio_count} files")
    print(f"   Announcement Audio: {ann_audio_count} files")
    
    print("\n" + "=" * 70 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Restaurant Audio AI System - Generate audio content using Gemini API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Set logging level (default: INFO)'
    )
    parser.add_argument(
        '--no-log-file',
        action='store_true',
        help='Disable logging to file'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    process_parser = subparsers.add_parser('process', help='Process menu and/or announcements')
    process_parser.add_argument('--menu', action='store_true', help='Process menu')
    process_parser.add_argument('--announcements', action='store_true', help='Process announcements')
    process_parser.add_argument('--all', action='store_true', help='Process both menu and announcements')
    process_parser.add_argument('--menu-file', type=str, help='Path to menu JSON file')
    process_parser.add_argument('--announcements-file', type=str, help='Path to announcements JSON file')
    process_parser.add_argument('--no-intros', action='store_true', help='Skip generating intro/outro audio')
    process_parser.add_argument('--include-inactive', action='store_true', help='Include inactive announcements')
    
    monitor_parser = subparsers.add_parser('monitor', help='Monitor files for changes (autonomous mode)')
    monitor_parser.add_argument('--scheduled', action='store_true', help='Use scheduled checking instead of file watching')
    monitor_parser.add_argument('--interval', type=int, default=60, help='Check interval in seconds (for scheduled mode)')
    monitor_parser.add_argument('--no-initial-process', action='store_true', help='Skip processing existing files on startup')
    
    test_parser = subparsers.add_parser('test', help='Test system components')
    test_parser.add_argument('--gemini', action='store_true', help='Test Gemini API')
    test_parser.add_argument('--audio', action='store_true', help='Test audio generation')
    test_parser.add_argument('--all', action='store_true', help='Test all components')
    
    info_parser = subparsers.add_parser('info', help='Show system information')
    
    args = parser.parse_args()
    
    setup_logging(
        log_level=args.log_level,
        log_to_file=not args.no_log_file
    )
    
    print_banner()
    
    if args.command not in ['info', None]:
        if not validate_setup():
            print("\n❌ Setup validation failed. Please fix configuration and try again.")
            sys.exit(1)
    
    if args.command == 'process':
        if not (args.menu or args.announcements or args.all):
            args.all = True
        command_process(args)
        
    elif args.command == 'monitor':
        command_monitor(args)
        
    elif args.command == 'test':
        if not (args.gemini or args.audio or args.all):
            args.all = True
        command_test(args)
        
    elif args.command == 'info':
        command_info(args)
        
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

