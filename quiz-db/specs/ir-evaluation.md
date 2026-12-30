# Judging Search Results: coverage spec

**Ladder:** Specialisations › Search & Information Retrieval   ·   **Prerequisites:** ml-metrics (precision, recall, kappa), basic logs and averages, Python basics (lists, sets, `enumerate`)
**Why it matters for AI/ML:** Every search box, recommender and retrieval-augmented chatbot is tuned against a number. If the number is worked out under the wrong convention, on incomplete judgements, or from biased clicks, the team ships the wrong ranker with confidence. This subject teaches the standard ranking metrics by hand, where their labels come from, and when a difference between two systems is real.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `relevance` | Relevance and the information need | need vs query; same query, different needs; matching words is not relevance | why judges get a written description of the need; word match against relevance, counted | near-duplicates judged one at a time; relevance that depends on time and place | ambiguous queries: precision against the share of users served; judging from the bare query |
| 2 | `precision-recall-k` | Precision and recall at k | P@k from flags; reading a recall@k; order inside the top k is ignored | what happens as k grows; fewer than k results; the ceiling when few documents are relevant | the cut-off where precision equals recall; averaging per query or pooling; an impossible target | duplicates that push recall above 1 |
| 3 | `average-precision` | Average precision and MAP | precision at each relevant rank; what AP rewards over P@k | AP by hand; the two denominators; MAP with a zero query | same P@k, different AP; dropping a late hit under the retrieved-only denominator | arithmetic against geometric mean; AP@k with more relevant documents than k |
| 4 | `reciprocal-rank` | Reciprocal rank and MRR | reciprocal rank in code; only the first hit counts | rank from MRR; a cut-off; equals AP with one relevant document | MRR against mean rank; which improvement moves MRR more; skipping unanswered queries | MRR rises while success at rank 1 falls |
| 5 | `ndcg` | Graded relevance, DCG and NDCG | what grades add; the gain of one document; a small DCG | NDCG by hand; why divide by the ideal; one document at rank 3 | the two gain formulas can disagree; the ideal must come from all judged documents; binary grades | junk below the good results is free; comparing NDCG from two tools |
| 6 | `test-collections` | Test collections, judgements and pooling | reuse of a collection; what pooling is | building a pool by hand; unjudged counted as irrelevant | the judged share of a top k; new kind of system outside the pool; a deeper pool lowers measured recall | leave-one-out check of a pool; many queries against deep pools |
| 7 | `judge-agreement` | Agreement between judges | why two judges; raw agreement; disagreement is normal | comparing two pairs by kappa; chance agreement from the judges' habits | near and far misses on a graded scale; system order is usually steadier than scores; a circular automatic judge | agreement between people as a rough ceiling |
| 8 | `click-data` | Click data and its biases | click-through rate; position bias; a click is not a judgement | correcting for examination; satisfied without a click | skipped results as preferences; presentation bias; swapping positions to measure the bias; reweighted clicks change the order | tiny propensities and clipping; falling clicks after direct answers |
| 9 | `online-tests` | Interleaving and online tests | offline vs online; what interleaving shows a user | team draft by hand; crediting clicks; share of decided wins | why interleaving is more sensitive; one vote per search, not per click | an unfair merge found by a same-against-same check; an interleaving win that loses the A/B test |
| 10 | `significance-choice` | Significance across queries and choosing a metric | a metric for a must-not-miss task; a few queries prove little; counting wins | per-query differences, mean against wins; why pair by query | a randomisation test; many variants; averaging by query or by search; a metric that matches how results are used | an interval that holds both no gain and a useful gain |

## Must-know facts
- Relevance is judged against the information need, not against the words of the query.
- P@k = relevant in the top k / k. Recall@k = relevant in the top k / all relevant. Both ignore order inside the top k.
- With fewer than k results the usual convention still divides by k.
- Recall@k never falls as k grows. P@k cannot exceed (number relevant) / k. At k = number relevant, the two are equal (R-precision).
- AP = the sum of the precision at the rank of each relevant document that was retrieved, divided by all relevant documents. Dividing by only those retrieved hides the missing ones.
- MAP = the mean of AP over queries: every query has the same weight, and a query with nothing found contributes 0.
- Reciprocal rank = 1 / rank of the first relevant result, 0 if there is none. With exactly one relevant document it equals AP.
- DCG adds gain / log2(rank + 1). The gain is the grade, or 2^grade - 1. The two agree for grades 0 and 1 and may order systems differently otherwise. State which one is used.
- NDCG = DCG / the DCG of the best possible order of all judged documents for that query. A query with no relevant documents has no defined NDCG: the convention must be stated.
- A test collection = documents + information needs + relevance judgements. It is reusable.
- Pooling judges the union of the top results of several systems. Unjudged is not the same as irrelevant, though the usual scoring treats it so.
- Report the share of the top k that has been judged. A new kind of system needs its unjudged results judged.
- Kappa = (observed agreement - chance agreement) / (1 - chance agreement). Judges disagree often; the order of systems is usually steadier than their absolute scores, though close systems can swap.
- A click depends on being seen (position), on looking attractive (presentation), and on relevance. No click can mean a satisfied user.
- Dividing clicks by the chance of examination corrects position bias, at the price of noise when that chance is tiny.
- Interleaving mixes two rankings in one list and credits clicks. It needs far less traffic than an A/B test to pick the better ranking, but it does not measure page-level or business effects.
- Compare systems on the same queries with a paired test. Significant is not the same as important, and not significant is not the same as equal.

## Common traps (each one must have at least one question)
- "It contains the query words, so it is relevant" -> it must serve the need.
- Dividing by the number returned when fewer than k came back -> an engine that returns one good result scores 1.0.
- Setting a target above what the number of relevant documents allows.
- Counting a repeated document twice -> recall above 1.
- Dividing AP by the relevant documents that were retrieved -> missing documents cost nothing.
- Leaving queries with no hit out of the mean -> a system that finds less scores more.
- Reading MRR 0.5 as "rank 2 on average".
- Mixing the two gain formulas, or building the ideal from the retrieved list only.
- Treating unjudged as irrelevant when a new kind of system is tested.
- Ranking pairs of judges by raw agreement -> the pair with less agreement by chance may have the higher kappa.
- Reading raw clicks as relevance; reading no click as failure.
- Merging two rankings with one always first -> that one collects the rank 1 clicks.
- Taking the best of many variants and quoting its p-value as if it were the only one tested.
- "p is above 0.05, so the systems are equal".

## Interview angle
- **"How would you evaluate a new search engine?"** Sample real queries with their needs, pool the top results of several systems, have them judged on a graded scale with measured agreement, compare NDCG or a metric that matches the product with a paired test by query, then confirm online by interleaving and an A/B test with guardrails.
- **"MAP, MRR or NDCG?"** One right answer: MRR or success at 1. Several relevant documents with yes/no labels: MAP. Graded labels and attention that fades down the page: NDCG. Must not miss anything: recall at a deep cut-off.
- **"Your new dense retriever scores lower offline. What do you check?"** The share of its top 10 that has been judged. If the pool was built from keyword systems, its new finds are unjudged and counted as irrelevant. Judge them and score again.
- **"Can we train on clicks?"** Yes, after dealing with position and presentation bias: estimate how often each rank is examined, weight by its inverse with a cap, keep some exploration, and do not read every missing click as a failure.
- **"Why interleave when you can A/B test?"** Each user compares both rankers on the same query, so differences between users cancel and far fewer impressions are needed. It gives a preference between rankings, not the effect on revenue or latency.

## Source material
To be added.
