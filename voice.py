"""Synchronous eSpeak NG synthesis. Serialize requests because the DLL is global."""
import ctypes as c
import io
import threading
import wave
import re
from pathlib import Path

lock = threading.Lock()
engine = None
callback = c.CFUNCTYPE(c.c_int, c.POINTER(c.c_short), c.c_int, c.c_void_p)


def speak(text, lang="fa"):
    global engine, rate
    with lock:
        if engine is None:
            base = Path(__file__).parent / "vendor" / "espeakng_loader"
            dll = c.CDLL(str(base / "espeak-ng.dll"))
            rate = dll.espeak_Initialize(2, 0, str(base / "espeak-ng-data").encode(), 0)
            if rate <= 0:
                raise RuntimeError("Speech engine unavailable")
            engine = dll
        if engine.espeak_SetVoiceByName({"en": b"en-us", "fa": b"fa"}[lang]):
            raise RuntimeError("Voice unavailable")
        engine.espeak_SetParameter(1, 150, 0)
        pcm = bytearray()

        @callback
        def collect(data, count, events):
            if data and count:
                pcm.extend(c.string_at(data, count * 2))
            return 0

        engine.espeak_SetSynthCallback(collect)
        raw = re.sub(r"[*#_~\x60]", "", text).encode("utf-8")
        if engine.espeak_Synth(raw, c.c_size_t(len(raw)+1), 0, 1, 0, 1, None, None) or not pcm:
            raise RuntimeError("Speech synthesis failed")
        out = io.BytesIO()
        with wave.open(out, "wb") as stream:
            stream.setparams((1, 2, rate, 0, "NONE", ""))
            stream.writeframes(pcm)
        return out.getvalue()
