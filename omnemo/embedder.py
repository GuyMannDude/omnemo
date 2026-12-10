"""Embedders: local only, one per store.

The store records which embedder produced its vectors and refuses to open
under a different one — mixing embedders fragments the vector space and
silently breaks recall.

No provider API keys are ever read from the environment; embedding never
leaves the machine (fastembed's one-time model download excepted), and
the dependencies' telemetry is switched off (see _import_text_embedding).
"""

from __future__ import annotations

import os
from typing import Protocol

from .config import cache_dir


def _import_text_embedding():
    """Import fastembed's TextEmbedding with its dependencies kept in
    Omnemo's own folders. Must run before onnxruntime or huggingface_hub
    loads: both read these variables once, at start-up.

    - ORT_DISABLE_TELEMETRY: onnxruntime otherwise writes a device id to
      ~/.cache/Microsoft/DeveloperTools/.onnxruntime and sends usage events
      to Microsoft.
    - HF_HUB_DISABLE_TELEMETRY: huggingface_hub otherwise fetches a list of
      AI agents to name in its download requests, and caches it.
    - HF_XET_TELEMETRY_ENABLED=0: hf_xet otherwise sends a transfer summary
      (byte counts, speeds) to the Xet storage service after the model
      download. hf_xet 1.8.2 also honours HF_HUB_DISABLE_TELEMETRY, but
      its own code calls that "temporary", so its switch is set too.
    - HF_HOME: what huggingface_hub still writes (the xet download log)
      goes under Omnemo's cache, not the shared ~/.cache/huggingface.
    - FASTEMBED_CACHE_PATH: the model goes under Omnemo's cache. fastembed's
      default is the temp dir, which a tmpfs /tmp empties at every boot,
      so the "one-time" download would repeat after each reboot.

    A value the user already set wins.
    """
    os.environ.setdefault("ORT_DISABLE_TELEMETRY", "1")
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    os.environ.setdefault("HF_XET_TELEMETRY_ENABLED", "0")
    os.environ.setdefault("HF_HOME", str(cache_dir() / "huggingface"))
    os.environ.setdefault("FASTEMBED_CACHE_PATH", str(cache_dir() / "fastembed"))
    from fastembed import TextEmbedding  # deferred: heavy import

    return TextEmbedding


class Embedder(Protocol):
    """A text embedder. `name` identifies it in store metadata; `dim` is the
    vector length. Both must be stable for the life of a store."""

    @property
    def name(self) -> str: ...

    @property
    def dim(self) -> int: ...

    def warm_up(self) -> None:
        """Load the model and run one embedding so first real use is fast."""
        ...

    def embed(self, texts: list[str]) -> list[list[float]]: ...


class FastEmbedEmbedder:
    """Local ONNX embedder via the fastembed package.

    The model is downloaded once to Omnemo's cache (~/.cache/omnemo/fastembed)
    on first use; after that everything runs offline.
    """

    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5") -> None:
        self._model_name = model_name
        self._model = None
        self._dim: int | None = None

    @property
    def name(self) -> str:
        return f"fastembed:{self._model_name}"

    @property
    def dim(self) -> int:
        if self._dim is None:
            # Known models: read the dimension from fastembed's registry so
            # opening a store (which checks it) never forces a model load.
            TextEmbedding = _import_text_embedding()

            for entry in TextEmbedding.list_supported_models():
                if entry["model"] == self._model_name:
                    self._dim = int(entry["dim"])
                    break
            else:
                self.warm_up()
        assert self._dim is not None
        return self._dim

    def warm_up(self) -> None:
        if self._model is None:
            TextEmbedding = _import_text_embedding()

            self._model = TextEmbedding(model_name=self._model_name)
            self._dim = len(next(iter(self._model.embed(["warm up"]))))

    def embed(self, texts: list[str]) -> list[list[float]]:
        self.warm_up()
        assert self._model is not None
        return [[float(x) for x in vec] for vec in self._model.embed(texts)]


def make_embedder(spec: str) -> Embedder:
    """Build an embedder from a config spec string:
    "fastembed:<model>" — local ONNX model (the default)."""
    if spec.startswith("fastembed:"):
        return FastEmbedEmbedder(spec.removeprefix("fastembed:"))
    raise ValueError(f"unknown embedder spec: {spec!r}")
