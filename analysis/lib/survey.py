"""Survey coding: reads the themes from codebook.md and counts them per group.

grading/survey_coding.csv (gitignored) has one row per answer: answer_id, question, text,
llm_codes (the LLM's codes, kept as they were), codes (the codes in use), reviewed, notes.
"""
from __future__ import annotations

import re

import pandas as pd

from lib.grades import GRADING_DIR, ROOT, answer_id

CODEBOOK = ROOT / "codebook.md"
CODING = GRADING_DIR / "survey_coding.csv"
COLUMNS = ["answer_id", "question", "text", "llm_codes", "codes", "reviewed", "notes"]


def themes() -> dict[str, str]:
    """code -> theme, from the table under "## Themes" in codebook.md."""
    t = CODEBOOK.read_text()
    section = t[t.index("## Themes"):]
    out = {}
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3 or cells[0] in ("Theme", "") or set(cells[0]) <= set("-"):
            continue
        for code in re.split(r"\s*,\s*", cells[1]):
            out[code] = cells[0]
    return out


def update_sheet(sv: pd.DataFrame) -> pd.DataFrame:
    """Add new survey answers to the coding sheet (empty codes) and return the whole sheet."""
    sv = sv.assign(answer_id=[answer_id(a, "survey", q) for a, q in zip(sv.session, sv.question)])
    old = (pd.read_csv(CODING, dtype=str, keep_default_na=False, encoding="utf-8-sig")
           if CODING.exists() else pd.DataFrame(columns=COLUMNS))
    for c in COLUMNS:
        if c not in old:
            old[c] = ""
    new = sv.loc[~sv.answer_id.isin(old.answer_id), ["answer_id", "question", "text"]]
    new = new.assign(**{c: "" for c in COLUMNS if c not in new})
    sheet = pd.concat([old[COLUMNS], new[COLUMNS]], ignore_index=True).sort_values(["question", "answer_id"])
    GRADING_DIR.mkdir(exist_ok=True)
    sheet.to_csv(CODING, index=False, encoding="utf-8-sig")
    return sheet


def long_codes(sheet: pd.DataFrame, who: pd.DataFrame) -> pd.DataFrame:
    """One row per (answer, code), with the learner's session, condition and theme.

    `who` maps answer_id -> session, condition.
    """
    coded = sheet[sheet.codes.str.strip() != ""].merge(who, on="answer_id")
    long = coded.assign(code=coded.codes.str.split(";")).explode("code")
    long["code"] = long.code.str.strip()
    long = long[long.code != ""]
    long["theme"] = long.code.map(themes()).fillna("(not in a theme)")
    long["reviewed"] = long.reviewed.str.strip().str.lower().isin(["yes", "y", "1", "x"])
    return long
