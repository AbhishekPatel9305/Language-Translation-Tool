from __future__ import annotations

import re
from dataclasses import dataclass
from io import BytesIO
from typing import Callable

from .languages import normalize_lang_code, tts_lang_code

TranslateFn = Callable[[str, str, str], str]


@dataclass
class TranslationResult:
    source_text: str
    translated_text: str
    source_lang: str
    target_lang: str
    engine: str
    protected_terms_applied: int


def parse_glossary(raw: str) -> dict[str, str]:
    """Parse glossary lines formatted as `term` (keep verbatim) or `term => replacement`."""
    mapping: dict[str, str] = {}
    for line in raw.splitlines():
        item = line.strip()
        if not item:
            continue
        if "=>" in item:
            src, dst = item.split("=>", 1)
            if src.strip():
                mapping[src.strip()] = dst.strip() or src.strip()
        else:
            mapping[item] = item
    return mapping


def apply_glossary_mask(text: str, glossary: dict[str, str]) -> tuple[str, dict[str, str]]:
    """Replace glossary terms with opaque placeholders before translation."""
    masked = text
    placeholders: dict[str, str] = {}
    sorted_terms = sorted(glossary.items(), key=lambda kv: len(kv[0]), reverse=True)
    for idx, (term, replacement) in enumerate(sorted_terms):
        pattern = re.compile(re.escape(term), re.IGNORECASE)
        if pattern.search(masked):
            token = f"__GLS{idx}__"
            masked = pattern.sub(token, masked)
            placeholders[token] = replacement
    return masked, placeholders


def restore_glossary_mask(text: str, placeholders: dict[str, str]) -> str:
    restored = text
    for token, replacement in placeholders.items():
        restored = re.sub(re.escape(token), replacement, restored, flags=re.IGNORECASE)
    return restored


def text_stats(source_text: str, translated_text: str) -> dict[str, float | int]:
    src_words = len(source_text.split())
    dst_words = len(translated_text.split())
    src_chars = len(source_text)
    dst_chars = len(translated_text)
    expansion = round(dst_chars / src_chars, 2) if src_chars else 1.0
    return {
        "source_chars": src_chars,
        "target_chars": dst_chars,
        "source_words": src_words,
        "target_words": dst_words,
        "expansion_ratio": expansion,
    }


def _google_translate(text: str, src: str, dest: str) -> str:
    from deep_translator import GoogleTranslator

    return GoogleTranslator(source=src, target=dest).translate(text)


def _mymemory_translate(text: str, src: str, dest: str) -> str:
    from deep_translator import MyMemoryTranslator

    src_code = "en" if src == "auto" else src
    return MyMemoryTranslator(source=src_code, target=dest).translate(text)


def translate_text(
    text: str,
    source_lang: str,
    target_lang: str,
    glossary: dict[str, str] | None = None,
    engines: list[tuple[str, TranslateFn]] | None = None,
) -> TranslationResult:
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Input text cannot be empty.")

    src = normalize_lang_code(source_lang)
    dest = normalize_lang_code(target_lang)
    if dest == "auto":
        raise ValueError("Target language cannot be 'auto'.")

    masked, placeholders = apply_glossary_mask(cleaned, glossary or {})

    active_engines = engines or [
        ("Google Translate", _google_translate),
        ("MyMemory Fallback", _mymemory_translate),
    ]

    last_err: Exception | None = None
    for engine_name, fn in active_engines:
        try:
            raw_output = fn(masked, src, dest)
            if not raw_output:
                raise RuntimeError("Empty translation returned.")
            final_output = restore_glossary_mask(raw_output, placeholders)
            return TranslationResult(
                source_text=cleaned,
                translated_text=final_output,
                source_lang=src,
                target_lang=dest,
                engine=engine_name,
                protected_terms_applied=len(placeholders),
            )
        except Exception as exc:
            last_err = exc

    raise RuntimeError(f"All translation engines failed: {last_err}")


def translate_batch(
    lines: list[str],
    source_lang: str,
    target_lang: str,
    glossary: dict[str, str] | None = None,
    engines: list[tuple[str, TranslateFn]] | None = None,
) -> list[TranslationResult]:
    results: list[TranslationResult] = []
    for line in lines:
        if not line.strip():
            continue
        results.append(
            translate_text(
                line,
                source_lang=source_lang,
                target_lang=target_lang,
                glossary=glossary,
                engines=engines,
            )
        )
    return results


def build_audio_bytes(text: str, language_code: str) -> bytes:
    from gtts import gTTS

    audio_buffer = BytesIO()
    gTTS(text=text, lang=tts_lang_code(language_code)).write_to_fp(audio_buffer)
    audio_buffer.seek(0)
    return audio_buffer.read()
