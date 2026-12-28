from __future__ import annotations

LANGUAGES: dict[str, str] = {
    "Auto Detect": "auto",
    "English": "en",
    "Hindi": "hi",
    "Punjabi": "pa",
    "Bengali": "bn",
    "Marathi": "mr",
    "Tamil": "ta",
    "Telugu": "te",
    "Gujarati": "gu",
    "Urdu": "ur",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Arabic": "ar",
    "Japanese": "ja",
    "Korean": "ko",
    "Chinese (Simplified)": "zh-CN",
    "Turkish": "tr",
    "Dutch": "nl",
    "Indonesian": "id",
}

TARGET_LANGUAGES: dict[str, str] = {k: v for k, v in LANGUAGES.items() if v != "auto"}

TTS_CODE_MAP: dict[str, str] = {
    "zh-CN": "zh-cn",
}

DEFAULT_PHRASEBOOK: list[dict[str, str]] = [
    {"category": "Greeting", "phrase": "Hello, how are you doing today?"},
    {"category": "Travel", "phrase": "Could you please tell me the way to the nearest metro station?"},
    {"category": "Work", "phrase": "Thank you for the update. I will review this and get back to you today."},
    {"category": "Support", "phrase": "Please share a screenshot of the error so we can resolve it quickly."},
    {"category": "Daily", "phrase": "I am learning a new language and practicing every day."},
]


def normalize_lang_code(code: str) -> str:
    cleaned = code.strip()
    if not cleaned:
        raise ValueError("Language code cannot be empty.")
    if cleaned in LANGUAGES.values():
        return cleaned
    lower = cleaned.lower()
    for name, val in LANGUAGES.items():
        if name.lower() == lower or val.lower() == lower:
            return val
    raise ValueError(f"Unsupported language code: {code}")


def tts_lang_code(code: str) -> str:
    return TTS_CODE_MAP.get(code, code.lower())
