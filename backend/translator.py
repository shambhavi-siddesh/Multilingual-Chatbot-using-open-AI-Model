from deep_translator import GoogleTranslator

def translate_to_en(text: str) -> tuple[str, str]:
    """
    Translates input text to English and returns both the translated text and detected source language name.
    """
    try:
        translator = GoogleTranslator(source='auto', target='en')
        translated = translator.translate(text)
        detected_lang = translator.get_source_language()
        return translated, detected_lang
    except Exception:
        return text, "unknown"  # fallback

def translate_from_en(text: str, target_lang: str) -> str:
    """
    Translates English text to the target language using its name or code.
    """
    try:
        # Convert "Hindi" → "hi", "Kannada" → "kn", "Telugu" → "te"
        lang_dict = GoogleTranslator().get_supported_languages(as_dict=True)
        lang_code = lang_dict.get(target_lang.lower(), "en")
        return GoogleTranslator(source='en', target=lang_code).translate(text)
    except Exception:
        return text  # fallback