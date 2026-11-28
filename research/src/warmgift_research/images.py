"""Reference images: download, convert, hash.

Job: for each candidate image URL found by uni_surfer / x_treg, download it into
`<run dir>/refs/<sha256[:12]>-<slug>.<ext>`, convert anything that is not PNG/JPEG/WebP to PNG,
and return a `ReferenceImage` with sha256, width, height, mime, page_url and a role
(object | pattern | insignia | scene). At most 3 per interest, best first.

The maker never fetches URLs, so everything it needs must be on disk after this step.
"""

from __future__ import annotations

from pathlib import Path

from warmgift_contracts import ReferenceImage


def fetch_reference(
    image_url: str, page_url: str, run_dir: Path, *, depicts: str, motif: str | None, role: str
) -> ReferenceImage:
    raise NotImplementedError("images.fetch_reference")
