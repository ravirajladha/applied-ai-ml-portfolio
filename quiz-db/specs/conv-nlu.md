# Understanding the User: Intents & Slots: coverage spec

**Ladder:** Specialist Topics › Conversational AI   ·   **Prerequisites:** nlp-classification (text classifiers, class probabilities), nlp-tagging (one label per word, entities), ml-metrics (precision, recall, thresholds), Python basics (dicts, lists, `re`, `datetime`)
**Why it matters for AI/ML:** An assistant acts on what it thinks was said. A message has to become a goal, a set of checked values, and a decision to act, ask or decline. Most failures of real assistants start here: badly cut intents, values stored in the wrong form, and guesses acted on without a check. This holds whether the reader is a small classifier or a large language model.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `intents` | Intents and how to cut them | intent as a goal; different words, same intent | too broad; too fine (values baked into names); counting intents after a slot is introduced | when to split a broad intent; what merging does to accuracy | an intent that the text cannot decide, because it depends on a record |
| 2 | `slots` | Slots and entity values | intent against slot values; values found by a list; counting values | roles by neighbouring word; one entity type, several slots; free-text slots | a list item found inside another word; a silent default is not something the user said | exclusions that a plain slot cannot hold |
| 3 | `training-phrases` | Training phrases | variety; copies teach little; the always-largest baseline | templates and twins across a split; wordings against phrases; where phrases should come from | splitting by template; a side cue learned instead of the goal | correcting calibrated scores from a balanced mix for a skewed live mix |
| 4 | `joint-models` | Joint intent-and-slot models | what a joint model returns; the two kinds of label that training needs | output shapes of the two heads; why the tasks help each other; the weighted loss | whole-message accuracy; the cost of a pipeline; the two rates do not multiply | a schema that repairs an impossible pair; values that no word supports |
| 5 | `thresholds` | Confidence: accept, ask or fall back | fallback; the asking band; high confidence is not certainty | cheapest of three actions; two close intents; a bar per action | break-even confidence; overconfidence; choosing a bar from a log | when asking costs more than the errors it prevents |
| 6 | `out-of-scope` | Out-of-scope requests | what it is; well written and still out of scope | near misses are the hard ones; word overlap; what an in-scope test set cannot show; in the domain but unsupported | the trade between the two rates; an `other` class knows only its examples; near misses hidden in an average | the same detector at two base rates |
| 7 | `normalising` | Normalising and checking values | one stored form; lakh; text against number | amounts with units; days counted from a date; ambiguous dates; keeping the raw words | the clock to count from; the weekday formula on that weekday; a unit shared by a range | `tonight at 12` and a check that catches it |
| 8 | `multi-intent` | Several requests in one message | counting requests; what a single label loses | splitting on `and`; a dictionary keeps one value; order of actions | tying values to requests; `there` across requests | requests served against messages scored; split first or read whole |
| 9 | `noisy-input` | Code-mixed, misspelt and noisy input | code-mixing; simple cleaning; correction is not always safe | stretched letters; a word with two readings; many spellings of one word | a corrector that changes a name; dropping unknown words drops `not` | routing by language; typos that break slot labels |
| 10 | `improving` | Improving from logs | where missing intents show up; counting fallbacks; no fallback is not success | smallest margin first; confusion as a share; signs of a wrong accept | uncertain messages give no fair estimate; weighting two samples | gains in one intent paid by its neighbour; clicks as biased labels |

## Must-know facts
- An intent is the goal of a message, chosen from a list the assistant can handle. A slot is a named detail the action needs; the words that fill it are its value.
- Cut intents by what the assistant must do differently. If only a value differs, it is a slot, not a new intent.
- Merging two confused intents always removes their mix-ups from the score. That is progress only if both lead to the same action.
- If the words cannot tell two intents apart, no amount of data will. Use a record or a question.
- One entity type (city) can fill several slots (origin, destination).
- Phrases need variety in wording, and should come from real messages. Phrases made from one template are near-copies and must stay on one side of a split.
- A joint model reads the message once and returns one intent plus one slot label per word. The two outputs can still contradict each other unless a schema is enforced.
- Whole-message accuracy (intent and every slot right) is at most the smaller of the two separate rates.
- Accept, ask or fall back: compare expected costs. With a wrong action costing W and a question costing Q, accept when the confidence is above 1 - Q / W, provided the confidence is calibrated.
- Out-of-scope messages can be fluent and close to the domain. Test near misses separately, on topics not used in training.
- Normalise to one form, then check: is it possible, is it allowed, is it later than now? Keep the raw words.
- Relative times are counted from when the user sent the message, in the user's time zone.
- Hindi in Latin letters has no single spelling, and small words such as `mat` (do not) reverse the meaning.
- Fallback logs show only the errors the assistant noticed. Confident errors are found by sampling accepted messages and by users who rephrase.
- Labelling the uncertain messages is good for training and useless as an estimate of live accuracy unless reweighted.

## Common traps (each one must have at least one question)
- One intent per city, date or product -> the list explodes and each has few phrases.
- Merging intents and announcing the higher accuracy.
- Storing a default as if the user had said it.
- Searching the raw text for a list item, so that it is found inside another word (`tea` in `steak`).
- Splitting template-made phrases at random -> a near-perfect score that means nothing.
- Multiplying intent accuracy by slot accuracy to get whole-message accuracy.
- One confidence bar for harmless and risky actions alike.
- Reading a softmax score as a chance without checking it.
- Believing that an `other` class covers everything else.
- Doing arithmetic on a number that is still text; losing the unit of the first number in `2 to 3 lakh`.
- Counting `tomorrow` from the server's clock.
- Splitting on every `and`.
- Dropping unknown words, and with them the negation.
- Spelling correction that rewrites a person's name.
- Taking a low fallback rate as proof of understanding.

## Interview angle
- **"How would you design the intents for a bank assistant?"** Start from real messages and the actions the bank can take. One intent per different handling, values in slots, a written definition with border examples, and two people labelling the same sample to find overlaps.
- **"How do you set the confidence threshold?"** Check calibration, write down the cost of a wrong action, a question and a fallback for each kind of action, then pick the cheapest action by confidence on labelled live messages.
- **"It scores 98% offline and users complain. Why?"** Look for near-copies across the split, phrases written by the team instead of users, an in-scope-only test set, and noisy or code-mixed messages missing from it.
- **"How do you handle requests you do not support?"** Reject by score, train with varied out-of-scope messages, test on unseen and near topics, and give frequent unsupported requests a label of their own with an honest reply.
- **"What do you label next week?"** Fallbacks grouped by topic, messages with a small margin, and a random sample of accepted messages, the last one to keep an honest estimate.

## Source material
To be added.
