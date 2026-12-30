# Dense & Hybrid Retrieval: coverage spec

**Ladder:** Specialisations › Search & Information Retrieval   ·   **Prerequisites:** nlp-embeddings (vectors, cosine, dot product), ir-ranking (BM25), ml-models (nearest neighbours, k-means), softmax and logs
**Why it matters for AI/ML:** Modern search, recommendation and retrieval-augmented generation all begin with "find the nearest vectors". The model that makes the vectors, the index that searches them, the filter beside them and the fusion with keyword search each lose documents in their own way, and an engineer has to know which one is losing them now.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `vocab-gap` | The vocabulary gap: dense or lexical? | same need in different words; counting shared words; a shared word with two meanings; a query that suits exact matching | a synonym list against dense vectors; a toy dense score that breaks a keyword tie; codes that look alike to a pooled vector; dense search always returns something | query types with opposite needs in one product | a new domain with few labels |
| 2 | `dual-encoder` | Training a dual encoder | what each tower reads; what makes a good positive pair; in-batch negatives counted; one query encoding per search | in-batch accuracy from a score matrix; updating only the query encoder; the softmax share of the positive; the loss of one query | why cosine scores need a small temperature; rows against columns of the score matrix; towers with different weights | gradient accumulation adds no negatives; popular documents over-penalised, and the correction for frequency |
| 3 | `negatives` | Hard negatives and false negatives | which document is a hard negative; random negatives are mostly easy | mining from a ranked list; what a false negative teaches; negatives per query with mined ones added | the push on each negative; filtering suspects with a stronger scorer; negatives that have become easy | training on hard negatives only |
| 4 | `exact-ann` | Exact against approximate search | what exact search does; its cost; what checking fewer candidates does | choosing an index from a table under three limits; why exact search still returns wrong texts; merging shards | index recall against relevance recall; settings that are beaten on every axis; recall per query, not only the mean | tuning on documents used as queries |
| 5 | `ivf` | Inverted lists and probes | the first step of a query; assigning vectors to centroids; vectors scanned per query | a neighbour across a list border; total comparisons with the centroids; probing every list | choosing the number of lists; more lists with the same probes | new kinds of data on old centroids |
| 6 | `graph-index` | Graph indexes and search effort | the greedy step; a greedy walk can stop early | tracing a walk; the upper layers; the candidate list against k; memory for links | a wider candidate list that escapes a dead end; graph or inverted lists for a given job | recall that stays flat as the effort grows; graph search from disk |
| 7 | `pq` | Product quantisation | what is stored in place of the numbers; the length of a code | encoding with two small codebooks; different vectors, same code | distance from lookup tables; how many vectors the codes can express; codes limit recall even with all lists probed | sharing the strong numbers out over the pieces; coding residuals |
| 8 | `filters` | Metadata filters with vector search | what belongs in the filter; expected survivors | how many to fetch when few match; widening until enough survive | a filter that is correlated with the query; a very selective filter, where every match is scored | filtering inside a graph walk; an attribute that changes all the time |
| 9 | `fusion` | Fusing lexical and dense results | why ranks and not scores; the size of the merged list | rank fusion to two decimals; min-max and a weighted sum; what rank fusion needs | present in both lists against first in one; how k changes the winner; what min-max hides | documents missing from one list; two retrievers that are nearly the same |
| 10 | `cascade` | Reranking cascades and late interaction | why the careful model cannot score the whole collection; what late interaction stores | a two-stage cascade in code; candidates within a time budget; mixing scores of two stages | best-match scoring against pooled vectors; storage of token vectors; negatives for a reranker | why reranking deeper can hurt; finding candidates with token vectors |

## Must-know facts
- Lexical search matches words. If the query and the document share none, the score is zero, whatever they mean.
- Dense search compares vectors, so different words can match. It always returns the k nearest, relevant or not.
- Exact strings (codes, names, rare terms) and domains the encoder never saw are where lexical search tends to win. Real traffic mixes both kinds of query.
- A dual encoder reads the query and the document separately, so document vectors are computed once and stored.
- In a batch of B pairs, each query has 1 positive and B - 1 in-batch negatives. The loss is minus the log of the positive's softmax share.
- Cosine lies in [-1, 1], so it is divided by a small temperature before the softmax.
- Accumulating gradients over small batches does not add negatives to the softmax.
- A hard negative looks relevant and is not. A false negative is relevant but was not labelled, and training on it teaches the wrong thing.
- Exact search costs N x d multiplications per query and has perfect recall of the nearest vectors. It does not make the vectors good.
- Index recall (agreement with exact search) and relevance recall (relevant documents found) are different numbers.
- IVF compares the query with every centroid, then scans the lists of the closest ones. Share scanned is about probes / lists.
- A graph index walks from neighbour to neighbour. A larger candidate list explores more, finds more and costs more.
- Training only the query encoder leaves the stored document vectors valid.
- PQ gives every piece the same number of bits, so the variation should be shared out over the pieces: a fixed reordering, or a learned rotation.
- PQ cuts a vector into m pieces and stores one codebook number per piece: m bytes per vector with 256 entries per codebook.
- Probing more lists cannot repair the error made by the codes; rescoring with full vectors can.
- Post-filtering loses results when few candidates match; a very small matching set should be scored directly.
- RRF score = sum over lists of 1 / (k + rank). It needs no score scaling and no labels.
- Raw BM25 and cosine scores are on different scales; normalise before a weighted sum.
- A cascade spends the expensive model only on the candidates a cheap stage kept.
- Late interaction keeps one vector per token and adds up, for each query token, its best match in the document.

## Common traps (each one must have at least one question)
- "The word matches, so the topic matches" -> one word can have several meanings.
- "Dense search returned something, so something relevant exists" -> it returns the nearest k in every case.
- Fine-tuning and reporting on the same few labels -> the gain cannot be trusted.
- Counting the positive among the negatives -> B - 1, not B.
- Accumulating gradients to get more negatives -> the softmax of each small batch is unchanged.
- Treating unlabelled top results as negatives -> some of them are correct answers.
- Training on hard negatives alone -> unrelated documents are no longer pushed away.
- Mining once and training on -> the mined negatives become easy.
- "Exact search means correct results" -> nearest is not the same as relevant.
- Asking each shard for fewer than k -> a result in the top k can be lost.
- Reporting only the mean recall -> a few queries with nothing right are hidden.
- Tuning recall with documents as queries -> real queries can be harder.
- More lists, same probes -> a smaller share is scanned and recall falls.
- Never refitting centroids -> new data crowds into a few lists.
- A candidate list shorter than k -> fewer than k results, unless the library raises it.
- "All lists probed, so exact" with PQ codes -> the codes are still approximate.
- Forgetting the filter's selectivity -> too few results, or none.
- Cutting non-matching nodes out of a graph walk -> matching nodes become unreachable.
- Adding a missing document as zero -> it is unknown, not zero.
- Two similar retrievers in one fusion -> they vote twice.
- Mixing first-stage and reranker scores in one sort -> different scales.
- "Rerank more, get better" -> a deep list holds more documents that fool the reranker.

## Interview angle
- **"How is a dense retriever trained?"** Two encoders, one for queries and one for documents, trained on query-document pairs. In a batch, the other queries' documents are negatives. The loss is a softmax over scores divided by a temperature. Mined hard negatives sharpen it, after false negatives are filtered out.
- **"IVF, graph or PQ?"** IVF scans the lists near the query: light, quick to build, tuned by probes. A graph walks towards the query: high recall at low latency, but it stores links and is slower to build. PQ is compression and combines with either. Measure recall against exact search on real queries, together with latency and memory.
- **"How do you combine BM25 and vector search?"** Start with reciprocal rank fusion: it uses only ranks. With labelled queries, try a weighted sum of normalised scores and tune the weight. Never add raw scores.
- **"Your filtered vector search returns too few results. What now?"** Check how many documents match. If it is a handful, score them all. Otherwise filter during the search, or fetch more candidates and widen until enough survive.
- **"When would you not use dense retrieval?"** For codes, names and rare terms, or in a domain the encoder never saw and you cannot fine-tune for. Usually the answer is both, judged on labelled queries split by type.

## Source material
To be added.
