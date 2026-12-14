# Study analysis

This folder holds the analysis of our study, following the M4 plan (section 4). One change from M4: LG2
(computing attention by hand) was dropped on Dec 1, 2026, so its quiz items are not scored.

| File | What it is |
|---|---|
| `evaluation.ipynb` | The whole analysis. It reads the data, scores it, and runs the tests for RQ1 and RQ2, then shows the survey answers. |
| `rubrics.md` | How many points each open answer gets. |
| `codebook.md` | The codes and themes for the survey answers. |
| `results/summary.md` | A short summary of the current results, for the slides. |
| `grading.py` | Makes the grading sheets and the LLM grader's instructions. |
| `lib/` | The code behind the notebook. The plots and effect sizes are adapted from the CS-411 statistics session. |

The folders `data/`, `grading/` and `figures/` are not in git because they contain participant answers.

## Running the notebook

You need [uv](https://docs.astral.sh/uv/) and the Supabase keys in `web/.env.local` (the same ones `npm run pull` uses).

    cd analysis
    uv sync
    uv run jupyter lab evaluation.ipynb

The notebook reads Supabase each time it runs, so you don't download anything. It also saves a copy of the
data in `data/`. When data collection ends, set `SNAPSHOT = "latest"` in the first cell so the final results
always come from that same copy.

Before committing, clear the notebook's outputs, since they show participant answers:

    uv run jupyter nbconvert --clear-output --inplace evaluation.ipynb

## Grading the open answers

Some answers are written text, so a computer can't score them. There are two kinds:

- the four open questions of the final quiz (questions 2, 3, 4 and 7). They count toward the post-test score (RQ1);
- the explanations learners write during the lesson: in the sentence lab ("Two contexts" and "Remove a word")
  and in "Your turn to explain" at the end of the Formula chapter. Their scores show whether revising helped (RQ2).

`rubrics.md` lists the ideas that earn a point for each question. Grading works like this:

1. **Make the sheets.** `uv run python grading.py export` writes one sheet per question in `grading/`, for
   example `sheet_post-softmax.csv`. Each row is one learner's answer. The sheet doesn't show the group or the
   round, so you grade without knowing them.
2. **The LLM grades first.** `uv run python grading.py prompt` writes one instruction file per question
   (`grading/llm_prompt_<question>.md`), with the rubric and the answers. Paste it into any LLM (Claude, ChatGPT,
   Claude Code...) and save its reply as a `.csv` file. Then store it:
   `uv run python grading.py import <question> <reply.csv> --model "<LLM name>"`.
   The LLM's points now appear in the sheet, with its reason for each.
3. **The three of you review.** Open each sheet (in Excel or Google Sheets) next to `rubrics.md`. For each row,
   read the answer and the LLM's points. Change a point if you disagree, then write `yes` in `reviewed`. Use
   `notes` for anything worth remembering. Decide together when you're unsure.
4. **Run the notebook again.** It uses the reviewed points. Section 5.1 shows how often you changed the LLM's
   points. The report needs that number.

When new participants arrive, repeat steps 1 to 4. Answers you have already reviewed stay as they are.

Until every answer is reviewed, the notebook marks the results as provisional.

## Coding the survey

After the final quiz, learners answer four open questions (what clicked, where they got stuck, why they did or
didn't revise, and how Byte felt). It works like the grading: the notebook writes `grading/survey_coding.csv`
(one row per answer, without the group), an LLM puts codes in it, and the team checks each row and writes `yes`
in `reviewed`. The notebook then counts, per group, how many learners mention each theme. `codebook.md` has the
codes, the themes and the steps.

## Results summary

`results/summary.md` is a short summary of the current results for the presentation. It holds group numbers
only, no answers, so it can go in git. Update it after each new batch of participants or after the review.
