"""Screenshot -> action loop on the H Models API (OpenAI-compatible).

Base URL `HAI_BASE_URL` (https://api.hcompany.ai/v1/), bearer `HAI_API_KEY`.
Model: `holo4-35b-a3b` for the fast interactive loop; `holo3-1-35b-a3b` (free tier, 10 rpm)
while developing. Tools: click(element, x, y) with x/y in [0, 1000], type, key, scroll,
answer(content); `tool_choice="required"`; stop on `answer`.

Image budget per request: 5. Keep the last 3 screenshots; attach at most 2 reference images
(`inputs.MAX_REFS_PER_REQUEST`). Reference images come from local files only: base64 data URIs,
never URLs.

Executors: pyautogui (pixel clicks) or agent-desktop (accessibility refs).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from warmgift_maker.inputs import RefFile


def run_loop(
    task: str,
    refs: list[RefFile],
    screenshot: Callable[[], bytes],
    execute: Callable[[str, dict], str],
    *,
    model: str = "holo4-35b-a3b",
    max_steps: int = 60,
    log_dir: Path | None = None,
) -> str:
    """Run until the model calls `answer`; return its content."""
    raise NotImplementedError("h_loop.run_loop")
