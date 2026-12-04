# Attention Playground (M3 prototype)

Interactive lesson on scaled dot-product attention. Spec: `../docs/superpowers/specs/2026-09-29-attention-playground-design.md`.

## Run
    npm install
    npm run dev        # http://localhost:3000  (?condition=ai | ?condition=control; add &pid=P07 for a participant)
                       # without ?condition, one is drawn at random (50/50) on entry
    npm test           # math, content invariants, tutor, API route

## AI tutor
Set `TUTOR_MODEL` and its key in `.env.local` (or in Vercel project settings). Without them, a
rule-based offline tutor answers.

    TUTOR_MODEL=anthropic/claude-haiku-5.5   AI_GATEWAY_API_KEY=…   # any Vercel AI Gateway id
    TUTOR_MODEL=groq:<model id>              GROQ_API_KEY=…         # free providers, called directly
    TUTOR_MODEL=openrouter:<model id>        OPENROUTER_API_KEY=…
    TUTOR_MODEL=gemini:<model id>            GEMINI_API_KEY=…

Study setup: `TUTOR_MODEL=anthropic/claude-haiku-5.5` (gateway) with `TUTOR_FALLBACK_MODEL=groq:openai/gpt-oss-120b`.
The backup is tried when the primary fails, within one 12 s budget; then the offline tutor. Each reply logs the model that wrote it.
Protection: Vercel firewall rule (20 requests/min per IP on `/api/feedback`), a $5/month AI Gateway team budget,
prepaid credits without auto top-up, and at most 1024 output tokens per call.

Prompt: `lib/tutor/prompt.ts` (formative reply after the first attempt, closing reply at the end).

### Comparing tutor models
Synthetic explanations (`eval/explanations.ts`, never real participant data) go through the real
prompt and checks for each model; the report lands in `eval/report-<date>.md`.

    npm run compare:models                                    # model ids your keys can use
    COMPARE_MODELS="groq:<id>,openrouter:<id>,gemini:<id>" npm run compare

## Pre-/post-test and data collection
Spec: `../docs/tests.md`. The profile questions (`PROFILE` in `content/steps.ts`) come right after consent, then the pre-test (before the hook);
the post-test is the last step. Record kinds: `profile`, `test`, `survey`, `session`.
Answers and session logs go to `POST /api/records`, which hands them to the store set in `.env.local`:

    COLLECT_STORE=none                       # default: nothing is kept (debug bar shows it in red)
    COLLECT_STORE=webhook                    # any URL that accepts a JSON POST
    COLLECT_WEBHOOK_URL=https://…
    COLLECT_WEBHOOK_SECRET=…                 # optional, sent as "Authorization: Bearer …"
    COLLECT_STORE=supabase                   # REST insert, one row per record
    SUPABASE_URL=https://<project>.supabase.co
    SUPABASE_SERVICE_ROLE_KEY=…              # server only, never NEXT_PUBLIC_
    SUPABASE_TABLE=study_records             # optional

Supabase table: `create table study_records (id bigint generated always as identity primary key, kind text,
session_id text, participant_id text, condition text, debug boolean, received_at timestamptz, data jsonb);`
A new backend is one function in `lib/collect/store.ts`.

### Pulling the data
Two read-only scripts read the Supabase table with the same `.env.local` keys (Node ≥ 20.6). Files land in
`data/`, which is gitignored because it holds participant answers. `?debug` sessions are left out unless you pass `--debug`.

    npm run pull                 # all rows → data/records-<time>.json, then an overview
    npm run survey               # reflection survey → data/survey-<time>.csv, answers printed by question
    npm run pull -- --debug      # include ?debug sessions (works for both)
    npm run pull -- --no-save    # print only, write no file (works for both)

`pull` prints record counts per kind × condition, one line per session (condition, age range, pre/post score, survey, log,
minutes), the mean pre → post per condition, and who took part: the profile answers (age range, studies, how they
heard of the study) counted per condition. A session is one participant: records are matched on `session_id`.
- Scores count auto-scored items only; open answers (`+N by hand`) are scored separately.
- `min` is the time from the first to the last logged event, so it includes time away from the tab. It is not active time.

`survey` prints the answers grouped by question, then by condition, with the first 8 characters of the
session id (the same as in `pull`). The CSV has one row per session; `duration_s` is the time spent on the survey page.
The question texts are copied in `scripts/pull-survey.mjs`: update them there when `SURVEY` in `content/tests.ts` changes.

## Where things live
- `content/steps.ts`: lesson flow, chapters, all learner-facing text, Byte's gifts (`GIFTS`)
- `content/tests.ts`: pre-/post-test items, answer keys and rubrics; `lib/assessment.ts` scores them
- `content/missions.ts`: the three explain tasks (contrast, remove, formula): rubrics, misconceptions, expert answers
- `lib/`: attention math, rule bricks (step 9), tiles, logger, tutor; `lib/nav.ts` says which steps have a Back button
- `components/steps/`: one view per linear step; `Lab.tsx` is the hub with six unlockable experiments in `components/lab/`
- `components/GiftProvider.tsx`: one gift for Byte per finished module (completion only, identical in both conditions)
- `components/garden/`: Byte's garden band (`Garden.tsx`) and its three.js world (`world.ts`), loaded lazily
