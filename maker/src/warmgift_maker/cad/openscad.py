"""Fixed-script fallback backend: spec -> .scad -> STL with the `openscad` CLI.

Always works offline, so the demo produces an object even if the computer-use agent
misclicks. Ignores reference images (they are for the visual agent).
"""

from __future__ import annotations

from pathlib import Path

from warmgift_maker.cad.base import CadResult
from warmgift_maker.inputs import RefFile


class OpenScadBackend:
    name = "openscad"

    def build(self, spec: dict, refs: list[RefFile], out_dir: Path) -> CadResult:
        raise NotImplementedError("OpenScadBackend.build")
