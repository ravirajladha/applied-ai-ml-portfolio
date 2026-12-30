# Social Data: Collection & Ethics: coverage spec

**Ladder:** Specialist Topics › Social Media Analytics   ·   **Prerequisites:** ml-data (features, sampling bias), Python basics (dicts, sets, `Counter`), percentages and averages
**Why it matters for AI/ML:** Posts, likes and follows are cheap to collect and easy to misread. They leave out most people, count a few people many times, and belong to real persons who did not write them for a dataset. This subject teaches what such data can show, how to collect and clean it with care, and how to protect the people in it.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `traces` | What a trace of behaviour shows | what a trace is; a like is not agreement; what is certain from a count | replaying like and unlike events; shares that criticise; a measure that misses readers | the app changes how a trace arises; follows set at sign-up; how many agree without a like | a measure that is steady but does not measure what its name says |
| 2 | `collecting` | Interfaces, limits and paging | what an interface is; terms of use; request windows | cursor paging; answering a refusal; rate limit against terms | new and deleted posts between pages; capped searches | a job that can stop and start again |
| 3 | `who-is-missing` | Sampling and who is missing | population against sample; more posts do not add non-users; age mix | share of adults who posted; choosing by a tag | location tags; language filters; large and biased against small and random; a changing mix of users that looks like a changing opinion | those who left |
| 4 | `silence` | Self-selection and silence | few write most; share of the top writers; silent readers | mean against median; strong feelings write reviews; no reply is not a yes | unequal chances of writing; a rule that makes people quiet; bounds for all members | asking those who do not answer |
| 5 | `unit` | Post, user or thread | which row a claim needs; one person, many rows | the same data by post and by person; a sentence that switches unit | thread size seen by posts; posts by one author are not independent; from places to persons; rudeness falls though nobody changes | an experiment on whole groups analysed by post, where one busy group makes the effect |
| 6 | `cleaning` | Cleaning social data | a post fetched twice; repost against duplicate; id against text | time zones; short greetings; automated posts | order in time; age of a post; deletions are not random; judging a cleaning rule | the order of cleaning steps |
| 7 | `consent` | Public is not consented | open to read is not agreed; the audience in mind; real consent | keeping fewer fields; closed groups; keeping a promise about deleted posts | asking everyone is impossible; friends of those who agreed; defaults | inferred facts |
| 8 | `anonymity` | Anonymity and re-identification | names removed; a combination of one; word-for-word quotes | smallest group; adding a field; codes for names | a group with one shared secret; exact averages that are updated; the cost of dropping small groups | what to use in place of hashed phone numbers; checking two releases together |
| 9 | `harm` | Harm to groups and vulnerable people | harm without names; a study that needs more care | exact places; wrong flags by dialect | tools that can be turned on a group; rare cases and false alarms | a map that reverses after checking flagged and unflagged posts |
| 10 | `documenting` | Documenting a dataset | a limit against a method; unsuitable uses | missing days; a repeatable query; a count of what was removed | a change half way; sharing ids and not text | undoing a known selection; an unclear "random sample" |

## Must-know facts
- A trace is a record that an action left. It shows that the action happened, not why.
- The app shapes its traces: a default, a new button or automatic play changes the counts without any change in people.
- A rate limit says how fast you may ask. Terms of use say what you may do. Keeping to one does not satisfy the other.
- Paging by position repeats or skips posts when the list changes. Paging from the last post seen does not shift.
- A result that hits the maximum size is a lower bound, not a count.
- App users are not the population, and people who post are not the app's users. More data of the same kind does not repair this.
- On most platforms a small share of users writes a large share of posts. Silence fits agreement, disagreement and not having seen the question.
- Choose the unit (post, user, thread, group) from the claim. The same rows can give opposite results by post and by person.
- Posts by one author are alike, so they count as less evidence than the same number of posts by different people.
- A duplicate is one post stored twice. A repost is a new action by another person.
- Store times with their zone, compare in one zone, and convert to local time to speak of day and night.
- Public means that people can read it. It does not mean that the author agreed to a new use.
- Without names a person can still be singled out: by a rare combination of fields, by a quote that can be searched, or by linking two releases.
- k is the size of the smallest group that shares a combination. A large k does not help when the whole group shares the same secret.
- A result about a group can harm its members although nobody is named.
- A dataset description says who collected what, how, when, for what purpose, what was removed, and what the data cannot show.

## Common traps (each one must have at least one question)
- Reading a like, a follow or a share as agreement -> it can be support, protest, a bookmark or a default.
- Reading a jump on the day of an app change as a change in people.
- "We kept to the rate limit, so we may use the data" -> speed and permission are different questions.
- Paging by position in a list that grows or shrinks -> repeated or missing posts, with no error.
- "We have ten million posts, so the bias is gone" -> a biased source stays biased.
- Studying only the accounts that still exist -> those who were driven away are missing.
- "Nobody objected, so everybody agrees".
- "60% of posts" turned into "60% of people".
- Treating thousands of posts by a few authors as thousands of independent opinions.
- Dropping every repeated text -> common greetings by different people vanish.
- Reading UTC hours as local hours.
- "It is public, so we can use it for anything".
- "The names are gone, so it is anonymous".
- Printing a sensitive post word for word.
- "Nobody is named, so nobody can be harmed".
- Writing "a random sample of posts by users" without saying what was drawn at random.

## Interview angle
- **"Your client wants public opinion from social posts. What do you say?"** The posts show what some users of one app chose to write. State who is missing, count people as well as posts, compare with a survey of the population, and offer what the data does well: early signals, wording, and reactions among those who post.
- **"The data is public. Why worry about ethics?"** People wrote for one audience and purpose. Collecting, linking and quoting moves the text to another. Keep only the needed fields, report totals, paraphrase sensitive posts, respect deletions, and have the plan reviewed.
- **"Is a dataset without names anonymous?"** Not necessarily. Count how many rows share each combination of harmless fields, look at small groups, at free text and at other releases that could be linked. Use wider bands or drop fields, and state what detail is lost.
- **"How would you check a cleaning rule for automated accounts?"** Read a sample of what it removed and of what it kept, report the main result with and without it, and see which groups lose the most posts.
- **"What goes into a dataset description?"** Purpose, source, exact query, dates and time zone, collection gaps, cleaning steps with counts, known gaps in who is covered, unsuitable uses, and a contact for removal requests.

## Source material
To be added.
