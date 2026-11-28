"""CAD backend interface. Both backends take the same spec and produce the same result."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, Protocol

from warmgift_maker.inputs import RefFile


@dataclass
class CadResult:
    stl_path: Path
    render_paths: list[Path] = field(default_factory=list)
    build_log_path: Path | None = None
    backend: Literal["computer_use", "openscad"] = "openscad"


class CadBackend(Protocol):
    name: Literal["computer_use", "openscad"]

    def build(self, spec: dict, refs: list[RefFile], out_dir: Path) -> CadResult:
        """Build the object described by `spec` into `out_dir`. `refs` are local files only."""
        ...
