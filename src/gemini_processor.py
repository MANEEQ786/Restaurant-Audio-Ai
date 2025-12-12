import warnings
import os
warnings.filterwarnings("ignore")

import vertexai
from vertexai.generative_models import (
    GenerativeModel,
    HarmCategory,
    HarmBlockThreshold,
    Part,
    SafetySetting,
)
from typing import Dict, List, Optional, Any
import logging
import time
from config.settings import Config
from config.prompts import PromptTemplates

logger = logging.getLogger(__name__)


class GeminiProcessor:
    def __init__(self):
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = Config.GOOGLE_APPLICATION_CREDENTIALS
        vertexai.init(
            project=Config.GOOGLE_PROJECT_ID,
            location=Config.GOOGLE_LOCATION
        )
        
        self.generation_config = {
            "temperature": Config.GEMINI_TEMPERATURE,
            "top_p": Config.GEMINI_TOP_P,
            "top_k": Config.GEMINI_TOP_K,
            "max_output_tokens": Config.GEMINI_MAX_OUTPUT_TOKENS,
        }
        
        self.safety_settings = [
            SafetySetting(
                category=HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                threshold=HarmBlockThreshold.BLOCK_NONE,
            ),
            SafetySetting(
                category=HarmCategory.HARM_CATEGORY_HARASSMENT,
                threshold=HarmBlockThreshold.BLOCK_NONE,
            ),
            SafetySetting(
                category=HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                threshold=HarmBlockThreshold.BLOCK_NONE,
            ),
            SafetySetting(
                category=HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                threshold=HarmBlockThreshold.BLOCK_NONE,
            )
        ]
        
        self.model = GenerativeModel(
            model_name=Config.GEMINI_MODEL,
            system_instruction=[PromptTemplates.SYSTEM_INSTRUCTION]
        )
        
        logger.info(f"✅ Gemini processor initialized via Vertex AI")
        logger.info(f"   Project: {Config.GOOGLE_PROJECT_ID}")
        logger.info(f"   Location: {Config.GOOGLE_LOCATION}")
        logger.info(f"   Model: {Config.GEMINI_MODEL}")
    
    def _generate_with_retry(self, prompt: str, max_retries: int = 3) -> str:
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(
                    prompt,
                    generation_config=self.generation_config,
                    safety_settings=self.safety_settings
                )
                if response and response.text:
                    return response.text.strip()
                else:
                    logger.warning(f"Empty response on attempt {attempt + 1}")
                    
            except Exception as e:
                logger.error(f"Error on attempt {attempt + 1}: {str(e)}")
                
                if attempt < max_retries - 1:
                    wait_time = Config.RETRY_DELAY * (attempt + 1)
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise
        
        raise Exception("Failed to generate content after all retries")
    
    def process_menu_item(
        self, 
        item_data: Dict[str, Any], 
        category: str = "Main Course",
        tone: str = "casual"
    ) -> str:
        logger.info(f"📝 Processing menu item: {item_data.get('name', 'Unknown')}")
        try:
            prompt = PromptTemplates.build_menu_prompt(item_data, category, tone)
            
            speech_text = self._generate_with_retry(prompt)
            
            optimized_text = PromptTemplates.optimize_for_tts(speech_text)
            
            logger.info(f"✅ Successfully processed: {item_data.get('name')}")
            return optimized_text
            
        except Exception as e:
            logger.error(f"❌ Error processing menu item: {str(e)}")
            return self._create_fallback_menu_text(item_data)
    
    def process_announcement(self, announcement_data: Dict[str, Any]) -> str:
        ann_title = announcement_data.get('title', 'Announcement')
        logger.info(f"📢 Processing announcement: {ann_title}")
        try:
            prompt = PromptTemplates.build_announcement_prompt(announcement_data)
            
            speech_text = self._generate_with_retry(prompt)
            
            optimized_text = PromptTemplates.optimize_for_tts(speech_text)
            
            logger.info(f"✅ Successfully processed announcement: {ann_title}")
            return optimized_text
            
        except Exception as e:
            logger.error(f"❌ Error processing announcement: {str(e)}")
            return announcement_data.get('text', announcement_data.get('content', ''))
    
    def process_category_intro(self, category_name: str) -> str:
        logger.info(f"📂 Generating intro for category: {category_name}")
        try:
            prompt = PromptTemplates.CATEGORY_INTRO_PROMPT.format(category=category_name)
            intro_text = self._generate_with_retry(prompt)
            return PromptTemplates.optimize_for_tts(intro_text)
            
        except Exception as e:
            logger.error(f"❌ Error generating category intro: {str(e)}")
            return f"Now let's explore our {category_name} section."
    
    def generate_menu_intro(self, restaurant_name: str) -> str:
        logger.info("🎤 Generating menu introduction")
        try:
            prompt = PromptTemplates.MENU_INTRO.format(restaurant_name=restaurant_name)
            intro = self._generate_with_retry(prompt)
            return PromptTemplates.optimize_for_tts(intro)
        except Exception as e:
            logger.error(f"❌ Error generating menu intro: {str(e)}")
            return f"Welcome to {restaurant_name}. Let's explore our menu."
    
    def generate_menu_outro(self) -> str:
        logger.info("🎤 Generating menu outro")
        try:
            intro = self._generate_with_retry(PromptTemplates.MENU_OUTRO)
            return PromptTemplates.optimize_for_tts(intro)
        except Exception as e:
            logger.error(f"❌ Error generating menu outro: {str(e)}")
            return "Thank you for listening. Our staff is ready to help with your order."
    
    def batch_process_items(
        self, 
        items: List[Dict[str, Any]], 
        category: str = "Menu Items"
    ) -> List[Dict[str, str]]:
        results = []
        for idx, item in enumerate(items):
            logger.info(f"Processing item {idx + 1}/{len(items)}")
            
            try:
                speech_text = self.process_menu_item(item, category)
                results.append({
                    'item_id': item.get('id', f'item_{idx}'),
                    'item_name': item.get('name', 'Unknown'),
                    'speech_text': speech_text,
                    'status': 'success'
                })
            except Exception as e:
                logger.error(f"Failed to process item {item.get('name')}: {str(e)}")
                results.append({
                    'item_id': item.get('id', f'item_{idx}'),
                    'item_name': item.get('name', 'Unknown'),
                    'speech_text': None,
                    'status': 'failed',
                    'error': str(e)
                })
        
        return results
    
    def _create_fallback_menu_text(self, item_data: Dict[str, Any]) -> str:
        name = item_data.get('name', 'Menu Item')
        description = item_data.get('description', '')
        price = item_data.get('price', '0.00')
        text = f"{name}. {description}"
        if price:
            text += f" Priced at {price} dollars."
        
        return text
    
    def test_connection(self) -> bool:
        try:
            logger.info("🔍 Testing Gemini API connection...")
            test_prompt = "Say 'Hello from Gemini!' in a friendly way."
            response = self.model.generate_content(test_prompt)
            if response and response.text:
                logger.info(f"✅ Connection successful! Response: {response.text[:50]}...")
                return True
            else:
                logger.error("❌ Connection failed: Empty response")
                return False
                
        except Exception as e:
            logger.error(f"❌ Connection test failed: {str(e)}")
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        return {
            'model_name': Config.GEMINI_MODEL,
            'project': Config.GOOGLE_PROJECT_ID,
            'location': Config.GOOGLE_LOCATION,
            'temperature': Config.GEMINI_TEMPERATURE,
            'top_p': Config.GEMINI_TOP_P,
            'top_k': Config.GEMINI_TOP_K,
            'max_tokens': Config.GEMINI_MAX_OUTPUT_TOKENS,
            'using_vertex_ai': True
        }

def test_gemini_setup():
    try:
        processor = GeminiProcessor()
        print("\n" + "="*60)
        print("🧪 Testing Gemini Processor")
        print("="*60)
        if processor.test_connection():
            print("✅ Gemini API is working correctly!")
            
            sample_item = {
                'name': 'Test Burger',
                'description': 'A delicious test burger',
                'price': '12.99'
            }
            
            result = processor.process_menu_item(sample_item, category="Test")
            print(f"\n📝 Sample Output:\n{result}\n")
            print("="*60)
            return True
        else:
            print("❌ Gemini API connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False


if __name__ == "__main__":
    test_gemini_setup()

