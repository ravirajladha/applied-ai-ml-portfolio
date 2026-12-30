# Dialogue State & Policy: coverage spec

**Ladder:** Specialist Topics › Conversational AI   ·   **Prerequisites:** Python basics (dicts, loops, functions), intents and slots (what a single message means), simple probability
**Why it matters for AI/ML:** Reading one message well is not enough to finish a task. An assistant has to remember what was settled, decide what to do next, call real services and own up when they fail. Most costly failures of assistants (double bookings, payments nobody agreed to, "your table is booked" when it is not) are failures of state and policy, not of language.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `state` | Dialogue state | what the state holds after several turns; why one message is not enough | one state per conversation; the last question asked is part of the state | an explicit record beside the transcript; several guesses with probabilities; two saves that overwrite each other | returning to an old conversation: what to keep and what to fetch again |
| 2 | `slot-filling` | Slot filling: what to ask next | the next missing slot; how many are left; never ask for what is known | required, optional and conditional slots; an answer to a different question | the question that narrows most; a zero that looks empty | one question at a time against one big question |
| 3 | `tracking` | Tracking changes and joint goal accuracy | "no, make it Friday"; joint goal accuracy defined | joint goal accuracy by hand; removing a value | values that depend on a changed value; undo; an error that sticks; empty slots flatter slot accuracy; same value, two spellings | a second request that is not a correction |
| 4 | `references` | Carrying context across turns | "the second one"; what a short follow-up leaves out | rewriting a follow-up so that it stands alone; inherited values | a list that was re-sorted after it was shown; facts that fall out of a message window | storing the resolved item, not the user's words |
| 5 | `policies` | Policies: choosing the next step | what a policy decides; a small state machine | finite-state against frame-based; unexpected input; branches multiply | rules around a language model's choice; mixing designs | a rule that must hold belongs in code; judging a policy by agreement with logs |
| 6 | `confirmation` | Confirmation and the cost of a mistake | explicit against implicit; which action needs a check | a rule from confidence and risk; "no, Thane" | break-even between asking and the cost of a mistake; habitual yes | a yes belongs to one exact set of values |
| 7 | `tool-calls` | Calling tools and telling the truth | a missing required argument; reporting failure | validating arguments; calls at the same time | partial failure and undoing; "none found" against "could not check"; valid is not the same as meant | a value the user never gave; one deadline for the whole turn |
| 8 | `digressions` | Digressions and resuming | answer, then come back; a stack of tasks | nested side questions; side question against change of task | slots kept apart per task; tasks that lapse | a yes matched to the wrong question |
| 9 | `safe-actions` | Actions that cannot be undone | which actions are hard to undo; a double tap | a timeout is not a "no"; a retry with the same key | a new key per attempt; the scope of a key; the receiver must remember keys | a model that forgets it has paid; a changed request after a timeout; a crash between acting and recording |
| 10 | `learning` | Learning a policy by reward | a sensible reward; adding one up; what a simulated user is | comparing two policies; a reward that teaches giving up | the value of asking first; the gap between simulated and real users; logs that lack the other choice | a reward that counts lost users as solved |

## Must-know facts
- The dialogue state is the record of what the user wants, what is known, what was last asked and what has been done. It lives per conversation.
- A message such as "seven" gets its meaning from the state, above all from the question asked last.
- Slot filling asks for the next missing required slot, skips what is known, and accepts answers that arrive early.
- "Filled" is not the same as "truthy": 0 and "no" are answers.
- A correction replaces one value and keeps the rest, but values that depended on the old one must be checked or cleared.
- Joint goal accuracy = turns where the whole state is right / all turns. One wrong slot makes the turn wrong, and an unrepaired error spoils every later turn.
- Finite-state: fixed order, easy to test, rigid. Frame-based: slots in any order. Learned: from data or reward. Language model: flexible, needs hard limits in code.
- Explicit confirmation costs a turn; implicit confirmation shows the value while moving on. Choose by the chance of a mistake times its cost.
- Validate tool arguments; a valid value can still be one the user never gave.
- Tell the user what really happened, part by part. A timeout means "unknown", not "failed" and not "done".
- An idempotency key names one confirmed request. It stays the same over retries and changes for a new request.
- A reward says what to aim for, not what you meant. Simulated users make practice cheap, but they are not real users.

## Common traps (each one must have at least one question)
- Acting on the latest message alone -> earlier details are lost.
- `if not state.get(slot)` -> a slot answered with 0 is asked for again and again.
- Clearing everything on a correction, or clearing nothing -> repeated questions, or a hotel in the wrong city.
- Quoting accuracy per slot when most slots are empty -> an idle tracker looks good.
- Resolving "the second one" against a freshly sorted list.
- Trusting a sentence in the prompt to enforce a safety rule.
- Asking "are you sure?" at every step -> people say yes without reading.
- Reporting "no flights" when the search itself failed.
- Matching a yes to an older question.
- Retrying after a timeout with a new key -> two bookings.
- Charging only for turns in the reward -> the policy learns to hang up.

## Interview angle
- **"How would you track state in a booking assistant?"** A record per conversation with required slots, the last question asked and the actions already done; update it with the change found in each turn; clear dependent values on a correction; measure joint goal accuracy with values put into one normal form.
- **"Rules or a language model for the next step?"** Let the model handle open-ended choices and wording, and let code decide which steps are allowed in the current state. A rule that must never be broken is enforced where the action runs.
- **"When do you confirm?"** Compare the chance of a mistake times its cost with the cost of one more question. Money and deletions: explicit, with the exact values. Cheap and easy to undo: implicit or none.
- **"The booking call timed out. What now?"** The outcome is unknown. Look it up, or retry with the same idempotency key. Tell the user it is being checked. Never claim success and never retry with a new key.
- **"How would you learn the policy?"** Start by imitating good human agents, practise against simulated users with a reward for success and a small cost per turn, then test with real users inside hard limits.

## Source material
To be added.
