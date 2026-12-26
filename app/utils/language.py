import re

def detect_language(text: str) -> str:
    text = text.lower()

    if re.search(r'[\u0B80-\u0BFF]', text):
        return "ta"

    if re.search(r'[\u0900-\u097F]', text):
        return "hi"

    hinglish_words = [
        "kal", "haan", "nahi", "chahiye",
        "karna", "bhejo", "ghar", "bhai"
    ]

    if any(word in text for word in hinglish_words):
        return "hinglish"

    return "en"


def get_greeting(language: str) -> str:
    greetings = {
        "en": "Hello! We noticed your delivery could not be completed. How can we help?",
        "hi": "नमस्ते! आपकी डिलीवरी पूरी नहीं हो पाई। हम आपकी कैसे मदद कर सकते हैं?",
        "hinglish": "Namaste! Aapki delivery complete nahi ho payi. Hum kaise help kar sakte hain?",
        "ta": "வணக்கம்! உங்கள் டெலிவரி முடிக்க முடியவில்லை. நாங்கள் எப்படி உதவலாம்?"
    }

    return greetings.get(language, greetings["en"])
