"""Read the study records from Supabase and turn them into one table per question.

The lesson sends every record to one Supabase table (see web/README.md): `profile`, `test` (pre and
post), `survey` and `session` (the full event log, sent again at each test and at the survey).
A run is one `session_id`. Nothing here writes to Supabase.

Reading needs the keys in web/.env.local (SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY). Each read keeps
a snapshot in analysis/data/ (gitignored), so a final analysis can be frozen on one file.
"""
from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT / "web" / ".env.local"
DATA_DIR = ROOT / "analysis" / "data"

# LG2 (compute) was dropped on Dec 1, 2026. Runs before that still store its items: they are left out,
# so every run is scored on the same items (pre-test 9 points, post-test 5 auto + 11 graded).
DROPPED_GOALS = {"LG2"}
SCORED_GOALS = ["prereq", "LG1", "LG3"]
PRE_MAX = {"prereq": 5, "LG1": 3, "LG3": 1}
POST_AUTO_MAX = {"LG1": 3, "LG3": 2}
# Open post-test items and their points (rubrics.md).
POST_OPEN_MAX = {"post-qkv-explain": 3, "post-softmax": 3, "post-scale": 2, "post-swap-explain": 3}
POST_OPEN_GOAL = {"post-qkv-explain": "LG1", "post-softmax": "LG1", "post-scale": "LG1", "post-swap-explain": "LG3"}

# The lesson's explanation tasks. The formula task is logged under the step id "explain".
TASK_OF_MISSION = {"contrast": "contrast", "remove": "remove", "explain": "formula"}


# ---------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------
def _env(path: Path = ENV_FILE) -> dict[str, str]:
    env = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def fetch_supabase(save: bool = True) -> list[dict]:
    """All rows of the study table, oldest first (pages through PostgREST's row cap)."""
    env = _env()
    base, key = env["SUPABASE_URL"].rstrip("/"), env["SUPABASE_SERVICE_ROLE_KEY"]
    table = env.get("SUPABASE_TABLE") or "study_records"
    rows, page = [], 500
    while True:
        start = len(rows)
        req = urllib.request.Request(
            f"{base}/rest/v1/{table}?select=*&order=received_at.asc",
            headers={"apikey": key, "Authorization": f"Bearer {key}", "Range": f"{start}-{start + page - 1}"},
        )
        with urllib.request.urlopen(req, timeout=30) as res:
            batch = json.load(res)
        rows += batch
        if len(batch) < page:
            break
    if save:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
        (DATA_DIR / f"records-{stamp}.json").write_text(json.dumps(rows))
    return rows


def load_records(snapshot: str | None = None) -> list[dict]:
    """Rows from a saved snapshot (file name in analysis/data/, or 'latest'), or live from Supabase if None."""
    if snapshot is None:
        return fetch_supabase()
    path = max(DATA_DIR.glob("records-*.json")) if snapshot == "latest" else DATA_DIR / snapshot
    return json.loads(path.read_text())


# ---------------------------------------------------------------------------
# One row per run
# ---------------------------------------------------------------------------
def _by_session(rows: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in rows:
        out.setdefault(r["session_id"], []).append(r)
    return out


def _last(records: list[dict], kind: str, test: str | None = None) -> dict | None:
    rs = [r for r in records if r["kind"] == kind and (test is None or r["data"].get("test") == test)]
    return rs[-1]["data"] if rs else None


def _full_log(records: list[dict]) -> dict | None:
    """The session log is sent again at each test and at the survey: keep the longest copy."""
    logs = [r["data"] for r in records if r["kind"] == "session"]
    return max(logs, key=lambda d: len(d.get("events", []))) if logs else None


def _goal_points(test: dict | None, kinds: set[str] | None = None) -> dict[str, float]:
    """Auto-scored points per goal, LG2 left out (open items have score None until graded)."""
    pts = {g: 0.0 for g in SCORED_GOALS}
    if test is None:
        return {g: float("nan") for g in SCORED_GOALS}
    for it in test["items"]:
        if it["goal"] in pts and it.get("score") is not None and (kinds is None or it["kind"] in kinds):
            pts[it["goal"]] += it["score"]
    return pts


def _choice(test: dict | None, item_id: str, options: list[str]) -> str | None:
    if test is None:
        return None
    for it in test["items"]:
        if it["id"] == item_id and "choice" in it.get("answer", {}):
            return options[it["answer"]["choice"]]
    return None


BG_ATTENTION = ["never heard", "heard, not how", "studied", "implemented"]
BG_ML = ["no", "taking now", "finished one"]


def participants(rows: list[dict]) -> pd.DataFrame:
    """One row per run (session), debug runs left out."""
    out = []
    for sid, recs in _by_session([r for r in rows if not r["debug"]]).items():
        log = _full_log(recs)
        events = log["events"] if log else []
        pre, post = _last(recs, "test", "pre"), _last(recs, "test", "post")
        profile = (_last(recs, "profile") or {}).get("answers", {})
        conds = [r["condition"] for r in recs if r["condition"]] + ([log["condition"]] if log and log.get("condition") else [])
        pre_pts, post_pts = _goal_points(pre), _goal_points(post)
        missions = {e.get("missionId") for e in events}
        fb = [e["payload"] for e in events if e["type"] == "feedback_received"]
        out.append({
            "session": sid,
            "sid": sid[:8],
            "condition": conds[-1] if conds else None,
            "started": pd.to_datetime(log["startedAt"] if log else recs[0]["received_at"], utc=True),
            # Runs before Dec 1 still had the compute step (worked example + practice).
            "lesson_version": "with compute step" if "compute" in missions else "current",
            "has_pre": pre is not None,
            "has_post": post is not None,
            "has_survey": any(r["kind"] == "survey" for r in recs),
            "pre_prereq": pre_pts["prereq"], "pre_LG1": pre_pts["LG1"], "pre_LG3": pre_pts["LG3"],
            "post_auto_LG1": post_pts["LG1"], "post_auto_LG3": post_pts["LG3"],
            "bg_attention": _choice(pre, "bg-attention", BG_ATTENTION),
            "bg_ml": _choice(pre, "bg-ml", BG_ML),
            "age": profile.get("age"), "education": profile.get("education"), "source": profile.get("source"),
            # Tutor fidelity (AI condition): M4 excludes any run with a rule-based (mock) reply.
            "tutor_llm": sum(p.get("source") == "llm" for p in fb),
            "tutor_mock": sum(p.get("source") == "mock" for p in fb),
            "tutor_mock_formative": sum(p.get("source") == "mock" and p.get("mode") == "formative" for p in fb),
            "tutor_errors": sum(p.get("source") == "error" for p in fb),
            "pastes_posttest_text": sum(
                e["type"] == "text_paste" and e["payload"].get("step") == "posttest"
                and str(e["payload"].get("field", "")).startswith("post-") for e in events),
        })
    df = pd.DataFrame(out).sort_values("started").reset_index(drop=True)
    df["pre_total"] = df[["pre_prereq", "pre_LG1", "pre_LG3"]].sum(axis=1, min_count=3)
    df["pre_goals"] = df["pre_LG1"] + df["pre_LG3"]
    df["post_auto"] = df["post_auto_LG1"] + df["post_auto_LG3"]
    return df


# ---------------------------------------------------------------------------
# Long tables: open answers, explanations, survey
# ---------------------------------------------------------------------------
def open_answers(rows: list[dict]) -> pd.DataFrame:
    """The post-test open answers, one row per (run, item)."""
    out = []
    for sid, recs in _by_session([r for r in rows if not r["debug"]]).items():
        post = _last(recs, "test", "post")
        if post is None:
            continue
        for it in post["items"]:
            if it["id"] in POST_OPEN_MAX:
                out.append({"session": sid, "item": it["id"], "round": 0, "text": (it.get("answer") or {}).get("text", "") or ""})
    return pd.DataFrame(out, columns=["session", "item", "round", "text"])


def explanations(rows: list[dict]) -> pd.DataFrame:
    """The explanations written in the lesson, one row per (run, task, round), with the feedback shown."""
    out = []
    for sid, recs in _by_session([r for r in rows if not r["debug"]]).items():
        log = _full_log(recs)
        if not log:
            continue
        rounds: dict[tuple[str, int], dict] = {}
        skipped: set[str] = set()
        for e in log["events"]:
            task = TASK_OF_MISSION.get(e.get("missionId"))
            if task is None:
                continue
            p = e["payload"]
            if e["type"] == "explanation_submit":
                # A resubmit of the same round (after a network error) replaces the earlier one.
                rounds[(task, p["round"])] = {"session": sid, "task": task, "round": p["round"], "text": p.get("text", ""),
                                              "parts": p.get("parts"), "t_submit": e["t"], "feedback_source": None,
                                              "feedback_mode": None, "feedback": None}
            elif e["type"] == "feedback_received" and (task, p.get("round")) in rounds and p.get("source") != "error":
                r = rounds[(task, p["round"])]
                r["feedback_source"], r["feedback_mode"] = p.get("source"), p.get("mode")
                if p.get("source") in ("llm", "mock"):
                    r["feedback"] = " | ".join(x for x in (p.get("correct"), p.get("missing"), p.get("question")) if x)
                    r["tutor_rubric_hits"] = ",".join(p.get("rubricHits") or [])
            elif e["type"] == "revision_skipped":
                skipped.add(task)
        for (task, rnd), r in rounds.items():
            r["revision_skipped_click"] = task in skipped
            out.append(r)
    cols = ["session", "task", "round", "text", "parts", "t_submit", "feedback_source", "feedback_mode", "feedback",
            "tutor_rubric_hits", "revision_skipped_click"]
    return pd.DataFrame(out).reindex(columns=cols).sort_values(["session", "task", "round"]).reset_index(drop=True)


def survey(rows: list[dict]) -> pd.DataFrame:
    """The reflection survey, one row per (run, question)."""
    out = []
    for sid, recs in _by_session([r for r in rows if not r["debug"]]).items():
        s = _last(recs, "survey")
        if s is None:
            continue
        for q, text in (s.get("open") or {}).items():
            out.append({"session": sid, "question": q, "text": (text or "").strip()})
    return pd.DataFrame(out, columns=["session", "question", "text"])


def logs(rows: list[dict]) -> dict[str, list[dict]]:
    """The full event log of each run."""
    return {sid: (_full_log(recs) or {}).get("events", []) for sid, recs in _by_session([r for r in rows if not r["debug"]]).items()}
