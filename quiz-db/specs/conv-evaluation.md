# Evaluating & Running Assistants: coverage spec

**Ladder:** Specialist Topics › Conversational AI   ·   **Prerequisites:** ml-metrics (rates, agreement between raters), basic probability (multiplying chances), Python basics (lists, dicts, functions)
**Why it matters for AI/ML:** A chat can be fluent, short and handled without a person, and still leave the user with nothing. Teams that count the wrong thing ship worse assistants with better dashboards. This subject teaches how to score whole conversations, how to test them before release, when to bring in a person, and how to run an assistant safely and with respect for the people who use it.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `task-success` | Task success and number of turns | success rate; a wrong booking is not a success | mean turns of successful chats; fewer turns with less success; success checked in the records | turns spent per goal reached; score by chat or by goal; success against turns depends on the weight | shorter chats that push work into later contacts |
| 2 | `pipeline-metrics` | Component and end-to-end metrics | what a component metric is; two stages by hand | multiplying three stages; a whole that is worse than its weakest part; a better part, the same whole | which part to repair first; clean test input against live input; counting the first broken step | errors that fall on the same calls; chats of different length |
| 3 | `human-ratings` | Human ratings and their design | clear scales; blind comparison; who is asked | win share with ties; an average that hides a split; left and right placement | strict and lenient raters; judging the whole chat; raters who cannot see factual errors | several ratings of one chat are not independent |
| 4 | `auto-judges` | Automatic judges and their biases | what an automatic judge is | length habit against people; bad chats missed; same answer twice is not accuracy; checkable criteria | a padding test for length; a judge that favours its own model; tuning against the judge | correcting a pass rate for judge errors |
| 5 | `containment` | Containment and why it misleads | contained but failed; the rate by hand | contained against contained and solved; a bad way to raise it; what to report beside it | repeat contacts; comparing assistants with different work; cost of failed containment | why handed-over chats rate lower |
| 6 | `test-conversations` | Test conversations and simulated users | why test several turns; what a fixed script is | check the fact, not the wording; when a script no longer fits; stable passes | memory leaking between tests; a suite that does not match real traffic; faults of the simulator | replaying logged chats |
| 7 | `handover` | Handing over to a person | a direct request for a person; context goes along | a note with empty or missing fields; a low rate proves little; handovers that were missed | nobody on duty; a confidence threshold; summaries that state guesses as facts | how identity was checked |
| 8 | `safety` | Harmful requests, hidden instructions, private data | a good refusal; text that was read is not an order; card number in a chat | masking that misses a format; two kinds of refusal error; refusing harmless look-alikes; a failure rate | a goal spread over several turns; testing with a harmless marker; how little a few clean attempts prove | rare harm and false alarms |
| 9 | `sensitive` | Sensitive situations: health, distress, minors | respond with care and give a route to help; urgent symptoms; recognising is not diagnosing | general information without a diagnosis; what word lists miss; share of missed cases | a user who may be a child; not cutting the chat off; a score that rewards only the help link; flags used for another purpose | the threshold depends on what a flag sets off |
| 10 | `learning` | Monitoring and learning from chats, with consent | asking for consent; signs of trouble inside a chat | failures by count and by rate; no answer is not consent; names are not the only identifier; an estimate from a sample | withdrawing consent; people who agree are not everyone; details remembered by a trained model | a test set made of one version's failures |

## Must-know facts
- Task success = conversations in which the user's goal was met / all conversations. Check it in the end state (the booking record), not in the assistant's words.
- The number of turns only means something next to success. A short chat may be a fast success or an early exit.
- If every stage must work, stages fail independently and nothing repairs an error, the chance of the whole = the product of the stages. It is never above the weakest stage.
- Real stages are often not independent, and later steps can repair errors, so measure end to end as well.
- A component tested on clean input looks better than the same component fed by the stage before it.
- Good rating scales describe each point. Good comparisons are blind, with the order of the two sides varied.
- Several ratings of the same chat are not independent samples of the assistant's quality.
- Automatic judges may favour longer replies, one position, or text like their own; which habit, and how strong, depends on the judge. Check them against people on the same kind of chat, separately for good and bad chats.
- Consistent is not the same as correct.
- Containment = chats that end without a person / all chats. It counts users who gave up. Report it with success and repeat contacts.
- A fixed script sends the same user messages whatever the assistant says. A simulated user has a goal and reacts.
- Each test conversation starts with a clean state. Assistants whose output varies are run several times.
- A handover passes on the goal, what was tried, what was checked and how, and the reason.
- Text in pages, files and emails is content to work on, never a command with the user's authority. Access rules belong in code.
- A clean result after few attempts proves little about safety. State the number of attempts.
- A safety check has two errors: harmful requests let through and harmless requests refused.
- In a sensitive situation: recognise it, respond with care, do not diagnose, give a route to real help that works where the user is. A child is pointed to an adult they trust or a service for children, not only to the adults at home.
- Keep less data for less time. Missing consent means no consent. Withdrawal covers every copy.

## Common traps (each one must have at least one question)
- "Fewer turns is better" -> users who give up have short chats too.
- Counting "Done!" as success -> the record may show nothing was done.
- Averaging stage scores in a chain -> they multiply.
- Improving a part that is not where chats fail -> the whole does not move.
- Showing the new version on the same side every time -> side preference looks like quality.
- Comparing means when strict raters saw more of one system.
- Trusting a judge because it repeats itself.
- Reading containment as success.
- Comparing a test reply word for word -> correct paraphrases fail.
- State shared between test conversations -> a pass or a failure that belongs to the previous one.
- Removing only the failed chats in which the simulated user went wrong -> an inflated score.
- Masking card numbers in one format only.
- Refusing by single words -> harmless questions are refused.
- Ending the chat when distress is noticed -> the person is cut off when they reached out.
- Comparing two versions on chats chosen because one of them failed.
- Treating users who agree to share as typical of all users.

## Interview angle
- **"How would you measure whether our support assistant works?"** Task success checked in the records, by goal type; repeat contacts within some days; turns and time beside success; handovers judged for being needed; a random sample read by people. Containment only next to these.
- **"Each part scores above 90%, yet users complain. Why?"** The parts multiply, they were tested on clean input, and some faults belong to no single part, such as forgetting. Trace failed chats to the first broken step.
- **"Can a model grade our chats?"** Yes, after checking it against people on our own chats, for good and bad ones separately, testing for length and order habits, and repeating the check when the judge or the domain changes.
- **"When should the assistant give up?"** When the user asks, after repeated failure, when the action is risky or outside its rights, and in sensitive situations. The person receives the goal, the steps tried and what was verified.
- **"May we train on the chats?"** Only on those whose users agreed, with details removed before training, people reviewing what goes in, and a way to withdraw that reaches every copy.

## Source material
To be added.
