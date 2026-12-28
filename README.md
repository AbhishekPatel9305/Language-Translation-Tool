# LinguaStudio — Multilingual Translation & Voice Studio

Modern **Streamlit** translation studio supporting 25+ world and Indian languages with automatic engine fallback, custom glossary term protection, batch document translation, and downloadable MP3 speech synthesis.

> Upgraded from legacy `googletrans==4.0.0-rc1` (broken on modern Python/httpx) to **`deep-translator`** with automatic `Google Translate → MyMemory` failover.

## Features
- **25+ Languages:** English, Hindi, Punjabi, Bengali, Marathi, Tamil, Telugu, Gujarati, Urdu, Spanish, French, German, Arabic, Japanese, Korean, Chinese, and more.
- **Automatic Fallback:** Seamlessly fails over from Google Translate to MyMemory if an engine errors.
- **Custom Glossary Protection:** Mask brand names or apply forced `term => replacement` rules so technical words stay intact.
- **Voice Output:** Play and download MP3 audio synthesized via `gTTS`.
- **Batch `.txt` Translation:** Translate documents line-by-line and export results as CSV.
- **Session History & Export:** Export full translation logs as CSV or JSON.
- **Automated Tests & CI:** Deterministic mocked `pytest` suite running on GitHub Actions.

## Quickstart

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Run Tests

```bash
pytest -v
```

## Deployment

- **Streamlit Community Cloud (free):** [Deploy app.py](https://share.streamlit.io/deploy?repository=AbhishekPatel9305/Language-Translation-Tool&branch=main&mainModule=app.py)
- **Render (Docker):** [Deploy to Render](https://render.com/deploy?repo=https://github.com/AbhishekPatel9305/Language-Translation-Tool)
- **Local Docker:**

```bash
docker build -t language-translation-tool .
docker run --rm -p 8501:8501 language-translation-tool
```
