"""Voice: read each station's latest script with Kokoro and save one MP3.

Kokoro (hexgrad/Kokoro-82M) downloads its model from Hugging Face on first run.
Output: web/public/stations/<id>/latest.mp3 (64 kbps mono, fine for speech).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

from common import WEB_STATIONS, load_stations

SR = 24000
_pipes = {}


def pipe(lang_code):
    if lang_code not in _pipes:
        _pipes[lang_code] = KPipeline(lang_code=lang_code)
    return _pipes[lang_code]


def speak(text, lang_code, voice):
    chunks = [audio for _, _, audio in pipe(lang_code)(text, voice=voice, speed=1.0)]
    return np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.float32)


def voice_station(station):
    out = WEB_STATIONS / station["id"]
    bulletin = json.loads((out / "latest.json").read_text())
    gap = np.zeros(int(SR * 0.6), dtype=np.float32)
    parts = []
    for seg in bulletin["segments"]:
        parts += [speak(seg.get("speak", seg["text"]), station["kokoro_lang"], station["voice"]), gap]
    audio = np.concatenate(parts)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "bulletin.wav"
        sf.write(wav, audio, SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
                        "-ac", "1", "-b:a", "64k", str(out / "latest.mp3")], check=True)
    bulletin["duration_sec"] = round(len(audio) / SR)
    (out / "latest.json").write_text(json.dumps(bulletin, ensure_ascii=False, indent=1))
    return bulletin["duration_sec"]


def main(only=None):
    for st in load_stations()["stations"]:
        if only and st["id"] != only:
            continue
        print(f"{st['id']}: {voice_station(st)} seconds of audio")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
