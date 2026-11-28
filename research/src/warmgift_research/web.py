# ruff: noqa: E501  (embedded HTML page)
"""Local test UI for research: `uv run warmgift-research-web` -> http://localhost:8765

Paste a LinkedIn URL (+ optional X handle), watch the stage log, inspect the ranked
interests, evidence, reference images, milestones and raw signals. Each run shells out to the
`warmgift-research` CLI, so the UI tests exactly what the pipeline does.

Run ids default to the LinkedIn slug so cached stages are reused (fast). Tick "fresh" to get a
new run id and redo every paid stage.
"""

from __future__ import annotations

import json
import mimetypes
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # repo root
RUNS = ROOT / "runs"
PORT = 8765
JOBS: dict[str, dict] = {}


def _slug(url: str) -> str:
    m = re.search(r"linkedin\.com/in/([^/?#]+)", url)
    return re.sub(r"[^a-z0-9-]+", "-", (m.group(1) if m else url).lower()).strip("-")[:60]


def _start(body: dict) -> str:
    url = body["linkedin_url"].strip()
    run_id = _slug(url) + (time.strftime("-%m%d-%H%M%S") if body.get("fresh") else "")
    out = RUNS / run_id / "profile.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "warmgift_research.cli", url, "--out", str(out)]
    if body.get("x_handle"):
        cmd += ["--x-handle", body["x_handle"].strip()]
    if body.get("skip_uni"):
        cmd.append("--skip-uni")
    if not body.get("fresh") and out.exists():
        out.unlink()  # rebuild profile from caches
    job = {"run_id": run_id, "status": "running", "log": [], "started": time.time()}
    JOBS[run_id] = job

    def work() -> None:
        proc = subprocess.Popen(
            cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
        )
        for line in proc.stdout:  # type: ignore[union-attr]
            job["log"].append(line.rstrip())
        job["status"] = "done" if proc.wait() == 0 else "failed"
        job["elapsed"] = round(time.time() - job["started"], 1)

    threading.Thread(target=work, daemon=True).start()
    return run_id


def _state(run_id: str) -> dict:
    d = RUNS / run_id
    job = JOBS.get(
        run_id,
        {
            "run_id": run_id,
            "status": "done" if (d / "profile.json").exists() else "unknown",
            "log": [],
        },
    )
    out = dict(job)
    for name, key in (("profile.json", "profile"), ("research/signals.json", "signals")):
        f = d / name
        if f.exists() and job["status"] != "running":
            out[key] = json.loads(f.read_text())
    uni = []
    for f in sorted((d / "research").glob("02-uni-*.json")):
        r = json.loads(f.read_text())
        uni.append(
            {k: r.get(k) for k in ("school", "status", "steps", "cost_usd", "wall_s")}
            | {"searched": (r.get("answer") or {}).get("searched", [])}
        )
    out["uni_sessions"] = uni
    return out


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a) -> None:  # quiet
        pass

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode(), "application/json")

    def do_GET(self) -> None:
        p = self.path.split("?")[0]
        if p == "/":
            return self._send(200, PAGE.encode(), "text/html; charset=utf-8")
        if p == "/api/runs":
            runs = (
                sorted(
                    (
                        x.name
                        for x in RUNS.iterdir()
                        if (x / "profile.json").exists() or (x / "research").exists()
                    ),
                    reverse=True,
                )
                if RUNS.exists()
                else []
            )
            return self._json(runs)
        if m := re.fullmatch(r"/api/run/([\w.-]+)", p):
            return self._json(_state(m.group(1)))
        if m := re.fullmatch(r"/runs/([\w.-]+)/refs/([\w.-]+)", p):
            f = RUNS / m.group(1) / "refs" / m.group(2)
            if f.is_file():
                return self._send(
                    200,
                    f.read_bytes(),
                    mimetypes.guess_type(f.name)[0] or "application/octet-stream",
                )
        self._send(404, b"not found", "text/plain")

    def do_POST(self) -> None:
        if self.path != "/api/run":
            return self._send(404, b"not found", "text/plain")
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if "linkedin.com/in/" not in body.get("linkedin_url", ""):
            return self._json({"error": "paste a linkedin.com/in/... URL"}, 400)
        self._json({"run_id": _start(body)})


def main() -> None:
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"warmgift research UI on http://localhost:{PORT}", flush=True)
    srv.serve_forever()


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>warmgift research</title>
<style>
:root{--bg:#f7f6f3;--card:#fff;--ink:#1d1c1a;--mute:#6b6862;--line:#e4e1da;--acc:#2f6f5e;--warn:#9a5b00;--bad:#a33}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#201f1d;--ink:#ecebe7;--mute:#9c988f;--line:#34322e;--acc:#6fbfa6;--warn:#e0a54a;--bad:#e07070}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 80px}h1{font-size:20px;margin:0 0 4px}p.sub{color:var(--mute);margin:0 0 20px}
form{display:grid;grid-template-columns:1fr 180px auto;gap:8px;align-items:center}
input[type=text]{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font:inherit}
button{padding:10px 16px;border:0;border-radius:8px;background:var(--acc);color:#fff;font:inherit;font-weight:600;cursor:pointer}button:disabled{opacity:.5}
.opts{grid-column:1/-1;display:flex;gap:18px;color:var(--mute);font-size:13px;flex-wrap:wrap}.opts select{font:inherit;background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:6px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-top:14px}
pre{margin:0;white-space:pre-wrap;font:12px/1.5 ui-monospace,Menlo,monospace;color:var(--mute);max-height:220px;overflow:auto}
.status{font-weight:600}.running{color:var(--warn)}.done{color:var(--acc)}.failed{color:var(--bad)}
.int{display:grid;grid-template-columns:44px 1fr;gap:12px}.rank{font-size:26px;font-weight:700;color:var(--acc)}
.int h3{margin:0;font-size:17px}.meta{color:var(--mute);font-size:13px}.pill{display:inline-block;padding:1px 8px;border-radius:99px;border:1px solid var(--line);font-size:12px;margin-right:4px}
.high{border-color:var(--acc);color:var(--acc)}.medium{border-color:var(--warn);color:var(--warn)}.low{color:var(--mute)}
ul.ev{margin:8px 0 0;padding-left:18px;font-size:13px}ul.ev a{color:var(--acc);word-break:break-all}.unv{color:var(--warn)}
.refs{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}.refs figure{margin:0;font-size:11px;color:var(--mute);max-width:180px}.refs img{max-width:180px;max-height:130px;border-radius:6px;border:1px solid var(--line)}
table{width:100%;border-collapse:collapse;font-size:12px}td,th{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}
details summary{cursor:pointer;font-weight:600}h2{font-size:15px;margin:22px 0 0}
@media (max-width:640px){form{grid-template-columns:1fr}}
</style></head><body><main>
<h1>warmgift — research</h1><p class="sub">LinkedIn URL → uni search (H web-surfer) + X follows → 5 ranked interests with evidence.</p>
<form id="f"><input type="text" id="url" placeholder="https://www.linkedin.com/in/…" required>
<input type="text" id="x" placeholder="X handle (optional)"><button id="go">Run</button>
<div class="opts"><label><input type="checkbox" id="fresh"> fresh (ignore cache, ~3 min, ~$0.10)</label>
<label><input type="checkbox" id="skip"> skip uni search</label>
<label>previous runs <select id="prev"><option value="">—</option></select></label></div></form>
<div id="out"></div></main>
<script>
const $=s=>document.querySelector(s), esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let timer;
async function loadRuns(){const r=await (await fetch('/api/runs')).json();$('#prev').innerHTML='<option value="">—</option>'+r.map(x=>`<option>${esc(x)}</option>`).join('')}
$('#prev').onchange=e=>{if(e.target.value)poll(e.target.value)};
$('#f').onsubmit=async e=>{e.preventDefault();$('#go').disabled=true;
 const r=await fetch('/api/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({linkedin_url:$('#url').value,x_handle:$('#x').value,fresh:$('#fresh').checked,skip_uni:$('#skip').checked})});
 const j=await r.json(); if(j.error){alert(j.error);$('#go').disabled=false;return} poll(j.run_id)};
function poll(id){clearTimeout(timer);(async function tick(){const s=await (await fetch('/api/run/'+id)).json();render(s);
 if(s.status==='running')timer=setTimeout(tick,1500);else{$('#go').disabled=false;loadRuns()}})()}
function render(s){const p=s.profile;let h=`<div class="card"><span class="status ${s.status}">${esc(s.status)}</span> · run <code>${esc(s.run_id)}</code>${s.elapsed?` · ${s.elapsed}s`:''}<pre>${esc((s.log||[]).join('\n'))||'…'}</pre></div>`;
 if(p){h+=`<h2>${esc(p.subject.display_name)} <span class="meta">${esc(p.subject.headline||'')}</span></h2>`;
  if(p.shortfall_reason)h+=`<p class="meta">Shortfall: ${esc(p.shortfall_reason)}</p>`;
  for(const i of p.interests){h+=`<div class="card int"><div class="rank">#${i.rank}</div><div><h3>${esc(i.name)}</h3>
   <div class="meta"><span class="pill ${i.confidence}">${i.confidence}</span><span class="pill">score ${i.score}</span><span class="pill">${esc(i.category)}</span></div>
   <p style="margin:6px 0">${esc(i.niche_detail)}</p><div class="meta">motifs: ${i.motifs.map(esc).join(', ')||'—'}</div>
   <ul class="ev">${i.evidence.map(e=>`<li>${e.identity_verified?'':'<span class="unv">[unverified]</span> '}<b>${esc(e.source)}</b> (${esc(e.era)}${e.observed_at?', '+e.observed_at.slice(0,4):''}): “${esc(e.quote)}” <a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.url)}</a></li>`).join('')}</ul>
   ${i.reference_images.length?`<div class="refs">${i.reference_images.map(r=>`<figure><img src="/runs/${esc(p.run_id)}/${esc(r.local_path)}" alt=""><figcaption>${esc(r.role)}: ${esc(r.depicts)}</figcaption></figure>`).join('')}</div>`:''}</div></div>`}
  if(p.milestones.length)h+=`<div class="card"><b>Milestones</b><ul class="ev">${p.milestones.map(m=>`<li>${esc(m.kind.replace('_',' '))}: ${esc(m.org)}, ${m.years} yr on ${m.date}</li>`).join('')}</ul></div>`}
 if(s.uni_sessions?.length)h+=`<div class="card"><details><summary>Uni search sessions (${s.uni_sessions.length})</summary>${s.uni_sessions.map(u=>`<p class="meta">${esc(u.school)}: ${esc(u.status)}, ${u.steps} steps, $${(u.cost_usd||0).toFixed(3)}, ${u.wall_s}s</p><pre>${esc(u.searched.join('\n'))}</pre>`).join('')}</details></div>`;
 if(s.signals)h+=`<div class="card"><details><summary>All signals (${s.signals.length})</summary><table><tr><th>id</th><th>src</th><th>era</th><th>ok</th><th>text</th></tr>${s.signals.map(g=>`<tr><td>${g.id}</td><td>${g.source}</td><td>${g.era}</td><td>${g.verified?'✓':'?'}</td><td>${esc(g.text)}</td></tr>`).join('')}</table></details></div>`;
 $('#out').innerHTML=h}
loadRuns();
</script></body></html>"""

if __name__ == "__main__":
    main()
