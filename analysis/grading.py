"""Grading the open answers. See README.md, "Grading the open answers".

    uv run python grading.py export      # add new answers from Supabase to the sheets in grading/
    uv run python grading.py prompt      # write the LLM's instructions for the answers it has not graded
    uv run python grading.py import <question> <file.csv> --model "<LLM name>"   # store the LLM's points
"""
from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

import pandas as pd

from lib import data, grades


def cmd_export(args):
    rows = data.load_records(args.snapshot)
    p = data.participants(rows)
    complete = p[p.has_pre & p.has_post]
    answers = grades.answers_to_grade(data.open_answers(rows), data.explanations(rows), complete)
    print(grades.export_sheets(answers).to_string())
    print("\nNext: `grading.py prompt` for the new answers, or open the sheets in grading/ if the LLM has graded them.")


def llm_columns(item: str) -> list[str]:
    return ["answer_id"] + grades.ideas(item) + grades.flags(item) + ["reason"]


def cmd_prompt(args):
    for item in grades.ITEMS:
        sheet, done = grades.read_sheet(item), grades.read_llm(item)
        todo = sheet[~sheet.answer_id.isin(done.answer_id)]
        out = grades.GRADING_DIR / f"llm_prompt_{item}.md"
        if todo.empty:
            out.unlink(missing_ok=True)
            print(f"{item}: nothing new to grade")
            continue
        answers = "\n\n".join(f"[{r.answer_id}]\n{r.answer or '(empty)'}" for r in todo.itertuples())
        out.write_text(
            "You are grading answers from a study on the attention mechanism. Use the rubric below exactly, "
            "and be strict (rule 3). You don't know which group a learner was in, or whether an answer is a "
            "first try or a revision. Grade each answer on its own.\n\n"
            + grades.general_rules() + "\n\n" + grades.section(item) + "\n\n"
            "## Answers\n\n" + answers + "\n\n## Your reply\n\n"
            "Reply with a CSV table and nothing else, one row per answer, with this header:\n\n"
            + ",".join(llm_columns(item)) + "\n\n"
            "Put 0 or 1 in each idea and misconception column. In `reason`, write one short sentence in double "
            "quotes saying which words earn or miss each point.\n")
        print(f"{item}: {len(todo)} answers -> grading/{out.name}")


def cmd_import(args):
    item = args.item
    if item not in grades.ITEMS:
        sys.exit(f"Unknown question {item}. Use one of: {', '.join(grades.ITEMS)}")
    raw = Path(args.file).read_text().strip().strip("`")
    new = pd.read_csv(io.StringIO(raw[raw.index("answer_id"):]), dtype=str, keep_default_na=False)
    missing = set(llm_columns(item)) - set(new.columns)
    if missing:
        sys.exit(f"Missing columns: {sorted(missing)}")
    unknown = set(new.answer_id) - set(grades.read_sheet(item).answer_id)
    if unknown:
        sys.exit(f"These answer_ids are not in sheet_{item}.csv: {sorted(unknown)}")
    for c in grades.ideas(item) + grades.flags(item):
        if not new[c].str.strip().isin(["0", "1"]).all():
            sys.exit(f"Column {c} must hold only 0 or 1")
    new = new[llm_columns(item)].assign(model=args.model)
    old = grades.read_llm(item)
    merged = pd.concat([old[~old.answer_id.isin(new.answer_id)], new], ignore_index=True)
    merged.to_csv(grades.GRADING_DIR / f"llm_{item}.csv", index=False)
    print(f"{item}: stored {len(new)} LLM grades, copied into {grades.prefill(item)} sheet rows")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export")
    e.add_argument("--snapshot", default=None, help="a file in analysis/data/, or 'latest'. Default: read Supabase")
    e.set_defaults(func=cmd_export)
    sub.add_parser("prompt").set_defaults(func=cmd_prompt)
    i = sub.add_parser("import")
    i.add_argument("item")
    i.add_argument("file")
    i.add_argument("--model", required=True, help="which LLM graded, e.g. 'Claude Opus 5.5'")
    i.set_defaults(func=cmd_import)
    a = ap.parse_args()
    a.func(a)
