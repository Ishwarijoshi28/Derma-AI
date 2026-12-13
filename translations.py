"""
Translation Manager for DermaVision AI
Handles multilingual support for 11 languages using JSON translation files.
"""

import json
import os
from typing import Dict, Optional

class TranslationManager:
    """Manages translations for the application."""
    
    def __init__(self, locales_dir: str = "locales"):
        """Initialize translation manager.
        
        Args:
            locales_dir: Directory containing translation JSON files
        """
        self.locales_dir = locales_dir
        self.current_language = "en"
        self.translations: Dict[str, Dict] = {}
        self._load_translations()
    
    def _load_translations(self):
        """Load all available translation files."""
        if not os.path.exists(self.locales_dir):
            os.makedirs(self.locales_dir, exist_ok=True)
            return
        
        for filename in os.listdir(self.locales_dir):
            if filename.endswith('.json'):
                lang_code = filename.replace('.json', '')
                filepath = os.path.join(self.locales_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        self.translations[lang_code] = json.load(f)
                except Exception as e:
                    print(f"Error loading translation file {filename}: {e}")
    
    def set_language(self, language: str):
        """Set the current language.
        
        Args:
            language: Language code (e.g., 'en', 'hi', 'mr')
        """
        if language in self.translations:
            self.current_language = language
        else:
            print(f"Language {language} not found, falling back to English")
            self.current_language = "en"
    
    def get(self, key: str, default: Optional[str] = None) -> str:
        """Get translation for a key.
        
        Args:
            key: Translation key in dot notation (e.g., 'app.title')
            default: Default value if key not found
            
        Returns:
            Translated string or default/key if not found
        """
        keys = key.split('.')
        current = self.translations.get(self.current_language, {})
        
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                # Try English as fallback
                if self.current_language != "en":
                    current = self.translations.get("en", {})
                    for k in keys:
                        if isinstance(current, dict) and k in current:
                            current = current[k]
                        else:
                            return default if default is not None else key
                    return current if isinstance(current, str) else key
                return default if default is not None else key
        
        return current if isinstance(current, str) else (default if default is not None else key)
    
    def t(self, key: str, **kwargs) -> str:
        """Get translation with formatting support.
        
        Args:
            key: Translation key
            **kwargs: Format arguments
            
        Returns:
            Formatted translated string
        """
        text = self.get(key)
        try:
            return text.format(**kwargs)
        except (KeyError, AttributeError):
            return text
    
    def get_available_languages(self) -> Dict[str, str]:
        """Get list of available languages.
        
        Returns:
            Dictionary mapping language names to codes
        """
        language_names = {
            "en": "English",
            "hi": "Hindi",
            "mr": "Marathi",
            "gu": "Gujarati",
            "ta": "Tamil",
            "te": "Telugu",
            "kn": "Kannada",
            "ml": "Malayalam",
            "pa": "Punjabi",
            "bn": "Bengali",
            "ur": "Urdu"
        }
        
        return {lang_name: code for code, lang_name in language_names.items() 
                if code in self.translations}


# Global translation manager instance
_translation_manager: Optional[TranslationManager] = None

def get_translation_manager() -> TranslationManager:
    """Get or create the global translation manager instance."""
    global _translation_manager
    if _translation_manager is None:
        _translation_manager = TranslationManager()
    return _translation_manager

def t(key: str, **kwargs) -> str:
    """Convenience function to get translation.
    
    Args:
        key: Translation key
        **kwargs: Format arguments
        
    Returns:
        Translated string
    """
    # Try to get session state translation manager first
    try:
        import streamlit as st
        if "translation_manager" in st.session_state:
            return st.session_state.translation_manager.t(key, **kwargs)
    except:
        pass
    # Fall back to global manager
    return get_translation_manager().t(key, **kwargs)

def set_language(language: str):
    """Set the current language.
    
    Args:
        language: Language code
    """
    # Update both global and session state managers
    get_translation_manager().set_language(language)
