# Codebook for the survey

After the final quiz, learners answer four optional questions ("A few questions about the lesson"):

| Column | Question |
|---|---|
| `helped` | Think of a moment when something clicked. What was it? |
| `stuck` | Was there a moment you got stuck? What did you do then? |
| `revise` | After writing an explanation, you could change it. Did you? What made you decide? |
| `byte` | How did it feel to have Byte with you during the lesson? Did he make you want to keep going, get in the way, or neither? |

We sort these answers into themes (thematic analysis, as planned in M4). The work goes the same way as for the
open answers: an LLM codes first, then the team checks.

## How to code

1. The notebook writes `grading/survey_coding.csv`: one row per answer, without the group.
2. An LLM reads each answer and puts one or more codes from the table below in `llm_codes`, separated by `;`.
   The same codes are copied into `codes`. `llm_codes` stays as it was, so we can see what the team changed.
3. The team reads each answer and its codes. Fix `codes` if needed (add a new code to the table if none fits),
   write a reason in `notes` when you change something, and write `yes` in `reviewed`.
4. Check that the themes below still fit the codes. Rename, merge or split them if the answers say otherwise.
5. Run the notebook again. It counts, per group, how many learners mention each theme.

New answers come in while data collection is open. They get an empty `codes` cell; code them the same way.

## Codes

| Code | Question | Meaning |
|---|---|---|
| click-formula | helped | Things clicked with the formula: seeing it, its animation, or clicking its parts. |
| click-visuals | helped | Things clicked with a diagram, an animation or the visualisation of the values. |
| click-softmax | helped | Things clicked with softmax (the "Meet softmax" experiment, weights adding up to 100 %). |
| click-worked-example | helped | Things clicked by following an example step by step. |
| click-explanations | helped | Things clicked with the written explanations of the theory. |
| click-feedback | helped | Things clicked with the feedback on their explanation. |
| click-byte | helped | Names Byte's gifts as the moment that stood out. |
| no-click | helped | Says nothing really clicked. |
| prior-knowledge | helped | Already knew the topic. |
| playground | any | Learned from, or went back to, the interactive parts (bars, toggles, slider, clickable formula). |
| stuck-explaining | stuck | Got stuck putting things in their own words, or explaining an answer. |
| stuck-math | stuck | Got stuck on the maths, the notation or the formula step. |
| stuck-qkv | stuck | Couldn't link query, key and value to what they already knew, or to the right role. |
| stuck-playground | stuck | Got lost in an interactive part (for example a case with very negative numbers). |
| stuck-early | stuck | The first steps were hard. |
| stuck-overload | stuck | Felt the lesson became unclear or too much. |
| gave-up | stuck | Gave up on a step (for example answered "I don't know"). |
| own-strategy | stuck | Did something on their own to get unstuck, like writing on paper. |
| used-feedback | stuck | Used the feedback to get unstuck. |
| feedback-unclear | any | Found the feedback not precise enough to help. |
| not-stuck | stuck | Says they didn't get stuck. |
| revised-feedback | revise | Changed their explanation because of the feedback (tutor reply or expert answer). |
| revised-self | revise | Changed their explanation on their own, for example after rereading the question. |
| revise-for-approval | revise | Rewrote to get positive feedback. |
| liked-second-try | revise | Liked getting a second try. |
| no-revise-effort | revise | Didn't revise for lack of time, energy or interest. |
| no-revise-satisfied | revise | Didn't revise because their answer seemed right. |
| no-revise-answer-shown | revise | Didn't revise because the answer had already been shown. |
| no-revise-avoid-copying | revise | Kept their own answer so as not to copy the expert answer. |
| no-revise | revise | Says no, without a reason. |
| copied | revise | Took the feedback's wording without saying they understood it. |
| byte-motivating | byte | Byte made them want to keep going, or made the lesson less boring. |
| byte-fun | byte | Found Byte fun, cute or nice, without saying he changed anything. |
| byte-neutral | byte | Byte made no difference. |
| byte-forgot | byte | Forgot Byte was there. |
| byte-not-seen | byte | Couldn't see Byte (for example on a phone, where the garden is hidden). |
| byte-wanted-more | byte | Wanted to do more with Byte. |
| byte-distracting | byte | Byte got in the way. |
| no-answer | any | "Idk", "I pass", or nothing to code. |

## Themes

These themes are the LLM's proposal from the first 64 answers. The team still has to check them.
The notebook reads this table, so keep its three columns and list every code once.

| Theme | Codes | What it means |
|---|---|---|
| Seeing the formula at work | click-formula, click-visuals, click-softmax, playground, click-worked-example, click-explanations | Things clicked when learners saw the parts at work: clicking the formula, the animations, the bars. |
| Explaining is the hard part | stuck-explaining, gave-up | Writing an explanation in their own words is where many got stuck. |
| Maths and Q/K/V | stuck-math, stuck-qkv, stuck-playground, stuck-early, stuck-overload | Some got stuck on the maths or the formula step, or couldn't map query, key and value to anything they knew. |
| Feedback as a reason to revise | revised-feedback, revised-self, click-feedback, used-feedback, liked-second-try, revise-for-approval, feedback-unclear | Learners who revised mostly did it because of the feedback. One found the tutor's corrections not precise enough. |
| Reasons not to revise | no-revise-effort, no-revise-satisfied, no-revise-answer-shown, no-revise-avoid-copying, no-revise, copied | Lack of time or energy, feeling right already, or (in the control group) the answer was already on screen and changing theirs felt like copying. |
| Byte is nice but in the background | byte-motivating, byte-fun, byte-neutral, byte-forgot, byte-not-seen, byte-wanted-more, byte-distracting, click-byte | Opinions are split. Some say he kept them going or made the lesson less boring; others liked him with no effect, forgot him, or couldn't see him. No one says he got in the way. |
| Other | no-answer, no-click, prior-knowledge, own-strategy, not-stuck | Answers that don't fit a theme. |
