"""Grading sheets for the open answers, and reading the grades back.

rubrics.md holds the rubric: one section per question, with its ideas ([qk]) and misconceptions ([!roles]).

Files in analysis/grading/ (gitignored, they hold participant answers):
- sheet_<question>.csv  one row per answer, no condition, no round. Filled in with the LLM's points;
                        the team checks each row, changes points if needed, and writes "yes" in `reviewed`.
- llm_<question>.csv    the LLM's original points, kept as they were, to count how often the team changed them.
- key.csv               answer_id -> run, question, round, condition. Not needed while grading.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pandas as pd

from lib.data import POST_OPEN_MAX

ROOT = Path(__file__).resolve().parents[1]
RUBRICS = ROOT / "rubrics.md"
GRADING_DIR = ROOT / "grading"
LESSON_TASKS = ["contrast", "remove", "formula"]
ITEMS = list(POST_OPEN_MAX) + LESSON_TASKS


# ---------------------------------------------------------------------------
# The rubric
# ---------------------------------------------------------------------------
def _text() -> str:
    return RUBRICS.read_text()


def general_rules() -> str:
    t = _text()
    start = t.index("## Rules for every answer")
    end = t.index("\n## ", start + 3)
    return t[start:end].strip()


def section(item: str) -> str:
    t = _text()
    m = re.search(rf"^### {re.escape(item)}\b.*$", t, flags=re.M)
    rest = t[m.end():]
    end = re.search(r"^(### |## )", rest, flags=re.M)
    return (t[m.start():m.end()] + rest[:end.start() if end else len(rest)]).strip()


def ideas(item: str) -> list[str]:
    """Idea ids of a question, in order (misconceptions excluded)."""
    return re.findall(r"^- \[(\w+)\]", section(item), flags=re.M)


def flags(item: str) -> list[str]:
    """Misconception columns of a question ('!roles')."""
    return ["!" + m for m in re.findall(r"^- \[!(\w+)\]", section(item), flags=re.M)]


def sheet_columns(item: str) -> list[str]:
    return ["answer_id", "answer"] + ideas(item) + flags(item) + ["llm_reason", "reviewed", "notes"]


# ---------------------------------------------------------------------------
# Writing the sheets
# ---------------------------------------------------------------------------
def answer_id(session: str, item: str, rnd) -> str:
    return hashlib.sha1(f"{session}|{item}|{rnd}".encode()).hexdigest()[:10]


def answers_to_grade(open_answers: pd.DataFrame, explanations: pd.DataFrame, people: pd.DataFrame) -> pd.DataFrame:
    """Every answer to grade, from the runs in `people`."""
    post = open_answers[["session", "item", "round", "text"]]
    lesson = explanations.rename(columns={"task": "item"})[["session", "item", "round", "text"]]
    out = pd.concat([post, lesson], ignore_index=True)
    out = out[out.session.isin(people.session)].merge(people[["session", "condition"]], on="session")
    out["answer_id"] = [answer_id(s, i, r) for s, i, r in zip(out.session, out["item"], out["round"])]
    out["text"] = out.text.fillna("").str.strip()
    return out


def read_sheet(item: str) -> pd.DataFrame:
    path = GRADING_DIR / f"sheet_{item}.csv"
    if not path.exists():
        return pd.DataFrame(columns=sheet_columns(item))
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def write_sheet(item: str, sheet: pd.DataFrame) -> None:
    sheet.reindex(columns=sheet_columns(item)).fillna("").sort_values("answer_id").to_csv(
        GRADING_DIR / f"sheet_{item}.csv", index=False, encoding="utf-8-sig")


def read_llm(item: str) -> pd.DataFrame:
    path = GRADING_DIR / f"llm_{item}.csv"
    return pd.read_csv(path, dtype=str, keep_default_na=False) if path.exists() else pd.DataFrame(columns=["answer_id"])


def prefill(item: str) -> int:
    """Copy the LLM's points into sheet rows nobody has graded yet. Returns how many rows were filled."""
    sheet, llm = read_sheet(item), read_llm(item).set_index("answer_id")
    cols = ideas(item) + flags(item)
    filled = 0
    for i, row in sheet.iterrows():
        empty = all(str(row.get(c, "")).strip() == "" for c in ideas(item))
        if empty and row.answer_id in llm.index:
            for c in cols:
                sheet.at[i, c] = llm.at[row.answer_id, c]
            sheet.at[i, "llm_reason"] = llm.at[row.answer_id, "reason"]
            filled += 1
    write_sheet(item, sheet)
    return filled


def export_sheets(answers: pd.DataFrame) -> pd.Series:
    """Write or extend the sheets. Grades already in them are kept. Returns new rows per question."""
    GRADING_DIR.mkdir(exist_ok=True)
    answers[["answer_id", "session", "item", "round", "condition"]].to_csv(GRADING_DIR / "key.csv", index=False)
    added = {}
    for item in ITEMS:
        old = read_sheet(item)
        new = answers.loc[(answers["item"] == item) & ~answers.answer_id.isin(old.answer_id), ["answer_id", "text"]]
        write_sheet(item, pd.concat([old, new.rename(columns={"text": "answer"})], ignore_index=True))
        prefill(item)
        added[item] = len(new)
    return pd.Series(added, name="new answers")


# ---------------------------------------------------------------------------
# Reading the grades
# ---------------------------------------------------------------------------
def scores(source: str = "sheet") -> pd.DataFrame:
    """One row per graded answer: answer_id, item, score, one column per idea and misconception, reviewed.

    source "sheet": the grades in the sheets (the LLM's points until the team changes them).
    source "llm": the LLM's original points.
    """
    frames = []
    for item in ITEMS:
        df = read_sheet(item) if source == "sheet" else read_llm(item)
        if df.empty:
            continue
        idea_cols = ideas(item)
        vals = df[idea_cols].apply(lambda c: pd.to_numeric(c.str.strip(), errors="coerce"))
        graded = vals.isin([0, 1]).all(axis=1)
        out = df.loc[graded, ["answer_id"]].copy()
        out["item"] = item
        out[idea_cols] = vals[graded].astype(int)
        for f in flags(item):
            if f in df:
                out[f] = pd.to_numeric(df.loc[graded, f].str.strip(), errors="coerce").fillna(0).astype(int)
        out["score"] = vals[graded].sum(axis=1).astype(int)
        out["reviewed"] = df.loc[graded].get("reviewed", pd.Series("", index=df.index)).str.strip().str.lower().isin(["yes", "y", "1", "x"])
        frames.append(out)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=["answer_id", "item", "score", "reviewed"])


def key() -> pd.DataFrame:
    path = GRADING_DIR / "key.csv"
    return pd.read_csv(path) if path.exists() else pd.DataFrame(columns=["answer_id", "session", "item", "round", "condition"])
