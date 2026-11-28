"""Render the STL to PNG previews (front, 3/4, top) for the demo and GiftArtifact.render_paths."""

from __future__ import annotations

from pathlib import Path


def render_previews(stl_path: Path, out_dir: Path) -> list[Path]:
    raise NotImplementedError("render.render_previews")
