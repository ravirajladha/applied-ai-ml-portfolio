# Trends, Bots & Misinformation: coverage spec

**Ladder:** Specialist Topics › Social Media Analytics   ·   **Prerequisites:** averages, percentages and spread; Python lists and dicts; soc-data helps (where posts come from), ml-metrics helps (precision and recall)
**Why it matters for AI/ML:** Trend lists, bot detectors, claim-checking tools and feed rankers are among the most widely used ML systems, and each of them fails in a way a single accuracy number hides: a baseline that forgets Sundays, a detector whose flags are mostly wrong because bots are rare, a ranker that rewards quarrels. The subject is taught from the side of the defender and the careful reader: recognising, checking and limiting harm.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `bursts` | What trending means | far above its own usual level, not just big; how many times the usual; why a steady topic leaves the list | ranking by count against ranking by rise; share of all posts when everything rises; posts against different accounts | what a shorter window costs; a slow rise that no hour-to-hour rule sees | the list itself brings posts: measuring its own effect |
| 2 | `baselines` | Baselines, weekly patterns and z-scores | a mean baseline; a z-score by hand | the same rise on a steady and on a jumpy topic; comparing with the same weekday, which also uncovers rises on quiet days; big ratios from tiny counts | adding a constant to both sides; an old burst inside the baseline; spread of a count as its square root | a window that contains the point it judges; heavier tails than the normal curve |
| 3 | `events` | Finding events and merging posts | many posts, one event; counting events in a short list | normalising text before comparing; words that label a group; splitting by a time gap; same words, different events | groups that drift; an event split over several wordings; removing copies without losing the size of the event | near-identical texts with a different number or meaning: why no similarity limit is enough |
| 4 | `bots` | Bots and signals of automation | a bot is run by a program; honest automation; seconds between posts | even gaps between posts; counting several weak signals; what a fixed posting time shows | fluent text is no proof of a person; a daily average that hides a burst; automation and harm as two questions | labels that contain only the bots old rules caught |
| 5 | `coordination` | Coordinated accounts and innocent look-alikes | acting to one plan while posing as strangers; open joint action is fine | accounts sharing one text; texts filled in by a share button; rare shared behaviour as stronger evidence | pairs that keep posting together; overlap expected by chance; acting on the core and not on the people it reached | chance matches among all pairs |
| 6 | `base-rates` | Base rates in detection | the base rate; false flags among genuine accounts; flags when there is no bot at all | precision by hand when bots are rare; a small false-flag rate is not enough | a balanced test set against live traffic; cutting false flags against catching more; a second check | estimating the real number of bots from the flags; two checks that share a mistake |
| 7 | `rumours` | Rumours and how they travel | unconfirmed is not false; questions as an early sign | counting doubt in replies; independent sources behind many reports; doubling before a correction | cue words without the claim; how many of the people misled a correction reached | signals that do not exist yet in the first minutes; data that holds only claims somebody checked |
| 8 | `checking` | Checking a claim | which statements can be checked; a real picture with a false caption; a picture older than the event | an old article shared as new; first copy against event date; what would settle the claim | no earlier copy found is not proof; fingerprints of pictures and what breaks them; a ratio without its counts; saying "unconfirmed" well | an old verdict matched to a new event |
| 9 | `moderation` | Moderation trade-offs | wrong removal and missed harm; reviewers needed for a queue; why one kind of error is not enough | a backlog hour by hour; ordering a queue by expected harm | what appeals can and cannot show; choosing by cost; estimating missed harm from a sample | decisions that hide their own errors; a rule on which people do not agree |
| 10 | `engagement` | Ranking for engagement and what it rewards | an engagement score; many comments do not mean approval; share rate | how comment weights change the winner; angry replies count as well | small early leads that grow; judging a ranker by more than clicks; newest-first is not neutral; subtracting against multiplying a penalty | effects on authors that a test on readers misses |

## Must-know facts
- Trending means rising well above a topic's own usual level. Volume alone puts the same everyday topics on top for ever.
- When all posting rises (evenings, a match), compare the topic's share of all posts, not its count.
- z = (now - usual) / usual spread. The same rise is news for a steady topic and noise for a jumpy one.
- Compare like with like: a Sunday with earlier Sundays, 9 pm with 9 pm.
- Ratios on tiny counts jump by chance. Adding a constant to both sides, or asking for a minimum count, calms them.
- For independent arrivals the spread of a count is about the square root of its mean. Real posts trigger other posts, so real spread is usually larger.
- A window that includes the point under test limits its own z-score.
- An event is a group of posts about one happening: similar words, close in time, often one place.
- A bot is an account run by a program. That says how it posts, not whether it is harmful.
- Each sign of automation has innocent causes: schedulers, shift teams, share buttons. Combine signs, then look.
- Coordination that deceives means acting to one plan while posing as unrelated people. Shared text or timing alone does not show it.
- When bots are rare, even a small false-flag rate gives more false flags than true ones.
- Precision moves with the base rate; hit rate and false-flag rate describe the detector on each group.
- A rumour is unconfirmed. It may turn out to be true.
- Many reports that quote one post are one source.
- Questions and denials in the replies are early signals, but they need time to appear.
- A real picture proves only that something was photographed. Ask when, where, and whether it was online before.
- Every moderation rule trades wrong removals against missed harm. Appeals show mainly the first; random samples show both.
- Engagement counts reactions, not approval, truth or value. A ranker gets more of what it rewards.

## Common traps (each one must have at least one question)
- Ranking trends by volume -> everyday topics win every day.
- Counting posts and not accounts -> six busy accounts look like a crowd.
- Comparing only with the previous hour -> a slow rise is never seen.
- One baseline for all weekdays -> the weekend is flagged every week, and a rise on a quiet day is missed.
- Trusting a large ratio on a handful of posts.
- Leaving an old burst in a mean baseline -> the next burst looks normal.
- Including the current value in its own baseline -> the z-score has a ceiling.
- Deleting copies before counting -> a widely shared warning looks like one post.
- Merging by shared words alone -> a corrected batch number disappears in the old notice.
- "Bot means bad", and "fluent text means a person".
- Treating one shared text or link as proof of a plan -> share buttons and big news do the same.
- Ignoring how many pairs were compared -> chance matches look like findings.
- Acting on everybody in the group -> most may be ordinary people who shared a post.
- "Only 1% false flags, so the flags are right" -> depends on the base rate.
- Quoting precision from a half-and-half test set.
- Taking the share of flagged accounts for the share of bots.
- Assuming two checks fail independently.
- Reading "unconfirmed" as "false".
- Counting reports instead of sources.
- Training on day-old replies and using the model in the first minutes.
- "No earlier copy found, so the picture is new."
- Reusing an old verdict for a new event with the same words.
- Judging moderation by one kind of mistake only.
- Few appeals read as few errors.
- Counting comments as approval.
- Subtracting a fixed penalty from an unlimited score.

## Interview angle
- **"Design a trending list."** Count posts and different accounts per topic in short windows; compare with a baseline for the same hour and weekday; add a constant or a minimum so that tiny topics do not jump; merge wordings of one event; keep a person's check before public display; hold back some topics at random to measure what the list itself causes.
- **"Our bot detector is 95% accurate. Can we suspend what it flags?"** First ask how rare bots are. At 1% bots, a 5% false-flag rate means most flags are genuine people. Cut false flags, add a second check that uses different evidence, keep an appeal, and separate "automated" from "harmful".
- **"Two hundred accounts posted the same text within ten minutes. Is it a campaign?"** Not enough. Look for a share button, a news item or an open call. Stronger evidence is unusual behaviour that repeats: the same little-known links, minutes apart, for weeks, compared with what chance would give.
- **"How would you help readers with an unconfirmed claim?"** Say what is known, what is missing and where it would be confirmed. Trace reports to independent sources, check date and picture, and update the note when the answer arrives.
- **"Clicks went up after our ranking change. Ship it?"** Look at what was rewarded: reports, hides, return visits, the share of posts that start quarrels. Remember that authors adapt after launch, which a test on readers cannot show.

## Source material
To be added.
