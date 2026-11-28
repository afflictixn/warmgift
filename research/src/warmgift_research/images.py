"""Reference images: download, convert, hash.

Version 0: only images the uni search agent saw on its pages, picked per interest by the
ranker. Saved to `<run dir>/refs/<sha256[:12]>-<slug>.<ext>`; anything that is not
PNG/JPEG/WebP is converted to PNG. Max 3 per interest. Failures are skipped, never fatal.

The maker never fetches URLs, so everything it needs must be on disk after this step.
"""

from __future__ import annotations

import hashlib
import io
import re
from pathlib import Path

import httpx
from PIL import Image
from warmgift_contracts import ReferenceImage

MIMES = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}
EXT = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}


def fetch_reference(
    image_url: str, page_url: str, run_dir: Path, *, depicts: str, motif: str | None, role: str
) -> ReferenceImage | None:
    try:
        r = httpx.get(
            image_url,
            timeout=20,
            follow_redirects=True,
            headers={"User-Agent": "Mozilla/5.0 warmgift-research"},
        )
        r.raise_for_status()
        img = Image.open(io.BytesIO(r.content))
        img.load()
    except Exception:
        return None
    data, mime = r.content, MIMES.get(img.format or "")
    if mime is None:  # gif, svg-rendered, bmp... -> png
        buf = io.BytesIO()
        img.convert("RGBA").save(buf, "PNG")
        data, mime = buf.getvalue(), "image/png"
    sha = hashlib.sha256(data).hexdigest()
    slug = re.sub(r"[^a-z0-9]+", "-", depicts.lower()).strip("-")[:30] or "ref"
    rel = Path("refs") / f"{sha[:12]}-{slug}.{EXT[mime]}"
    (run_dir / rel).parent.mkdir(parents=True, exist_ok=True)
    (run_dir / rel).write_bytes(data)
    return ReferenceImage(
        local_path=str(rel),
        sha256=sha,
        image_url=image_url,
        page_url=page_url,
        depicts=depicts,
        motif=motif,
        role=role,
        width=img.width,
        height=img.height,
        mime=mime,
    )
