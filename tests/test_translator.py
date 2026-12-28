from __future__ import annotations

import pytest

from src.translator import (
    apply_glossary_mask,
    normalize_lang_code,
    parse_glossary,
    restore_glossary_mask,
    text_stats,
    translate_batch,
    translate_text,
)


def test_parse_and_mask_glossary() -> None:
    rules = parse_glossary("Streamlit\nAI => Artificial Intelligence\n")
    masked, placeholders = apply_glossary_mask("Build apps with Streamlit and AI", rules)
    assert "Streamlit" not in masked
    restored = restore_glossary_mask(masked, placeholders)
    assert "Streamlit" in restored
    assert "Artificial Intelligence" in restored


def test_translate_uses_fallback_engine_when_primary_fails() -> None:
    def broken_engine(text: str, src: str, dest: str) -> str:
        raise ConnectionError("Primary down")

    def backup_engine(text: str, src: str, dest: str) -> str:
        return f"[{dest}] {text}"

    res = translate_text(
        "Hello Streamlit",
        source_lang="en",
        target_lang="hi",
        glossary={"Streamlit": "Streamlit"},
        engines=[("Primary", broken_engine), ("Backup", backup_engine)],
    )
    assert res.engine == "Backup"
    assert res.translated_text == "[hi] Hello Streamlit"
    assert res.protected_terms_applied == 1


def test_translate_batch_skips_blank_lines() -> None:
    res = translate_batch(
        ["Hello", "   ", "World"],
        source_lang="en",
        target_lang="es",
        engines=[("Stub", lambda t, s, d: t.upper())],
    )
    assert [r.translated_text for r in res] == ["HELLO", "WORLD"]


def test_validation_and_stats() -> None:
    with pytest.raises(ValueError, match="empty"):
        translate_text("   ", "en", "hi")
    with pytest.raises(ValueError, match="Target language"):
        translate_text("hello", "en", "auto")
    assert normalize_lang_code("Hindi") == "hi"
    stats = text_stats("Hello world", "Hola mundo!!")
    assert stats["source_words"] == 2
    assert stats["expansion_ratio"] > 1.0
