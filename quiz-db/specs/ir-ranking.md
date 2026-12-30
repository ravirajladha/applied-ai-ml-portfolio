# Ranking: TF-IDF & BM25: coverage spec

**Ladder:** Specialisations › Search & Information Retrieval   ·   **Prerequisites:** ir-indexing (postings, normalised terms), ml-bayes (probability, logs), Python basics
**Why it matters for AI/ML:** Keyword ranking still runs inside site search, log search and the first stage of many question-answering systems, and BM25 is the baseline a new retriever has to beat. Its three ideas (repeats help less and less, rare words say more, long texts need a correction) are also the first features of a learned ranker, so an engineer who can read a BM25 score can debug a search box.

BM25 and IDF exist in several published variants. Every numeric question states its formula and its log base.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `why-rank` | Why rank at all | what an order adds to a match; AND against OR on four texts; a partial match can be returned | asking for at least m of n words; ticked options as filters, typed words as a score | scores are not comparable between queries; a fixed score cut-off | sorting an OR result by date exposes the weak matches |
| 2 | `term-freq` | Term frequency and saturation | what tf counts; counting a word in lower-cased text; raw counts overstate relevance | what saturation means; 1 + log10(tf); raw against saturated winner | a count that reaches a given share of the ceiling; a logarithm has no ceiling, the ratio has | why k1 hardly matters on very short texts |
| 3 | `idf` | Inverse document frequency | which query word tells least; log10(N / df) by hand; df counts documents, not occurrences | one rare word against two common ones; the log base does not change the order; idf when the collection grows | a variant that goes negative; idf and one-word queries | idf computed separately on each shard |
| 4 | `length-norm` | Length normalisation | why long texts win on raw counts; count per word; length over average length | the factor 1 - b + b x L / avg; what b = 0 does; why full division overshoots | wordy against wide-ranging long documents; a winner that changes with b | an average length spoiled by a few giant files |
| 5 | `bm25` | BM25 by hand | the three ingredients; a sum over query words; no query word, no score | one word by hand, in a document of twice the average length; raising k1; word positions are ignored | the ceiling of one word; k1 = 0; two words with different idf; a constant factor | very long documents that match; a swapped ratio in the length factor |
| 6 | `query-likelihood` | Query likelihood and smoothing | the idea; one product by hand; the zero problem | mixing with the collection model; where the background comes from; the pseudo-count in Dirichlet smoothing | how document length sets the share of the background; rare words still count more | how the mixing weight moves between "all words" and "strong words" |
| 7 | `fields-boosts` | Fields and boosts | why a title match says more; a weighted sum; a boost is not a filter | boost or filter for recency; sum against best field; the smallest boost that changes an order | one word rewarded once per field; query words spread over fields | idf per field and a name in the wrong field |
| 8 | `feedback-expansion` | Relevance feedback and query expansion | what expansion is; adding synonyms in code; what feedback uses | pseudo-relevance feedback; query drift; gains and costs of synonyms | one Rocchio update; why weak queries get worse | synonyms counted as separate words |
| 9 | `learning-to-rank` | Learning to rank | what is learned; what a feature is; pointwise | pairwise; counting the training pairs; pairs stay within a query | small error against right order; what listwise adds; clicks as labels; splitting by query | a model trained only on the old top results |
| 10 | `diagnosis` | Diagnosing a bad ranking | reading a score breakdown; comparing two breakdowns before changing anything | the word that decides; a word that never matches; what to check before release | repeats that outweigh a missing word; an average that hides losses; a popularity term on another scale | a ranking that moved with no code change; what no weight can fix |

## Must-know facts
- A Boolean query returns a set, not an order. AND shrinks the set with each word, OR grows it.
- A ranking score is only an ordering for one query. It is not a probability and its size depends on the query's words.
- tf is a count inside one document, df is a number of documents, N is the number of documents in the collection.
- Relevance grows with tf, but less and less. tf x (k1 + 1) / (tf + k1) never passes k1 + 1; 1 + log(tf) has no ceiling.
- idf = log(N / df) is large for rare words and 0 for a word in every document. The base only rescales all scores.
- ln((N - df + 0.5) / (df + 0.5)) is negative when a word is in more than half of the documents; adding 1 inside the logarithm prevents it.
- idf changes when the collection changes, and it cannot reorder the results of a one-word query.
- The BM25 length factor is 1 - b + b x L / avg: 1 for an average document, above 1 for a longer one. b = 0 switches it off, b = 1 applies it in full.
- BM25 = the sum over the query words of idf x tf x (k1 + 1) / (tf + k1 x length factor). Words not in the document add 0.
- k1 = 0 ignores the counts. A larger k1 lets repeats go on adding; in the limit the count part is the raw count (at average length).
- A factor that is the same for all documents never changes the order.
- BM25 sees neither word order nor distance between words.
- Query likelihood ranks by the probability that the document's language model produces the query. Mixing in the collection's word shares keeps a missing word from making the product 0, and gives rare words more influence.
- Dirichlet smoothing adds mu x P(word | collection) to every count, so short documents lean on the collection more.
- A boost multiplies a field's score; a filter removes documents.
- Summing separately scored fields rewards one word several times; combining the counts before saturation does not.
- Expansion adds words to find more relevant documents, and risks drift. Pseudo-relevance feedback assumes the top results are relevant.
- Pointwise scores one document, pairwise orders two documents of the same query, listwise looks at the whole list.
- Clicks depend on position as well as on relevance, so raw clicks teach the old order.
- Diagnosis starts with the breakdown of the score for the wrong and the right document, and ends with a set of judged queries.

## Common traps (each one must have at least one question)
- Joining all words of a long query by AND -> few or no results.
- Hiding results under a fixed score -> short queries lose good results.
- Sorting an OR result by date or price -> the weak matches come first.
- Counting occurrences for df -> it counts documents.
- Trusting raw counts -> long and stuffed documents win.
- "A logarithm caps the count" -> it only slows it down.
- "The log base changes the ranking" -> it scales every score alike.
- Dividing the count by the full length -> tiny stubs win.
- Dropping giant files into an index -> the average length, and so every length factor, moves.
- Swapping L / avg -> long documents are rewarded.
- Forgetting smoothing -> one missing word gives probability 0.
- Reading a boost as a requirement -> documents without the field match are still returned.
- Adding the field scores of one word -> it beats a document that has two query words.
- Feeding back words from wrong top results -> drift.
- Scoring each synonym as its own query word -> a page listing synonyms wins.
- Making training pairs across queries -> grades compare documents of one query only.
- Splitting rows instead of queries -> the same query is in training and test.
- Using raw clicks as relevance labels -> the model copies the old order.
- Using a model on documents unlike its training sample -> odd documents score high.
- Adding an unbounded popularity number to BM25 -> popular pages win every query.
- Tuning on one complaint -> other queries get worse unnoticed.

## Interview angle
- **"Explain BM25 to me."** For each query word: rarity (idf) times a count that saturates, with the count judged against the document's length; then add up. k1 sets how long repeats go on helping, b sets how strongly length counts.
- **"Why not raw TF-IDF?"** Raw counts grow without limit, so repeats and long texts dominate. BM25 gives each word a ceiling and corrects for length only in part.
- **"How do you handle a query word that is missing from a document under a language-model ranker?"** Mix the document's word shares with the collection's. The missing word then costs a factor instead of making the product 0, and rarer words separate documents more.
- **"Pointwise, pairwise or listwise?"** Pointwise fits a grade per document, although only the order matters. Pairwise learns the order inside a query. Listwise ties the loss to the whole list, so errors at the top can cost more. With clicks, correct for position first.
- **"A user says the search is bad. What do you do?"** Check that the right document matches at all, compare the score breakdown of the right and the wrong document word by word, change one thing, and run a set of judged queries to see what got worse.

## Source material
To be added.
