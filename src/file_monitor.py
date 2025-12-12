import time
import logging
from pathlib import Path
from typing import Optional, Set, Union
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent

from src.workflow_manager import WorkflowManager
from config.settings import Config

logger = logging.getLogger(__name__)


class RestaurantDataChangeHandler(FileSystemEventHandler):
    def __init__(self, workflow_manager: WorkflowManager):
        super().__init__()
        self.workflow = workflow_manager
        self.last_modified: Dict[str, float] = {}
        self.debounce_delay = Config.DEBOUNCE_DELAY
        logger.info("👀 File change handler initialized")
    
    def on_modified(self, event):
        if event.is_directory:
            return
        if not event.src_path.endswith('.json'):
            return
        
        file_path = Path(event.src_path)
        
        if not self._is_monitored_file(file_path):
            return
        
        current_time = time.time()
        last_mod_time = self.last_modified.get(event.src_path, 0)
        
        if current_time - last_mod_time < self.debounce_delay:
            logger.debug(f"Skipping duplicate event for: {file_path.name}")
            return
        
        self.last_modified[event.src_path] = current_time
        
        self._handle_data_change(file_path)
    
    def _is_monitored_file(self, file_path: Path) -> bool:
        monitored_files = {
            Config.MENU_FILE.name,
            Config.ANNOUNCEMENTS_FILE.name,
            'menu.json',
            'announcements.json'
        }
        return file_path.name in monitored_files
    
    def _handle_data_change(self, file_path: Path) -> None:
        logger.info("\n" + "🔔"*35)
        logger.info(f"📝 File changed detected: {file_path.name}")
        logger.info(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("🔔"*35)
        try:
            if 'menu' in file_path.name.lower():
                logger.info("🍽️  Menu file changed - Regenerating menu audio...")
                logger.info("-"*70)
                
                self.workflow.process_full_menu(menu_file=file_path)
                
                logger.info("\n✅ Menu audio regeneration complete!")
                
            elif 'announcement' in file_path.name.lower():
                logger.info("📢 Announcements file changed - Regenerating announcement audio...")
                logger.info("-"*70)
                
                self.workflow.process_announcements(announcements_file=file_path)
                
                logger.info("\n✅ Announcements audio regeneration complete!")
            
            logger.info("\n" + "✅"*35)
            logger.info("🎉 Autonomous regeneration successful!")
            logger.info("✅"*35 + "\n")
            
        except Exception as e:
            logger.error(f"\n❌ Error during autonomous regeneration: {str(e)}")
            logger.error("❌"*35 + "\n")


class FileMonitor:
    def __init__(
        self, 
        watch_directory: Optional[Union[str, Path]] = None,
        workflow_manager: Optional[WorkflowManager] = None
    ):
        self.watch_directory = Path(watch_directory) if watch_directory else Config.DATA_DIR
        if not self.watch_directory.exists():
            raise FileNotFoundError(f"Watch directory does not exist: {self.watch_directory}")
        
        self.workflow = workflow_manager if workflow_manager else WorkflowManager()
        
        self.observer = Observer()
        self.event_handler = RestaurantDataChangeHandler(self.workflow)
        
        logger.info(f"📂 File monitor initialized for: {self.watch_directory}")
    
    def start(self, initial_process: bool = True) -> None:
        logger.info("\n" + "="*70)
        logger.info("🚀 STARTING AUTONOMOUS FILE MONITORING")
        logger.info("="*70)
        logger.info(f"📂 Watching directory: {self.watch_directory}")
        logger.info(f"🔍 Monitoring files: menu.json, announcements.json")
        logger.info(f"⏱️  Debounce delay: {Config.DEBOUNCE_DELAY} seconds")
        logger.info("="*70)
        if initial_process:
            logger.info("\n📊 Processing existing data files...")
            self._process_existing_files()
        
        self.observer.schedule(
            self.event_handler,
            str(self.watch_directory),
            recursive=False
        )
        
        self.observer.start()
        
        logger.info("\n" + "✅"*35)
        logger.info("👀 Monitoring started! Watching for file changes...")
        logger.info("💡 Tip: Edit menu.json or announcements.json to trigger regeneration")
        logger.info("🛑 Press Ctrl+C to stop monitoring")
        logger.info("✅"*35 + "\n")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self) -> None:
        logger.info("\n" + "🛑"*35)
        logger.info("Stopping file monitor...")
        logger.info("🛑"*35)
        self.observer.stop()
        self.observer.join()
        
        logger.info("✅ File monitor stopped successfully\n")
    
    def _process_existing_files(self) -> None:
        try:
            if Config.MENU_FILE.exists():
                logger.info(f"  📄 Found menu file: {Config.MENU_FILE.name}")
                logger.info("     Processing menu...")
                self.workflow.process_full_menu()
            else:
                logger.warning(f"  ⚠️  Menu file not found: {Config.MENU_FILE}")
            if Config.ANNOUNCEMENTS_FILE.exists():
                logger.info(f"  📄 Found announcements file: {Config.ANNOUNCEMENTS_FILE.name}")
                logger.info("     Processing announcements...")
                self.workflow.process_announcements()
            else:
                logger.warning(f"  ⚠️  Announcements file not found: {Config.ANNOUNCEMENTS_FILE}")
            
            logger.info("\n✅ Initial processing complete!")
            
        except Exception as e:
            logger.error(f"❌ Error during initial processing: {str(e)}")


class ScheduledMonitor:
    def __init__(
        self,
        check_interval: int = 60,
        workflow_manager: Optional[WorkflowManager] = None
    ):
        self.check_interval = check_interval
        self.workflow = workflow_manager if workflow_manager else WorkflowManager()
        self.last_check_times: Dict[str, datetime] = {}
        self.running = False
        logger.info(f"⏰ Scheduled monitor initialized (interval: {check_interval}s)")
    
    def start(self) -> None:
        self.running = True
        logger.info("\n" + "="*70)
        logger.info("🚀 STARTING SCHEDULED MONITORING")
        logger.info("="*70)
        logger.info(f"⏱️  Check interval: {self.check_interval} seconds")
        logger.info("🛑 Press Ctrl+C to stop")
        logger.info("="*70 + "\n")
        
        try:
            while self.running:
                self._check_for_changes()
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self) -> None:
        logger.info("\n🛑 Stopping scheduled monitor...")
        self.running = False
        logger.info("✅ Scheduled monitor stopped\n")
    def _check_for_changes(self) -> None:
        files_to_check = [
            ('menu', Config.MENU_FILE),
            ('announcements', Config.ANNOUNCEMENTS_FILE)
        ]
        for file_type, file_path in files_to_check:
            if not file_path.exists():
                continue
            
            current_mod_time = datetime.fromtimestamp(file_path.stat().st_mtime)
            last_check = self.last_check_times.get(str(file_path))
            
            if last_check is None or current_mod_time > last_check:
                logger.info(f"🔔 Change detected in {file_type} file!")
                
                try:
                    if file_type == 'menu':
                        self.workflow.process_full_menu(file_path)
                    else:
                        self.workflow.process_announcements(file_path)
                    
                    self.last_check_times[str(file_path)] = datetime.now()
                    
                except Exception as e:
                    logger.error(f"❌ Error processing {file_type}: {str(e)}")


def start_monitoring(
    mode: str = "watch",
    initial_process: bool = True,
    check_interval: int = 60
) -> None:
    if mode == "watch":
        monitor = FileMonitor()
        monitor.start(initial_process=initial_process)
    elif mode == "scheduled":
        monitor = ScheduledMonitor(check_interval=check_interval)
        monitor.start()
    else:
        raise ValueError(f"Invalid mode: {mode}. Use 'watch' or 'scheduled'")

if __name__ == "__main__":
    import sys
    
    logging.basicConfig(
        level=logging.INFO,
        format=Config.LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(Config.LOG_FILE)
        ]
    )
    
    print("🧪 Starting File Monitor Test\n")
    print("💡 Edit data/input/menu.json or data/input/announcements.json")
    print("   to see automatic regeneration in action!\n")
    
    try:
        start_monitoring(mode="watch", initial_process=True)
    except Exception as e:
        print(f"\n❌ Monitor test failed: {str(e)}")
        raise

