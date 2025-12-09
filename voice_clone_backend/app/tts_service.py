# app/tts_service.py
from TTS.api import TTS
from pathlib import Path
import uuid
import torch
import os

MODEL_NAME = "tts_models/multilingual/multi-dataset/xtts_v2"

class TTSService:
    def __init__(self, use_gpu: bool | None = None):
        if use_gpu is None:
            self.use_gpu = torch.cuda.is_available()
        else:
            self.use_gpu = use_gpu and torch.cuda.is_available()

        print(f"[TTSService] Loading model {MODEL_NAME} (use_gpu={self.use_gpu}) ...")
        # instantiate model (this will download model if necessary)
        self.tts = TTS(model_name=MODEL_NAME, progress_bar=False)

        # try to move model to GPU if available (handle if model doesn't expose .to)
        device = "cuda" if self.use_gpu else "cpu"
        print("[TTSService] Moving model to device:", device)
        try:
            # some TTS wrappers support .to()
            self.tts = self.tts.to(device)
        except Exception as e:
            print("[TTSService] Could not .to(device):", e)

        self.speakers = getattr(self.tts, "speakers", None)
        self.languages = getattr(self.tts, "languages", None)
        print("[TTSService] Model loaded. Speakers:", (self.speakers if self.speakers else "N/A"))

    def synthesize(self, text: str, language: str, reference_wav: str | None = None, out_dir: str = "tmp/outputs"):
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        out_path = str(Path(out_dir) / f"{uuid.uuid4().hex}.wav")
        try:
            if reference_wav:
                print("[TTSService] Synthesizing (clone) chunk, ref:", reference_wav[:200] if len(reference_wav)>200 else reference_wav)
                self.tts.tts_to_file(text=text, speaker_wav=reference_wav, language=language, file_path=out_path)
            else:
                speaker = None
                if self.speakers:
                    try:
                        speaker = list(self.speakers)[0]
                    except Exception:
                        speaker = None
                if speaker:
                    self.tts.tts_to_file(text=text, speaker=speaker, language=language, file_path=out_path)
                else:
                    self.tts.tts_to_file(text=text, language=language, file_path=out_path)
            return out_path
        except Exception as e:
            print("[TTSService] synthesis error:", e)
            raise

# instantiate service on import (keeps original behavior)
tts_service = TTSService()
