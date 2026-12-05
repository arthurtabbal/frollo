"""Fixtures globais da suíte."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bin"))


@pytest.fixture(autouse=True)
def _sem_som(request, monkeypatch):
    """Perguntas, permissões e fim de turno tocam som: na suíte, nunca de verdade."""
    if request.module.__name__.endswith("test_sound"):
        return
    from lib import sound
    monkeypatch.setattr(sound, "play", lambda kind: None)
