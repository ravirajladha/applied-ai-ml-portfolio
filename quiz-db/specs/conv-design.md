# Dialogue Systems & Conversation Design: coverage spec

**Ladder:** Specialist Topics › Conversational AI   ·   **Prerequisites:** Python basics (lists, dicts, functions); the idea of a text classifier helps but is not required
**Why it matters for AI/ML:** A strong model inside a badly designed conversation still fails its users: they do not know what to ask, cannot tell what was understood, and have no way back from an error. This subject teaches how to choose the kind of system, shape its turns, and read logs to find the design fault. Every design choice is argued from the user, the goal and what was observed, not from taste.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `system-kinds` | Task, question-answering and open chat systems | recognising a task system; what open chat is | longer talk is not better for a task; a question that turns into a task; a small router | routing errors multiply with answer errors | a correct answer that leaves the user's real goal unmet |
| 2 | `design-approaches` | Rule-based, retrieval, generative and hybrid designs | what a rule bot does; a miss when no keyword matches; retrieval picks from a store | first match wins; approved answers only; the nearest stored question can be wrong | rules that hide the model; exact figures from data, wording from a model; rules that can never fire | a new broad rule breaks old messages |
| 3 | `pipeline` | The parts of a pipeline and end-to-end models | what the policy does; the order of the parts; adding speech | running a tiny pipeline; finding the failing part in a log; errors multiply | what end-to-end makes harder; words without an action; replacing one part by a perfect one; counting wrong actions | a better part that makes the whole worse |
| 4 | `turns-acts` | Turns and dialogue acts | what an utterance does; counting turns; "ok" has several uses | a request worded as a statement; form is not function; a question that leaves the bot's own question open; promises | a question that "yes" can answer; nested pairs; questions left open | the same word needs the turn before it |
| 5 | `grounding` | Grounding: showing you understood | echoing the content; "OK" shows little; an echo exposes a misreading | echo only what is new; feedback covers only the part it repeats | paraphrase against copying; a new item hidden in a full repeat; pending and shared facts | moving on is weak evidence; the cost and saving of an echo |
| 6 | `initiative` | Initiative: who leads the conversation | system initiative; mixed initiative; needless questions | measuring who opens the topics; when the system should lead; turns saved | one design for new and daily users; the better leader depends on the mix of users | an open prompt that saves nothing |
| 7 | `prompts-menus` | Opening prompts and menus | an opening that says what can be done; ends of a menu; labels in users' words | menu depth; popular options first; overlapping labels; errors over levels | typed requests beside buttons; breadth against depth | a menu order that keeps moving |
| 8 | `repair` | Repair when it goes wrong | a helpful first repair; the fallback rate; repeating a prompt | failures in a row; help that grows; a ladder with a last step | misunderstanding against non-understanding; judging each repair step by the users who reach it | failures spread over a task; a choice list that forces a wrong choice |
| 9 | `persona-honesty` | Persona, and being honest about being a machine | what a persona is for; "am I talking to a person?"; a name is not disclosure | invented experience; a persona or introduction that promises too much | hiding the bot for short-term gain; an automatic disclosure check that passes too easily | liked is not the same as safe to rely on |
| 10 | `channel-choice` | Chat, voice or an ordinary form | many known fields; hands and eyes busy; listening against reading | finding the right form by talking; long spoken lists; privacy; a small chooser | what a chat loses against a form; the break-even point | combining a form and a chat |

## Must-know facts
- A task system helps the user finish something specific; a question-answering system gives information; an open chat system keeps a conversation going. Many products combine them, and must work out which one is wanted.
- For a task, fewer turns for the same result is better. For open chat, a long conversation may be fine.
- A rule-based bot matches hand-written patterns. A retrieval bot picks a stored reply. A generative bot composes new text. A hybrid combines them.
- Stored replies can be approved in advance; generated replies can handle new wording but can state things that are false.
- A classic text pipeline: understanding, state tracking, policy (what to do next), generation (how to word it). Speech recognition and synthesis go around it.
- An end-to-end model replaces several parts with one learned mapping from conversation to reply. It does not by itself carry out an action in another system.
- A turn is everything one speaker says before the other takes over.
- A dialogue act is what the speaker does with an utterance: ask, request, inform, promise, agree. The form of the sentence does not settle it.
- Grounding means making sure that both sides share the same understanding. Repeating the content shows more than "OK".
- System initiative: the system leads. User initiative: the user leads. Mixed: either can take the lead.
- A good opening says what the system can do and ends with one clear question.
- With b options on each screen, d screens reach at most b to the power d ends.
- Non-understanding: the system knows it has no reading. Misunderstanding: it acts on a wrong reading and does not know.
- Each repair in a row should give new help, and there must be a last step that ends the loop.
- A persona is a consistent manner. It never justifies claiming to be a person or inventing experience.
- A form shows all the fields at once and lets the user fix any of them; a chat helps people who do not know what they need; voice helps when hands or eyes are busy.

## Common traps (each one must have at least one question)
- "Longer conversations mean users like it" -> for a task they mean more work.
- Putting a broad keyword rule before a narrow one -> the narrow rule never fires.
- Trusting the nearest stored reply -> something is always nearest, even when nothing fits.
- Letting a model write "done" without the action having happened.
- Improving one part alone and expecting the whole to improve.
- Reading "ok" or "yeah" as agreement.
- Asking an either-or question that invites "yes".
- "OK, got it" as proof of understanding.
- Repeating the whole list after every change -> the new detail, where the mistake is, gets lost.
- Opening with "ask me anything".
- Two menu labels that could both hold the same request.
- Repeating the same prompt after a failure.
- Reading a low fallback rate as proof that the bot understands.
- A persona that implies skills the system does not have.
- Turning a good form into a chat because chat is newer.

## Interview angle
- **"Rules, retrieval or a generative model?"** Ask what must be exact, how varied the wording is, and who has to approve replies. Fixed, approved answers: retrieval or rules. Varied wording: a model for understanding and phrasing, with facts and actions taken from systems that hold them.
- **"Pipeline or end-to-end?"** A pipeline can be inspected and tested part by part, but errors multiply and the interfaces need upkeep. An end-to-end model needs fewer hand-made steps and is harder to trace; actions still need real calls and checks.
- **"The fallback rate is only 2%. Is the bot good?"** Not shown. That counts the times the bot knew it was lost. Look for user corrections, repeats, and tasks that ended wrongly.
- **"How would you design repair?"** Say what went wrong, offer something new each time (a rephrased question, examples or choices, another route), count failures over the task as well as in a row, and always leave a way out.
- **"Should this form be a chatbot?"** Only if users do not know what to enter or which form they need. For known fields a form is faster to scan and to correct. Often the best answer is a form with help at the hard step.

## Source material
To be added.
