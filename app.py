from __future__ import annotations

import json
from datetime import datetime

import pandas as pd
import streamlit as st

from src.translator import (
    DEFAULT_PHRASEBOOK,
    LANGUAGES,
    TARGET_LANGUAGES,
    build_audio_bytes,
    parse_glossary,
    text_stats,
    translate_batch,
    translate_text,
)

st.set_page_config(
    page_title="LinguaStudio — Translation & Voice",
    page_icon="🌐",
    layout="wide",
)

if "history" not in st.session_state:
    st.session_state.history = []
if "glossary_text" not in st.session_state:
    st.session_state.glossary_text = "Streamlit\nPython\nAPI"

st.title("LinguaStudio")
st.caption("25+ world & Indian languages, automatic engine fallback, glossary protection, batch documents & MP3 voice synthesis.")

tab_main, tab_batch, tab_phrase, tab_history = st.tabs(
    ["Translate & Voice", "Batch Document", "Phrasebook & Glossary", "History & Export"]
)

with tab_main:
    c1, c2 = st.columns(2)
    with c1:
        src_name = st.selectbox("Source language", list(LANGUAGES.keys()), index=0)
    with c2:
        dst_name = st.selectbox("Target language", list(TARGET_LANGUAGES.keys()), index=1)

    text_input = st.text_area(
        "Source text",
        height=170,
        placeholder="Type or paste text in English, Hindi, Punjabi, Spanish, French...",
    )
    use_glossary = st.checkbox("Protect custom glossary terms during translation", value=True)

    if st.button("Translate & Generate Audio", type="primary", use_container_width=True):
        if not text_input.strip():
            st.warning("Please enter text to translate.")
        else:
            glossary = parse_glossary(st.session_state.glossary_text) if use_glossary else {}
            try:
                result = translate_text(
                    text_input,
                    source_lang=LANGUAGES[src_name],
                    target_lang=TARGET_LANGUAGES[dst_name],
                    glossary=glossary,
                )
                stats = text_stats(result.source_text, result.translated_text)
                st.session_state.history.insert(
                    0,
                    {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "source_lang": src_name,
                        "target_lang": dst_name,
                        "engine": result.engine,
                        "source_text": result.source_text,
                        "translated_text": result.translated_text,
                    },
                )

                out_l, out_r = st.columns(2)
                with out_l:
                    st.subheader("Original")
                    st.text_area("Original", value=result.source_text, height=150, disabled=True, label_visibility="collapsed")
                with out_r:
                    st.subheader(f"Translated ({dst_name})")
                    st.text_area("Translated", value=result.translated_text, height=150, label_visibility="collapsed")

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Engine", result.engine)
                m2.metric("Source Words", stats["source_words"])
                m3.metric("Target Words", stats["target_words"])
                m4.metric("Length Ratio", f"{stats['expansion_ratio']}x")

                if result.protected_terms_applied:
                    st.info(f"Protected {result.protected_terms_applied} glossary term(s) from mistranslation.")

                try:
                    audio_bytes = build_audio_bytes(result.translated_text, result.target_lang)
                    st.audio(audio_bytes, format="audio/mp3")
                    st.download_button(
                        "Download MP3 Audio",
                        data=audio_bytes,
                        file_name=f"translation_{result.target_lang}.mp3",
                        mime="audio/mpeg",
                    )
                except Exception as audio_exc:
                    st.warning(f"Translation succeeded, but voice synthesis is unavailable for this language: {audio_exc}")
            except Exception as exc:
                st.error(f"Translation error: {exc}")

with tab_batch:
    st.subheader("Translate a .TXT File Line-by-Line")
    bc1, bc2 = st.columns(2)
    with bc1:
        b_src = st.selectbox("Batch source language", list(LANGUAGES.keys()), index=0, key="b_src")
    with bc2:
        b_dst = st.selectbox("Batch target language", list(TARGET_LANGUAGES.keys()), index=1, key="b_dst")

    uploaded = st.file_uploader("Upload UTF-8 .txt file (up to 40 non-empty lines)", type=["txt"])
    if uploaded is not None and st.button("Translate File", type="primary"):
        raw_lines = uploaded.getvalue().decode("utf-8", errors="ignore").splitlines()
        lines = [ln for ln in raw_lines if ln.strip()][:40]
        if not lines:
            st.warning("Uploaded file has no text lines.")
        else:
            glossary = parse_glossary(st.session_state.glossary_text)
            with st.spinner(f"Translating {len(lines)} lines..."):
                results = translate_batch(
                    lines,
                    source_lang=LANGUAGES[b_src],
                    target_lang=TARGET_LANGUAGES[b_dst],
                    glossary=glossary,
                )
            rows = [
                {
                    "Source": r.source_text,
                    "Translation": r.translated_text,
                    "Engine": r.engine,
                }
                for r in results
            ]
            batch_df = pd.DataFrame(rows)
            st.dataframe(batch_df, use_container_width=True, hide_index=True)
            st.download_button(
                "Download Translated CSV",
                data=batch_df.to_csv(index=False).encode("utf-8"),
                file_name=f"batch_translation_{TARGET_LANGUAGES[b_dst]}.csv",
                mime="text/csv",
            )

with tab_phrase:
    left, right = st.columns(2)
    with left:
        st.subheader("Custom Glossary (Keep Terms Intact)")
        st.caption("One entry per line: `BrandName` (keep verbatim) or `term => replacement`.")
        st.session_state.glossary_text = st.text_area(
            "Glossary rules",
            value=st.session_state.glossary_text,
            height=200,
        )
    with right:
        st.subheader("Quick Starter Phrasebook")
        st.dataframe(pd.DataFrame(DEFAULT_PHRASEBOOK), use_container_width=True, hide_index=True)

with tab_history:
    st.subheader("Session Translation History")
    if not st.session_state.history:
        st.info("No translations yet in this session.")
    else:
        hist_df = pd.DataFrame(st.session_state.history)
        st.dataframe(hist_df, use_container_width=True, hide_index=True)
        e1, e2, e3 = st.columns(3)
        with e1:
            st.download_button(
                "Export CSV",
                data=hist_df.to_csv(index=False).encode("utf-8"),
                file_name="translation_history.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with e2:
            st.download_button(
                "Export JSON",
                data=json.dumps(st.session_state.history, indent=2, ensure_ascii=False).encode("utf-8"),
                file_name="translation_history.json",
                mime="application/json",
                use_container_width=True,
            )
        with e3:
            if st.button("Clear History", use_container_width=True):
                st.session_state.history = []
                st.rerun()
