"""Avisos sonoros: distinção, formato e disparo não bloqueante."""

import wave
import sys
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))

from lib import sound


def test_three_distinct_short_wavs(tmp_path):
    contents = []
    for kind, notes in sound._NOTES.items():
        path = tmp_path / f"{kind}.wav"
        sound._write_wav(path, notes)
        with wave.open(str(path)) as wav:
            assert wav.getnchannels() == 1
            assert wav.getsampwidth() == 2
            assert 0 < wav.getnframes() / wav.getframerate() < 0.5
        contents.append(path.read_bytes())
    assert len(set(contents)) == 3


def test_play_respects_setting_and_spawns_player(tmp_path, monkeypatch):
    monkeypatch.setattr(sound, "_CACHE", tmp_path)
    monkeypatch.setattr(sound.config, "load", lambda: {"sound": False})
    popen = Mock()
    monkeypatch.setattr(sound.subprocess, "Popen", popen)
    monkeypatch.setattr(sound.shutil, "which", lambda name: "/usr/bin/paplay")
    sound.play("done")
    popen.assert_not_called()

    monkeypatch.setattr(sound.config, "load", lambda: {"sound": True})
    sound.play("question")
    popen.assert_called_once()
    assert popen.call_args.args[0][-1] == str(tmp_path / "question.wav")
