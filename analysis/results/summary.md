# Results so far (Dec 13, 2026)

Provisional. The open answers were graded by an LLM (Claude) and the survey was coded by the same LLM. The team
hasn't checked them yet. Data collection is still open, so every number here will change. Rerun
`evaluation.ipynb` and update this page after each batch or after the review.

## Who took part

| | Control (expert answer) | AI tutor |
|---|---|---|
| Started the lesson | 16 | 19 |
| Took the pre-test | 13 | 18 |
| Finished (analysed) | 9 | 9 |
| Took the earlier lesson, with the compute step (before Dec 1) | 4 | 4 |
| Already finished an ML course | 4 | 7 |
| Answered the survey | 9 | 8 |

About half the people who started didn't reach the final quiz.

7 of the 9 AI learners got at least one rule-based reply instead of a real tutor reply (the fallback when the
tutor call fails or times out), mostly the closing reply. They are kept in the analysis and marked. Of the 2
others, one also had 4 failed tutor calls, so only 1 AI learner had the tutor working the whole way.

## RQ1: did the AI group learn more?

| | Control | AI |
|---|---|---|
| Pre-test ("Before we start: a short quiz", 9 points) | 63 % (SD 26) | 59 % (SD 19) |
| Final quiz (16 points) | 47 % (SD 12) | 44 % (SD 22) |
| Final quiz, adjusted for the pre-test (ANCOVA) | 46 % | 44 % |

- ANCOVA (as planned in M4): no difference. F(1, 15) = 0.08, p = .78, partial η² = .01. The AI group is
  2.5 points lower, but the 95 % interval goes from 21 points lower to 16 points higher.
- The gain check gives the same answer: Welch t(15.8) = −0.77, p = .45, d = −0.36 [−1.29, 0.57].
- The two tests have different questions and different maxima, so the lower final quiz score is not a loss
  of knowledge.
- The AI group's scores are more spread out. One AI learner scored 1 of 16 on the final quiz.
- Power: with 9 per group, we would detect a difference 80 % of the time only if it were huge (d ≥ 1.4).
  For a medium effect (d = 0.5) the chance is 17 %.
- Other cuts don't change the picture: AI runs without a rule-based reply before the revision (6 vs 9),
  p = .62; current lesson only (5 vs 5), AI 10 points higher, p = .36.

In one sentence: so far we see no difference in learning between the groups, and the study is too small to
show anything but a very large one.

## RQ2: did the AI group work differently?

Taken from the logs. Descriptive only, no tests.

| | Control | AI |
|---|---|---|
| Revised in "Remove a word" (sentence lab, experiment 3) | 3 of 9 | 5 of 9 |
| Revised in "Your turn to explain" (Formula chapter) | 5 of 9 | 3 of 9 |
| Never revised | 4 of 9 | 2 of 9 |
| Rubric score, "Remove a word", round 1 → 2 | 22 % → 33 % | 26 % → 40 % |
| Rubric score, "Your turn to explain", round 1 → 2 | 51 % → 60 % | 40 % → 67 % |
| Active time, whole lesson (median) | 16 min | 19 min |
| Active time, sentence lab (median) | 6 min | 10 min |
| Active time, Formula chapter (median) | 6 min | 10 min |

- More AI learners revised at least once (7 of 9 vs 5 of 9), but not more often overall.
- Those who revised gained a little on average, but the median change is 0: most revisions didn't add a
  new idea from the rubric.
- AI learners spent about 3 more minutes. They were slower everywhere, even in the warm-up before any tutor
  reply, so the extra time isn't only the tutor.
- The round 2 scores come from 3 to 5 learners per cell. Too few to compare.

## What learners said (survey)

Learners per group who mention each theme at least once (LLM codes, to be checked):

| Theme | Control (of 9) | AI (of 8) |
|---|---|---|
| Seeing the formula at work (clicking its parts, animations, visualisations) | 6 | 4 |
| Feedback as a reason to revise | 4 | 5 |
| Reasons not to revise | 6 | 2 |
| Maths and Q/K/V were hard | 3 | 5 |
| Writing in your own words was hard | 3 | 2 |

- What made things click was mostly the interactive formula and the visuals, in both groups.
- In the AI group, revising was driven by the tutor's feedback. One learner found its corrections
  not precise enough, and one rewrote mainly to get positive feedback.
- In the control group, the expert answer held people back: two kept their own answer so as not to copy it,
  one saw no point once the answer was shown.
- The hard parts were writing an explanation in your own words, the maths of the formula step, and linking
  query, key and value to something familiar.
- Byte: 6 of 17 say he kept them going or made the lesson less boring. 9 liked him or didn't care, without
  saying he changed anything (2 forgot him). One couldn't see him on a phone. No one says he got in the way.

## What we can and can't say

- We can't say the AI tutor helps or hurts learning. The groups are small and the result is close to zero
  with a very wide interval.
- The AI condition wasn't the one we planned: most AI learners got at least one rule-based reply.
- The process data hints that the two conditions lead to different revision behaviour (the expert answer
  discourages rewriting, the tutor encourages it), but these are small counts.
- Grades and survey codes are the LLM's until the team checks them. If the team changes a grade, rerun the
  notebook and update this page.
- Half the learners who started dropped out before the final quiz, and the ones who finished may be the more
  motivated ones.

## Figures for the slides

In `figures/` after running the notebook (not in git):

- `rq1_pre_post.png`: every learner's pre-test and final quiz, per group, rule-based runs dashed.
- `rq1_box.png`: final quiz and gain per group.
- `rq2_time.png`: active time per chapter.
