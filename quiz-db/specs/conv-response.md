# Generating Replies: coverage spec

**Ladder:** Specialist Topics › Conversational AI   ·   **Prerequisites:** Python basics (strings, lists, dictionaries), what a token is, what a language model does
**Why it matters for AI/ML:** The reply is the only part of an assistant that the user sees. A bot can understand the request and still fail by saying "arrives on None", inventing a date, forgetting an allergy, joking about a lost payment or sending a table to a phone that shows plain text. This subject is about choosing or writing the reply, keeping it true, and fitting it to the person, the conversation and the channel.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `templates` | Templates and variation | what a slot is; singular and plural; a template cannot invent | a key that holds None; honest wording for a missing value; what must stay the same across variants; counting combinations | variation without a repeat; a language with three plural forms | silent defaults that state false facts |
| 2 | `retrieval-replies` | Choosing a reply from a bank | choosing against writing; word overlap; the best score may still be bad | threshold and fallback; matching user phrasings; counting fallbacks | a close second place; threshold by cost | stored replies that report actions from another chat |
| 3 | `neural-replies` | Neural generation and dull replies | writing word by word; what makes a reply dull; smooth is not understood | why likely means vague; common replies counted; how much likelier than usual; distinct words | variety is not relevance; what a diversity score misses | penalising common replies too much; tuning on ratings |
| 4 | `grounded-replies` | Grounding and saying "I don't know" | grounded in one line; a useful "I don't know"; a lookup with an honest default | answering the part that is known; numbers not in the record; correcting an earlier mistake | a check that misses swapped values; model words with code-filled values; accuracy on answered questions; a failed lookup treated like an empty one | a warning on every reply |
| 5 | `history-budget` | Conversation history in a limited context | why a detail is forgotten; keeping room for the reply; summary against full turns | pinned facts beside the newest turns; what to pin; turns that fit beside a summary | a rolling summary traced; cutting inside an exchange; what a summary costs when it is sent with every request | summaries of summaries; a pinned fact that was corrected |
| 6 | `user-memory` | Memory across sessions | history against memory; what is worth keeping; typed is not consent | asking before saving; set and forget; dating each fact | whose fact is it; expiry; copies left after deletion | shared devices; memories that claim a right |
| 7 | `tone-persona` | Tone and persona | same fact, two tones; what a persona is | tone for bad news; one style for templates and model; mirroring anger; a style check | drift in long chats; contradictions between turns | a restyling step that changes the meaning |
| 8 | `length-form` | Length and form for the channel | answer first; message parts | a hard cut changes the meaning; whole sentences; checking the limit | trimming by importance; formatting per channel; characters and bytes; total words read | several messages and an ambiguous "yes" |
| 9 | `rich-replies` | Buttons, lists, cards and fallbacks | what a quick reply is; when tapping beats typing; plain-text version | numbered fallback; accepting typed answers; fixed ids behind labels; choosing by channel | paging a long list; stale buttons | what the user saw is missing from the history |
| 10 | `multilingual` | Replies in the user's language and script | matching language and script; the two are separate | detecting the script; short messages and sticky language; whole-sentence templates and word order; longer token counts | an average hides one language | checks written for one language only |

## Must-know facts
- A template says only what its author wrote plus the slot values. A wrong or missing value still makes a false sentence.
- `d.get(key, default)` returns `None`, not the default, when the key exists and holds `None`.
- A default must not turn "unknown" into a fact: 0 rupees and "no orders" are claims.
- The highest score in a bank only means "nearest". A threshold decides whether it is near enough; a margin decides whether it is clear.
- Raising the threshold trades wrong replies for more fallbacks. The right point depends on what each one costs.
- Vague replies fit many messages, so a model trained to give likely replies tends towards them.
- Variety, relevance and truth are three separate properties.
- Grounded means that each claim is backed by a source the bot was given. Checking that a number appears in the source does not check that it is attached to the right thing.
- "I don't know" should name what is missing and offer a next step.
- Room for history = context limit - instructions - pinned facts - space for the reply.
- A summary saves tokens and loses detail; exact values belong in separate fields.
- Memory across sessions needs a purpose, consent, a date, a way to correct it and a way to delete every copy.
- Tone may change with the situation; facts and persona should not.
- A length instruction is a request. Code has to check a hard limit.
- Buttons are shortcuts: typed text must still work, and each channel needs a fallback.
- Language and script are separate choices; reply in the pair the user is using.

## Common traps (each one must have at least one question)
- A default passed to `.get` -> a stored `None` still reaches the user.
- The top-scoring stored reply is sent whatever its score -> confident nonsense when nothing fits.
- More randomness as a cure for dull replies -> varied but off the point.
- A failed lookup tested like an empty list -> "You have no orders".
- Every number in the reply occurs in the record -> two numbers may be swapped.
- Summarising the summary again and again -> amounts and names blur.
- Cutting the history in the middle of an exchange -> a "yes" with no question.
- Deleting one record of a memory -> copies stay in summaries and indexes.
- Cutting text at a character count -> the condition disappears.
- Restyling a finished reply -> "may" becomes "will".
- Detecting the language from "ok" -> the bot changes language for no reason.

## Interview angle
1. **Templates, retrieval or generation?** Templates for fixed, high-stakes messages; retrieval when a set of approved answers covers the questions; generation when the wording must fit an open conversation. Many products combine them: code supplies the facts and a model supplies the wording.
2. **Why do chat models give bland replies?** Vague replies follow many different messages, so they have high probability everywhere. Give the model specifics to use, rank candidates by how much this message raises their probability, and do not confuse variety with relevance.
3. **The chat no longer fits. What do you do?** Reserve room for the reply, pin exact key facts, keep the newest whole exchanges, and summarise the rest. Update a pinned fact when the user corrects it.
4. **How should a bot say it does not know?** Separate "looked and found nothing" from "could not look". Answer the part that is known, name the missing part, and offer a next step.
5. **What would you store about a user between chats?** Lasting preferences that help later and that the user agreed to, with a date and a source, visible, correctable and deletable everywhere. Rights and entitlements come from the account system.

## Source material
To be added.
