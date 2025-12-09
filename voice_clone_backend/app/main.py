# app/main.py
import os
import time
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import json

from app.utils import (
    extract_text_from_pdf,
    detect_language,
    translate_text_offline,
    chunk_text,
    safe_convert_to_wav,
    merge_wavs_numpy,
    unique_output_name
)
from app.tts_service import tts_service

BASE = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE / "tmp" / "uploads"; UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR = BASE / "tmp" / "outputs"; OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="XTTS Multilingual Voice Cloning API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

SUPPORTED_LANGS = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "pl": "Polish",
    "tr": "Turkish",
    "ru": "Russian",
    "nl": "Dutch",
    "cs": "Czech",
    "ar": "Arabic",
    "zh-cn": "Chinese",
    "hu": "Hungarian",
    "ko": "Korean",
    "ja": "Japanese",
    "hi": "Hindi"
}


@app.get("/api/languages")
def get_languages():
    return SUPPORTED_LANGS

@app.post("/api/extract-pdf-text")
async def extract_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF supported")
    target = UPLOAD_DIR / file.filename
    with target.open("wb") as f:
        f.write(await file.read())
    text = extract_text_from_pdf(str(target))
    return {"text": text}

@app.post("/api/tts_chunk")
async def tts_chunk(
    text: str = Form(...),
    language: str = Form(...),
    reference_voice: UploadFile | None = File(None)
):
    if language not in SUPPORTED_LANGS:
        raise HTTPException(400, "Unsupported language")

    ref_wav_path = None
    if reference_voice:
        raw_path = UPLOAD_DIR / reference_voice.filename
        with raw_path.open("wb") as f:
            f.write(await reference_voice.read())
        wav_path = UPLOAD_DIR / (raw_path.stem + "_converted.wav")
        try:
            safe_convert_to_wav(raw_path, wav_path)
            ref_wav_path = str(wav_path)
        except Exception as e:
            print("[tts_chunk] convert error:", e)
            raise HTTPException(400, "Reference voice conversion failed.")

    try:
        out_path = tts_service.synthesize(text, language, ref_wav_path)
    except Exception as e:
        print("[tts_chunk] synth error:", e)
        raise HTTPException(500, "TTS synthesis failed.")

    # Return the public URL (so frontend can GET it)
    return {"url": f"/outputs/{Path(out_path).name}"}

@app.post("/api/tts")
async def tts_full(
    text: str = Form(...),
    language: str = Form(...),
    reference_voice: UploadFile | None = File(None),
    translate_if_needed: bool = Form(True)
):
    if language not in SUPPORTED_LANGS:
        raise HTTPException(400, "Unsupported language")

    ref_wav_path = None
    if reference_voice:
        raw_path = UPLOAD_DIR / reference_voice.filename
        with raw_path.open("wb") as f:
            f.write(await reference_voice.read())
        wav_path = UPLOAD_DIR / (raw_path.stem + "_converted.wav")
        try:
            safe_convert_to_wav(raw_path, wav_path)
            ref_wav_path = str(wav_path)
        except Exception as e:
            print("[tts_full] convert error:", e)
            raise HTTPException(400, "Reference voice conversion failed.")

    detected = detect_language(text)
    translated = text
    if translate_if_needed and detected != language:
        try:
            translated = translate_text_offline(text,language)
        except Exception as e:
            print("[tts_full] translate error:", e)
            translated = text

    chunks = chunk_text(translated, lang=language)
    if not chunks:
        raise HTTPException(400, "No text to synthesize")

    chunk_files = []
    try:
        for idx, chunk in enumerate(chunks, start=1):
            print(f"[tts_full] Synthesizing chunk {idx}/{len(chunks)} chars={len(chunk)}")
            out = tts_service.synthesize(chunk, language, ref_wav_path)
            chunk_files.append(out)
    except Exception as e:
        print("[tts_full] synthesis loop error:", e)
        raise HTTPException(500, "Error during synthesis")

    out_fname = unique_output_name("final", "wav")
    final_path = str(OUTPUT_DIR / out_fname)
    try:
        merge_wavs_numpy(chunk_files, final_path, sr=22050)
    except Exception as e:
        print("[tts_full] merge error:", e)
        raise HTTPException(500, "Failed to merge chunks")

    # Return public URL to final file
    return {"url": f"/outputs/{out_fname}"}

@app.post("/api/tts_stream")
async def tts_stream(
    text: str = Form(...),
    language: str = Form(...),
    reference_voice: UploadFile | None = File(None),
    translate_if_needed: bool = Form(True)
):
    if language not in SUPPORTED_LANGS:
        return StreamingResponse(iter(["data: " + json.dumps({"error":"unsupported language"}) + "\n\n"]), media_type="text/event-stream")

    ref_wav = None
    if reference_voice:
        raw_path = UPLOAD_DIR / reference_voice.filename
        with raw_path.open("wb") as f:
            f.write(await reference_voice.read())
        wav_path = UPLOAD_DIR / (raw_path.stem + "_converted.wav")
        try:
            safe_convert_to_wav(raw_path, wav_path)
            ref_wav = str(wav_path)
        except Exception as e:
            print("[tts_stream] convert error:", e)
            return StreamingResponse(iter(["data: " + json.dumps({"error":"reference conversion failed"}) + "\n\n"]), media_type="text/event-stream")

    detected = detect_language(text)
    translated = text
    if translate_if_needed and detected != language:
        try:
            translated = translate_text_offline(text,language)
        except Exception as e:
            print("[tts_stream] translate failed:", e)
            translated = text

    chunks = chunk_text(translated, lang=language)
    if not chunks:
        return StreamingResponse(iter(["data: " + json.dumps({"error":"no text to synthesize"}) + "\n\n"]), media_type="text/event-stream")

    total = len(chunks)

    def event_generator():
        try:
            chunk_files = []
            for i, chunk in enumerate(chunks, start=1):
                yield f"data: {json.dumps({'stage':'synth_chunk','idx':i,'total':total})}\n\n"
                out = tts_service.synthesize(chunk, language, ref_wav)
                chunk_files.append(out)
                # provide public-facing filename
                public_file = f"/outputs/{Path(out).name}"
                yield f"data: {json.dumps({'stage':'chunk_done','idx':i,'total':total,'file': public_file})}\n\n"

            yield f"data: {json.dumps({'stage':'merging','total':total})}\n\n"
            out_fname = unique_output_name("final", "wav")
            final_path = str(OUTPUT_DIR / out_fname)
            merge_wavs_numpy(chunk_files, final_path, sr=22050)

            # done — return public URL
            yield f"data: {json.dumps({'stage':'done','file': f'/outputs/{out_fname}'})}\n\n"
        except Exception as e:
            print("[tts_stream] exception:", e)
            yield f"data: {json.dumps({'stage':'error','detail':str(e)})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

# Public file serving route (returns WAV by filename)
@app.get("/outputs/{filename}")
async def serve_output(filename: str):
    file_path = OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(404, "File not found")
    return FileResponse(str(file_path), media_type="audio/wav")
