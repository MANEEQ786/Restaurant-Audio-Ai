import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DataLoader:
    def __init__(self):
        logger.info("📂 Data loader initialized")
    def load_json(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Data file not found: {file_path}")
        
        logger.info(f"📖 Loading data from: {file_path.name}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"✅ Successfully loaded: {file_path.name}")
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ Invalid JSON in {file_path}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"❌ Error loading {file_path}: {str(e)}")
            raise
    
    def save_json(self, data: Dict[str, Any], file_path: Union[str, Path]) -> None:
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        logger.info(f"💾 Saving data to: {file_path.name}")
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ Successfully saved: {file_path.name}")
            
        except Exception as e:
            logger.error(f"❌ Error saving {file_path}: {str(e)}")
            raise
    
    def load_menu(self, menu_file: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
        from config.settings import Config
        if menu_file is None:
            menu_file = Config.MENU_FILE
        
        data = self.load_json(menu_file)
        
        self._validate_menu_data(data)
        
        return data
    
    def load_announcements(
        self, 
        announcements_file: Optional[Union[str, Path]] = None
    ) -> Dict[str, Any]:
        from config.settings import Config
        if announcements_file is None:
            announcements_file = Config.ANNOUNCEMENTS_FILE
        
        data = self.load_json(announcements_file)
        
        self._validate_announcements_data(data)
        
        return data
    
    def _validate_menu_data(self, data: Dict[str, Any]) -> None:
        required_keys = ['restaurant_name', 'categories']
        for key in required_keys:
            if key not in data:
                raise ValueError(f"Missing required key in menu data: {key}")
        
        if not isinstance(data['categories'], list):
            raise ValueError("'categories' must be a list")
        
        if not data['categories']:
            logger.warning("⚠️ Menu has no categories")
        
        for idx, category in enumerate(data['categories']):
            if 'name' not in category:
                raise ValueError(f"Category {idx} missing 'name' field")
            
            if 'items' not in category:
                raise ValueError(f"Category '{category['name']}' missing 'items' field")
            
            if not isinstance(category['items'], list):
                raise ValueError(f"Category '{category['name']}' items must be a list")
            
            for item_idx, item in enumerate(category['items']):
                required_item_keys = ['name', 'description', 'price']
                for key in required_item_keys:
                    if key not in item:
                        raise ValueError(
                            f"Item {item_idx} in category '{category['name']}' "
                            f"missing '{key}' field"
                        )
        
        logger.info("✅ Menu data validation passed")
    
    def _validate_announcements_data(self, data: Dict[str, Any]) -> None:
        if 'announcements' not in data:
            raise ValueError("Missing 'announcements' key in data")
        if not isinstance(data['announcements'], list):
            raise ValueError("'announcements' must be a list")
        
        if not data['announcements']:
            logger.warning("⚠️ No announcements found")
        
        for idx, announcement in enumerate(data['announcements']):
            required_keys = ['type', 'text']
            
            for key in required_keys:
                if key not in announcement:
                    raise ValueError(
                        f"Announcement {idx} missing required field: {key}"
                    )
        
        logger.info("✅ Announcements data validation passed")
    
    def get_menu_summary(self, menu_data: Dict[str, Any]) -> Dict[str, Any]:
        total_items = sum(
            len(category.get('items', []))
            for category in menu_data.get('categories', [])
        )
        categories = [
            {
                'name': cat['name'],
                'item_count': len(cat.get('items', []))
            }
            for cat in menu_data.get('categories', [])
        ]
        
        return {
            'restaurant_name': menu_data.get('restaurant_name', 'Unknown'),
            'total_categories': len(menu_data.get('categories', [])),
            'total_items': total_items,
            'categories': categories,
            'last_updated': menu_data.get('last_updated', 'Unknown')
        }
    
    def get_announcements_summary(
        self, 
        announcements_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        announcements = announcements_data.get('announcements', [])
        types_count = {}
        active_count = 0
        
        for ann in announcements:
            ann_type = ann.get('type', 'unknown')
            types_count[ann_type] = types_count.get(ann_type, 0) + 1
            
            if ann.get('active', True):
                active_count += 1
        
        return {
            'total_announcements': len(announcements),
            'active_announcements': active_count,
            'types_count': types_count,
            'last_updated': announcements_data.get('last_updated', 'Unknown')
        }
    
    def filter_active_announcements(
        self, 
        announcements_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        return [
            ann for ann in announcements_data.get('announcements', [])
            if ann.get('active', True)
        ]
    def get_category_items(
        self, 
        menu_data: Dict[str, Any], 
        category_name: str
    ) -> List[Dict[str, Any]]:
        for category in menu_data.get('categories', []):
            if category['name'].lower() == category_name.lower():
                return category.get('items', [])
        logger.warning(f"⚠️ Category not found: {category_name}")
        return []
    
    def save_processed_data(
        self, 
        data: Dict[str, Any], 
        filename: str
    ) -> str:
        from config.settings import Config
        output_path = Config.PROCESSED_DIR / filename
        self.save_json(data, output_path)
        
        return str(output_path)
    
    def file_modified_time(self, file_path: Union[str, Path]) -> Optional[datetime]:
        file_path = Path(file_path)
        if not file_path.exists():
            return None
        
        timestamp = file_path.stat().st_mtime
        return datetime.fromtimestamp(timestamp)
    
    def is_file_modified(
        self, 
        file_path: Union[str, Path], 
        since: datetime
    ) -> bool:
        mod_time = self.file_modified_time(file_path)
        if mod_time is None:
            return False
        
        return mod_time > since


def print_menu_summary(menu_file: Union[str, Path]) -> None:
    loader = DataLoader()
    try:
        menu_data = loader.load_menu(menu_file)
        summary = loader.get_menu_summary(menu_data)
        
        print("\n" + "="*60)
        print(f"📋 Menu Summary: {summary['restaurant_name']}")
        print("="*60)
        print(f"Total Categories: {summary['total_categories']}")
        print(f"Total Items: {summary['total_items']}")
        print(f"Last Updated: {summary['last_updated']}")
        print("\nCategories:")
        
        for cat in summary['categories']:
            print(f"  - {cat['name']}: {cat['item_count']} items")
        
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def print_announcements_summary(announcements_file: Union[str, Path]) -> None:
    loader = DataLoader()
    try:
        ann_data = loader.load_announcements(announcements_file)
        summary = loader.get_announcements_summary(ann_data)
        
        print("\n" + "="*60)
        print("📢 Announcements Summary")
        print("="*60)
        print(f"Total Announcements: {summary['total_announcements']}")
        print(f"Active Announcements: {summary['active_announcements']}")
        print(f"Last Updated: {summary['last_updated']}")
        print("\nBy Type:")
        
        for ann_type, count in summary['types_count'].items():
            print(f"  - {ann_type}: {count}")
        
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    from config.settings import Config
    
    print("🧪 Testing Data Loader\n")
    
    print_menu_summary(Config.MENU_FILE)
    print_announcements_summary(Config.ANNOUNCEMENTS_FILE)

