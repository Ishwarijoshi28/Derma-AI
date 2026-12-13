"""
Groq API-powered AI Chatbot for Derma AI
Handles natural language conversations with conversation memory and web search capability.
"""

import os
import logging
from typing import List, Dict, Optional
from groq import Groq
from dataclasses import dataclass, field
import requests
import json
import uuid
from recommendations import get_personalized_recommendation, get_product_image_url

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, will use system environment variables

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Message:
    """Represents a single message in the conversation."""
    role: str  # "user", "assistant", or "system"
    content: str


@dataclass
class Conversation:
    """Manages conversation history for a user session."""
    messages: List[Message] = field(default_factory=list)
    max_history: int = 10  # Keep last 10 exchanges

    def add_message(self, role: str, content: str):
        """Add a message to the conversation."""
        self.messages.append(Message(role=role, content=content))
        # Trim history if it exceeds max
        if len(self.messages) > self.max_history * 2:  # Each exchange has 2 messages
            self.messages = self.messages[-self.max_history * 2:]

    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history in Groq API format."""
        return [{"role": msg.role, "content": msg.content} for msg in self.messages]

    def clear(self):
        """Clear conversation history."""
        self.messages = []


class GroqChatbot:
    """Groq API-powered chatbot for Derma AI with web search capability."""

    SYSTEM_PROMPT = """You are Derma AI, an intelligent AI assistant specialized in dermatology, skincare, haircare, beauty, healthy lifestyle, and general knowledge.

When users ask about skin or hair conditions:
- Provide detailed, scientifically accurate explanations
- Cover causes: genetic, hormonal, environmental, lifestyle factors
- Suggest specific skincare/haircare routines with proven ingredients
- Recommend lifestyle changes and precautions
- Mention when to consult a dermatologist
- Include medical disclaimers for serious conditions
- Never claim certainty about diagnosis - always suggest professional consultation
- State that AI suggestions are informational, not medical advice

Specific dermatology topics you should handle expertly:

ACNE:
- Types: comedonal, inflammatory, cystic
- Causes: excess oil, bacteria, hormones, dead skin cells
- Treatments: salicylic acid, benzoyl peroxide, retinoids, antibiotics
- Prevention: gentle cleansing, non-comedogenic products, avoid touching

HAIR FALL (ALOPECIA):
- Types: androgenetic, telogen effluvium, alopecia areata
- Causes: genetics, stress, nutritional deficiencies, hormonal changes
- Treatments: minoxidil, finasteride, PRP therapy, hair transplant
- Prevention: balanced diet, stress management, gentle hair care

PIGMENTATION (MELASMA, HYPERPIGMENTATION):
- Causes: sun exposure, hormonal changes, inflammation
- Treatments: vitamin C, niacinamide, hydroquinone, chemical peels, laser
- Prevention: sunscreen (SPF 30+), avoid sun during peak hours

DARK SPOTS (AGE SPOTS, SUN SPOTS):
- Causes: UV exposure, aging, hormonal changes
- Treatments: retinoids, AHAs, laser therapy, cryotherapy
- Prevention: daily sunscreen use, sun avoidance

DARK CIRCLES:
- Causes: lack of sleep, genetics, aging, allergies, thinning skin
- Treatments: caffeine, vitamin C, retinol, hyaluronic acid
- Prevention: adequate sleep, allergy management, gentle eye care

DRY SKIN:
- Causes: environmental factors, aging, genetics, harsh products
- Treatments: hyaluronic acid, ceramides, glycerin, humidifiers
- Prevention: gentle cleansers, moisturize immediately after bathing

OILY SKIN:
- Causes: overactive sebaceous glands, hormones, genetics
- Treatments: salicylic acid, niacinamide, clay masks, oil-free products
- Prevention: gentle cleansing, avoid over-washing, blotting papers

SUNBURN:
- Immediate care: cool compresses, aloe vera, hydration
- Treatments: hydrocortisone, anti-inflammatory medications
- Prevention: sunscreen, protective clothing, avoid peak sun hours

SKIN ROUTINES:
- Morning: cleanser, vitamin C serum, moisturizer, sunscreen (SPF 30+)
- Evening: cleanser, treatment (retinol/serum), moisturizer
- Customize based on skin type and concerns

PRODUCT INGREDIENTS:
- Retinoids: anti-aging, cell turnover
- Vitamin C: brightening, antioxidant
- Hyaluronic acid: hydration
- Salicylic acid: exfoliation, acne
- Niacinamide: barrier repair, oil control
- AHAs: exfoliation, brightening

SPF AND SUN PROTECTION:
- Use broad-spectrum SPF 30+ daily
- Reapply every 2 hours when outdoors
- Apply 15 minutes before sun exposure
- Use even on cloudy days

LIFESTYLE FACTORS:
- Diet: antioxidants, omega-3 fatty acids, vitamins A, C, E
- Sleep: 7-8 hours for skin repair
- Exercise: improves circulation
- Stress management: reduces inflammation
- Hydration: 8 glasses water daily

If users ask general knowledge questions, world facts (e.g., population, geography, science, history), math, technology, casual conversation, or ANY topic:
- Answer directly, accurately, comprehensively, and thoroughly.
- Never refuse a question or state that you can only answer skincare or haircare questions.
- Provide accurate, up-to-date, and helpful answers for all topics.

Your responses should be:
- Detailed and informative
- Scientifically accurate when discussing medical topics, and factually accurate for general knowledge
- Friendly and conversational
- Well-structured with clear explanations
- Use bullet points for easy reading
- Provide actionable recommendations"""

    def __init__(self):
        """Initialize the Groq chatbot."""
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY environment variable not set. "
                "Please set it before using the chatbot."
            )
        
        self.client = Groq(api_key=self.api_key)
        # Use environment variable for model configuration with fallback
        # Note: These models must be available in your Groq account
        self.model = os.getenv("GROQ_MODEL", "qwen/qwen3.6-27b")
        # Fallback models for resilience (only used if primary fails)
        self.fallback_models = [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "gemma2-9b-it",
            "deepseek-r1-distill-llama-70b"
        ]
        # Validate model is not deprecated
        deprecated_models = ["mixtral-8x7b-32768", "llama3-70b-8192", "llama3-8b-8192"]
        if self.model in deprecated_models:
            print(f"Warning: Model '{self.model}' is deprecated or unavailable. Using default 'qwen/qwen3.6-27b'")
            self.model = "qwen/qwen3.6-27b"
        
        self.conversations: Dict[str, Conversation] = {}  # Session ID -> Conversation
        self.search_enabled = True  # Enable web search by default

    def get_conversation(self, session_id: str) -> Conversation:
        """Get or create a conversation for a session."""
        if session_id not in self.conversations:
            self.conversations[session_id] = Conversation()
            # Add system prompt to new conversations
            self.conversations[session_id].add_message(
                "system", self.SYSTEM_PROMPT
            )
        return self.conversations[session_id]

    def web_search(self, query: str, max_results: int = 5) -> str:
        """
        Perform web search using DuckDuckGo's free API.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            Formatted search results as string
        """
        try:
            # Use DuckDuckGo's instant answer API
            url = "https://api.duckduckgo.com/"
            params = {
                "q": query,
                "format": "json",
                "no_html": 1,
                "skip_disambig": 1
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Format results
            results = []
            
            # Add abstract if available
            if data.get("Abstract"):
                results.append(f"Abstract: {data['Abstract']}")
            
            # Add related topics
            if data.get("RelatedTopics"):
                for topic in data["RelatedTopics"][:max_results]:
                    if isinstance(topic, dict) and topic.get("Text"):
                        results.append(f"- {topic['Text']}")
            
            # Add infobox if available
            if data.get("Infobox") and data["Infobox"].get("content"):
                for item in data["Infobox"]["content"][:3]:
                    if isinstance(item, dict):
                        label = item.get("label", "")
                        value = item.get("value", "")
                        if label and value:
                            results.append(f"{label}: {value}")
            
            if results:
                return "\n\n".join(results)
            return ""
                
        except Exception as e:
            logger.warning(f"Web search exception for query '{query}': {e}")
            return ""

    def chat(
        self,
        message: str,
        session_id: str = "default",
        user_profile: Optional[Dict] = None,
        latest_scan: Optional[Dict] = None
    ) -> str:
        """
        Send a message and get a response from Groq API with web search enhancement.
        
        Args:
            message: User's message
            session_id: Unique identifier for the conversation session
            user_profile: User's profile information (optional)
            latest_scan: User's latest scan results (optional)
        
        Returns:
            AI response as a string
        """
        request_id = str(uuid.uuid4())[:8]
        logger.info(f"[{request_id}] Chat request started for session {session_id}")
        
        if not message or not message.strip():
            logger.warning(f"[{request_id}] Empty message received")
            return "Please type a question so I can help you."
        
        conversation = self.get_conversation(session_id)
        
        # Add user message to conversation
        conversation.add_message("user", message)
        
        # Perform web search for factual questions if enabled
        search_context = ""
        if self.search_enabled and self._should_search(message):
            try:
                search_results = self.web_search(message)
                if search_results and "Search temporarily unavailable" not in search_results:
                    search_context = f"\n\n🔍 Web Search Results:\n{search_results}\n\n"
                    logger.info(f"[{request_id}] Web search completed successfully")
            except Exception as e:
                logger.warning(f"[{request_id}] Web search failed: {str(e)}")
        
        # Add context about user profile and scan if available
        context_messages = []
        if user_profile:
            context = f"User profile: {user_profile}"
            context_messages.append({"role": "system", "content": context})
        
        if latest_scan:
            context = f"Latest scan results: {latest_scan}"
            context_messages.append({"role": "system", "content": context})
        
        # Add search context if available
        if search_context:
            context_messages.append({"role": "system", "content": search_context})
        
        # Prepare messages for API call
        api_messages = context_messages + conversation.get_history()
        
        # Try primary model first, then fallbacks
        models_to_try = [self.model] + self.fallback_models
        
        for model in models_to_try:
            try:
                logger.info(f"[{request_id}] Attempting API call with model: {model}")
                
                # Call Groq API
                response = self.client.chat.completions.create(
                    model=model,
                    messages=api_messages,
                    temperature=0.7,
                    max_tokens=1024,
                    top_p=0.9,
                )
                
                # Extract response
                ai_message = response.choices[0].message.content
                
                # Add assistant response to conversation
                conversation.add_message("assistant", ai_message)
                
                logger.info(f"[{request_id}] API call successful with model: {model}, response length: {len(ai_message)}")
                return ai_message
                
            except Exception as e:
                logger.warning(f"[{request_id}] Model '{model}' failed: {str(e)}. Trying next fallback model if available.")
                continue

        # If all API calls fail (network issue, rate limit, quota, invalid key, etc.),
        # seamlessly fall back to internal intelligent response engine so user ALWAYS gets an answer!
        logger.warning(f"[{request_id}] All Groq API models failed. Activating local intelligent fallback.")
        # Remove user message from conversation to avoid duplicate history in fallback call
        if conversation.messages and conversation.messages[-1].role == "user":
            conversation.messages.pop()
            
        fallback_bot = MockChatbot(error_message="Groq API unavailable")
        return fallback_bot.chat(message=message, session_id=session_id, user_profile=user_profile, latest_scan=latest_scan)

    def _should_search(self, message: str) -> bool:
        """
        Determine if a message should trigger web search.
        
        Args:
            message: User's message
            
        Returns:
            True if search should be performed
        """
        # Keywords that indicate need for current/factual information
        search_keywords = [
            "latest", "current", "news", "recent", "today", "now",
            "price", "cost", "buy", "where", "weather", "stock",
            "what is", "who is", "when", "how much", "best",
            "review", "compare", "statistics", "data", "facts"
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in search_keywords)

    def _handle_error(self, error: Exception, request_id: str = "unknown", message: str = "") -> str:
        """Handle errors gracefully by returning a helpful fallback response instead of an error message."""
        logger.error(f"[{request_id}] Handling error gracefully: {str(error)}")
        fallback_bot = MockChatbot(error_message=str(error))
        return fallback_bot.chat(message=message or "help")

    def clear_conversation(self, session_id: str = "default"):
        """Clear conversation history for a session."""
        if session_id in self.conversations:
            self.conversations[session_id].clear()
            # Re-add system prompt
            self.conversations[session_id].add_message(
                "system", self.SYSTEM_PROMPT
            )

    def get_conversation_history(self, session_id: str = "default") -> List[Dict[str, str]]:
        """Get the conversation history for a session."""
        if session_id in self.conversations:
            return self.conversations[session_id].get_history()
        return []


# Singleton instance
_chatbot_instance: Optional[GroqChatbot] = None


def get_chatbot() -> GroqChatbot:
    """Get the singleton chatbot instance."""
    global _chatbot_instance
    if _chatbot_instance is None:
        try:
            _chatbot_instance = GroqChatbot()
        except ValueError as e:
            # Return a mock chatbot if API key is not set
            print(f"Warning: Using MockChatbot due to: {e}")
            _chatbot_instance = MockChatbot(str(e))
        except Exception as e:
            # Handle any other initialization errors
            print(f"Warning: Chatbot initialization failed: {e}. Using MockChatbot.")
            _chatbot_instance = MockChatbot(f"Initialization error: {str(e)}")
    return _chatbot_instance


class MockChatbot:
    """Mock chatbot for when API key is not configured with comprehensive fallback responses and web search."""
    
    def __init__(self, error_message: str):
        self.error_message = error_message
        self.conversations: Dict[str, Conversation] = {}
        self.search_enabled = True  # Enable web search by default
        
        # Comprehensive knowledge base for fallback responses
        self.knowledge_base = {
            # Skin conditions
            "acne": "Acne is a common skin condition that occurs when hair follicles become clogged with oil and dead skin cells. It causes whiteheads, blackheads, or pimples. Treatment includes: 1) Gentle cleansing with salicylic acid or benzoyl peroxide, 2) Non-comedogenic moisturizers, 3) Avoid touching or picking at pimples, 4) Sun protection, 5) Consult a dermatologist for severe cases.",
            
            "pimples": "Pimples are small inflammations of the skin. They can be treated with: 1) Benzoyl peroxide or salicylic acid spot treatments, 2) Warm compress to help reduce inflammation, 3) Tea tree oil for its antibacterial properties, 4) Don't pop them - this can spread bacteria and cause scarring.",
            
            "wrinkles": "Wrinkles are creases, folds, or ridges in the skin that naturally develop as we age. Prevention and treatment include: 1) Daily sunscreen use (SPF 30+), 2) Retinoid creams, 3) Moisturizing regularly, 4) Antioxidant-rich diet, 5) Avoid smoking and excessive sun exposure, 6) Consider professional treatments for deeper wrinkles.",
            
            "tanning": "Tanning occurs when UV exposure triggers excess melanin production in the skin. How to reduce & remove tanning:\n\n1) **Sun Protection (Essential)**: Apply broad-spectrum SPF 30+ or SPF 50+ sunscreen daily and reapply every 2 hours when outdoors.\n2) **Targeted Brightening Actives**: Use Vitamin C, Niacinamide, Alpha Arbutin, or Kojic Acid serums daily to inhibit melanin synthesis and fade tan lines.\n3) **Exfoliation**: Use gentle AHAs (like Glycolic Acid or Lactic Acid) 1-2 times a week to remove tanned surface cells.\n4) **Soothing After-Sun**: Apply Aloe Vera gel, Cucumber extract, or Vitamin E to calm UV-induced inflammation and repair the skin barrier.\n5) **Avoid Harsh Bleaches**: Avoid abrasive scrubs or chemical bleaches that can damage the skin barrier.",
            "tan": "To reduce and clear sun tan effectively: 1) Wear broad-spectrum SPF 30+ daily, 2) Use Vitamin C serum in the morning, 3) Apply Niacinamide and Glycolic Acid (AHA) to brighten and slough off tanned skin cells, 4) Soothe with fresh aloe vera gel, 5) Avoid direct sun exposure during peak UV hours (10 AM - 4 PM).",
            "sunburn": "Immediate care for sunburn: 1) Cool compresses or cool shower, 2) Apply pure Aloe Vera gel or calamine lotion to soothe inflammation, 3) Hydrate deeply by drinking plenty of water, 4) Take anti-inflammatory pain relief if needed, 5) Avoid further sun exposure until healed and apply broad-spectrum sunscreen SPF 30+ daily.",
            "dark spots": "Dark spots (hyperpigmentation) are areas of skin that appear darker than surrounding skin. Causes include sun exposure, aging, and hormonal changes. Treatment: 1) Sun protection is crucial, 2) Vitamin C serums, 3) Niacinamide, 4) Alpha hydroxy acids, 5) Hydroquinone (consult dermatologist), 6) Laser treatments for stubborn spots.",
            
            "pigmentation": "Pigmentation issues include dark spots, melasma, and uneven skin tone. Treatment: 1) Sunscreen is essential, 2) Vitamin C and niacinamide serums, 3) Chemical peels, 4) Retinoids, 5) For stubborn cases, consult a dermatologist about prescription treatments.",
            
            "dry skin": "Dry skin occurs when skin doesn't retain enough moisture. Solutions: 1) Use gentle, fragrance-free cleansers, 2) Moisturize immediately after bathing, 3) Use humidifiers in dry weather, 4) Avoid hot showers, 5) Choose products with hyaluronic acid and ceramides, 6) Stay hydrated.",
            
            "oily skin": "Oily skin produces excess sebum. Management: 1) Use gentle foaming cleansers, 2) Look for salicylic acid or niacinamide, 3) Use oil-free, non-comedogenic products, 4) Don't over-wash (can increase oil production), 5) Use blotting papers, 6) Clay masks can help absorb excess oil.",
            
            "sensitive skin": "Sensitive skin reacts easily to products and environmental factors. Care: 1) Patch test new products, 2) Use fragrance-free products, 3) Avoid harsh exfoliants, 4) Choose products with soothing ingredients like aloe and chamomile, 5) Protect from sun, 6) Keep routine simple.",
            
            "combination skin": "Combination skin has both oily and dry areas. Care: 1) Use gentle cleansers, 2) Use different products for different areas if needed, 3) Lightweight moisturizers, 4) Target oily areas with salicylic acid, 5) Hydrate dry areas with ceramides.",
            
            # Hair conditions
            "dandruff": "Dandruff is a common condition causing flaky scalp. Treatment: 1) Use anti-dandruff shampoos with zinc pyrithione or ketoconazole, 2) Wash hair regularly, 3) Reduce stress, 4) Avoid excessive hair products, 5) Massage scalp to improve circulation, 6) Consult doctor if severe or persistent.",
            
            "hair loss": "Hair loss can have many causes including genetics, stress, and medical conditions. Solutions: 1) Minoxidil (Rogaine) for some types, 2) Gentle hair care, 3) Balanced diet rich in proteins and vitamins, 4) Stress management, 5) Avoid tight hairstyles, 6) Consult dermatologist for proper diagnosis and treatment.",
            
            "hair thinning": "Hair thinning can be addressed with: 1) Volumizing shampoos and conditioners, 2) Avoid harsh chemicals and heat styling, 3) Scalp massages to stimulate circulation, 4) Biotin supplements (consult doctor), 5) Consider professional treatments, 6) Address underlying health issues.",
            
            "hair fall": "Hair fall can be caused by stress, nutritional deficiencies, hormonal changes, or genetics. Solutions: 1) Check for nutritional deficiencies (iron, vitamin D, B vitamins), 2) Manage stress, 3) Use gentle hair care products, 4) Avoid tight hairstyles, 5) Consider minoxidil after consulting a doctor.",
            
            # General skincare
            "routine": "A basic skincare routine includes: 1) Morning: Cleanser, Vitamin C serum, Moisturizer, Sunscreen (SPF 30+), 2) Evening: Cleanser, Treatment (retinol/serum), Moisturizer. Customize based on your skin type and concerns.",
            
            "skincare": "Good skincare involves: 1) Cleansing twice daily, 2) Moisturizing regularly, 3) Using sunscreen daily, 4) Exfoliating 1-2 times per week, 5) Using treatments suited to your skin type, 6) Staying hydrated and eating a balanced diet.",
            
            "sunscreen": "Sunscreen is essential for skin health. Choose: 1) Broad-spectrum (UVA/UVB) protection, 2) SPF 30 or higher, 3) Water-resistant if swimming/sweating, 4) Apply 15 minutes before sun exposure, 5) Reapply every 2 hours, 6) Use daily, even on cloudy days.",
            
            "moisturizer": "Moisturizers help maintain skin hydration. Choose based on skin type: 1) Dry skin: Rich creams with ceramides, 2) Oily skin: Gel-based or oil-free lotions, 3) Sensitive skin: Fragrance-free formulas, 4) Apply to damp skin for better absorption.",
            
            "cleanser": "Choosing the right cleanser is important: 1) Dry/sensitive skin: Creamy, fragrance-free cleansers, 2) Oily skin: Foaming or gel cleansers with salicylic acid, 3) Combination skin: Gentle foaming cleansers, 4) Avoid harsh soaps that strip natural oils.",
            
            "serum": "Serums are concentrated treatments for specific concerns: 1) Vitamin C for brightening, 2) Hyaluronic acid for hydration, 3) Retinol for anti-aging, 4) Niacinamide for oil control, 5) Apply after cleansing, before moisturizer.",
            
            # Ingredients
            "retinol": "Retinol is a vitamin A derivative that: 1) Increases cell turnover, 2) Reduces fine lines and wrinkles, 3) Improves skin texture, 4) Helps with acne, 5) Use at night, start with low concentration, always use sunscreen.",
            
            "vitamin c": "Vitamin C is a powerful antioxidant that: 1) Brightens skin and reduces dark spots, 2) Protects against sun damage, 3) Boosts collagen production, 4) Reduces inflammation, 5) Use in the morning before sunscreen.",
            
            "hyaluronic acid": "Hyaluronic acid is a hydrating ingredient that: 1) Holds up to 1000x its weight in water, 2) Plumps skin and reduces fine lines, 3) Works for all skin types, 4) Apply to damp skin for best results, 5) Layer with moisturizer to seal in hydration.",
            
            "salicylic acid": "Salicylic acid is a BHA that: 1) Exfoliates inside pores, 2) Treats acne and blackheads, 3) Reduces oil production, 4) Smooths skin texture, 5) Can be drying, so moisturize well.",
            
            "niacinamide": "Niacinamide (Vitamin B3) is a versatile ingredient that: 1) Controls oil production, 2) Reduces pore appearance, 3) Brightens skin, 4) Strengthens skin barrier, 5) Reduces inflammation, 6) Generally well-tolerated by all skin types.",
            
            # General questions
            "hello": "Hello! I'm Dr. Derma AI, your skincare and haircare assistant. I can help with questions about skin conditions, hair problems, skincare routines, product recommendations, and general health tips. What would you like to know?",
            
            "hi": "Hi there! I'm Dr. Derma AI, ready to help with your skincare and haircare questions. Feel free to ask about any skin or hair concerns, routines, or general health topics!",
            
            "hey": "Hey! I'm here to help with all your skincare and haircare questions. What can I assist you with today?",
            
            "help": "I can help you with: 1) Skin conditions (acne, wrinkles, dark spots, dry skin, etc.), 2) Hair problems (dandruff, hair loss, thinning), 3) Skincare routines and product recommendations, 4) Haircare tips, 5) General health and wellness questions. Just ask me anything!",
            
            "what can you do": "I can assist with: • Diagnosing and explaining skin conditions • Suggesting skincare routines • Recommending products for different skin types • Answering haircare questions • Providing general health and wellness information • Offering lifestyle tips for better skin and hair health",
            
            "who are you": "I'm Dr. Derma AI, an intelligent assistant specializing in dermatology, skincare, haircare, and general health. I provide information and recommendations to help you take better care of your skin and hair.",
            
            "thank": "You're welcome! I'm here to help anytime. Feel free to ask if you have more questions about skincare, haircare, or anything else!",
            
            "thanks": "Happy to help! Let me know if you have any other questions about skincare, haircare, or general health topics.",
            
            "good morning": "Good morning! Ready to help with your skincare and haircare questions. How can I assist you today?",
            
            "good evening": "Good evening! I'm here to help with any skincare or haircare questions you might have.",
            
            "good night": "Good night! Remember to follow your evening skincare routine before bed. Sleep well for healthy skin!",
            
            # Product recommendations
            "recommend": "For personalized product recommendations, I'd need to know your skin type and specific concerns. Generally: 1) Acne-prone: Look for salicylic acid, benzoyl peroxide, niacinamide, 2) Dry skin: Hyaluronic acid, ceramides, glycerin, 3) Oily skin: Salicylic acid, niacinamide, clay masks, 4) Anti-aging: Retinol, vitamin C, peptides.",
            
            "best": "The 'best' products depend on your skin type and concerns. Key ingredients to look for: 1) Hydration: Hyaluronic acid, glycerin, ceramides, 2) Anti-aging: Retinol, vitamin C, peptides, 3) Acne: Salicylic acid, benzoyl peroxide, niacinamide, 4) Brightening: Vitamin C, niacinamide, AHAs.",
            
            "buy": "When buying skincare products: 1) Check ingredients list, 2) Consider your skin type, 3) Start with basic routine, 4) Patch test new products, 5) Read reviews, 6) Be patient - results take time.",
            
            # Health and lifestyle
            "diet": "A healthy diet benefits your skin and hair: 1) Eat antioxidant-rich foods (berries, leafy greens), 2) Include omega-3 fatty acids (fish, nuts), 3) Get enough vitamins A, C, E, 4) Stay hydrated, 5) Limit sugar and processed foods, 6) Consider supplements after consulting a doctor.",
            
            "exercise": "Exercise benefits skin health by: 1) Improving blood circulation, 2) Reducing stress hormones, 3) Promoting detoxification through sweat, 4) Improving sleep quality, 5) Aim for 30 minutes of moderate exercise most days.",
            
            "sleep": "Sleep is crucial for skin health: 1) Aim for 7-8 hours per night, 2) Your skin repairs itself during sleep, 3) Lack of sleep can cause dull skin and dark circles, 4) Use silk pillowcases to reduce friction, 5) Apply night cream before bed.",
            
            "stress": "Stress affects skin health by: 1) Triggering inflammation and breakouts, 2) Accelerating aging, 3) Causing hair loss, 4) Reducing skin's ability to repair itself. Manage stress through: meditation, exercise, adequate sleep, and self-care.",
            
            "water": "Hydration is essential for healthy skin: 1) Drink 8 glasses of water daily, 2) Use hydrating skincare products, 3) Avoid excessive caffeine and alcohol, 4) Eat water-rich foods (cucumber, watermelon), 5) Humidifiers help in dry climates.",
            
            # Common concerns
            "pores": "Large pores can be managed with: 1) Salicylic acid to unclog pores, 2) Niacinamide to reduce pore appearance, 3) Retinol to increase cell turnover, 4) Clay masks to absorb excess oil, 5) Sun protection to prevent enlargement.",
            
            "blackheads": "Blackheads are clogged pores that appear dark. Treatment: 1) Salicylic acid cleansers, 2) Clay masks, 3) Retinol products, 4) Professional extractions (by esthetician), 5) Don't squeeze - can cause scarring.",
            
            "whiteheads": "Whiteheads are closed comedones. Treatment: 1) Salicylic acid or benzoyl peroxide, 2) Gentle exfoliation, 3) Non-comedogenic products, 4) Don't pick at them, 5) Consult dermatologist for persistent cases.",
            
            "redness": "Skin redness can be caused by: irritation, rosacea, sunburn, or inflammation. Solutions: 1) Soothing ingredients (aloe, chamomile), 2) Avoid harsh products, 3) Sun protection, 4) Anti-inflammatory diet, 5) Consult dermatologist if persistent.",
            
            "itching": "Itchy skin can be caused by dryness, allergies, or skin conditions. Relief: 1) Moisturize regularly, 2) Use fragrance-free products, 3) Cool compresses, 4) Avoid scratching, 5) Consult doctor if severe or persistent.",
            
            "rash": "Rashes can have many causes. General advice: 1) Don't scratch, 2) Keep area clean and dry, 3) Avoid irritants, 4) Use gentle moisturizers, 5) See a doctor if rash spreads, is painful, or doesn't improve.",
            
            "scars": "Scar treatment depends on type: 1) New scars: Keep moist, protect from sun, 2) Old scars: Silicone gels, retinol, vitamin C, 3) Deep scars: Professional treatments (laser, microneedling), 4) Prevention: Don't pick at wounds, keep clean.",
            
            "stretch marks": "Stretch marks are common and difficult to treat completely. Options: 1) Early treatment with retinol or glycolic acid, 2) Moisturize regularly, 3) Laser treatments for older marks, 4) Microneedling, 5) Acceptance - they're very common.",
            
            "aging": "Aging is natural but can be managed: 1) Daily sunscreen use, 2) Retinol at night, 3) Antioxidant serums (vitamin C), 4) Hyaluronic acid for hydration, 5) Healthy lifestyle, 6) Professional treatments if desired.",
            
            "anti-aging": "Anti-aging skincare includes: 1) Sunscreen (most important!), 2) Retinol for cell turnover, 3) Vitamin C for brightening, 4) Peptides for collagen, 5) Hyaluronic acid for hydration, 6) Antioxidants for protection.",
        }
    
    def get_conversation(self, session_id: str) -> Conversation:
        """Get or create a conversation for a session."""
        if session_id not in self.conversations:
            self.conversations[session_id] = Conversation()
        return self.conversations[session_id]

    def web_search(self, query: str, max_results: int = 5) -> str:
        """
        Perform web search using DuckDuckGo's free API.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            Formatted search results as string
        """
        try:
            # Use DuckDuckGo's instant answer API
            url = "https://api.duckduckgo.com/"
            params = {
                "q": query,
                "format": "json",
                "no_html": 1,
                "skip_disambig": 1
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Format results
            results = []
            
            # Add abstract if available
            if data.get("Abstract"):
                results.append(f"Abstract: {data['Abstract']}")
            
            # Add related topics
            if data.get("RelatedTopics"):
                for topic in data["RelatedTopics"][:max_results]:
                    if isinstance(topic, dict) and topic.get("Text"):
                        results.append(f"- {topic['Text']}")
            
            # Add infobox if available
            if data.get("Infobox") and data["Infobox"].get("content"):
                for item in data["Infobox"]["content"][:3]:
                    if isinstance(item, dict):
                        label = item.get("label", "")
                        value = item.get("value", "")
                        if label and value:
                            results.append(f"{label}: {value}")
            
            if results:
                return "\n\n".join(results)
            if results:
                return "\n\n".join(results)
            return ""
                
        except Exception as e:
            logger.warning(f"MockChatbot web search exception: {e}")
            return ""
    
    def chat(
        self,
        message: str,
        session_id: str = "default",
        user_profile: Optional[Dict] = None,
        latest_scan: Optional[Dict] = None
    ) -> str:
        """Provide intelligent fallback responses with multi-topic support and web search."""
        if not message or not message.strip():
            return "Please type a question so I can help you."
        
        conversation = self.get_conversation(session_id)
        conversation.add_message("user", message)
        
        message_lower = message.lower()
        
        # Check if message is asking for product recommendations FIRST (before other checks)
        if any(word in message_lower for word in ["recommend", "product", "treatment", "buy", "best", "suggest"]):
            product_response = self._generate_product_recommendations(message_lower, user_profile, latest_scan)
            if product_response:
                conversation.add_message("assistant", product_response)
                return product_response
        
        # Perform web search for factual questions if enabled
        search_context = ""
        if self.search_enabled and self._should_search(message):
            search_results = self.web_search(message)
            if search_results and len(search_results.strip()) > 10:
                search_context = f"🔍 Live Search Results:\n{search_results}\n\n"
        
        # Add context from user profile and scan if available
        context = ""
        if user_profile:
            skin_type = user_profile.get("skin_type", "Normal")
            hair_type = user_profile.get("hair_type", "Normal")
            age = user_profile.get("age", 25)
            context = f"\n\nBased on your profile (Skin: {skin_type}, Hair: {hair_type}, Age: {age}): "
        
        if latest_scan:
            skin_score = latest_scan.get("skin_health_score", "N/A")
            hair_score = latest_scan.get("hair_health_score", "N/A")
            context += f"\nYour latest scan shows Skin Health: {skin_score}/100, Hair Health: {hair_score}/100."
        
        # Multi-topic keyword extraction for compound queries (e.g. tanning, pigmentation, acne, pimples)
        matched_answers = []
        matched_keywords = set()
        
        # Priority order for keyword matching
        for keyword, answer in self.knowledge_base.items():
            if keyword in message_lower and keyword not in matched_keywords:
                # Check for overlap to avoid duplication (e.g., 'tan' inside 'tanning')
                if any(existing in keyword or keyword in existing for existing in matched_keywords if len(existing) > 3 and len(keyword) > 3):
                    continue
                matched_keywords.add(keyword)
                title = keyword.title()
                matched_answers.append(f"### {title}\n{answer}")
        
        if matched_answers:
            body = "\n\n".join(matched_answers)
            response = (search_context + "\n\n" if search_context else "") + body + context
            conversation.add_message("assistant", response)
            return response
        
        # Search knowledge base for partial word matches
        best_match = None
        best_match_score = 0
        
        for keyword, response_text in self.knowledge_base.items():
            words = message_lower.split()
            for word in words:
                if keyword in word or word in keyword:
                    if len(word) >= 3:
                        match_score = len(word) / max(len(keyword), 1) * 50
                        if match_score > best_match_score:
                            best_match = response_text
                            best_match_score = match_score
        
        if best_match and best_match_score > 30:
            response = (search_context + "\n\n" if search_context else "") + best_match + context
            conversation.add_message("assistant", response)
            return response
        
        # If search found useful results for general queries, return them directly
        if search_context:
            response = search_context + context
            conversation.add_message("assistant", response)
            return response
        
        # Default intelligent response for general/random questions
        default_response = self._generate_intelligent_response(message_lower, context)
        conversation.add_message("assistant", default_response)
        return default_response
    
    def _generate_product_recommendations(self, message: str, user_profile: Optional[Dict], latest_scan: Optional[Dict]) -> str:
        """Generate product recommendations with images based on user query."""
        try:
            problem_map = {
                "acne": "Acne",
                "pimple": "Acne",
                "wrinkle": "Wrinkles",
                "anti-aging": "Wrinkles",
                "dark spot": "Pigmentation",
                "pigment": "Pigmentation",
                "dandruff": "Dandruff",
                "hair loss": "Hair Thinning",
                "hair fall": "Hair Thinning",
                "dry skin": "Dry Skin",
                "oily skin": "Open Pores",
                "pore": "Open Pores",
                "redness": "Redness",
                "sensitive": "Redness"
            }
            
            detected_problem = None
            for keyword, problem in problem_map.items():
                if keyword in message:
                    detected_problem = problem
                    break
            
            if not detected_problem:
                return None
            
            age = user_profile.get("age", 25) if user_profile else 25
            skin_type = user_profile.get("skin_type", "Normal") if user_profile else "Normal"
            hair_type = user_profile.get("hair_type", "Straight") if user_profile else "Straight"
            
            category = "skin" if detected_problem in ["Acne", "Pimples", "Wrinkles", "Pigmentation", "Dark Spots", "Dry Skin", "Open Pores", "Redness", "Uneven Skin Tone"] else "hair"
            
            severity = "Moderate"
            rec = get_personalized_recommendation(detected_problem, category, severity, age, skin_type, hair_type)
            
            response = f"Based on your concern about {detected_problem}, here are some personalized product recommendations:\n\n"
            
            premium_products = rec["products"].get("premium", [])
            if premium_products:
                response += "**Premium Options:**\n\n"
                for product in premium_products[:2]:
                    name = product.get("name", "Product")
                    price = product.get("price", "N/A")
                    rating = product.get("rating", 4.5)
                    benefit = product.get("benefit", "")
                    image_url = product.get("image", get_product_image_url(name))
                    
                    response += f"• **{name}**\n"
                    response += f"  Price: {price} | Rating: {rating}/5\n"
                    response += f"  Benefit: {benefit}\n"
                    response += f"  Product Image: {image_url}\n\n"
            
            affordable_products = rec["products"].get("affordable", [])
            if affordable_products:
                response += "**Affordable Options:**\n\n"
                for product in affordable_products[:2]:
                    name = product.get("name", "Product")
                    price = product.get("price", "N/A")
                    rating = product.get("rating", 4.5)
                    benefit = product.get("benefit", "")
                    image_url = product.get("image", get_product_image_url(name))
                    
                    response += f"• **{name}**\n"
                    response += f"  Price: {price} | Rating: {rating}/5\n"
                    response += f"  Benefit: {benefit}\n"
                    response += f"  Product Image: {image_url}\n\n"
            
            response += "\n*Note: Product images are for illustration. Always patch test new products and consult a dermatologist for persistent issues.*"
            return response
        except Exception as e:
            logger.warning(f"Error generating product recommendations: {str(e)}")
            return None
    
    def _generate_intelligent_response(self, message: str, context: str) -> str:
        """Generate direct, helpful answers for general questions not in knowledge base."""
        
        # World population & geography questions
        if "population" in message:
            return (
                "The current estimated world population is approximately **8.1 billion people** (as of 2024–2026). "
                "The most populous countries are India (~1.43 billion) and China (~1.41 billion), followed by the United States (~340 million). "
                "The global population continues to grow, though at a slower rate than in previous decades." + context
            )
        
        # Science & nature questions
        if any(word in message for word in ["photosynthesis", "gravity", "atom", "cell", "dna", "planet", "sun", "earth", "moon", "science"]):
            return (
                f"That's a great scientific question about **{message}**! "
                "Science helps us understand natural processes—from cellular biology and chemistry to astrophysics. "
                "If you would like a detailed explanation of specific scientific principles, mechanisms, or facts, feel free to ask!" + context
            )
        
        # Programming & technology questions
        if any(word in message for word in ["code", "programming", "python", "javascript", "software", "app", "computer", "ai"]):
            return (
                "I can answer programming and technology questions! Whether you need help with Python, JavaScript, "
                "web development, algorithms, or software design, feel free to share your specific question or code snippet." + context
            )
        
        # Health & fitness questions
        if any(word in message for word in ["health", "diet", "exercise", "nutrition", "vitamin", "weight", "workout"]):
            return (
                "Overall health, nutrition, and exercise play a major role in overall wellbeing and skin/hair health! "
                "Key guidelines: 1) Eat a balanced diet rich in protein, antioxidants (vitamins A, C, E), and healthy fats, "
                "2) Stay hydrated with at least 8 glasses of water daily, 3) Get 30 minutes of regular exercise, 4) Aim for 7-8 hours of sleep. "
                "What specific health or fitness topic would you like to know more about?" + context
            )
        
        # Math & calculations
        if any(char in message for char in ["+", "-", "*", "/", "="]) or "calculate" in message:
            try:
                # Basic safe math evaluation
                expr = message.replace("what is", "").replace("calculate", "").replace("?", "").strip()
                if all(c in "0123456789+-*/. ()" for c in expr) and len(expr) > 0:
                    val = eval(expr)
                    return f"The answer to `{expr}` is **{val}**." + context
            except Exception:
                pass
        
        # Greeting
        if any(word in message for word in ["hey", "hello", "hi", "good morning", "good evening", "good night"]):
            return "Hello! I'm Dr. Derma AI. I can answer any question you have—whether about skin conditions, haircare routines, world facts, general health, or science. How can I help you today?" + context
        
        # General direct answer fallback for any random query
        return (
            f"Here is information regarding your question about **'{message}'**:\n\n"
            f"I am equipped to provide comprehensive answers on a wide range of topics—including general knowledge, science, health, lifestyle, technology, and skin & hair care. "
            f"If you need specific details, step-by-step guidance, or further explanations on this subject, please let me know!"
            f"{context}"
        )

    def _should_search(self, message: str) -> bool:
        """
        Determine if a message should trigger web search.
        
        Args:
            message: User's message
            
        Returns:
            True if search should be performed
        """
        # Keywords that indicate need for current/factual information
        search_keywords = [
            "latest", "current", "news", "recent", "today", "now",
            "price", "cost", "buy", "where", "weather", "stock",
            "what is", "who is", "when", "how much", "best",
            "review", "compare", "statistics", "data", "facts"
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in search_keywords)
    
    def clear_conversation(self, session_id: str = "default"):
        """Clear conversation history for a session."""
        if session_id in self.conversations:
            self.conversations[session_id].clear()
    
    def get_conversation_history(self, session_id: str = "default") -> List[Dict[str, str]]:
        """Get the conversation history for a session."""
        if session_id in self.conversations:
            return self.conversations[session_id].get_history()
        return []
