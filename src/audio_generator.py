from gtts import gTTS
from pathlib import Path
from typing import Optional, Dict, Any, List
import logging
from config.settings import Config

logger = logging.getLogger(__name__)


class AudioGenerator:
    VOICE_PROFILES = {
        'us_default': {
            'lang': 'en',
            'tld': 'com',
            'description': 'US English - Default',
            'quality': '⭐⭐⭐'
        },
        'australian': {
            'lang': 'en',
            'tld': 'com.au',
            'description': 'Australian English - Softer, friendlier',
            'quality': '⭐⭐⭐⭐'
        },
        'british': {
            'lang': 'en',
            'tld': 'co.uk',
            'description': 'British English - Elegant, sophisticated',
            'quality': '⭐⭐⭐⭐⭐'
        },
        'canadian': {
            'lang': 'en',
            'tld': 'ca',
            'description': 'Canadian English - Clear, neutral',
            'quality': '⭐⭐⭐'
        },
        'indian': {
            'lang': 'en',
            'tld': 'co.in',
            'description': 'Indian English - Warm',
            'quality': '⭐⭐⭐'
        },
    }
    
    def __init__(self, voice_profile: str = 'australian'):
        try:
            if voice_profile not in self.VOICE_PROFILES:
                logger.warning(f"Unknown voice profile '{voice_profile}', using 'australian'")
                voice_profile = 'australian'
            self.voice_profile = voice_profile
            self.voice_config = self.VOICE_PROFILES[voice_profile]
            
            self.language = self.voice_config['lang']
            self.tld = self.voice_config['tld']
            self.slow = False
            
            logger.info("✅ Audio generator initialized (using gTTS)")
            logger.info(f"   Voice: {self.voice_config['description']}")
            logger.info(f"   Quality: {self.voice_config['quality']}")
            logger.info(f"   Format: MP3")
            logger.info(f"   Engine: gTTS (FREE)")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize audio generator: {str(e)}")
            raise
    
    def generate_audio(
        self,
        text: str,
        output_filename: str,
        slow: bool = False,
        max_retries: int = 3
    ) -> Optional[str]:
        if not text or not text.strip():
            logger.warning("⚠️ Empty text provided, skipping audio generation")
            return None
        import time
        
        for attempt in range(1, max_retries + 1):
            try:
                output_path = Config.AUDIO_DIR / output_filename
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                logger.info(f"🎵 Generating audio: {output_filename} (Attempt {attempt}/{max_retries})")
                
                tts = gTTS(
                    text=text,
                    lang=self.language,
                    tld=self.tld,
                    slow=slow or self.slow
                )
                
                tts.save(str(output_path))
                
                if output_path.exists() and output_path.stat().st_size > 0:
                    file_size = output_path.stat().st_size / 1024
                    logger.info(f"✅ Audio generated: {output_filename} ({file_size:.1f} KB)")
                    return str(output_path)
                else:
                    raise Exception("Generated file is empty or doesn't exist")
                
            except Exception as e:
                logger.error(f"❌ Attempt {attempt} failed: {str(e)}")
                
                if attempt < max_retries:
                    wait_time = 2 ** attempt
                    logger.info(f"⏳ Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"❌ All {max_retries} attempts failed for {output_filename}")
                    return None
        
        return None
    
    def generate_menu_item_audio(
        self,
        speech_text: str,
        category: str,
        item_name: str,
        index: int = 0
    ) -> Optional[str]:
        safe_category = self._sanitize_filename(category)
        safe_name = self._sanitize_filename(item_name)
        output_filename = f"menu/{safe_category}_{safe_name}.mp3"
        
        return self.generate_audio(speech_text, output_filename)
    
    def generate_category_intro(
        self,
        speech_text: str,
        category: str
    ) -> Optional[str]:
        safe_category = self._sanitize_filename(category)
        output_filename = f"menu/00_{safe_category}_intro.mp3"
        return self.generate_audio(speech_text, output_filename)
    
    def generate_announcement_audio(
        self,
        speech_text: str,
        announcement_id: str,
        title: str = ""
    ) -> Optional[str]:
        output_filename = f"announcements/{announcement_id}.mp3"
        return self.generate_audio(speech_text, output_filename)
    
    def _sanitize_filename(self, name: str) -> str:
        safe = name.lower()
        safe = safe.replace(' & ', '_and_')
        safe = safe.replace('&', '_and_')
        safe = ''.join(c if c.isalnum() or c in '-_' else '_' for c in safe)
        safe = '_'.join(filter(None, safe.split('_')))  # Remove double underscores
        return safe[:50]
    
    def generate_menu_intro(self, speech_text: str) -> Optional[str]:
        output_filename = f"menu/00_menu_intro.mp3"
        return self.generate_audio(speech_text, output_filename)
    def generate_menu_outro(self, speech_text: str) -> Optional[str]:
        output_filename = f"menu/99_menu_outro.mp3"
        return self.generate_audio(speech_text, output_filename)
    def batch_generate(
        self,
        items: List[Dict[str, str]],
        output_type: str = "menu"
    ) -> List[Dict[str, Any]]:
        results = []
        for i, item in enumerate(items, 1):
            logger.info(f"[{i}/{len(items)}] Generating: {item.get('filename', 'unknown')}")
            
            try:
                output_path = self.generate_audio(
                    text=item['text'],
                    output_filename=item['filename']
                )
                
                results.append({
                    'filename': item['filename'],
                    'status': 'success' if output_path else 'failed',
                    'path': output_path
                })
            except Exception as e:
                logger.error(f"Failed to generate {item['filename']}: {str(e)}")
                results.append({
                    'filename': item['filename'],
                    'status': 'failed',
                    'error': str(e)
                })
        
        return results
    
    def list_available_voices(self) -> List[Dict[str, str]]:
        voices = []
        for profile_id, config in self.VOICE_PROFILES.items():
            voices.append({
                'id': profile_id,
                'description': config['description'],
                'quality': config['quality'],
                'language': config['lang'],
                'tld': config['tld']
            })
        return voices
    def switch_voice(self, voice_profile: str) -> bool:
        if voice_profile not in self.VOICE_PROFILES:
            logger.error(f"❌ Unknown voice profile: {voice_profile}")
            logger.info(f"Available profiles: {', '.join(self.VOICE_PROFILES.keys())}")
            return False
        self.voice_profile = voice_profile
        self.voice_config = self.VOICE_PROFILES[voice_profile]
        self.language = self.voice_config['lang']
        self.tld = self.voice_config['tld']
        
        logger.info(f"✅ Switched to voice: {self.voice_config['description']}")
        return True
    
    def test_audio_generation(self, test_text: str = "Hello! This is a test of the audio generation system.") -> bool:
        try:
            test_file = "test/audio_test.mp3"
            result = self.generate_audio(test_text, test_file)
            if result:
                logger.info("✅ Audio generation test: SUCCESS")
                logger.info(f"   Test file: {result}")
                return True
            else:
                logger.error("❌ Audio generation test: FAILED")
                return False
                
        except Exception as e:
            logger.error(f"❌ Audio generation test failed: {str(e)}")
            return False
    
    def get_audio_info(self) -> Dict[str, Any]:
        return {
            'engine': 'gTTS',
            'engine_type': 'FREE (No API key required)',
            'voice_profile': self.voice_profile,
            'voice_description': self.voice_config['description'],
            'voice_quality': self.voice_config['quality'],
            'language': self.language,
            'tld': self.tld,
            'format': 'MP3',
            'slow_mode': self.slow,
            'output_directory': str(Config.AUDIO_DIR),
            'authentication_required': False,
            'available_profiles': list(self.VOICE_PROFILES.keys())
        }

def test_gtts_installation():
    try:
        from gtts import gTTS
        print("✅ gTTS is installed and ready!")
        return True
    except ImportError:
        print("❌ gTTS is not installed.")
        print("   Install it with: pip3 install gTTS")
        return False

if __name__ == "__main__":
    print("Testing gTTS Audio Generator with Multiple Voices...\n")
    
    if test_gtts_installation():
        print("\n🎤 Testing Different Voice Profiles:\n")
        
        test_text = "Welcome to The Golden Spoon Restaurant. This is a test of our text-to-speech system."
        
        for profile_id, config in AudioGenerator.VOICE_PROFILES.items():
            print(f"Testing: {config['description']} {config['quality']}")
            generator = AudioGenerator(voice_profile=profile_id)
            success = generator.test_audio_generation(test_text)
            print()
        
        print("\n🎉 All voice profiles tested!")
        print("\n💡 To use a specific voice in your system:")
        print("   Edit src/workflow_manager.py line where AudioGenerator() is initialized")
        print("   Change: self.audio_generator = AudioGenerator()")
        print("   To: self.audio_generator = AudioGenerator(voice_profile='british')")

