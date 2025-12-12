class PromptTemplates:
    
    SYSTEM_INSTRUCTION = """You are a professional audio script writer specializing in restaurant content.
Your goal is to create natural, engaging audio scripts optimized for text-to-speech.
Use clear, conversational language that sounds natural when spoken aloud.
Focus on sensory descriptions and appetizing language.
Keep sentences concise and well-paced for audio delivery."""

    MENU_ITEM_PROMPT = """Create a natural, appetizing audio description for this menu item:

Item Name: {item_name}
Description: {description}
Price: ${price}
Category: {category}

Requirements:
- 2-3 sentences maximum
- Natural conversational tone
- Include the price in spoken format (e.g., "twelve ninety-nine")
- Make it sound delicious and appealing
- Keep it concise for audio

Output only the audio script text, nothing else."""

    MENU_ITEM_SHORT_PROMPT = """Create a brief audio description (1 sentence) for: {item_name}
Price: ${price}
Make it appetizing and include the price naturally."""

    CATEGORY_INTRO_PROMPT = """Create a welcoming 1-sentence introduction for the {category} section of our menu.
Make it inviting and set the tone for this category."""

    ANNOUNCEMENT_PROMPT = """Create a clear, engaging audio announcement:

Type: {announcement_type}
Message: {content}

Make it conversational, friendly, and appropriate for restaurant audio. Keep it brief (2-3 sentences)."""

    SPECIAL_PROMOTION_PROMPT = """Create an enthusiastic audio announcement for this special offer:

{content}

Make it exciting and include a clear call-to-action. Keep it under 3 sentences."""

    EVENT_ANNOUNCEMENT_PROMPT = """Create an inviting audio announcement for this event:

{content}

Include key details (date, time if available) and make guests feel welcome. Keep it conversational."""

    MENU_INTRO = """Create a warm welcome message (2 sentences) for {restaurant_name} menu.
Make guests feel excited to explore the menu."""

    MENU_OUTRO = """Create a friendly closing message (1-2 sentences) thanking guests for listening to the menu."""
    
    @staticmethod
    def format_price_for_speech(price):
        if isinstance(price, str):
            price = float(price.replace('$', ''))
        dollars = int(price)
        cents = int((price - dollars) * 100)
        
        if cents == 0:
            return f"{dollars} dollars"
        else:
            return f"{dollars} {cents:02d}"
    
    
    TONE_CASUAL = "Use a casual, friendly tone as if talking to a regular customer."
    TONE_FORMAL = "Use a polished, professional tone suitable for fine dining."
    TONE_ENERGETIC = "Use an energetic, excited tone to create enthusiasm."
    TONE_CALM = "Use a calm, soothing tone for a relaxed atmosphere."
    
    
    @classmethod
    def build_menu_prompt(cls, item_data, category="Main Course", tone="casual"):
        base_prompt = cls.MENU_ITEM_PROMPT.format(
            name=item_data.get('name', 'Unknown Item'),
            description=item_data.get('description', ''),
            price=item_data.get('price', '0.00'),
            category=category
        )
        if tone == "formal":
            base_prompt += f"\n\n{cls.TONE_FORMAL}"
        elif tone == "energetic":
            base_prompt += f"\n\n{cls.TONE_ENERGETIC}"
        else:
            base_prompt += f"\n\n{cls.TONE_CASUAL}"
        
        return base_prompt
    
    @classmethod
    def build_announcement_prompt(cls, announcement_data):
        ann_type = announcement_data.get('type', 'general')
        content = announcement_data.get('text', announcement_data.get('content', ''))
        if ann_type in ['special', 'promotion', 'deal']:
            return cls.SPECIAL_PROMOTION_PROMPT.format(content=content)
        elif ann_type in ['event', 'celebration']:
            return cls.EVENT_ANNOUNCEMENT_PROMPT.format(content=content)
        else:
            return cls.ANNOUNCEMENT_PROMPT.format(
                announcement_type=ann_type,
                content=content
            )
    
    @classmethod
    def optimize_for_tts(cls, text):
        replacements = {
            ' oz ': ' ounce ',
            ' oz.': ' ounce',
            ' lb ': ' pound ',
            ' lb.': ' pound',                                                                                                   
            ' Dr.': ' Doctor',
            ' Mr.': ' Mister',
            ' Mrs.': ' Missus',
            '&': ' and ',
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        text = text.replace('.', '. ').replace(',', ', ')
        text = ' '.join(text.split())  # Remove extra spaces
        
        return text

