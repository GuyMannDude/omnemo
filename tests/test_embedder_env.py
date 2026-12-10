"""The embedder keeps its dependencies' files in Omnemo's own folders and
their telemetry off (snag: deviceid + huggingface leftovers, #8034)."""

import os
import sys
import types

from omnemo import embedder

VARS = (
    "ORT_DISABLE_TELEMETRY",
    "HF_HUB_DISABLE_TELEMETRY",
    "HF_XET_TELEMETRY_ENABLED",
    "HF_HOME",
    "FASTEMBED_CACHE_PATH",
)


def _clean_env(monkeypatch, tmp_path):
    for name in VARS:
        # setenv first so monkeypatch records "was absent" and removes the
        # key again afterwards; a bare delenv on an absent key records
        # nothing, and the code's setdefault would leak into later tests.
        monkeypatch.setenv(name, "x")
        monkeypatch.delenv(name)
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))


def _fake_fastembed(monkeypatch, seen):
    """A stand-in fastembed that records the environment at the moment
    `from fastembed import TextEmbedding` runs (the real one would start
    onnxruntime and huggingface_hub there), so the model never loads."""
    mod = types.ModuleType("fastembed")

    class TextEmbedding:
        def __init__(self, model_name):
            pass

        @staticmethod
        def list_supported_models():
            return [{"model": "known", "dim": 3}]

        def embed(self, texts):
            return iter([[0.0, 0.0, 0.0] for _ in texts])

    def __getattr__(name):
        if name == "TextEmbedding":
            seen.append({k: os.environ.get(k) for k in VARS})
            return TextEmbedding
        raise AttributeError(name)

    mod.__getattr__ = __getattr__
    monkeypatch.setitem(sys.modules, "fastembed", mod)
    return TextEmbedding


def test_switches_are_set_before_fastembed_loads(monkeypatch, tmp_path):
    _clean_env(monkeypatch, tmp_path)
    seen = []
    TextEmbedding = _fake_fastembed(monkeypatch, seen)
    assert embedder._import_text_embedding() is TextEmbedding
    assert seen == [{
        "ORT_DISABLE_TELEMETRY": "1",
        "HF_HUB_DISABLE_TELEMETRY": "1",
        "HF_XET_TELEMETRY_ENABLED": "0",
        "HF_HOME": str(tmp_path / "cache" / "omnemo" / "huggingface"),
        "FASTEMBED_CACHE_PATH": str(tmp_path / "cache" / "omnemo" / "fastembed"),
    }]


def test_every_fastembed_load_goes_through_the_switches(monkeypatch, tmp_path):
    # dim (store open) and warm_up (first embed) both load fastembed.
    for load in (lambda e: e.dim, lambda e: e.warm_up()):
        _clean_env(monkeypatch, tmp_path)
        seen = []
        _fake_fastembed(monkeypatch, seen)
        load(embedder.FastEmbedEmbedder("known"))
        assert seen and seen[0]["ORT_DISABLE_TELEMETRY"] == "1"


def test_a_value_the_user_set_wins(monkeypatch, tmp_path):
    _clean_env(monkeypatch, tmp_path)
    monkeypatch.setenv("ORT_DISABLE_TELEMETRY", "0")
    monkeypatch.setenv("HF_HOME", str(tmp_path / "mine"))
    _fake_fastembed(monkeypatch, [])
    embedder._import_text_embedding()
    assert os.environ["ORT_DISABLE_TELEMETRY"] == "0"
    assert os.environ["HF_HOME"] == str(tmp_path / "mine")
