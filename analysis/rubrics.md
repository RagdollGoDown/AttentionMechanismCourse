# Rubric for the open answers

This file says how many points each open answer gets. It covers two kinds of answers:

- the four open questions of the **final quiz** (post-test). These give the learning score for RQ1;
- the three **explanations learners write during the lesson**, in both rounds (before and after feedback).
  These show whether revising helped, for RQ2.

Each question has a few ideas, each worth one point. The ideas come from the lesson
(`web/content/tests.ts` and `web/content/missions.ts`). The LLM grader gets this file as its instructions, so
any change here changes how it grades.

## Rules for every answer

1. Each idea earns 0 or 1. There are no half points. The answer's score is the number of ideas it earns.
2. Own words, short sentences, typos and other languages are fine. The idea has to be there, though: a word
   like "softmax" without saying what it does earns nothing.
3. Don't guess what the learner meant. If you have to read something into the answer, the point is missing.
   If the three of you are unsure, give 0.
4. If an answer states an idea and also its opposite, that idea gets 0.
5. Mark a misconception with 1 in its `!` column when the answer states it. Marking it never removes a point.
6. Empty answers, "I don't know", off-topic answers and answers that only repeat the question get 0 everywhere.
7. Grade copied text on what it says. If an answer copies the expert answer or the tutor's reply almost word
   for word, write `copied` in the notes.
8. Each idea is graded on its own: an answer can earn the second idea without the first.

In the sections below, the heading starts with the question's id. Ideas are in square brackets, and
misconceptions start with `!`.

## Final quiz (post-test)

### post-qkv-explain: final quiz, question 2 (LG1, 3 points)

**Question.** "Pick one word in a sentence. Explain how attention uses its query, and the keys and values of the
other words, to give it a new vector. (2 to 4 sentences)"

**Model answer.** The word's query is compared with the key of every word (a dot product), which gives one match
score per word. softmax turns the scores into weights, so a better match gets a bigger weight. The new vector is
the sum of the values, each multiplied by its weight.

- [qk] The query is compared with the keys (dot product, similarity, match), which gives one score per word.
  "We check how similar the query is to each key" earns it. Describing the roles alone ("the query is what the
  word looks for, the keys are what the others offer") does not.
- [weights] The scores become weights, and a better match gets a bigger weight ("softmax of the scores",
  "the higher the match, the more attention"). Naming "attention weights" without linking them to the scores
  does not count.
- [values] The new vector mixes the values, each weighted by its attention weight ("weighted sum of the
  values"). "The values are passed on" without saying they are weighted does not count.
- [!roles] Mixes up the roles: the values are compared with the query, or the keys or queries are what gets
  summed into the output.

### post-softmax: final quiz, question 3 (LG1, 3 points)

**Question.** "Why does attention apply softmax to the match scores, instead of using the scores directly as
weights? (1 to 3 sentences)"

**Model answer.** Scores can be any number, even negative, and softmax makes every weight positive. The weights
then add up to 1 (100 %), so each one is a share of the attention. A higher score still gets a higher weight.

- [positive] Scores can be negative; after softmax every weight is positive. The answer has to mention the sign
  ("negative", "positive", "≥ 0", "between 0 and 1"). "A probability distribution" alone doesn't earn this point.
- [sum] The weights add up to 1 (100 %, normalised, shares, "a probability distribution").
- [order] A higher score still gets a higher weight ("the best match gets the most", "keeps the order").
  "Only the largest one counts" is the misconception below and gets 0 here.
- [!maxOnly] softmax keeps only the highest score and gives the others 0.

### post-scale: final quiz, question 4 (LG1, 2 points)

**Question.** "Real models divide the match scores by √dₖ before softmax. In one sentence: what does this prevent?"

**Model answer.** With many numbers per key (a large dₖ), the scores get large. Without the division, softmax
gives almost all the weight to one word, and training gets stuck.

- [big] The scores get too large when dₖ is large ("too big numbers", "values explode"). Saying the scores get
  too big is enough, even without mentioning dₖ.
- [peak] Without the division, softmax puts almost all the weight on one word, or training gets stuck
  (vanishing gradients). "It keeps things stable" or "it normalises" without a consequence doesn't count.
- [!sumTo1] Thinks the division is what makes the weights add up to 1.
- [!cosmetic] Thinks the division changes nothing, or only the look of the numbers.

### post-swap-explain: final quiz, question 7 (LG3, 3 points)

**Question.** Question 6 compared "after the fishing trip the bank was quiet" with "after the robbery the bank was
quiet" and asked which word "bank" listens to most in the second sentence. Question 7 asks: "Explain your last
answer. Why does that word get the most weight, and what happens to the weights of the other words when 'fishing
trip' becomes 'robbery'? (2 to 4 sentences)"

**Model answer.** "robbery" fits the money meaning of "bank", so it matches the query of "bank" best and gets the
highest weight. Position doesn't decide: "the" and "was", right next to "bank", get no extra weight for being
close. The weights still add up to 100 %, so as "robbery" gains weight, the other words lose some.

- [match] "robbery" gets the most weight because it fits the meaning "bank" has here (money, a financial
  institution). "robbery is the most important word" or "it is a noun", with no link to the meaning of "bank",
  doesn't count.
- [position] Says that position or closeness doesn't decide. It must be said; leaving it out earns nothing.
- [shares] When "robbery" gains weight, the other words lose some, because the weights add up to 100 %.
  "The other weights stay the same" is the `!fixedPair` misconception.
- [!nearest] Thinks attention goes to the nearest word.
- [!fixedPair] Thinks each pair of words has a fixed weight.

## Explanations written during the lesson

Learners write these twice. Round 1 comes before any feedback. Round 2 is the optional revision, after the
feedback (AI group: the tutor's reply; control group: the expert answer). Both rounds use the same rubric, and
the sheets don't say which round an answer is.

### contrast: sentence lab, experiment 1 "Two contexts" (2 points, one round)

**Task.** The learner sees "after the fashion show the model smiled" and "after the training run the model
predicted", and clicks the word "model" listens to most in each. Only learners who pick the wrong word write
this: "Your pick was not the word 'model' listened to most. What made you think it was?" Grade what the answer
says about how attention picks a word, not whether the pick was right.

**Model answer.** "model" has two meanings. In each sentence it listens most to the word that fits the meaning it
has there: "fashion show" in the first sentence, "training run" in the second. Position doesn't matter: the word
right next to "model" ("smiled", "predicted") gets less weight.

- [context] The word "model" listens to most is the one that fits its meaning in that sentence (fashion in the
  first, machine learning in the second).
- [position] Says position doesn't decide: the neighbouring word gets less weight than the word that fits the meaning.
- [!nearest] Thinks attention goes to the nearest word ("I picked it because it's right next to model").

### remove: sentence lab, experiment 3 "Remove a word" (3 points)

**Task.** In "after the fashion show the model smiled", the learner notes the weight "model" gives to "fashion
show", removes "smiled", and predicts what happens to that weight. Then they see that the match score of
"fashion show" stayed the same while its weight went up, and answer: "The score of 'fashion show' did not change,
yet its weight went up. Why?"

**Model answer.** The score of "model" and "fashion show" depends only on those two words, so it stays the same.
Weights are shares of a total that always adds up to 100 %, and a word's weight depends on how its score compares
with all the other scores. When "smiled" leaves, its share (about 16 %) is freed and split among the remaining
words, so "fashion show" goes up.

- [sum] The weights always add up to 1 (100 %, a fixed total).
- [relative] A word's weight depends on how its score compares with the other words' scores, not on the pair
  alone ("it's relative", "it competes with the others").
- [freed] Removing a word frees its share, which goes to the words that are left ("fewer words to share the weight").
- [!fixedPair] Thinks each pair of words has a fixed weight.

### formula: Formula chapter, "Your turn to explain" (5 points)

**Task.** After exploring the formula softmax(QKᵀ/√dₖ)·V part by part, the learner writes one short sentence per
part, in five boxes: Q, Kᵀ, √dₖ, softmax, V. Each idea is graded in its own box only.

**Model answer.** Q is what "model" is looking for, its question to the sentence. K is what each word offers; Q
times Kᵀ compares them and gives one match score per word. √dₖ: long vectors make big scores, and dividing keeps
them in range so one word doesn't take all the weight. softmax turns the scores into positive weights that add up
to 100 %. V is what each word passes on; "model" takes a weighted mix of the values.

- [q] (Q box) Q is what the word is looking for, its question to the other words. "The query" or "the query
  matrix" with no role doesn't count.
- [qk] (Kᵀ box) Q·Kᵀ compares the query with every key and gives a match score per word. The comparison
  (match, similarity, dot product, score) must be there.
- [scale] (√dₖ box) Dividing by √dₖ keeps the scores from getting too large, so softmax doesn't put almost all
  the weight on one word. Either half is enough. "Normalise" or "scale" alone doesn't count.
- [softmax] (softmax box) softmax turns the scores into weights that are positive or add up to 100 %
  (a probability distribution, shares, "normalises").
- [values] (V box) The output mixes the values, weighted by the attention weights. "The values" or "the
  content" alone doesn't count.
- [!maxOnly] (softmax box) Thinks softmax keeps only the word with the highest score.
