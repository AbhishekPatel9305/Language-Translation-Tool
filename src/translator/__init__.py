"""LinguaStudio — Multilingual Translation & Voice Studio."""

from .languages import DEFAULT_PHRASEBOOK, LANGUAGES, TARGET_LANGUAGES, normalize_lang_code
from .service import (
    TranslationResult,
    apply_glossary_mask,
    build_audio_bytes,
    parse_glossary,
    restore_glossary_mask,
    text_stats,
    translate_batch,
    translate_text,
)

__all__ = [
    "DEFAULT_PHRASEBOOK",
    "LANGUAGES",
    "TARGET_LANGUAGES",
    "TranslationResult",
    "apply_glossary_mask",
    "build_audio_bytes",
    "normalize_lang_code",
    "parse_glossary",
    "restore_glossary_mask",
    "text_stats",
    "translate_batch",
    "translate_text",
]
