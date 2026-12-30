# Opinion & Topic Mining: coverage spec

**Ladder:** Specialist Topics › Social Media Analytics   ·   **Prerequisites:** ml-metrics (precision, recall), text classification basics, averages and percentages, Python basics (dicts, sets, comprehensions)
**Why it matters for AI/ML:** A dashboard that says "62% positive" steers product and policy decisions. Behind it stand a keyword list, a classifier with errors, a few very loud accounts and a group of people who never post. This subject teaches how to get from posts to a statement about people, by hand, and how to say honestly how sure that statement is.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `counting` | Counting posts and counting people | posts against distinct authors; a share of posts is not a share of people | one view per person when their posts disagree (majority rule); what a repost says | pooled mean against mean per person; the share of posts moves while the share of people does not | working back to how much more often unhappy people post |
| 2 | `over-time` | Volume, share of voice and sentiment over time | share of voice by hand; volume has no direction; net sentiment | mentions up, share of voice down; net sentiment 0; a share rises with a flat count; the set compared changes the share | averaging daily shares against pooling; both platforms improve and the total falls | telling a change of model from a change of opinion |
| 3 | `aspects` | Aspect and target | which aspect is criticised; share among those who mention it; counting complaints per aspect | implied aspects; the target of a comparison; overall share against the worst aspect | the nearest-noun rule fails; aspects mentioned only when they fail | same aspect, different party to blame |
| 4 | `topic-models` | Topic models in outline | a topic is a weighted word list; a document is a mixture; no labels needed; reading top words | probability of a word in a mixture; one word in two topics; word order is ignored | grouping posts with LDA; why very short posts are hard | which topic a word came from (mixture times word weight); topic share is not complaint share |
| 5 | `topic-names` | Number of topics and honest names | the analyst sets the number; a name that the words support; read posts before naming | words that occur together; too few and too many topics; the word-intrusion check | fit against readability; matching topics between runs; topic numbers are arbitrary | choosing the number after seeing the result |
| 6 | `stance` | Stance against sentiment | angry support; stance needs a stated proposal; one post, two proposals | negative share against opposing share; calm posts take sides; support among those who take a side | tone words as a stance rule; forcing a side on posts with none | hashtag labels against hand labels |
| 7 | `informal` | Sarcasm, slang, emoji and code-mixing | an opinion carried only by an emoji; one emoji, two uses; slang in a word list | code-mixed posts and an English word list; spelling variants; the effect of missed sarcasm on a share | emoji made of several characters; dropping posts by language | posts that cannot be judged without their context |
| 8 | `queries` | Keyword lists: precision and recall of a query | precision of a query by hand; a name that is also a common word; substring matches | precision and recall in code; OR and recall; what a sample of matches cannot show; complaint words in the query | estimating recall from an independent set; the price of an exclusion word | estimating the total from two overlapping queries |
| 9 | `weighting` | From posts to public opinion | what weighting does; a weight by hand; it changes counts, not answers | weighted share in code and by hand; an empty group | effective sample size; self-selection inside each group | matching totals against matching combinations; capping a large weight |
| 10 | `uncertainty` | Reporting with uncertainty | tiny samples; more posts, narrower interval; reading a margin | margin and sample size; overlapping weeks; small counts at the top of a ranking; flagged share from error rates | correcting a rate for classifier errors; margin of a difference; more data does not cure wrong labels | a corrected change; an impossible corrected rate |

## Must-know facts
- A share of posts is not a share of people. A few accounts can write most of the posts. Count each person once before you speak about people.
- A repost or a like is not a clear statement of the sharer's own view.
- Volume says how much is written, not whether it is favourable.
- Share of voice = mentions of one subject / mentions of all subjects compared. It depends on which subjects are in the set.
- Net sentiment = (positive - negative) / all posts, and other definitions exist: state yours. Zero can mean "all neutral" or "evenly split".
- Pool counts before dividing, or weight daily shares by their volume. A plain mean of daily shares gives a quiet day the weight of a busy one.
- The target is the thing judged; the aspect is the part or property of it that is judged. One post can hold several (target, aspect, opinion) triples.
- A topic model turns each document into a mixture of topics and each topic into a set of word weights. It needs no labels and returns no names. Names are the analyst's reading.
- Models on word counts ignore word order. Very short texts give little evidence of which words belong together.
- In LDA the number of topics is set by the analyst. Better fit to unseen text does not guarantee topics that people find clear. Topic numbers are arbitrary and change between runs.
- Name a topic from its top words and from posts in which it is strong, claim no more than they show, and call a mixed topic mixed.
- Sentiment is tone; stance is the side taken on a stated proposal. Either can change without the other.
- Precision of a query = on-topic matches / matches. Recall = on-topic matches / all on-topic posts. Reading the matches gives precision only.
- Weight of a group = population share / sample share. Weighting repairs known group shares. It cannot repair an empty group or a group whose posters differ from its silent members.
- Large weights cost precision: effective sample size = (sum of weights)^2 / (sum of squared weights).
- For a random sample the 95% margin of a share is about 1.96 * sqrt(p(1 - p) / n). Four times the sample halves it. It covers chance only.
- Flagged share = TPR * true share + FPR * (1 - true share), so true share = (flagged - FPR) / (TPR - FPR), as long as the error rates still hold for the new posts.

## Common traps (each one must have at least one question)
- "60% of posts are negative, so 60% of people are" -> one loud account can produce most of them.
- Reading a rise in volume as a rise in liking.
- Reading net sentiment 0 as "nobody cares".
- Reading a higher negative share as more complaints -> the other posts may have become fewer.
- Averaging daily shares whatever their volume.
- Changing the model, the query or the set of rivals in the middle of a time series.
- Giving the sentiment of a post to every product it names.
- Treating a topic's number, or the name an analyst gave it, as output of the model.
- Reading a topic's growth as growth of complaints.
- Treating negative tone as opposition.
- Deleting emoji or non-English posts as "noise".
- Judging a query by its matches alone -> nobody sees what it missed.
- Putting complaint words in the query and then reporting a high share of complaints.
- Believing that weighting by age repairs who chooses to post.
- Quoting a tiny margin from a huge but one-sided or mislabelled collection.
- Reporting the flagged share as the true share.

## Interview angle
- **"Our dashboard says 70% negative. What do you ask first?"** Posts or people? Which query collected them, and with what precision? How often is the classifier wrong in each direction? How many posts, over which days? Who does not post at all?
- **"Sentiment or stance?"** Sentiment is the tone of the text. Stance is for or against a stated proposal. "It is a disgrace that the last train leaves at 11" is negative in tone and supports later trains. If the decision is about a proposal, label stance, with a "no clear side" label.
- **"How do you choose the number of topics?"** Fit several, look at whether words belong together and whether people can tell the topics apart, check that they survive another run, choose for the purpose, and report whether the finding holds at nearby numbers.
- **"Can you weight posts to get public opinion?"** Weighting repairs known group shares if every group is present and its posters resemble its silent members. The second condition usually cannot be checked from the posts, so compare with a survey or limit the claim to people who post.
- **"The classifier flags 31% as negative. What is the real share?"** With its true and false positive rates from a hand-labelled sample of the same kind of posts, (0.31 - FPR) / (TPR - FPR). A result below 0 or above 1 usually means that the rates no longer hold, or that the sample is small.

## Source material
To be added.
