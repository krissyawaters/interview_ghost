# core/audio_tools.py

import uuid
from pathlib import Path
from typing import Optional

import numpy as np
import sounddevice as sd
import whisper
import soundfile as sf


SAMPLE_RATE = 16000
CHANNELS = 1

_model: Optional[whisper.Whisper] = None


def get_model() -> whisper.Whisper:
    global _model
    if _model is None:
        # English-only model: smaller + faster
        _model = whisper.load_model("tiny.en")
    return _model


def trim_silence(audio: np.ndarray, threshold: float = 0.01) -> np.ndarray:
    """
    Remove leading/trailing silence based on a simple amplitude threshold.
    This is crude but good enough to avoid long dead-air segments.
    """
    if audio.ndim > 1:
        # collapse to mono energy
        energy = np.abs(audio).mean(axis=1)
    else:
        energy = np.abs(audio)

    mask = energy > threshold

    if not np.any(mask):
        # all silence, return as-is
        return audio

    start = np.argmax(mask)
    end = len(mask) - np.argmax(mask[::-1])
    return audio[start:end]


class StreamingRecorder:
    """
    Simple start/stop recorder using sounddevice.InputStream.
    - call start() to begin capturing
    - call stop_and_save(outdir) to stop and write a WAV file
    """

    def __init__(self, samplerate: int = SAMPLE_RATE, channels: int = CHANNELS):
        self.samplerate = samplerate
        self.channels = channels
        self._buffer = []
        self._stream: Optional[sd.InputStream] = None

    def _callback(self, indata, frames, time, status):
        if status:
            print(f"[audio] Status: {status}")
        # copy to avoid referencing internal buffer
        self._buffer.append(indata.copy())

    def start(self):
        if self._stream is not None:
            # already recording
            return
        print("[audio] Starting streaming recorder...")
        self._buffer = []
        self._stream = sd.InputStream(
            samplerate=self.samplerate,
            channels=self.channels,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()
        print("[audio] Recording started.")

    def stop_and_save(self, output_dir: Path) -> Path:
        if self._stream is None:
            raise RuntimeError("Recorder was not started")

        print("[audio] Stopping recorder...")
        self._stream.stop()
        self._stream.close()
        self._stream = None
        print("[audio] Recorder stopped.")

        if not self._buffer:
            raise RuntimeError("No audio captured")

        # Concatenate buffered chunks
        audio = np.concatenate(self._buffer, axis=0)

        # Trim leading/trailing silence
        audio = trim_silence(audio)

        output_dir.mkdir(parents=True, exist_ok=True)
        filename = f"recording_{uuid.uuid4().hex}.wav"
        file_path = output_dir / filename

        sf.write(str(file_path), audio, self.samplerate)
        print(f"[audio] Saved stream to {file_path}")
        return file_path


def transcribe_wav(file_path: Path) -> str:
    """
    Transcribe the given WAV file using Whisper.
    Returns the recognized text (may be empty).
    """
    model = get_model()
    print(f"[audio] Transcribing {file_path}...")
    result = model.transcribe(str(file_path))
    text = result.get("text", "").strip()
    print(f"[audio] Transcription result: {text!r}")
    return text
