"""Public-mode tests explicitly opt in regardless of the launching shell."""
import pytest


@pytest.fixture(autouse=True)
def local_mode(monkeypatch):
    monkeypatch.delenv("PROFITLEAK_PUBLIC", raising=False)
