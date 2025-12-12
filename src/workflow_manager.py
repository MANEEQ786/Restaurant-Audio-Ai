import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import json

from src.data_loader import DataLoader
from src.gemini_processor import GeminiProcessor
from src.audio_generator import AudioGenerator
from config.settings import Config

logger = logging.getLogger(__name__)


class WorkflowManager:
    def __init__(self):
        logger.info("🚀 Initializing Workflow Manager")
        try:
            self.data_loader = DataLoader()
            self.gemini_processor = GeminiProcessor()
            self.audio_generator = AudioGenerator(voice_profile='british')
            
            logger.info("✅ All components initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize workflow manager: {str(e)}")
            raise
    
    def process_full_menu(
        self, 
        menu_file: Optional[Union[str, Path]] = None,
        generate_intros: bool = True
    ) -> Dict[str, Any]:
        start_time = datetime.now()
        logger.info("\n" + "="*70)
        logger.info("🍽️  PROCESSING FULL MENU")
        logger.info("="*70)
        
        menu_data = self.data_loader.load_menu(menu_file)
        restaurant_name = menu_data.get('restaurant_name', 'Restaurant')
        
        logger.info(f"📋 Restaurant: {restaurant_name}")
        
        results = {
            'restaurant_name': restaurant_name,
            'start_time': start_time.isoformat(),
            'menu_intro': None,
            'menu_outro': None,
            'categories': [],
            'total_items_processed': 0,
            'total_items_failed': 0,
            'audio_files_generated': []
        }
        
        try:
            if generate_intros:
                logger.info("\n🎤 Generating menu introduction...")
                intro_text = self.gemini_processor.generate_menu_intro(restaurant_name)
                intro_audio = self.audio_generator.generate_menu_intro(intro_text)
                results['menu_intro'] = {
                    'text': intro_text,
                    'audio_path': intro_audio
                }
                results['audio_files_generated'].append(intro_audio)
            
            for category_idx, category in enumerate(menu_data.get('categories', [])):
                category_name = category['name']
                items = category.get('items', [])
                
                logger.info(f"\n{'='*70}")
                logger.info(f"📂 Category {category_idx + 1}: {category_name} ({len(items)} items)")
                logger.info(f"{'='*70}")
                
                category_result = {
                    'name': category_name,
                    'intro': None,
                    'items': [],
                    'items_processed': 0,
                    'items_failed': 0
                }
                
                if generate_intros and len(items) > 0:
                    try:
                        logger.info(f"  🎤 Generating category intro...")
                        cat_intro_text = self.gemini_processor.process_category_intro(category_name)
                        cat_intro_audio = self.audio_generator.generate_category_intro(
                            cat_intro_text,
                            category_name
                        )
                        category_result['intro'] = {
                            'text': cat_intro_text,
                            'audio_path': cat_intro_audio
                        }
                        results['audio_files_generated'].append(cat_intro_audio)
                    except Exception as e:
                        logger.error(f"  ❌ Failed to generate category intro: {str(e)}")
                
                for item_idx, item in enumerate(items):
                    item_name = item.get('name', f'Item {item_idx + 1}')
                    item_id = item.get('id', f'item_{category_idx}_{item_idx}')
                    
                    try:
                        logger.info(f"  [{item_idx + 1}/{len(items)}] Processing: {item_name}")
                        
                        speech_text = self.gemini_processor.process_menu_item(
                            item, 
                            category=category_name
                        )
                        
                        audio_path = self.audio_generator.generate_menu_item_audio(
                            speech_text=speech_text,
                            category=category_name,
                            item_name=item_name,
                            index=item_idx
                        )
                        
                        category_result['items'].append({
                            'id': item_id,
                            'name': item_name,
                            'speech_text': speech_text,
                            'audio_path': audio_path,
                            'status': 'success'
                        })
                        
                        category_result['items_processed'] += 1
                        results['total_items_processed'] += 1
                        results['audio_files_generated'].append(audio_path)
                        
                        logger.info(f"  ✅ Success: {item_name}")
                        
                    except Exception as e:
                        logger.error(f"  ❌ Failed to process {item_name}: {str(e)}")
                        
                        category_result['items'].append({
                            'id': item_id,
                            'name': item_name,
                            'status': 'failed',
                            'error': str(e)
                        })
                        
                        category_result['items_failed'] += 1
                        results['total_items_failed'] += 1
                
                results['categories'].append(category_result)
                
                logger.info(f"\n  📊 Category Summary:")
                logger.info(f"     ✅ Processed: {category_result['items_processed']}")
                logger.info(f"     ❌ Failed: {category_result['items_failed']}")
            
            if generate_intros:
                logger.info("\n🎤 Generating menu outro...")
                outro_text = self.gemini_processor.generate_menu_outro()
                outro_audio = self.audio_generator.generate_menu_outro_audio(outro_text)
                results['menu_outro'] = {
                    'text': outro_text,
                    'audio_path': outro_audio
                }
                results['audio_files_generated'].append(outro_audio)
            
        except Exception as e:
            logger.error(f"\n❌ Critical error in menu processing: {str(e)}")
            results['error'] = str(e)
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        results['end_time'] = end_time.isoformat()
        results['duration_seconds'] = duration
        results['success_rate'] = (
            results['total_items_processed'] / 
            (results['total_items_processed'] + results['total_items_failed'])
            * 100
            if (results['total_items_processed'] + results['total_items_failed']) > 0
            else 0
        )
        
        self._save_results(results, 'menu_processing_results.json')
        
        self._print_menu_summary(results)
        
        return results
    
    def process_announcements(
        self, 
        announcements_file: Optional[Union[str, Path]] = None,
        active_only: bool = True
    ) -> Dict[str, Any]:
        start_time = datetime.now()
        logger.info("\n" + "="*70)
        logger.info("📢 PROCESSING ANNOUNCEMENTS")
        logger.info("="*70)
        
        ann_data = self.data_loader.load_announcements(announcements_file)
        
        if active_only:
            announcements = self.data_loader.filter_active_announcements(ann_data)
            logger.info(f"📋 Processing {len(announcements)} active announcements")
        else:
            announcements = ann_data.get('announcements', [])
            logger.info(f"📋 Processing {len(announcements)} total announcements")
        
        results = {
            'start_time': start_time.isoformat(),
            'total_announcements': len(announcements),
            'processed': 0,
            'failed': 0,
            'announcements': [],
            'audio_files_generated': []
        }
        
        for idx, announcement in enumerate(announcements):
            ann_id = announcement.get('id', f'ann_{idx}')
            ann_title = announcement.get('title', f'Announcement {idx + 1}')
            ann_type = announcement.get('type', 'general')
            
            try:
                logger.info(f"\n[{idx + 1}/{len(announcements)}] Processing: {ann_title}")
                logger.info(f"  Type: {ann_type}")
                
                speech_text = self.gemini_processor.process_announcement(announcement)
                
                audio_path = self.audio_generator.generate_announcement_audio(
                    speech_text=speech_text,
                    announcement_id=ann_id,
                    title=ann_title
                )
                
                results['announcements'].append({
                    'id': ann_id,
                    'title': ann_title,
                    'type': ann_type,
                    'speech_text': speech_text,
                    'audio_path': audio_path,
                    'status': 'success'
                })
                
                results['processed'] += 1
                results['audio_files_generated'].append(audio_path)
                
                logger.info(f"  ✅ Success: {ann_title}")
                
            except Exception as e:
                logger.error(f"  ❌ Failed to process {ann_title}: {str(e)}")
                
                results['announcements'].append({
                    'id': ann_id,
                    'title': ann_title,
                    'type': ann_type,
                    'status': 'failed',
                    'error': str(e)
                })
                
                results['failed'] += 1
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        results['end_time'] = end_time.isoformat()
        results['duration_seconds'] = duration
        results['success_rate'] = (
            results['processed'] / results['total_announcements'] * 100
            if results['total_announcements'] > 0
            else 0
        )
        
        self._save_results(results, 'announcements_processing_results.json')
        
        self._print_announcements_summary(results)
        
        return results
    
    def process_single_item(
        self,
        item_data: Dict[str, Any],
        category: str,
        item_type: str = "menu"
    ) -> Dict[str, Any]:
        try:
            if item_type == "menu":
                speech_text = self.gemini_processor.process_menu_item(item_data, category)
                audio_path = self.audio_generator.generate_menu_item_audio(
                    speech_text=speech_text,
                    category=category,
                    item_name=item_data.get('name', 'item'),
                    index=0
                )
            else:
                speech_text = self.gemini_processor.process_announcement(item_data)
                audio_path = self.audio_generator.generate_announcement_audio(
                    speech_text=speech_text,
                    announcement_id=item_data.get('id'),
                    title=item_data.get('title', 'announcement')
                )
            return {
                'status': 'success',
                'speech_text': speech_text,
                'audio_path': audio_path
            }
            
        except Exception as e:
            logger.error(f"Failed to process single item: {str(e)}")
            return {
                'status': 'failed',
                'error': str(e)
            }
    
    def _save_results(self, results: Dict[str, Any], filename: str) -> None:
        try:
            output_path = Config.LOGS_DIR / filename
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            logger.info(f"\n💾 Results saved to: {output_path}")
            
        except Exception as e:
            logger.error(f"Failed to save results: {str(e)}")
    
    def _print_menu_summary(self, results: Dict[str, Any]) -> None:
        logger.info("\n" + "="*70)
        logger.info("📊 MENU PROCESSING SUMMARY")
        logger.info("="*70)
        logger.info(f"Restaurant: {results['restaurant_name']}")
        logger.info(f"Duration: {results['duration_seconds']:.1f} seconds")
        logger.info(f"Total Categories: {len(results['categories'])}")
        logger.info(f"Total Items Processed: {results['total_items_processed']}")
        logger.info(f"Total Items Failed: {results['total_items_failed']}")
        logger.info(f"Success Rate: {results['success_rate']:.1f}%")
        logger.info(f"Audio Files Generated: {len(results['audio_files_generated'])}")
        logger.info("\n📂 Output Directory: " + str(Config.OUTPUT_DIR))
        logger.info("="*70 + "\n")
    def _print_announcements_summary(self, results: Dict[str, Any]) -> None:
        logger.info("\n" + "="*70)
        logger.info("📊 ANNOUNCEMENTS PROCESSING SUMMARY")
        logger.info("="*70)
        logger.info(f"Duration: {results['duration_seconds']:.1f} seconds")
        logger.info(f"Total Announcements: {results['total_announcements']}")
        logger.info(f"Processed: {results['processed']}")
        logger.info(f"Failed: {results['failed']}")
        logger.info(f"Success Rate: {results['success_rate']:.1f}%")
        logger.info(f"Audio Files Generated: {len(results['audio_files_generated'])}")
        logger.info("\n📂 Output Directory: " + str(Config.ANNOUNCEMENTS_AUDIO_DIR))
        logger.info("="*70 + "\n")

if __name__ == "__main__":
    import sys
    
    logging.basicConfig(
        level=logging.INFO,
        format=Config.LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    print("🧪 Testing Workflow Manager\n")
    
    try:
        workflow = WorkflowManager()
        
        print("\n" + "="*70)
        print("Testing Menu Processing")
        print("="*70)
        
        menu_results = workflow.process_full_menu()
        
        print("\n" + "="*70)
        print("Testing Announcements Processing")
        print("="*70)
        
        ann_results = workflow.process_announcements()
        
        print("\n✅ Workflow test completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Workflow test failed: {str(e)}")
        raise

