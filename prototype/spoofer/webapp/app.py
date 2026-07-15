"""
Name Tag Attack Console — local FastAPI backend.

Wraps the proven Bleak primitives (nametag_lib.py) + the runners (engine.py)
behind a small HTTP/SSE API for the static single-page UI. Local-only,
single-user, single-worker (one event loop is required for Bleak/CoreBluetooth).

Run:
    cd Prototype/spoofer
    .venv/bin/python webapp/app.py
    # open http://127.0.0.1:8000
"""

import asyncio
import json
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))          # so `import engine` works regardless of cwd

import engine  # noqa: E402
import nametag_lib as nt  # noqa: E402

app = FastAPI(title="Name Tag Attack Console")


@app.middleware("http")
async def _no_cache(request: Request, call_next):
    # Local dev tool: never let the browser cache the page or static assets,
    # so edits to index.html / style.css / app.js show up on a plain reload.
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store, must-revalidate"
    return response


STATIC_DIR = BASE / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# ---- request models ----------------------------------------------------------
class ScanReq(BaseModel):
    scan_s: float = Field(default=8.0, ge=2.0, le=30.0)


class SingleReq(BaseModel):
    target: str


class CoordReq(BaseModel):
    target: str
    count: int = Field(ge=1, le=10000)
    gap: float = Field(ge=0.0, le=3600.0)


class VerifyReq(BaseModel):
    target: str
    max: int = Field(default=nt.MAX_DRAIN, ge=1, le=2000)


class ResetReq(BaseModel):
    target: str


# ---- page --------------------------------------------------------------------
@app.get("/")
async def index() -> FileResponse:
    return FileResponse(str(STATIC_DIR / "index.html"))


# ---- scan (awaited directly; short) ------------------------------------------
@app.post("/api/scan")
async def scan(body: ScanReq):
    if engine.jobs.running or engine.ble_lock.locked():
        raise HTTPException(status_code=409, detail="Busy — stop the current job first.")
    badges = await engine.scan(body.scan_s)
    return {"badges": badges}


# ---- attacks + verify (started as the single cancellable job) ----------------
def _start(kind: str, factory):
    if not engine.jobs.start(kind, factory):
        raise HTTPException(status_code=409, detail="A job is already running.")
    return {"started": True, "kind": kind}


@app.post("/api/attack/single")
async def single(body: SingleReq):
    return _start("single",
                  lambda: engine.run_coordinated(body.target, 1, 0.0, label="single"))


@app.post("/api/attack/coordinated")
async def coordinated(body: CoordReq):
    return _start("coordinated",
                  lambda: engine.run_coordinated(body.target, body.count, body.gap))


@app.post("/api/verify")
async def verify(body: VerifyReq):
    return _start("verify",
                  lambda: engine.run_verify(body.target, body.max))


@app.post("/api/reset")
async def reset_counter(body: ResetReq):
    return _start("reset",
                  lambda: engine.run_reset_counters(body.target))


@app.post("/api/stop")
async def stop():
    return {"stopped": await engine.jobs.stop()}


@app.get("/api/status")
async def status():
    return {"running": engine.jobs.running, "kind": engine.jobs.kind}


# ---- SSE event stream --------------------------------------------------------
def _sse(event: dict) -> str:
    return f"data: {json.dumps(event)}\n\n"


@app.get("/api/events")
async def events(request: Request):
    async def gen():
        q = engine.bus.subscribe()
        try:
            yield _sse({"type": "log", "ts": nt.ts(), "msg": "console connected."})
            while True:
                if await request.is_disconnected():
                    break
                try:
                    ev = await asyncio.wait_for(q.get(), timeout=15.0)
                    yield _sse(ev)
                except (asyncio.TimeoutError, TimeoutError):
                    yield ": keepalive\n\n"
        finally:
            engine.bus.unsubscribe(q)

    return StreamingResponse(gen(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
