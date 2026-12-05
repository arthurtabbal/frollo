"""Avisos sonoros curtos, sem dependências Python ou bloqueio do turno."""

import contextlib
import math
import os
import shutil
import struct
import subprocess
import tempfile
import threading
import wave
from pathlib import Path

from . import config, errors


_NOTES = {
    "done": ((523, 0.11), (659, 0.17)),
    "question": ((659, 0.11), (880, 0.20)),
    "error": ((392, 0.15), (311, 0.22)),
}
_PLAYERS = (("paplay", ()), ("pw-play", ()), ("aplay", ("-q",)),
            ("ffplay", ("-nodisp", "-autoexit", "-loglevel", "quiet")))
_errors_seen = set()
_CACHE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "frollo" / "sounds"


def _write_wav(path, notes):
    """Gera o WAV num temporário e só então o publica: nunca fica um toque pela metade."""
    rate = 22050
    path = Path(path)
    # mkstemp: nome imprevisível, O_EXCL e 0600 — não segue link nem reaproveita arquivo alheio.
    fd, tmp = tempfile.mkstemp(prefix=f".{path.stem}-", suffix=".wav", dir=path.parent)
    try:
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
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def play(kind):
    """Dispara o toque; áudio ausente nunca bloqueia a interação."""
    if kind not in _NOTES or not config.load().get("sound", True):
        return
    player = next(((path, args) for path, args in
                   ((shutil.which(name), args) for name, args in _PLAYERS) if path), None)
    if player is None:
        return
    try:
        _CACHE.mkdir(mode=0o700, parents=True, exist_ok=True)
        path = _CACHE / f"{kind}.wav"
        if not path.exists():
            _write_wav(path, _NOTES[kind])
        proc = subprocess.Popen([player[0], *player[1], str(path)],
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, start_new_session=True)
    except (OSError, wave.Error) as exc:
        # Som é acessório: a falha vai só pro errors.jsonl, uma vez por tipo.
        errors.report_once(_errors_seen, f"sound:{type(exc).__name__}", "frollo/som",
                           f"{type(exc).__name__}: {exc}", severity="warning",
                           code="sound_failed", chat=False, tools=False)
        return
    # Recolhe o player ao terminar, sem deixar processo zumbi nem bloquear o turno.
    threading.Thread(target=proc.wait, daemon=True).start()
