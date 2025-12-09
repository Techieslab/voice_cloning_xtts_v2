# app/utils.py
import re
import time
from pathlib import Path
import subprocess
import sys

# PDF extraction
import fitz  # PyMuPDF

# language detect
from langdetect import detect, LangDetectException



# optional online fallback translator
try:
    from deep_translator import GoogleTranslator
    DEEP_TRANSLATOR_AVAILABLE = True
except Exception:
    DEEP_TRANSLATOR_AVAILABLE = False

# audio libs
import soundfile as sf
import librosa
import numpy as np

def extract_text_from_pdf(pdf_path: str) -> str:
    try:
        doc = fitz.open(pdf_path)
        pages = []
        for page in doc:
            pages.append(page.get_text())
        doc.close()
        text = "\n".join(pages)
        text = re.sub(r"\s+", " ", text).strip()
        return text
    except Exception as e:
        print("[extract_text_from_pdf] error:", e)
        return ""

def detect_language(text: str) -> str:
    try:
        code = detect(text)
        return code
    except LangDetectException:
        return "en"
    except Exception as e:
        print("[detect_language] error:", e)
        return "en"

from deep_translator import GoogleTranslator

def translate_text_offline(text: str, target_lang: str) -> str:
    """
    Always translate using Google Translate (online).
    If translation fails, return original text.
    """
    if not text.strip():
        return text

    try:
        translated = GoogleTranslator(source="auto", target=target_lang).translate(text)
        if translated:
            return translated
        return text
    except Exception as e:
        print("[translation error]", e)
        print(text)
        return text



def chunk_text(text: str, lang: str = "en", max_chars_override: int | None = None):
    limits = {
        "hi": 150,
        "zh": 150,
        "ja": 150,
        "ko": 150,
        "default": 300,
    }
    max_len = max_chars_override if max_chars_override else limits.get(lang, limits["default"])

    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []

    words = text.split(" ")
    chunks = []
    current = []
    cur_len = 0
    for w in words:
        wlen = len(w) + (1 if cur_len > 0 else 0)
        if cur_len + wlen > max_len and current:
            chunks.append(" ".join(current).strip())
            current = [w]
            cur_len = len(w)
        else:
            current.append(w)
            cur_len += wlen
    if current:
        chunks.append(" ".join(current).strip())
    return chunks

def safe_convert_to_wav(in_path: Path, out_path: Path, sr: int = 22050):
    in_path = Path(in_path)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        ffmpeg_cmd = ["ffmpeg", "-y", "-i", str(in_path), "-ac", "1", "-ar", str(sr), "-sample_fmt", "s16", str(out_path)]
        subprocess.run(ffmpeg_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return
    except Exception as e:
        print("[safe_convert_to_wav] ffmpeg failed or not present:", e)

    try:
        audio, _ = librosa.load(str(in_path), sr=sr, mono=True)
        sf.write(str(out_path), audio, sr, subtype="PCM_16")
        return
    except Exception as e:
        print("[safe_convert_to_wav] librosa fallback failed:", e)
        raise RuntimeError("Audio conversion failed")

def merge_wavs_numpy(paths: list[str], out_path: str, sr: int = 22050):
    arrays = []
    for p in paths:
        data, samplerate = sf.read(p, dtype="float32")
        if data.ndim > 1:
            data = np.mean(data, axis=1)
        if samplerate != sr:
            data = librosa.resample(data, orig_sr=samplerate, target_sr=sr)
        arrays.append(data)

    if not arrays:
        raise RuntimeError("No audio files to merge")

    final = np.concatenate([np.zeros(int(sr * 0.15))] + arrays + [np.zeros(int(sr * 0.1))])
    maxv = np.max(np.abs(final)) if final.size else 1.0
    if maxv > 0:
        final = final / maxv * 0.99
    sf.write(out_path, final, sr, subtype="PCM_16")
    return out_path

def unique_output_name(prefix: str = "final", ext: str = "wav"):
    t = int(time.time() * 1000)
    return f"{prefix}_{t}.{ext}"
