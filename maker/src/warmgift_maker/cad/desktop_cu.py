"""Computer-use backend: an H model drives a CAD app on screen (Tinkercad first).

Uses `h_loop` for screenshot -> tool_call -> execute -> repeat, then exports STL.
Images per H request: the last 3 screenshots + at most 2 reference images (H limit is 5).
References inform the shape and colours; never trace a logo, crest or artwork.
Records the run (screenshots + actions) to the build log for the demo.
"""

from __future__ import annotations

from pathlib import Path

from warmgift_maker.cad.base import CadResult
from warmgift_maker.inputs import RefFile


class DesktopCuBackend:
    name = "computer_use"

    def build(self, spec: dict, refs: list[RefFile], out_dir: Path) -> CadResult:
        raise NotImplementedError("DesktopCuBackend.build")
