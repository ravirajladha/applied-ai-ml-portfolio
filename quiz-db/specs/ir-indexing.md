# Indexing & Boolean Search: coverage spec

**Ladder:** Specialisations › Search & Information Retrieval   ·   **Prerequisites:** py-dicts (dicts, sets, sorting), nlp-tokens (tokenising, stemming, stop words), basic arithmetic with powers of two
**Why it matters for AI/ML:** Every keyword search box, log search and the keyword half of a retrieval-augmented LLM system runs on an inverted index. Knowing how posting lists are built, merged, compressed and split over machines explains what such a system can answer fast, what it silently misses, and why a query is slow. Scoring the matches is the next subject; this one is about finding them.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `search-task` | The search task and why scanning fails | document, collection, query; a scan reads everything; the time of one scan | whole words against substrings; when a scan is fine; more machines do not reduce the work of a scan | an index moves work to write time | how the machines for a scan grow with data and traffic together |
| 2 | `inverted-index` | The inverted index: terms, postings, ids | term -> document ids; a posting list; document frequency; a tiny index in code | postings with a term count; why ids are integers; tokens against postings | the share of a term-document matrix that is filled; hash against sorted dictionary; how the dictionary and the postings grow with the collection | — |
| 3 | `building` | Building the index: tokenise, sort, merge | order of the steps; sorting (term, id) pairs; lists come out sorted | duplicate ids in a list; merging partial indexes | why a merge needs little memory | splitting a heavy term over reducers; block-local term numbers |
| 4 | `boolean-merge` | AND, OR and NOT by merging postings | AND, OR and NOT on short lists | the two-pointer merge and its comparisons; sorted input; all-or-nothing results | the most comparisons a merge can need; an unsorted list loses matches; NOT alone; size of a bitmap against an id list | AND of a short id list and a bitmap |
| 5 | `order-skips` | Query order and skip pointers | shortest list first; an AND never grows | cost of two orders; what a skip pointer is; square-root spacing; binary search into the long list | when a skip may be taken; OR gains nothing; ordering OR groups | skip data with compressed blocks; when skips cannot help |
| 6 | `phrase-positional` | Phrase and positional queries | what positions add; positions of a word | adjacent positions; false matches of a two-word index; words within k positions | positional size; removed stop words and positions | a three-word phrase by shifted positions; phrases across field values; which phrases deserve their own entry |
| 7 | `normalising` | Normalising terms, and what each step loses | the same rules for documents and queries; case folding; stemming widens matches | what stop-word removal and case folding lose; two words with one stem; merging the lists of case variants | dictionary against postings savings; Unicode forms; synonyms at index or query time | new query rules on an old index; exact and stemmed forms together |
| 8 | `tolerant` | Wildcards, spelling and edit distance | edit distance; a trailing wildcard | prefix range in a sorted dictionary; computing edit distance; leading wildcards; the allowed distance depends on word length | k-gram candidates must be checked; misspellings inside the index | term rotations and a wildcard in the middle |
| 9 | `compression` | Compressing postings: gaps and variable-byte | ids to gaps; gaps back to ids; why gaps are small | bytes per number; variable-byte encoding; decoding is not always a slowdown | bytes for a whole list; bit-packing a block; why gaps cannot be binary searched | an outlier in a packed block; the order in which ids are given out |
| 10 | `updates-shards` | Updating the index and splitting it over machines | marks for deleted documents; a small index for new ones | changed document = delete + add; many segments; sharding by document asks every shard | segment sizes under merging; sharding by term ships postings; modulo sharding moves documents | how rare a slow shard must be when all are waited for; deleted documents that still count |

## Must-know facts
- Scanning costs work in proportion to the whole collection for every query. An index is built once and each query reads only the lists of its terms.
- An inverted index maps each term to a posting list: the sorted ids of the documents that contain it. The list length is the document frequency.
- A plain posting list holds a document once, however often the term occurs; the count and the positions are optional extras.
- A term-document matrix is almost all zeros; the index stores only the filled cells.
- Building: tokenise and normalise, make (term, id) pairs, sort by term then id, group. Too big for memory: write sorted runs, then merge them.
- Merging two sorted lists of lengths x and y takes at most x + y - 1 comparisons. It needs both lists in the same order.
- NOT is cheap as "AND NOT" and expensive alone.
- For an AND of several terms start with the shortest lists; the running result can never grow.
- A skip pointer may be taken only when the id it leads to is not beyond the id being looked for. Skips help AND, not OR.
- Phrase queries need positions (or indexed word pairs). A word-pair index alone gives false matches for phrases of three or more words.
- Documents and queries must go through the same normalisation.
- Lower-casing, stemming and stop-word removal merge or drop terms: more matches or a smaller index, and some distinctions are lost for good.
- Removing stop words saves postings, hardly any dictionary entries.
- Edit distance = the fewest single-character insertions, deletions and replacements.
- A trailing wildcard is a range in a sorted dictionary; a leading one needs reversed terms, rotations or character k-grams. K-gram candidates must be checked against the pattern.
- Sorted ids are stored as gaps. Variable-byte: 7 bits of the number per byte, 1 bit to mark the last byte. 1 byte up to 127, 2 bytes up to 16,383.
- Common terms gain most from gaps. Gaps can only be decoded from a known starting id, so lists are cut into blocks.
- Segments are not edited: a new document goes to a new segment, a deletion is a mark, a change is both, and merging cleans up.
- Sharding by document: every shard answers every query and intersections stay local. Sharding by term: fewer machines per query, but posting lists travel between them.

## Common traps (each one must have at least one question)
- `"car" in text` as a word test -> it also matches inside longer words.
- "More machines make the scan cheap" -> the total work per query stays the same.
- Adding an id at every occurrence -> duplicates in the posting list.
- Merging blocks by numbers that each block gave to its own terms -> lists of different terms are mixed.
- Merging an unsorted list -> matches are lost without any error.
- Running NOT on its own -> it returns nearly the whole collection.
- Starting an AND with the longest list -> the same answer for more work.
- Taking a skip that lands beyond the target -> matches are missed.
- "Both words are in the document, so the phrase is" -> positions are needed.
- Word pairs all present -> the longer phrase may still be absent.
- Renumbering positions after dropping stop words -> words that were apart look adjacent.
- Normalising only one side -> queries silently find nothing.
- "Stop-word removal shrinks the dictionary" -> it shrinks the postings.
- Trusting k-gram candidates -> some do not match the wildcard.
- One maximum edit distance for all word lengths -> short words match almost anything.
- Encoding ids rather than gaps -> most of the saving is lost.
- One very large gap in a bit-packed block -> every number in the block gets wider.
- "Deleting documents frees the space" -> only merging does.
- Sharding by `id % N` and changing N -> most documents move.

## Interview angle
- **"How does a search engine avoid reading every document?"** It inverts the collection once: term -> sorted document ids. A query looks up its terms and merges their lists, so the work depends on the length of those lists and not on the size of the collection's text.
- **"How do you run `a AND b AND c` fast?"** Sort the terms by document frequency, intersect the two shortest lists, and carry the small result on. With lists of very different lengths use skip pointers or a galloping search instead of reading the long list in full.
- **"How do phrase queries work?"** Store positions per document. Intersect on the document id, then look for positions that differ by the words' offsets. Pair entries speed up phrases of very common words.
- **"Why is an index compressed, and how?"** Sorted ids become small gaps, which take one byte or a few bits. Less data is read and more fits in memory, which is often faster in spite of the decoding. Block headers keep the first or last id so that whole blocks can be skipped.
- **"Shard by document or by term?"** By document in most systems: writes go to one shard, intersections are local and load is even, at the price of asking every shard. By term, a query touches few machines, but long lists cross the network and popular terms make hot spots.

## Source material
To be added.
