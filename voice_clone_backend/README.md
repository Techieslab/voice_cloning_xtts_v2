Voice Clone Backend (XTTS-v2)
=============================

This package contains a FastAPI backend for XTTS-v2 (Coqui TTS).
It auto-configures FFmpeg using `imageio-ffmpeg` so you don't need to install ffmpeg manually.

Included files
--------------
- app/main.py        (FastAPI app)
- app/tts_service.py (model loader and synthesize wrapper)
- app/utils.py       (PDF extraction and text chunking)
- tmp/uploads/       (upload dir)
- tmp/outputs/       (output dir)
- requirements.txt

Quick start (Windows)
---------------------
1. Install Python 3.10 and ensure `py -3.10` works.
2. Open PowerShell or CMD, navigate to this folder.

   cd path\to\voice_clone_backend

3. Create and activate venv:

   py -3.10 -m venv venv
   venv\Scripts\activate

4. Install PyTorch (pick CPU or GPU). Example CPU:

   pip install torch --index-url https://download.pytorch.org/whl/cpu
   pip install torchaudio --index-url https://download.pytorch.org/whl/cpu

Or GPU (CUDA 12.1 example):

   pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121

5. Install remaining Python packages:

   pip install -r requirements.txt

6. Start the server:

   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Test TTS (text only):

   curl -X POST "http://localhost:8000/api/tts" -F "text=Hello" -F "language=en" --output test.wav

Test with reference voice:

   curl -X POST "http://localhost:8000/api/tts" -F "text=Hi" -F "language=en" -F "reference_voice=@sample.wav" --output out.wav
