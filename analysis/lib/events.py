"""Time per step from the event logs (M4: "we log and report time per step").

Every event carries `t` (ms since the run started) and `missionId` (the step or lab experiment it
happened in). The time between two events goes to the step of the first one, except:
- time with the tab hidden (`tab_hidden` until the next `tab_visible`), which is time away;
- time in Byte's gift window (`gift_opened.ms`), which is not lesson time (same in both conditions);
- a single gap longer than IDLE_CAP_MIN, capped there (the tab stayed open but nobody was there).
"""
from __future__ import annotations

import pandas as pd

IDLE_CAP_MIN = 10

# Steps grouped into the chapters of the M4 table (the compute step only exists in runs before Dec 1).
CHAPTER = {
    "welcome": "1 start", "consent": "1 start", "profile": "1 start", "pretest": "1 start",
    "hook": "2 warm-up", "why": "2 warm-up", "vectors": "2 warm-up",
    "lab": "3 sentence lab", "contrast": "3 sentence lab", "qk": "3 sentence lab", "remove": "3 sentence lab",
    "rule": "3 sentence lab", "softmax": "3 sentence lab",
    "formula": "4 formula", "compute": "4 formula", "explain": "4 formula",
    "posttest": "5 post-test", "reflection": "6 survey",
}


def active_ms_per_step(events: list[dict]) -> dict[str, float]:
    """Active milliseconds per missionId for one run."""
    ev = sorted(events, key=lambda e: e["t"])
    out: dict[str, float] = {}
    hidden = False
    cap = IDLE_CAP_MIN * 60_000
    for a, b in zip(ev, ev[1:]):
        if a["type"] == "tab_hidden":
            hidden = True
        elif a["type"] == "tab_visible":
            hidden = False
        if hidden:
            continue
        step = a.get("missionId") or "none"
        out[step] = out.get(step, 0.0) + min(b["t"] - a["t"], cap)
    for e in ev:
        if e["type"] == "gift_opened":
            step = e.get("missionId") or "none"
            out[step] = max(0.0, out.get(step, 0.0) - float(e["payload"].get("ms") or 0))
    return out


def time_table(logs: dict[str, list[dict]]) -> pd.DataFrame:
    """Long table: session, step, chapter, active minutes."""
    rows = []
    for sid, events in logs.items():
        for step, ms in active_ms_per_step(events).items():
            rows.append({"session": sid, "step": step, "chapter": CHAPTER.get(step, "other"), "minutes": ms / 60_000})
    return pd.DataFrame(rows, columns=["session", "step", "chapter", "minutes"])


def wallclock_minutes(events: list[dict]) -> float:
    return (events[-1]["t"] - events[0]["t"]) / 60_000 if len(events) > 1 else 0.0
