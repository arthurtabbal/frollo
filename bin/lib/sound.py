"""Avisos sonoros curtos, sem dependências Python ou bloqueio do turno."""

import math
import os
import shutil
import struct
import subprocess
import wave
from pathlib import Path

from . import config


_NOTES = {
    "done": ((523, 0.11), (659, 0.17)),
    "question": ((659, 0.11), (880, 0.20)),
    "error": ((392, 0.15), (311, 0.22)),
}
_PLAYERS = (("paplay", ()), ("pw-play", ()), ("aplay", ("-q",)),
            ("ffplay", ("-nodisp", "-autoexit", "-loglevel", "quiet")))
_CACHE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "frollo" / "sounds"


def _write_wav(path, notes):
    rate = 22050
    # O_EXCL|O_NOFOLLOW: nunca escreve através de link nem sobre arquivo alheio.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as raw, wave.open(raw, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        for frequency, duration in notes:
            count = int(rate * duration)
            frames = bytearray()
            for i in range(count):
                envelope = min(1.0, i / (rate * 0.012), (count - i) / (rate * 0.045))
                sample = int(9500 * envelope * math.sin(2 * math.pi * frequency * i / rate))
                frames.extend(struct.pack("<h", sample))
            wav.writeframes(frames)


def play(kind):
    """Dispara o toque; áudio ausente nunca bloqueia a interação."""
    if kind not in _NOTES or not config.load().get("sound", True):
        return
    player = next(((shutil.which(name), args) for name, args in _PLAYERS
                   if shutil.which(name)), None)
    if player is None:
        return
    try:
        _CACHE.mkdir(mode=0o700, parents=True, exist_ok=True)
        path = _CACHE / f"{kind}.wav"
        if not path.exists():
            try:
                _write_wav(path, _NOTES[kind])
            except FileExistsError:
                pass  # outro processo do Frollo gerou o mesmo toque ao mesmo tempo
        subprocess.Popen([player[0], *player[1], str(path)],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, close_fds=False)
    except OSError:
        return
