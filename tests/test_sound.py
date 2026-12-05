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


def test_cache_fica_no_home_do_usuario(monkeypatch, tmp_path):
    import importlib
    original = sound._CACHE
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    try:
        assert importlib.reload(sound)._CACHE == tmp_path / "frollo" / "sounds"
    finally:
        sound._CACHE = original


def test_write_wav_substitui_link_sem_escrever_no_alvo(tmp_path):
    alvo = tmp_path / "alvo.txt"
    alvo.write_text("intacto")
    link = tmp_path / "done.wav"
    link.symlink_to(alvo)
    sound._write_wav(link, sound._NOTES["done"])
    assert alvo.read_text() == "intacto"
    assert not link.is_symlink()
    with wave.open(str(link)) as wav:
        assert wav.getnframes() > 0


def test_write_wav_interrompido_nao_deixa_arquivo(tmp_path, monkeypatch):
    import pytest

    def boom(self, frames):
        raise KeyboardInterrupt
    monkeypatch.setattr(sound.wave.Wave_write, "writeframes", boom)
    with pytest.raises(KeyboardInterrupt):
        sound._write_wav(tmp_path / "question.wav", sound._NOTES["question"])
    assert list(tmp_path.iterdir()) == []


def test_play_registra_falha_sem_propagar(tmp_path, monkeypatch):
    monkeypatch.setattr(sound, "_CACHE", tmp_path / "arquivo" / "sounds")
    (tmp_path / "arquivo").write_text("não é diretório")
    monkeypatch.setattr(sound.config, "load", lambda: {"sound": True})
    monkeypatch.setattr(sound.shutil, "which", lambda name: "/usr/bin/paplay")
    monkeypatch.setattr(sound, "_errors_seen", set())
    report = Mock()
    monkeypatch.setattr(sound.errors, "report", report)
    sound.play("done")
    assert report.call_args.kwargs["code"] == "sound_failed"
    assert report.call_args.kwargs["chat"] is False
