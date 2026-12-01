# Pre-test and post-test

Implements M3 §2, §5.3 and §7. Items live in `web/content/tests.ts`. Every number in them is computed
from `lib/attention.ts` and checked by `web/tests/content-tests.test.ts`.

## Why two tests

- **Pre-test** (lesson step 2, between the welcome and the hook, ~5 min): a *prerequisite test* in the sense of
  mastery learning (dot product, matrix product, probability distribution, embedding, softmax), prior exposure
  (attention, ML course), and **one short item per learning goal**. It gives (1) the score used to assign the
  condition so both groups start level, and (2) a baseline per goal, used as a covariate and for gains.
  It is scored automatically, so the experimenter can read the score right away.
- **Post-test** (last lesson step, ~6 min, identical in both conditions): every goal on new material
  (backward design). LG1: Q/K/V roles, why softmax, one scaling sentence.
  LG3: a new ambiguous word, *bank* (transfer). No feedback and no correct answers are shown in either test.

## Items

| Test | Id | Goal | Kind | Scoring |
|---|---|---|---|---|
| pre | bg-attention, bg-ml | background | choice | not scored (covariates) |
| pre | pre-dot, pre-matmul, pre-prob, pre-embedding, pre-softmax | prereq | number / choice | auto, 1 pt each |
| pre + post | qkv-match | LG1 | match (same item in both) | auto, 1 pt per role (3) |
| pre | pre-remove (*bat*) | LG3 | choice (twin `lg3-remove`) | auto |
| post | post-qkv-explain, post-softmax, post-scale | LG1 | open text | rubric, 1 pt per idea (3 + 3 + 2) |
| post | post-remove (*bank*) | LG3 | choice (twin `lg3-remove`) | auto |
| post | post-swap, post-swap-explain (*fishing trip* → *robbery*) | LG3 | choice + open text | auto + rubric (3) |

Knowledge items offer "I don't know" to cut guessing. The formula is **not** shown in either test.

**LG2 dropped (Dec 1, 2026).** The compute step (worked 3-token example + practice) was removed to bring a run to
20–30 min, and with it the LG2 items `pre-weight` and `post-compute` (twin `lg2-weights`). Runs recorded before
this keep them in their stored items: leave them out when scoring, so every run is scored on the same items
(pre-test 9 auto points, post-test 5 auto + 11 rubric points).

## Reflection survey (after the post-test)

A last step, `reflection` (~3 min, `SURVEY` in `web/content/tests.ts`): the qualitative measure of the M4 plan.
Four open questions, optional, identical in both conditions: a moment something clicked, a moment of being stuck
and what came next, whether and why they revised their explanation (RQ2), and Byte (did he make them want to keep going, get in the way, or neither).
Sent as a `survey` record (answers, duration), then the full session log. Behaviour toward Byte is also in the log
(`garden_toggled`, `pet_petted`), and so is the gift window: `gift_offered` (window shown) and `gift_opened`
(`via`: button, close or hidden; `ms` in the window), so time on gifts can be taken out of time per step.

## Assigning the condition

It runs before the hook, so nothing in the lesson has taught its answers yet, and it is one session with the lesson.

- Study link **without** a condition (`/?pid=P07`): the pre-test ends on "please tell the experimenter". A collapsed
  "For the experimenter" panel shows the scores per goal, the prior-exposure answer and the save status, with
  two buttons, "Continue: AI tutor" / "Continue: control". The choice is logged as `condition_change`
  (`from: null`), written into the URL, and the lesson goes on to the hook. Events before it have `condition: null`.
- Link **with** `?condition=ai|control`: the learner just clicks "Start the lesson" (the panel is still there).
  Any other value counts as no condition.

Suggested rule (to confirm as a team): two strata ("studied attention before" yes/no), then alternate AI/control
within each stratum in arrival order, and check after ~10 participants that the mean pre-test scores are close.

## Data

Each submit sends two records to `POST /api/records`: `test` (answers, per-item score, first/last touch time,
scores per goal, pending rubric points) and `session` (the full event log, as in the download). Events:
`test_answer`, `test_submit`, `calc_use`, `data_sent`. Over the whole lesson, `text_paste` (step, field, number of
characters, never the text) and `tab_hidden` / `tab_visible` (step) show pastes and time spent away from the page, since
sessions are not supervised. The pre-test sends the session log so far; the post-test sends the complete one (same `sessionId`).

The server passes records to the store chosen by `COLLECT_STORE` (see `web/README.md`): `none` (default, nothing
is kept), `webhook` (any URL that accepts JSON) or `supabase` (REST insert, no SDK). The debug bar shows the
store in red when nothing is kept. If a send fails, the page offers the JSON download.

## Open points

- Rubric scoring of the open items: who scores, and blind to the condition (M3 placeholder).
- The pre-test shows the role wording of Q/K/V before the lesson (mild priming, the same in both groups).
- Lesson + tests + survey now take ~50 min (the welcome and consent pages say so). The post-test can be cut by dropping post-qkv-explain if needed.
- `/api/records` has no authentication: fine for a supervised study, but anyone with the URL can post records.
