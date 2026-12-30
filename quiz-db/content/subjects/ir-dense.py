from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ir-dense"

TOPICS = [
    ("vocab-gap", "The vocabulary gap: dense or lexical?"),
    ("dual-encoder", "Training a dual encoder"),
    ("negatives", "Hard negatives and false negatives"),
    ("exact-ann", "Exact against approximate search"),
    ("ivf", "Inverted lists and probes"),
    ("graph-index", "Graph indexes and search effort"),
    ("pq", "Product quantisation"),
    ("filters", "Metadata filters with vector search"),
    ("fusion", "Fusing lexical and dense results"),
    ("cascade", "Reranking cascades and late interaction"),
]

LESSONS = {
    "vocab-gap": lesson(
        "People rarely describe a need in the words of the document that meets it. You will see when "
        "comparing meaning beats comparing words, and when it is the other way round.",
        ["Lexical (keyword) search scores the words that the query and a document share. With no shared word, "
         "the score is zero. This mismatch of words is the vocabulary gap.",
         "Dense search turns each text into a vector (a list of numbers) and compares vectors, so 'doctor' can "
         "match 'physician'.",
         "A single vector is a blurred summary. Two serial numbers that differ in one digit can get nearly the "
         "same vector, while an exact word match tells them apart.",
         "Dense search returns the nearest k documents every time, even when none of them is relevant. Keyword "
         "search can return nothing.",
         "Encoders work best on text like their training text. In a new domain, keyword search is a strong "
         "baseline."],
        example="""
query: "doctor near me"
                               shared words  vector score
"find a physician nearby"           0            0.86
"doctor strange film review"        1            0.41
(scores made up to show the idea)
""",
        lang="text",
        trap="Replacing keyword search because dense search wins on average. Split the test queries by type: "
             "names and codes often get worse while full questions get better."),
    "dual-encoder": lesson(
        "A dual encoder learns to place a question next to its answer. The training trick is cheap: the other "
        "answers in the same batch serve as the wrong ones.",
        ["One encoder (tower) reads the query, the other reads the document. Neither sees the other's text, so "
         "document vectors can be computed once and stored.",
         "A positive pair is a query and a document that answers it, for example a question and the page that "
         "solved it.",
         "In-batch negatives: with B pairs in a batch, a query treats the other B - 1 documents as wrong "
         "answers. No extra documents need encoding.",
         "The loss takes the softmax of a query's scores (each score as an exponential, divided by their sum) "
         "and returns minus the log of the positive's share.",
         "Cosine scores are divided by a small temperature first; otherwise the softmax stays almost flat."],
        example="""
import numpy as np
S = np.array([[3.0, 1.0],    # query 0 against docs 0, 1
              [2.0, 2.0]])   # query 1 against docs 0, 1
P = np.exp(S) / np.exp(S).sum(axis=1, keepdims=True)
print(P.diagonal().round(2))            # [0.88 0.5 ]
print((-np.log(P.diagonal())).round(2)) # [0.13 0.69]
""",
        trap="Believing that gradient accumulation gives more negatives. Each small batch has its own softmax, "
             "so a query still competes only with the documents of that small batch."),
    "negatives": lesson(
        "A model learns most from wrong answers that look right. The danger is that some of these 'wrong' "
        "answers are in fact right.",
        ["An easy negative is clearly off topic. The model already scores it low, so it teaches little.",
         "A hard negative looks relevant but does not answer the query. It is usually found by running a search "
         "and taking high results that are not labelled positive.",
         "A false negative does answer the query, but nobody labelled it. Training on it pushes a good answer "
         "away.",
         "A stronger scorer can check mined negatives: drop the ones it also finds relevant.",
         "Mix hard negatives with random or in-batch ones, and mine again as the model improves."],
        example="""
query     "reset my wifi router"
positive  "Restart the router to factory settings"
easy      "Bus timings for Mysuru"
hard      "Choosing a wifi router for a flat"
false     "Hold the router's reset button for 10 s"
          (it answers the query, but has no label)
""",
        lang="text",
        trap="Assuming 'not labelled' means 'not relevant'. Most collections label one good document per query "
             "and leave the other good ones unmarked."),
    "exact-ann": lesson(
        "Comparing a query with every stored vector is simple and always finds the nearest ones. Approximate "
        "indexes skip most of that work, and you decide how much accuracy to give for it.",
        ["Exact search scores all N vectors. With d numbers per vector that is N x d multiplications per query, "
         "so the time grows in step with N.",
         "Approximate nearest-neighbour (ANN) search looks at a small part of the collection and can miss a "
         "true neighbour.",
         "Index recall is the share of the exact top k that the index also returned. Measure it on real "
         "queries.",
         "Recall, speed and memory pull against each other. Fix the two you cannot give up, then get the best "
         "you can of the third.",
         "Exact means 'the nearest vectors', not 'the right documents'. A poor encoder stays poor under exact "
         "search."],
        example="""
import numpy as np
D = np.array([[1, 0], [0, 1], [2, 2]])
q = np.array([1, 3])
print(D @ q)                   # [1 3 8]
print(int((D @ q).argmax()))   # 2
print(D.size)                  # 6
# 6 multiplications: 3 vectors x 2 numbers
""",
        trap="Splitting a collection over machines and asking each for fewer than k results. All of the best k "
             "may sit on one machine, so every shard has to return k."),
    "ivf": lesson(
        "An inverted-list index (IVF) sorts vectors into groups in advance, so a query reads only a few groups. "
        "It is a simple index to reason about and to tune.",
        ["Building: k-means finds a set of centroids (group centres), and each vector goes into the list of its "
         "nearest centroid.",
         "Searching: compare the query with all centroids, pick the closest few, and scan only their lists. The "
         "number of lists scanned is the number of probes.",
         "With lists of equal size, the share of vectors scanned is probes / lists.",
         "A neighbour just across a border sits in another list. More probes find it and cost more time.",
         "More lists make each list shorter, but there are more centroids to compare and more probes are needed "
         "to cover the same share."],
        example="""
lists = {0: [1, 2, 3], 20: [18, 19, 24], 50: [48, 55]}
q = 17
near = sorted(lists, key=lambda c: abs(c - q))
print(near)                        # [20, 0, 50]
seen = lists[near[0]]              # one probe
print(min(seen, key=lambda x: abs(x - q)))   # 18
print(len(lists) + len(seen))      # 6
# 6 comparisons: 3 centroids + 3 vectors
""",
        trap="Raising the number of lists and leaving the probes alone. The search gets faster only because it "
             "looks at a smaller part of the data, and recall falls."),
    "graph-index": lesson(
        "A graph index links each vector to some of its near neighbours. A search then walks towards the query, "
        "a little like asking for directions at every corner.",
        ["At each step the search looks at the links of the current vector and moves to one that is closer to "
         "the query.",
         "A purely greedy walk stops when no link is closer. That point may not be the true nearest vector.",
         "To avoid dead ends the search keeps a list of its best candidates. A longer list means more search "
         "effort: better recall, more time. It must hold at least k entries to return k results.",
         "In a layered graph (HNSW), sparse upper layers have long links for big jumps, and the bottom layer "
         "holds every vector.",
         "The links need memory on top of the vectors, and building the graph takes time."],
        example="""
query = 12, start at 1

  1 ---- 6 ---- 10 ---- 13 ---- 20

at 1:  link 6 is closer        -> move
at 6:  link 10 is closer       -> move
at 10: link 13 is closer       -> move
at 13: links 10, 20 are farther -> stop, answer 13
""",
        lang="text",
        trap="Trying to repair a badly built graph with search effort alone. If a vector has hardly any links "
             "leading to it, a longer candidate list may still not reach it."),
    "pq": lesson(
        "Full vectors fill memory quickly. Product quantisation (PQ) stores a short code for each vector that "
        "is good enough to pick candidates.",
        ["Cut each vector into m equal pieces. For each piece position, learn a codebook: a small table of "
         "typical pieces.",
         "Store, for each piece, only the number of the closest codebook entry. With 256 entries per codebook, "
         "a number fits in 1 byte, so a vector takes m bytes.",
         "The code is a rounded copy. Different vectors can share one code, and distances become estimates.",
         "Distances are fast: compute the query's distance to every codebook entry once, then add up m table "
         "values per stored vector.",
         "Common practice: find candidates with the codes, then rescore them with the full vectors."],
        example="""
import numpy as np
book = np.array([[0, 0], [10, 10]])   # 2 entries
x = np.array([9, 8, 1, 2])            # 2 pieces of 2
codes = [int(((book - p) ** 2).sum(axis=1).argmin())
         for p in x.reshape(2, 2)]
print(codes)                          # [1, 0]
print(book[codes].ravel())            # [10 10  0  0]
# here both pieces share one codebook, to keep it short
""",
        trap="Trying to win back recall only by searching more of the index. The error is in the codes "
             "themselves; longer codes or rescoring with full vectors is what repairs it."),
    "filters": lesson(
        "Real searches carry hard conditions: in stock, in this city, in the user's own files. Where the filter "
        "is applied decides whether you get ten results or none.",
        ["Metadata are plain fields stored beside the vector, such as price or date. Use them for conditions "
         "that are true or false, and the vector for meaning.",
         "Post-filtering searches first and then removes what fails the condition. If few documents match, few "
         "or no results are left.",
         "Pre-filtering finds the matching documents first and searches only among them.",
         "Expected survivors = candidates fetched x share that matches, if matching has nothing to do with "
         "similarity. Often it does.",
         "If only a small set matches, score every one of them. That is exact, and quick."],
        example="""
200 candidates fetched, 10% of documents match
  survivors expected: 200 x 0.10 = 20

the same 200 candidates, 0.5% match
  survivors expected: 200 x 0.005 = 1
  to expect 20, fetch 20 / 0.005 = 4000
""",
        lang="text",
        trap="Trusting the average share. If the condition and the query pull in different directions, the "
             "nearest hundreds may hold no match even though half the collection matches."),
    "fusion": lesson(
        "Keyword and dense search miss different documents, so running both and merging the lists usually finds "
        "more. The care is in how you merge.",
        ["The two scores are on different scales: a BM25 score can be 25 while a cosine never exceeds 1. Added "
         "raw, the larger scale decides.",
         "Reciprocal rank fusion (RRF) uses positions only: a document's score is the sum over the lists of "
         "1 / (k + rank), with rank starting at 1.",
         "A document missing from a list gets nothing from that list. Being in both lists helps a lot.",
         "Weighted fusion first brings both scores to one range, for example min-max: (score - min) / "
         "(max - min), and then mixes them.",
         "RRF works without labels. Weights should be tuned on labelled queries."],
        example="""
k = 9
rank = {"x": (1, 6), "y": (3, 1), "z": (2, None)}
for doc, rs in rank.items():
    print(doc, round(sum(1 / (k + r) for r in rs if r), 3))
# x 0.167
# y 0.183
# z 0.091
""",
        trap="Adding BM25 and cosine as they are. The sum looks like a hybrid, but its order is nearly the BM25 "
             "order."),
    "cascade": lesson(
        "The best scoring models are too slow for a whole collection. A cascade lets a cheap stage narrow the "
        "field and an expensive stage decide.",
        ["Stage one scans everything cheaply and keeps perhaps a hundred candidates. Stage two reads each query "
         "and candidate together and reorders them.",
         "A document that stage one drops cannot come back, so stage one is tuned for recall and the last stage "
         "for the order at the top.",
         "The time of the second stage grows with the number of candidates it scores.",
         "Late interaction sits in between. It stores one vector per document token, finds the best match for "
         "each query token, and adds these up.",
         "Token vectors can be stored in advance, but they need far more space than one vector per document."],
        example="""
import numpy as np
Q = np.array([[2, 0], [0, 1]])          # 2 query tokens
D = np.array([[1, 0], [0, 3], [1, 1]])  # 3 doc tokens
S = Q @ D.T
print(S.tolist())           # [[2, 0, 2], [0, 3, 1]]
print(S.max(axis=1))        # [2 3]
print(S.max(axis=1).sum())  # 5
""",
        trap="Improving the reranker when the first stage is at fault. If the correct document is not among the "
             "candidates, no second stage can show it. Check the candidate list first."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- vocab-gap
    mcq("A user searches for 'laptop won't turn on'. The page that solves the problem is titled 'Notebook fails to "
        "power up' and never uses the user's words. Why does a plain keyword search miss it?",
        ["The query and the page have no words in common to match",
         "The page is too short to be given a useful word score",
         "Keyword search ignores queries longer than three words",
         "The index drops any page that describes a fault or an error"], 0,
        "List the words of each side and compare them.",
        "Keyword search scores shared words. 'Laptop' and 'notebook' mean the same to a person but are two unrelated "
        "strings to the index, so the score is zero. This is the vocabulary gap.",
        analogy="Looking for 'aubergine' in a shop's price list that says only 'brinjal'.",
        topic="vocab-gap", level=1),
    out("""
q = set("cheap flat for rent".split())
good = set("affordable apartment to let".split())
bad = set("cheap paint for flat walls".split())
print(len(q & good), len(q & bad))
""",
        ["0 3", "0 2", "4 3", "3 0"], 0,
        "`&` keeps the words that are in both sets.",
        "The page that answers the query shares no word with it, while a page about paint shares 'cheap', 'flat' and "
        "'for'. Word overlap alone ranks the wrong page first.",
        topic="vocab-gap", level=1),
    tf("If the word 'python' appears in both a query and a page, then the two are about the same thing.",
       False,
       "Think of what a zoo's website might say.",
       "The word can mean the snake or the programming language. A keyword match cannot tell; an encoder that reads "
       "the surrounding words often can. The vocabulary problem runs both ways: one meaning with many words, and one "
       "word with many meanings.",
       topic="vocab-gap", level=1),
    mcq("Which of these searches is the safest one to leave to exact keyword matching, with no dense vectors?",
        ["the invoice number INV-2291-B",
         "how do I get my money back",
         "shoes for a rainy mountain hike",
         "a film about a lonely robot"], 0,
        "For which one is a 'similar' result useless?",
        "An invoice number has one right match and no synonyms. The other three describe a need that the right page "
        "may put in completely different words, which is where dense vectors help.",
        topic="vocab-gap", level=1),
    fill("A keyword search returns every document that has at least one word of the query 'mobile bill'. It returns "
         "____ of these documents. (Answer with a whole number.)",
         "3",
         "Only the exact words count, not words that mean the same.",
         "D2 has 'mobile', D3 has 'bill', D5 has both. D1 and D4 are about phones and invoices, but they use other "
         "words, so they are missed, while D3, about electricity, is returned.",
         code="""
D1  phone recharge offers
D2  pay your mobile charges
D3  electricity bill download
D4  handset invoice copy
D5  cancel mobile bill autopay
""", lang="text",
         topic="vocab-gap", level=1),
    mcq("A team fights the vocabulary gap by adding a hand-made synonym list to its keyword search. What limits this "
        "approach, compared with a trained encoder?",
        ["Each pair must be thought of, and a synonym in one context is wrong in another",
         "Each pair doubles the index, and the search time grows with the square of it",
         "Synonyms can only be used for documents, and the query has to stay unchanged",
         "Synonyms remove the original word, and exact matches can no longer be found"], 0,
        "Consider 'bank' = 'shore', and who has to write that line.",
        "A list covers only what someone wrote down, and it applies blindly: 'charge' = 'fee' helps in billing and "
        "hurts for batteries. An encoder learns which words are used alike and reads them in context. Lists still help "
        "for in-house terms.",
        topic="vocab-gap", level=2),
    out("""
import numpy as np
V = {"scooter": [5, 0], "bike": [4, 1], "soup": [0, 5],
     "repair": [2, 2], "recipe": [1, 4]}
def vec(text):
    return np.mean([V[w] for w in text.split()], axis=0)
q, docs = "scooter repair", ["bike repair", "soup recipe", "repair soup"]
shared = [len(set(q.split()) & set(d.split())) for d in docs]
dense = [float(vec(q) @ vec(d)) for d in docs]
print(shared, dense.index(max(dense)))
""",
        ["[1, 0, 1] 0", "[1, 0, 1] 2", "[1, 0, 2] 0", "[0, 0, 1] 2"], 0,
        "Axis 0 is roughly 'vehicle', axis 1 is roughly 'food'. Where does the query point?",
        "By shared words, documents 0 and 2 tie on 'repair'. In vector space 'scooter' lies near 'bike' and far from "
        "'soup', so document 0 gets the highest score (12.0 against 6.25 and 7.0).",
        topic="vocab-gap", level=2),
    out("""
from collections import Counter
def pooled(text):          # a crude vector: character counts
    return Counter(text)
query, docs = "KX-41", ["KX-14", "KX-41", "KZ-41"]
print([pooled(d) == pooled(query) for d in docs])
print([d == query for d in docs])
""",
        ["[True, True, False]\n[False, True, False]",
         "[False, True, False]\n[False, True, False]",
         "[True, True, True]\n[False, True, False]",
         "[True, True, False]\n[True, True, False]"], 0,
        "A count of characters forgets their order.",
        "KX-14 and KX-41 have the same characters, so this summary cannot separate them. Real encoders do keep some "
        "order, but the lesson carries over: a summary vector can place similar codes almost on top of each other, "
        "while string matching keeps them apart.",
        question="A crude 'vector' of a product code counts its characters. The code compares these counts first, and "
                 "then the plain strings. What does this print?",
        analogy="A checksum that only adds up the digits: 14 and 41 look equal.",
        topic="vocab-gap", level=2),
    tf("Asked for its top 5, a plain dense search with no score cut-off returns 5 of the 10,000 stored documents even "
       "if none of them has anything to do with the query.",
       True,
       "Is there always a nearest petrol pump?",
       "There is always a nearest vector, near or not. Keyword search returns nothing when no word matches. With dense "
       "search, 'nothing relevant' has to be detected separately, for example by a tuned cut-off or a reranker.",
       topic="vocab-gap", level=2),
    mcq("A legal search moves from keyword matching to a dense encoder trained on general web questions. Full-sentence "
        "questions get better results. Searches such as 'Section 138 notice' get worse. What is the soundest reading?",
        ["Two kinds of query have opposite needs, so run both searches and merge them",
         "The vector index is losing neighbours, so raise its search effort and test again",
         "Short queries are too vague for any search, so ask users for full sentences",
         "The old index was tuned to section numbers, so its results were good by accident"], 0,
        "What differs between the queries that gained and the queries that lost?",
        "Full questions gain from matching meaning. A section number needs the exact string, and a general encoder "
        "places 'Section 138' near other section numbers. An average over all queries would hide this split; a hybrid "
        "serves both.",
        topic="vocab-gap", level=3),
    mcq("You launch search over a hospital's documents. An off-the-shelf encoder loses to keyword search on 300 "
        "labelled queries, the only labels you have. Which plan is the most sensible?",
        ["Fuse it with keyword search now; fine-tune on domain pairs and check on held-out queries",
         "Drop dense search for good; an encoder that loses to keywords cannot learn a new domain",
         "Fine-tune on all 300 queries; report the gain on those queries, as they are the only labels",
         "Switch to a graph index; losing to keywords shows that the approximate search is missing hits"], 0,
        "What helps today, what helps later, and how will you know?",
        "Encoders are weakest on text unlike their training data, and that can be improved with domain pairs (from "
        "logs, titles or generated questions). Some labels must stay unseen, or the gain cannot be trusted. An index "
        "change cannot fix vectors that are poor for the domain.",
        topic="vocab-gap", level=4),

    # ------------------------------------------------------------- dual-encoder
    mcq("A dual encoder has two towers (two encoders), one for queries and one for documents. What does the document "
        "tower read?",
        ["The text of one document, with no query",
         "The text of one document, plus the query",
         "The vector that the query tower produced",
         "The document's position in the results"], 0,
        "The document vectors are ready before any user types something.",
        "Each tower sees only its own side. That is what allows every document vector to be computed once, in advance, "
        "and stored in an index.",
        diagram="""
 query text            document text
     |                      |
[query tower]        [document tower]
     |                      |
 query vector  --dot--  document vector
               score
""",
        topic="dual-encoder", level=1),
    mcq("You are collecting positive pairs (texts that should end up close together) to train a support-search "
        "encoder. Which pair is the best one?",
        ["a customer question and the article that solved it",
         "a customer question and the article read most often",
         "two articles that were written by the same person",
         "two customer questions that arrived on the same day"], 0,
        "The pair should show the model what 'answers this' means.",
        "The model copies whatever relation the pairs show. Question and solving article is exactly the relation the "
        "search needs. Popularity, author and date are different relations.",
        topic="dual-encoder", level=1),
    fill("A training batch holds 8 pairs of a query and its own correct document. Each query uses the other queries' "
         "documents as negatives (wrong answers). So each query has ____ negatives. (Whole number.)",
         "7",
         "One of the documents in the batch is the right one for this query.",
         "There are 8 documents in the batch and 1 of them is the query's positive, which leaves 7. In general, a batch "
         "of B pairs gives B - 1 in-batch negatives.",
         diagram="""
        d1  d2  d3 ... d8
  q1    +   -   -      -
  q2    -   +   -      -
  ...
  q8    -   -   -      +
""",
         topic="dual-encoder", level=1),
    tf("At search time, a dual encoder runs its query tower once per search, no matter how many documents are stored.",
       True,
       "Which vectors were computed earlier?",
       "The document vectors already sit in the index. Only the query has to be encoded, and its vector is then compared "
       "with stored ones, which is far cheaper than running a neural network per document.",
       topic="dual-encoder", level=1),
    out("""
import numpy as np
S = np.array([[5, 1, 2],     # row i: scores of query i
              [0, 3, 4],     # column j: document j
              [1, 0, 6]])    # document i answers query i
print((S.argmax(axis=1) == np.arange(3)).tolist())
""",
        ["[True, False, True]", "[True, True, True]", "[False, True, False]", "[True, False, False]"], 0,
        "In each row, is the largest score on the diagonal?",
        "Query 1 gives document 2 a score of 4 and its own document only 3, so it is wrong. The share of rows that are "
        "right is the in-batch accuracy, a quick check during training.",
        topic="dual-encoder", level=2),
    mcq("A search with separate query and document encoders is live. You train only the query encoder further, against "
        "the unchanged outputs of the document encoder. What must be done with the 10 million stored document vectors?",
        ["Nothing, as the document encoder still gives the same vectors",
         "Encode them all again, as any training run changes the space",
         "Encode only the documents that were used in the new training",
         "Rescale them all, so that they fit the new query vectors"], 0,
        "Which of the two encoders made the stored vectors?",
        "The stored vectors come from the document encoder, which did not change, and the query encoder has learned to "
        "aim at them. This makes frequent updates cheap. If the document encoder is trained as well, every document "
        "has to be encoded again.",
        topic="dual-encoder", level=2),
    out("""
import math
# the correct document's score comes first
scores = [math.log(6), math.log(1), math.log(2), math.log(1)]
e = [math.exp(s) for s in scores]
print(round(e[0] / sum(e), 2))
""",
        ["0.6", "0.67", "1.5", "0.25"], 0,
        "exp undoes log, so the four terms are 6, 1, 2 and 1.",
        "The softmax share of the positive is 6 / (6 + 1 + 2 + 1) = 0.6. The loss is -log(0.6). 1.5 leaves the positive "
        "out of the sum; 0.25 would be a model that cannot tell the four apart.",
        topic="dual-encoder", level=2),
    fill("After taking exponentials, a query's scores are 2 for its correct document and 6, 4 and 4 for three wrong "
         "ones. If the loss is minus the base-2 logarithm of the correct document's softmax share, the loss is ____. "
         "(Whole number.)",
         "3",
         "First find the share: the correct value over the sum of all four.",
         "The share is 2 / (2 + 6 + 4 + 4) = 1/8, and -log2(1/8) = 3. Libraries use the natural log, which only changes "
         "the unit.",
         topic="dual-encoder", level=2),
    mcq("Cosine scores lie between -1 and 1. A model is trained with a softmax over the raw cosines, with 999 negatives "
        "per query. Why can the loss not get close to 0, even for a perfect model?",
        ["The largest score gap is 2, too little to beat 999 terms in the sum",
         "The softmax needs positive scores, and cosines can be below zero",
         "The loss is averaged over 999 negatives, which hides the correct one",
         "The softmax is divided by the batch size, so shares stay small"], 0,
        "Work out the best case: positive at 1, all negatives at -1.",
        "In the best case the share is e^1 / (e^1 + 999 e^-1) = 2.72 / 370, under 1%. Dividing the scores by a small "
        "temperature such as 0.05 stretches the gap from 2 to 40, and the positive can then take almost all of the "
        "softmax.",
        analogy="Marks between 0 and 2 for a thousand candidates: no one can stand out until the scale is stretched.",
        topic="dual-encoder", level=3),
    out("""
import numpy as np
S = np.array([[4, 5],      # rows: queries
              [1, 6]])     # columns: documents
right = np.arange(2)       # document i answers query i
print(int((S.argmax(axis=1) == right).sum()),
      int((S.argmax(axis=0) == right).sum()))
""",
        ["1 2", "2 1", "1 1", "2 2"], 0,
        "First pick the best document per query, then the best query per document.",
        "By rows, query 0 prefers document 1 (5 > 4), so only query 1 is right. By columns, document 0 prefers query 0 "
        "and document 1 prefers query 1: both right. The two directions are different tasks, and some losses average "
        "both.",
        question="How many queries pick their own document, and how many documents pick their own query? What does this "
                 "print?",
        topic="dual-encoder", level=3),
    tf("The query tower and the document tower must share the same weights, because otherwise their vectors could not "
       "be compared.",
       False,
       "What makes two vectors comparable: equal weights, or being trained together?",
       "The loss trains both towers so that a query lands near its answer, so their outputs share one space even with "
       "different weights. Sharing weights is a common choice that saves memory, not a requirement. Two encoders "
       "trained separately would not be comparable.",
       topic="dual-encoder", level=3),
    mcq("The GPU fits batches of 64 pairs. To get 'the effect of a batch of 1,024', someone accumulates gradients over "
        "16 such batches before each weight update. How many in-batch negatives does each query have now?",
        ["63, since every small batch still computes its own softmax",
         "1,023, since the 16 batches add up to one large softmax",
         "1,008, since only the other 15 batches count as negatives",
         "78, since every extra batch adds one negative to each query"], 0,
        "Which scores are in the denominator when the loss is computed?",
        "Accumulation averages gradients of 16 separate losses, and each loss saw 64 documents. More negatives need all "
        "vectors in one score matrix, for example by caching the vectors first or by gathering them from several GPUs.",
        analogy="Sixteen races of 64 runners are not one race of 1,024: each runner still meets only 63 rivals.",
        diagram="""
accumulate:  [64x64] + [64x64] + ... 16 small matrices
real batch:  [      1024 x 1024      ] one matrix
""",
        topic="dual-encoder", level=4),
    mcq("Training pairs come from clicks, so a few popular documents are the positive for a large share of the queries. "
        "With in-batch negatives, what happens to these documents, and which change to the training corrects it?",
        ["They are negatives very often and get scored too low; correct scores for frequency",
         "They are positives very often and cannot be learned; delete them from the data",
         "They are never negatives and get scored too high; add them to every batch by hand",
         "They fill the batch and slow down training; use a smaller batch for these pairs"], 0,
        "How often does such a document appear in the batches of other queries?",
        "In-batch negatives are drawn in proportion to how often a document is a positive. Popular ones are pushed "
        "away again and again, more than their relevance deserves. A known remedy, common in recommendation, is to "
        "subtract the log of each document's sampling frequency from its score inside the training loss, and to search "
        "with the plain score.",
        topic="dual-encoder", level=4),

    # ---------------------------------------------------------------- negatives
    mcq("A hard negative is a document that looks relevant to a query but does not answer it. Which one is a hard "
        "negative for the query 'how to renew a passport'?",
        ["a page on how to cancel a passport",
         "a page on passport renewal by post",
         "a page on how to cook lemon rice",
         "a guide to replacing an expired passport"], 0,
        "It should share the topic and miss the need.",
        "Cancelling is about passports too, but it answers another question. Lemon rice is an easy negative. The other "
        "two pages answer the query, so they are not negatives at all.",
        topic="negatives", level=1),
    tf("In a large, mixed collection, a document picked at random is usually an easy negative for a given query.",
       True,
       "What are the odds that a random page is even about the same subject?",
       "Almost every random document is about something else, so a partly trained model already scores it low. That is "
       "why hard negatives have to be searched for.",
       topic="negatives", level=1),
    out("""
scores = {"a": 0.91, "b": 0.88, "c": 0.40, "d": 0.86}
positives = {"a"}
rest = [d for d in scores if d not in positives]
rest.sort(key=scores.get, reverse=True)
print(rest[:2])
""",
        ["['b', 'd']", "['a', 'b']", "['c', 'd']", "['d', 'b']"], 0,
        "Remove the positive, then keep the two with the highest scores.",
        "The current model scores b and d almost as high as the positive, so they are the documents it confuses with "
        "the answer. Document c is already far away and would teach little.",
        question="Two hard negatives are mined from the scores of the current model. What does this print?",
        topic="negatives", level=2),
    mcq("During training, a document counts as a negative for a query although it does answer that query (a false "
        "negative). What does this do to the model?",
        ["It learns to score a good answer low",
         "It learns nothing, as the loss is zero",
         "It learns to score all documents high",
         "It learns the query, not the document"], 0,
        "What does the loss do with every negative?",
        "The loss lowers the score of whatever is called negative. Here that is a correct answer, and similar good "
        "answers are pushed away with it. The loss is large, not zero, because the model rightly gave it a high score.",
        analogy="Marking a correct answer wrong because it is not the one printed in the answer key.",
        topic="negatives", level=2),
    fill("A batch has 16 queries. Each query brings its correct document and one mined hard negative. Every query is "
         "scored against all documents in the batch. How many negatives does each query have? ____ (Whole number.)",
         "31",
         "Count all documents in the batch first.",
         "The batch holds 16 + 16 = 32 documents, and one is the query's own positive, so 31 are negatives: 15 other "
         "positives and 16 mined ones. The mined negatives of other queries come at no extra encoding cost.",
         topic="negatives", level=2),
    out("""
# exponentials of the scores of one query
positive, negatives = 4, [4, 1, 1]
total = positive + sum(negatives)
push = [n / total for n in negatives]
print(push)
""",
        ["[0.4, 0.1, 0.1]", "[0.67, 0.17, 0.17]", "[0.33, 0.33, 0.33]", "[1.0, 0.25, 0.25]"], 0,
        "The positive is part of the total.",
        "The total is 10. The negative that ties with the positive is pushed down four times as hard as each easy one, "
        "with no extra rule. This is why hard negatives drive the learning, and why a hard negative that is in fact "
        "correct does so much harm.",
        question="With a softmax loss, the push on each negative's score equals that negative's softmax share. What "
                 "does this print?",
        diagram="""
positive  ####   0.4
hard neg  ####   0.4  <- pushed most
easy neg  #      0.1
easy neg  #      0.1
""",
        topic="negatives", level=3),
    mcq("You mine negatives from the top results of a search engine. Reading a sample shows that about a third of them "
        "answer the query. Which step removes most of these and still keeps the training hard?",
        ["Score the mined pairs with a cross-encoder and drop those it finds relevant",
         "Replace the mined pairs with random documents, which are rarely relevant",
         "Keep the mined pairs and train for longer so that the noise averages out",
         "Keep only the mined pairs that share the most words with the correct text"], 0,
        "You need a second opinion that is better than the first search.",
        "A cross-encoder reads query and document together and is a more careful judge, so its high scorers can be "
        "removed as suspects. Random documents are clean but easy. Longer training learns the wrong labels more firmly.",
        topic="negatives", level=3),
    mcq("Hard negatives were mined once, with the untrained model, and reused in every epoch. The loss on them is now "
        "almost zero, but retrieval on the validation queries has stopped improving. What is the best next step?",
        ["Mine again with the current model, as the old negatives are now easy",
         "Raise the learning rate, as the loss is now too small to train on",
         "Add more positives per query, as the negatives are clearly correct",
         "Stop the training, as a near-zero loss means the best model is found"], 0,
        "Hard for which version of the model?",
        "Hardness is relative to the model. Those documents fooled the first version and no longer fool this one. The "
        "current model makes different mistakes, and a new search shows which.",
        analogy="Practising only the sums you got wrong last year.",
        topic="negatives", level=3),
    mcq("A retriever is trained with only one mined hard negative per query and no other negatives. It separates near "
        "misses well, yet clearly unrelated documents turn up in its search results. Why?",
        ["Nothing in the loss ever pushed unrelated documents away from the query",
         "Hard negatives make the vectors longer, so any document can score high",
         "The mined negatives were false ones, so relevant documents were removed",
         "The index is approximate, and hard negatives make its neighbours random"], 0,
        "Which comparisons did the training contain, and which did it leave out?",
        "The model was only asked to choose between the answer and a close rival. Where the rest of the collection goes "
        "was never constrained. Mixing in random or in-batch negatives shapes the whole space, and hard ones sharpen "
        "the top of the list.",
        topic="negatives", level=4),

    # ---------------------------------------------------------------- exact-ann
    mcq("What does exact (brute-force) nearest-neighbour search do with a query vector?",
        ["Compares it with every stored vector and keeps the closest ones",
         "Compares it with a sample of vectors and guesses the closest ones",
         "Looks up the stored vector that has exactly the same numbers in it",
         "Follows links between vectors until no closer vector can be found"], 0,
        "Exact means that nothing is skipped.",
        "It scores the full collection, so it cannot miss a nearest vector. The price is work that grows with the size "
        "of the collection. 'Exact' does not mean that the vectors have to be equal.",
        topic="exact-ann", level=1),
    fill("Exact search scores a query against 1,000 stored vectors with the dot product. Each vector has 100 numbers. "
         "That takes ____ multiplications. (Whole number, no comma.)",
         "100000",
         "One dot product multiplies the numbers pair by pair.",
         "Each dot product needs 100 multiplications, and there are 1,000 of them: 100,000. A processor does this in "
         "well under a millisecond, so a small collection needs no index.",
         topic="exact-ann", level=1),
    tf("If the number of stored vectors doubles, exact search does about four times as much work per query.",
       False,
       "How many times is the query compared with each vector?",
       "Each stored vector is compared with the query once, so twice the vectors is twice the work. Fourfold growth "
       "belongs to comparing every vector with every other one.",
       topic="exact-ann", level=1),
    mcq("You change a setting of an approximate search index so that it checks fewer candidates per query. What is the "
        "most likely effect?",
        ["Faster answers, with a few more true neighbours missed",
         "Faster answers, with the same true neighbours returned",
         "Slower answers, with a few more true neighbours found",
         "The same speed, with much less memory used by the index"], 0,
        "Less work is done, so something may be overlooked.",
        "Every candidate that is not checked saves time and might have been a true neighbour. This is the basic trade "
        "of approximate search. The memory hardly changes, because the same vectors are still stored.",
        topic="exact-ann", level=1),
    mcq("You need recall of at least 0.90, answers within 10 ms, and at most 16 GB of memory. Which index do you pick "
        "from this table?",
        ["index C", "index A", "index B", "index D"], 0,
        "Cross out every row that breaks one of the three limits.",
        "A is too slow and too big, B is too big, D misses the recall. C is best on no single measure, yet it is the "
        "only one that meets all three. Set the limits first, then compare.",
        code="""
index   recall   time     memory
  A      0.99    40 ms    60 GB
  B      0.96     6 ms    62 GB
  C      0.93     8 ms     5 GB
  D      0.81     2 ms     4 GB
""", lang="text",
        topic="exact-ann", level=2),
    mcq("A search uses exact nearest-neighbour search, yet some of its top results are plainly irrelevant. What "
        "explains this?",
        ["The encoder placed those texts close to the query",
         "The search skipped some of the stored vectors",
         "The index was built with too few links or lists",
         "The similarity scores were computed only roughly"], 0,
        "What is guaranteed by 'exact', and what is not?",
        "Exact search guarantees the nearest vectors, nothing more. If they belong to the wrong texts, the encoder (or "
        "the way texts were cut up) is at fault, and no index setting will help. Testing with exact search is a good "
        "way to tell the two apart.",
        topic="exact-ann", level=2),
    out("""
shard1 = {"a": 0.9, "b": 0.8, "c": 0.3}
shard2 = {"d": 0.7, "e": 0.2}
def top(d, n):
    return sorted(d, key=d.get, reverse=True)[:n]
every = shard1 | shard2
for n in (1, 2):           # results asked from each shard
    pool = top(shard1, n) + top(shard2, n)
    print(top({x: every[x] for x in pool}, 2))
""",
        ["['a', 'd']\n['a', 'b']", "['a', 'b']\n['a', 'b']", "['a', 'd']\n['a', 'd']", "['a']\n['a', 'b']"], 0,
        "With n = 1, which document never leaves its shard?",
        "The two best documents, a and b, are on the same machine. Asking each machine for one result loses b. To be "
        "sure of the global top k, every shard has to return its own top k.",
        analogy="To find the two tallest pupils in a school, ask every class for its two tallest, not for one.",
        question="A collection is split over two machines and the user wants the best 2 documents. What does this print?",
        diagram="""
shard 1:  a 0.9   b 0.8   c 0.3      best two: a, b
shard 2:  d 0.7   e 0.2
ask 1 each -> a, d       ask 2 each -> a, b, d, e -> a, b
""",
        topic="exact-ann", level=2),
    out("""
def recall(target, got):
    return len(set(target) & set(got)) / len(target)
exact = ["d1", "d2", "d3", "d4"]     # true nearest vectors
index = ["d1", "d2", "d3", "d9"]     # from the index
relevant = ["d3", "d9"]              # what users needed
print(recall(exact, index),
      recall(relevant, exact), recall(relevant, index))
""",
        ["0.75 0.5 1.0", "0.75 1.0 0.5", "1.0 0.5 0.75", "0.75 0.5 0.75"], 0,
        "The first argument is the list that should have been found.",
        "The index agrees with exact search on 3 of 4 vectors (0.75). Against real needs, exact search finds 1 of 2 and "
        "the index happens to find both. Index recall measures the search; relevance recall measures the whole system. "
        "Report which one you mean.",
        topic="exact-ann", level=3),
    fill("A setting is worth keeping only if no other setting has both higher recall and a lower time. Of these five "
         "settings, ____ are worth keeping. (Whole number.)",
         "3",
         "For each row, look for another row that beats it on both numbers.",
         "Q beats P on both, and R beats S on both. Q, R and T remain: each gives more recall for more time than the "
         "one before. These form the trade-off curve, and the choice along it depends on your limits.",
         code="""
setting   recall   time
   P       0.90    4 ms
   Q       0.92    3 ms
   R       0.95    8 ms
   S       0.94    9 ms
   T       0.99   30 ms
""", lang="text",
         diagram="""
recall
 0.99 |                          T
 0.95 |      R
 0.94 |        S   (R is better)
 0.92 |  Q
 0.90 |   P        (Q is better)
      +---------------------------- time
""",
         topic="exact-ann", level=3),
    out("""
# recall of each of 20 test queries, for two indexes
index_a = [0.95] * 20
index_b = [1.0] * 19 + [0.0]
for r in (index_a, index_b):
    mean = round(sum(r) / len(r), 2)
    print(mean, min(r), sum(x < 0.5 for x in r))
""",
        ["0.95 0.95 0\n0.95 0.0 1", "0.95 0.95 0\n1.0 0.0 1", "0.95 0.95 0\n0.95 1.0 19", "0.95 0.95 20\n0.95 0.0 1"], 0,
        "19 ones and a zero: what is their average?",
        "Both indexes have a mean of 0.95. With A every query loses a little; with B one query in 20 finds nothing, and "
        "that user is badly served. Look at the lowest few per cent of queries as well as the mean. Bad queries often "
        "share a language, a filter or a sparse region.",
        topic="exact-ann", level=3),
    mcq("You tune an index by using 1,000 stored document vectors as test queries and reach a recall of 0.98. On real "
        "user queries, compared with exact search, the same settings give 0.86. Both numbers barely move when the test is "
        "repeated with other samples. What is the best explanation?",
        ["User queries can lie away from the documents, where the index is harder to search",
         "User queries are shorter, so their vectors have fewer dimensions to compare",
         "Exact search is less reliable on user queries, so the 0.86 is too pessimistic",
         "The 1,000 vectors were too few, so the 0.98 is mostly random sampling error"], 0,
        "Where do query vectors fall, compared with document vectors?",
        "Indexes are built around the documents' positions. A stored document sits right among its neighbours, while "
        "a question's vector may fall in a different region, with its true neighbours spread over many lists or graph "
        "areas. The stored document also finds itself, which is an easy hit. Tune on a sample of real queries.",
        diagram="""
   documents:   o o oo o ooo o o
                 o oo O o o            O = document as query

   real query:            x            x = outside the cloud
""",
        topic="exact-ann", level=4),

    # ---------------------------------------------------------------------- ivf
    mcq("An inverted-list index (IVF) has grouped its vectors into lists. Each list has a centroid, the average of its "
        "vectors. A query arrives. What does the search do first?",
        ["Compares the query with the centroids",
         "Compares the query with all the vectors",
         "Adds the query to the closest list",
         "Runs the grouping again with the query"], 0,
        "It has to decide which lists are worth opening.",
        "There are far fewer centroids than vectors, so this step is cheap. Only the lists with the closest centroids "
        "are then scanned. A query is never stored, and the groups stay as they are.",
        analogy="In a library you read the shelf signs first, then the books on one or two shelves.",
        topic="ivf", level=1),
    out("""
centroids = [0, 10]
vectors = [1, 9, 4, 6]
print([min((0, 1), key=lambda i: abs(v - centroids[i]))
       for v in vectors])
""",
        ["[0, 1, 0, 1]", "[0, 1, 1, 0]", "[0, 1, 0, 0]", "[1, 9, 4, 4]"], 0,
        "For each vector, which centroid is nearer: number 0 at position 0, or number 1 at position 10?",
        "1 and 4 are closer to 0, while 9 and 6 are closer to 10. The border lies halfway, at 5. This assignment "
        "decides in which list each vector is stored.",
        question="Vectors are single numbers here, to keep it simple. Each one goes to the list of its nearest "
                 "centroid. What does this print?",
        topic="ivf", level=1),
    fill("An IVF index splits 1,000,000 vectors evenly into 1,000 lists. A query scans the 5 closest lists. It scans "
         "____ stored vectors. (Whole number, no comma.)",
         "5000",
         "How long is one list?",
         "Each list holds 1,000,000 / 1,000 = 1,000 vectors, and five lists hold 5,000. That is 0.5% of the "
         "collection, the same as 5 lists out of 1,000.",
         topic="ivf", level=1),
    out("""
lists = {0: [1, 3], 10: [5.2, 9]}     # centroid -> vectors
q = 4.9
order = sorted(lists, key=lambda c: abs(c - q))
for probes in (1, 2):
    seen = [v for c in order[:probes] for v in lists[c]]
    print(min(seen, key=lambda v: abs(v - q)))
""",
        ["3\n5.2", "5.2\n5.2", "3\n3", "5.2\n3"], 0,
        "Which centroid is closest to 4.9, and what is in its list?",
        "4.9 is slightly nearer to centroid 0, so one probe sees only 1 and 3 and returns 3. The true neighbour, 5.2, "
        "is just across the border at 5. The second probe finds it.",
        question="A query is answered with one probe (one list scanned) and then with two. What does this print?",
        diagram="""
       list of 0        |       list of 10
 0---1-------3-------q  |  5.2---------9---10
                    4.9 5
                     border
""",
        topic="ivf", level=2),
    fill("90,000 vectors are split evenly into 300 lists. A query is compared with every centroid, and then with every "
         "vector in the 3 closest lists. That is ____ comparisons in total. (Whole number, no comma.)",
         "1200",
         "Two parts: the centroids, and the vectors in the lists.",
         "300 centroids, plus 3 lists of 90,000 / 300 = 300 vectors, gives 300 + 900 = 1,200. Exact search would need "
         "90,000. The centroid step is easy to forget, and it matters when there are many lists.",
         topic="ivf", level=2),
    tf("An IVF index stores the full vectors. If a query probes every list, the result has the same nearest vectors as "
       "exact search.",
       True,
       "Is there any vector that it has not looked at?",
       "Each vector is in one of the lists, so probing all lists scans everything. It even costs slightly more than exact "
       "search, because of the centroid comparisons. The gain comes only from skipping lists.",
       topic="ivf", level=2),
    out("""
n = 10_000                          # stored vectors
for lists in (10, 100, 1000):
    print(lists + n // lists)       # centroids + one list
""",
        ["1010\n200\n1010", "1010\n110\n1010", "1000\n100\n10", "1010\n200\n20"], 0,
        "Few lists are long; many lists mean many centroids.",
        "With 10 lists the list is long (1,000 vectors); with 1,000 lists the centroids dominate. The minimum lies where "
        "both parts are equal, at the square root of n. That is why rules of thumb for the number of lists grow with "
        "the square root of the collection.",
        question="The cost of a query with one probe is counted in comparisons. What does this print?",
        diagram="""
comparisons
 1010 | *                 *
      |   *             *
  200 |        *
      +---------------------
        10     100     1000   lists
""",
        topic="ivf", level=3),
    out("""
n, probes = 8_000_000, 8
for lists in (1000, 4000):
    scanned = probes * (n // lists)
    print(scanned, scanned / n)
""",
        ["64000 0.008\n16000 0.002", "64000 0.008\n64000 0.008", "64000 0.008\n256000 0.032", "8000 0.001\n2000 0.00025"], 0,
        "How long is one list, before and after?",
        "With four times as many lists, each list is a quarter as long, so the same 8 probes scan a quarter of the "
        "vectors. The search gets faster, but neighbours that used to be in a probed list are now skipped, and recall "
        "falls. Compare settings at equal recall, by raising the probes along with the lists.",
        question="An index of 8 million vectors is rebuilt with four times as many lists, and the number of probes stays "
                 "the same. The code prints how many vectors are scanned, and as what share. What does this print?",
        diagram="""
1000 lists: [########]            8 probes = 0.8% of the data
4000 lists: [##]                  8 probes = 0.2% of the data
""",
        topic="ivf", level=3),
    mcq("An IVF index was built a year ago on articles about cricket. Football articles have been added every day "
        "since, without a rebuild. Football queries are now slow and need many probes. What is going on?",
        ["New vectors crowd into a few old lists; fit the centroids again on current data",
         "New vectors were given no list at all; raise the probes until they are found",
         "Old vectors have drifted from their centroids; delete the oldest articles first",
         "Old centroids were moved by the new vectors; freeze them before adding more data"], 0,
        "Where do the centroids sit, and who decided that?",
        "Centroids are normally fixed when the index is built. All of them describe cricket, so football lands in the "
        "few that happen to be nearest, and those lists grow long and hold a poorly divided region. Refit when the data "
        "changes, and watch the list sizes.",
        topic="ivf", level=4),

    # -------------------------------------------------------------- graph-index
    mcq("In a graph index each vector has links to some of its near neighbours. A simple search stands at one vector "
        "and wants to get closer to the query. What does it do next?",
        ["Moves to the linked vector that is closest to the query",
         "Moves to the linked vector that has the most links itself",
         "Moves to the linked vector that is closest to where it is now",
         "Moves to a random vector, and keeps it if it is closer"], 0,
        "What is it trying to make smaller?",
        "Each move reduces the distance to the query. The distance to the current vector does not matter, and neither "
        "does the number of links. The walk ends when no link is closer.",
        analogy="Asking at each corner which street leads closest to the station.",
        topic="graph-index", level=1),
    tf("A walk through a graph index that always moves to a closer link, and stops when there is none, is certain to "
       "end at the vector nearest to the query.",
       False,
       "Can you be at the top of a small hill and not on the highest mountain?",
       "It can stop at a vector whose links are all farther away, even though a closer vector exists elsewhere in the "
       "graph. Keeping several candidates open at once makes this less likely.",
       topic="graph-index", level=1),
    out("""
pos = {"A": 0, "B": 4, "C": 7, "D": 9}
links = {"A": "B", "B": "AC", "C": "BD", "D": "C"}
q, cur, path = 7.2, "A", "A"
while True:
    best = min(links[cur], key=lambda n: abs(pos[n] - q))
    if abs(pos[best] - q) >= abs(pos[cur] - q):
        break
    cur = best
    path += cur
print(path)
""",
        ["ABC", "ABCD", "AC", "ABCB"], 0,
        "The walk moves only when the best link is closer to 7.2 than the current node.",
        "From A (0) it goes to B (4) and then to C (7), at a distance of 0.2. C's best link is D (9), at a distance of "
        "1.8, so the walk stops. A cannot jump to C, because there is no such link.",
        question="Nodes lie on a line, and a greedy walk starts at A. What does this print?",
        topic="graph-index", level=2),
    mcq("Layered graph indexes keep all vectors in the bottom layer and fewer and fewer in the layers above. What are "
        "the upper layers for?",
        ["They cover long distances in a few steps before the fine search",
         "They hold the vectors that users ask for most often in a cache",
         "They hold the newest vectors until the bottom layer is rebuilt",
         "They store shorter vectors so that the comparisons are cheaper"], 0,
        "What is different about neighbours when only a few vectors are present?",
        "With few vectors, links between neighbours are long, so the search crosses the space in a few hops. It then "
        "drops a layer and refines. The vectors in the upper layers are picked at random, not by popularity or age.",
        diagram="""
top      o-----------------------o
middle   o-------o-------o-------o
bottom   o-o-o-o-o-o-o-o-o-o-o-o-o
        start            >>    query
""",
        analogy="Take the motorway to the right city, then main roads, then side streets.",
        topic="graph-index", level=2),
    mcq("A graph search keeps its 40 best candidates while it walks, and at the end returns the top k from that list. "
        "This program uses the list size exactly as it is set. A user asks for k = 100. What follows?",
        ["At most 40 results come back, so the list must hold 100 or more",
         "All 100 results come back, but the last 60 are in random order",
         "All 100 results come back, but the search takes 2.5 times as long",
         "At most 40 results come back, so the graph needs 100 links a node"], 0,
        "Where are the results taken from?",
        "The results are the best part of the candidate list, so it cannot give more than it holds. Some libraries "
        "raise the list size to k by themselves, others return fewer results or an error. For good "
        "recall it should be clearly longer than k.",
        topic="graph-index", level=2),
    fill("A graph index stores 32 links per vector, and each link is a 4-byte number. For 1,000,000 vectors the links "
         "alone take ____ MB. (Whole number; 1 MB = 1,000,000 bytes.)",
         "128",
         "First the bytes per vector, then times a million.",
         "32 x 4 = 128 bytes per vector, so 128 MB per million. A vector of 768 four-byte numbers takes 3,072 bytes, so "
         "here the links add little. With short or compressed vectors, the links can be the larger part.",
         topic="graph-index", level=2),
    out("""
pos = {"S": 4, "X": 7, "T": 5.1}
links = {"S": "X", "X": "ST", "T": "X"}
def search(q, size):              # size of candidate list
    seen, best, done = {"S"}, ["S"], set()
    while todo := [n for n in best if n not in done]:
        done.add(todo[0])
        seen |= set(links[todo[0]])
        best = sorted(seen, key=lambda n: abs(pos[n] - q))[:size]
    return best[0]
print(search(5, 1), search(5, 2))
""",
        ["S T", "S S", "T T", "X T"], 0,
        "From S the only link is X. Is X closer to 5 than S is?",
        "S is at distance 1 and X at distance 2, so a list of one drops X and stops at S. A list of two keeps X, "
        "follows its links and finds T at distance 0.1. The longer list pays for a step that looks worse.",
        question="Nodes lie on a line and the search starts at S. It follows the links of its best unvisited candidate "
                 "and keeps only the `size` best nodes seen so far. What does this print?",
        diagram="""
position:  4      5.1       7
           S       T        X
links:     S -------------- X
                   T ------ X
query at 5: S -> X looks worse, but X leads to T
""",
        topic="graph-index", level=3),
    mcq("All vectors are recomputed and indexed again every hour. The machine has little memory beyond the vectors "
        "themselves. Queries are few, so scanning somewhat more per query is fine. Which index fits best?",
        ["Inverted lists: they build quickly and add little memory",
         "A graph index: it builds quickly and adds little memory",
         "A graph index: its links make up for the short build time",
         "Inverted lists: they need no training on the vectors first"], 0,
        "Which one has to search for good links for every vector it inserts?",
        "Building a graph runs a search per inserted vector and stores all the links. Inverted lists need one "
        "clustering, often on a sample, and one assignment per vector. Graphs usually earn their cost with many "
        "queries that need high recall at low latency.",
        topic="graph-index", level=3),
    mcq("A graph index stays at a recall of 0.88 against exact search. Raising the candidate list from 100 to 1,000 "
        "makes queries much slower, but recall hardly moves. The index stores full vectors, uses no filter, and measures "
        "distance exactly as the exact search does. What is the most likely cause, and the fix?",
        ["Some vectors can barely be reached through links; rebuild with more links per node",
         "The candidate list is still far too short; raise it to the size of the collection",
         "The upper layers hold too many vectors; remove them and start from the bottom layer",
         "The queries are too close to the vectors; add a little noise to them before searching"], 0,
        "What can a longer walk not do if there is no road?",
        "Compressed vectors, a filter or a different distance could also hold recall down, but they are ruled out here. "
        "Search effort explores only the graph that exists: a vector with hardly any links leading to it stays hidden. "
        "Link count and build effort decide the quality of the graph; the candidate list decides how well it is used.",
        topic="graph-index", level=4),
    mcq("An index no longer fits in memory, so its links and vectors are moved to an SSD. Each inverted list is stored "
        "as one unbroken block; graph nodes lie scattered. With the same number of distance computations, the graph "
        "search is now much slower. Why?",
        ["Each hop is a small random read that must wait for the one before it",
         "Each hop reads the whole graph, as links are kept in a single block",
         "Each hop needs the exact distance, which an SSD cannot give in time",
         "Each hop writes the visited nodes back, which wears the drive down"], 0,
        "Compare the pattern of reads, not their number.",
        "The next node is known only after the current one has been read, so the reads form a chain of waits. Here a "
        "list is one long read, and all the chosen lists are known at once, so they can be read in parallel. "
        "Disk-based graph designs therefore keep compressed vectors in memory and store a node together with its links to "
        "cut the number of reads.",
        topic="graph-index", level=4),

    # ----------------------------------------------------------------------- pq
    mcq("Product quantisation (PQ) cuts each vector into pieces. For each piece it has a codebook, a small numbered "
        "table of typical pieces. What does the index store for one vector?",
        ["For each piece, the number of the closest entry in its codebook",
         "For each piece, the average of all the values inside that piece",
         "For each piece, the full values of the closest codebook entry",
         "For each piece, the sign of every value and nothing else at all"], 0,
        "What is the shortest note that lets you look the typical piece up again?",
        "A number such as 137 takes one byte, and the codebook turns it back into an approximate piece. The codebook "
        "values themselves are stored once for the whole index, not once per vector.",
        diagram="""
vector   [ 0.1 0.9 | 0.4 0.4 | 0.8 0.0 ]
             |         |         |
         codebook 1 codebook 2 codebook 3
             |         |         |
code         12       200        7        3 bytes
""",
        analogy="Describing a face by catalogue numbers: eyes 12, nose 200, mouth 7.",
        topic="pq", level=1),
    fill("Product quantisation cuts a vector of 128 numbers into pieces of 8 numbers and stores each piece as a 1-byte "
         "code. The code of one vector takes ____ bytes. (Whole number.)",
         "16",
         "The size of the code depends on how many pieces there are.",
         "128 / 8 = 16 pieces, at 1 byte each. The original 128 numbers of 4 bytes take 512 bytes, so the code is 32 "
         "times smaller. Shorter pieces would mean more of them: a longer code, but a more exact one.",
         topic="pq", level=1),
    out("""
import numpy as np
books = [np.array([[0, 0], [4, 4], [9, 0]]),   # piece 0
         np.array([[1, 0], [0, 5], [5, 5]])]   # piece 1
x = np.array([8, 1, 1, 4])
pieces = x.reshape(2, 2)
print([int(((b - p) ** 2).sum(axis=1).argmin())
       for b, p in zip(books, pieces)])
""",
        ["[2, 1]", "[1, 2]", "[2, 2]", "[3, 2]"], 0,
        "The pieces are (8, 1) and (1, 4). Which row of its own codebook is each one nearest to?",
        "(8, 1) is closest to (9, 0), row 2 of the first codebook. (1, 4) is closest to (0, 5), row 1 of the second. "
        "Rows are counted from 0. From the code, the index would rebuild the vector as (9, 0, 0, 5).",
        topic="pq", level=2),
    tf("Two different vectors can be stored as the same product quantisation code, and the index cannot tell them apart "
       "from their codes.",
       True,
       "How many vectors are there, and how many codes?",
       "All vectors whose pieces are closest to the same codebook entries share a code and get the same estimated "
       "distance. Rescoring the best candidates with their full vectors puts them back in the right order.",
       analogy="Prices rounded to the nearest thousand: 1,980 and 2,040 rupees both become 2,000.",
       topic="pq", level=2),
    out("""
# T[i][c]: squared distance from query piece i
#          to entry c of codebook i
T = [[0, 1, 4],
     [9, 1, 0],
     [2, 5, 3]]
codes = [1, 2, 0]          # one stored vector
print(sum(T[i][c] for i, c in enumerate(codes)))
""",
        ["3", "18", "4", "2"], 0,
        "Take one value from each row; the code says which column.",
        "T[0][1] + T[1][2] + T[2][0] = 1 + 0 + 2 = 3. The table is computed once per query. After that, each stored "
        "vector costs only a few look-ups and additions, which is why PQ is fast as well as small.",
        question="A search with product quantisation adds up squared distances from a small table. What does this "
                 "print?",
        topic="pq", level=3),
    out("""
entries, pieces = 256, 2        # per codebook, per vector
print(entries * pieces)         # rows that are stored
print(entries ** pieces)        # different codes possible
""",
        ["512\n65536", "512\n512", "65536\n512", "512\n131072"], 0,
        "Any entry of the first codebook can be combined with any entry of the second.",
        "Only 512 short rows are stored, yet they combine into 65,536 different vectors. This is the 'product' in the "
        "name. A single codebook with the same detail would need 65,536 full rows, and with 8 pieces the gap becomes "
        "astronomical.",
        analogy="Ten shirts and ten trousers give a hundred outfits from twenty items.",
        topic="pq", level=3),
    tf("An IVF index keeps only product quantisation codes of its vectors. If a query probes every list, the ranking is "
       "the same as that of exact search on the original vectors.",
       False,
       "Two separate things are approximate here. Which one do more probes repair?",
       "All vectors are now looked at, but each distance is still an estimate from a rounded copy. Recall levels off "
       "below 1. Longer codes or rescoring with the full vectors is needed to go further.",
       topic="pq", level=3),
    mcq("Nearly all the variation in a set of 128-number vectors lies in the first 16 numbers, which vary independently. "
        "PQ cuts each vector into 8 consecutive pieces of 16, with 256 entries per codebook, and recall is poor. What "
        "helps without longer codes?",
        ["Reorder all vectors in the same way, so each piece gets two of the strong numbers",
         "Scale all vectors to unit length, so each piece counts equally in the distance",
         "Sort the numbers inside each vector, so that similar values share a piece",
         "Train on more vectors, so that the first codebook can use more of its entries"], 0,
        "How are the 64 bits of a code shared out, and where is the information?",
        "Every piece gets 8 bits, so 7 of the 8 bytes describe numbers that hardly vary. With two strong numbers per "
        "piece, all 8 bytes do useful work. One fixed order for all vectors and queries keeps every distance; sorting "
        "each vector by itself destroys them. When the variation is not lined up with single positions, a learned "
        "rotation does the same job.",
        diagram="""
S = strong number, . = hardly varies
before:  [SSSSSSSSSSSSSSSS] [................] ... x 8
after:   [SS..............] [SS..............] ... x 8
""",
        topic="pq", level=4),
    out("""
centroids, vectors = [0, 100], [1, 99, 102]
def errors(values, book):       # distance to nearest entry
    return [min(abs(v - b) for b in book) for v in values]
print(errors(vectors, [0, 35, 70, 105]))
rest = [v - min(centroids, key=lambda c: abs(v - c))
        for v in vectors]
print(errors(rest, [-1, 0, 1, 2]))
""",
        ["[1, 6, 3]\n[0, 0, 0]", "[1, 6, 3]\n[1, 6, 3]", "[1, 1, 2]\n[0, 0, 0]", "[1, 6, 3]\n[1, 1, 2]"], 0,
        "`rest` holds what is left of each vector after its nearest centroid is subtracted.",
        "The leftovers are 1, -1 and 2: small and alike, so four entries describe them well. The raw values are spread "
        "from 1 to 102, and four entries leave large errors. This is why an IVF index with PQ commonly codes the "
        "difference to the centroid, not the vector itself.",
        question="Both codebooks have four entries. The first codes the vectors, the second codes what remains after "
                 "subtracting the nearest centroid. What does this print?",
        topic="pq", level=4),

    # ------------------------------------------------------------------ filters
    mcq("A shopper types 'comfortable red running shoes, size 8, under 2,000 rupees'. Which split between the vector "
        "and the filter on stored fields makes most sense?",
        ["Vector for the style and comfort; filter for the size and price",
         "Vector for the size and price; filter for the style and comfort",
         "Vector for the whole sentence; filter for nothing in this query",
         "Vector for nothing in this query; filter for each separate word"], 0,
        "Which parts are strictly true or false for a given shoe?",
        "Size 8 and a price limit are hard conditions on stored fields. Vectors handle numbers poorly: a shoe for 2,400 "
        "looks very similar to one for 1,900. 'Comfortable' has no exact field, so it belongs to the similarity search.",
        topic="filters", level=1),
    fill("A vector search returns 300 candidates, and then everything that is not in stock is removed. 3% of all "
         "products are in stock, and stock has nothing to do with the query. On average, ____ candidates survive. "
         "(Whole number.)",
         "9",
         "Take the share that matches, out of what was fetched.",
         "300 x 0.03 = 9. If the page needs 20 products, more than half of it stays empty, even though the shop may "
         "have thousands of matching ones.",
         diagram="""
300 fetched  ->  [ in stock? ]  ->  about 9 left
                      |
                 about 291 removed
""",
         topic="filters", level=1),
    out("""
need = 10                        # results on the page
for share in (0.5, 0.1, 0.01):   # share that passes
    print(round(need / share))
""",
        ["20\n100\n1000", "5\n1\n0", "20\n100\n100", "15\n11\n10"], 0,
        "If half of the candidates pass, how many must be fetched to be left with 10?",
        "Fetching must grow as 1 / share. At 50% it is a small extra; at 1% the search has to return 1,000 candidates "
        "to keep 10, and it gets slow. These are averages, so a safety margin is needed on top.",
        question="Results are filtered after the search. How many candidates have to be fetched, on average? What does "
                 "this print?",
        topic="filters", level=2),
    out("""
# 1 = passes the filter; ordered by similarity
ok = [0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0]
k = 2
while sum(ok[:k]) < 3:
    k *= 2
print(k)
""",
        ["16", "8", "9", "12"], 0,
        "Count the ones in the first 2, 4, 8 and 16 positions.",
        "There are 0, 1 and 2 matches in the first 2, 4 and 8. The third match is at position 9, and the next size tried "
        "is 16. Widening the search until enough pass handles queries with few matches, but such queries take "
        "longer.",
        question="Three results are needed, and the search is widened until enough pass. What does this print?",
        topic="filters", level=2),
    out("""
# 1 = passes the filter; ordered by similarity
ok = [0, 0, 0, 0, 1, 1, 1, 1]
print(sum(ok) / len(ok))
print([sum(ok[:k]) for k in (2, 4, 6)])
""",
        ["0.5\n[0, 0, 2]", "0.5\n[1, 2, 3]", "0.5\n[2, 2, 4]", "4.0\n[0, 0, 2]"], 0,
        "Do not multiply k by the share; count.",
        "Half of all documents pass, but none of the four most similar ones does. This happens when filter and query "
        "disagree, such as 'heavy winter coat' in a shop filtered to a hot region. The rule 'k x share' assumes "
        "that they are independent.",
        question="Eight documents are listed from most to least similar to a query. What does this print?",
        topic="filters", level=3),
    mcq("An index holds 10 million documents. A filter on customer and month leaves about 800 of them. What is the "
        "simplest plan that gives fast and exact results?",
        ["Fetch the 800 by the filter, then score every one of them",
         "Fetch 800 by the vector index, then apply the filter to them",
         "Raise the search effort until the index returns 10 matches",
         "Build a new vector index for every customer and every month"], 0,
        "How long does it take to score 800 vectors?",
        "Scoring 800 vectors is far below a millisecond of arithmetic, and it misses nothing. The vector index would "
        "have to dig through millions, since only 1 document in 12,500 matches. Good systems estimate how many match "
        "and choose the plan from that.",
        topic="filters", level=3),
    mcq("To apply a filter inside a graph index, a developer makes the walk ignore every node that does not match. With "
        "a filter that 3% of the nodes pass, recall collapses. Why, and what is a better rule?",
        ["The matching nodes lose the paths between them; walk through all, return only matches",
         "The matching nodes are visited too often; stop the walk as soon as the first is found",
         "The matching nodes have the wrong distances; recompute them for the filtered part only",
         "The matching nodes sit in the upper layers; search only the bottom layer when filtering"], 0,
        "What did the ignored nodes do for the walk, besides being possible results?",
        "Non-matching nodes are also the roads. With 97% of them gone, the graph falls into pieces and the walk gets "
        "stuck. Using them as stepping stones keeps the graph connected; other designs add links for common filters. For "
        "very small matching sets, scoring all matches is better still.",
        diagram="""
M = match, x = no match
 full graph:   M --- x --- x --- M --- x --- M
 x removed:    M                 M           M
               (no path left between matches)
""",
        analogy="Closing every station where you do not want to get off also cuts the line.",
        topic="filters", level=4),
    mcq("The 'in stock' flag of products changes thousands of times a minute. The copy in the vector index lags by a few "
        "minutes, and shoppers see sold-out items. Which design handles this best?",
        ["Filter on the copy, fetch some extra, and check live stock just before display",
         "Remove the filter, and let shoppers find out about the stock at the checkout",
         "Encode the flag into each vector, and encode the product again on every change",
         "Rebuild the vector index on each change, so that the copy is never out of date"], 0,
        "Use each system for what it is good at: one is fast, one is current.",
        "The copy is right most of the time and keeps the search efficient. The live check on a few dozen items is cheap "
        "and catches the rest, and the extra candidates fill the gaps. Encoding a changing fact into a vector is slow and "
        "cannot enforce a condition.",
        topic="filters", level=4),

    # ------------------------------------------------------------------- fusion
    fill("Keyword search returns 50 documents and dense search returns 50 documents. 20 documents appear in both "
         "results. The merged list has ____ different documents. (Whole number.)",
         "80",
         "Documents that are in both results should be counted once.",
         "50 + 50 - 20 = 80. The smaller the overlap, the more each search contributes that the other missed, which is "
         "the reason for merging them.",
         diagram="""
keyword only | both | dense only
     30      |  20  |     30        = 80
""",
         topic="fusion", level=1),
    mcq("Reciprocal rank fusion merges two result lists by looking only at positions (first, second, third, ...). Why "
        "does it use positions and not the scores themselves?",
        ["Positions mean the same in both lists, and scores do not",
         "Positions are more precise than the scores behind them",
         "Positions can be computed without running both searches",
         "Positions show how much better one result is than another"], 0,
        "One search gives scores such as 23.7, the other such as 0.81.",
        "A keyword score of 23.7 and a cosine of 0.81 cannot be compared, but 'first place' is first place in both. The "
        "price is that the size of the gap between two results is thrown away.",
        analogy="Combining judges who mark out of 10 and out of 100 by using their placings.",
        topic="fusion", level=1),
    fill("Reciprocal rank fusion gives a document the sum of 1 / (k + rank) over the lists that contain it. With k = 3, "
         "a document is 2nd in the keyword list and 1st in the dense list. Its score is ____. (A decimal with two "
         "places.)",
         "0.45",
         "Work out one fraction per list, then add.",
         "1 / (3 + 2) + 1 / (3 + 1) = 0.20 + 0.25 = 0.45. In practice k is larger, often 60, which makes the steps "
         "between neighbouring ranks much smaller.",
         topic="fusion", level=2),
    out("""
lex = {"a": 20, "b": 10, "c": 0}
den = {"a": 0.5, "b": 0.9, "c": 0.7}
def norm(s):
    lo, hi = min(s.values()), max(s.values())
    return {d: (x - lo) / (hi - lo) for d, x in s.items()}
L, D = norm(lex), norm(den)
print([round(0.5 * L[d] + 0.5 * D[d], 2) for d in "abc"])
""",
        ["[0.5, 0.75, 0.25]", "[10.25, 5.45, 0.35]", "[0.75, 0.95, 0.35]", "[0.5, 0.75, 0.5]"], 0,
        "After scaling, the lowest score of each search becomes 0 and the highest becomes 1.",
        "Scaled keyword scores are 1, 0.5, 0 and scaled dense scores are 0, 1, 0.5. The averages are 0.5, 0.75, 0.25, so "
        "b wins. Without scaling the averages would be 10.25, 5.45, 0.35, and the dense search would have no say.",
        topic="fusion", level=2),
    tf("Reciprocal rank fusion can be used only after its constant has been trained on a set of labelled queries.",
       False,
       "What does the formula need, apart from the lists?",
       "It needs only the ranks and a constant that can be picked in advance; 60 is a common starting value. That makes "
       "it a reasonable first choice when there are no labels. With labels, tuned weights may do better.",
       topic="fusion", level=2),
    tf("With reciprocal rank fusion and k = 60, a document ranked 40th in both of two lists gets a higher score than one "
       "that is ranked 1st in one list and missing from the other.",
       True,
       "Write down the two sums: one has two terms, the other has one.",
       "Twice 1/100 is 0.020, and 1/61 is about 0.016. A large k rewards agreement between the searches more than a "
       "single top place. If one list is right about codes and names, its lone first place can get buried.",
       topic="fusion", level=3),
    out("""
ranks = {"X": (1, 10), "Y": (4, 4)}
for k in (0, 60):
    score = {d: sum(1 / (k + r) for r in rs)
             for d, rs in ranks.items()}
    print(k, max(score, key=score.get))
""",
        ["0 X\n60 Y", "0 Y\n60 X", "0 X\n60 X", "0 Y\n60 Y"], 0,
        "With k = 0, X gets 1 + 0.1 and Y gets 0.25 + 0.25.",
        "With k = 0 a first place is worth 1 and dominates. With k = 60 the values are nearly a straight line over these "
        "ranks, so the average rank decides: 4 for Y against 5.5 for X. The constant sets how much a top place counts "
        "against steady agreement.",
        question="X is 1st and 10th in two lists, Y is 4th in both. Which document wins the rank fusion? What does this "
                 "print?",
        diagram="""
1/(k + rank), scaled so that rank 1 is 1.00
rank      1     4     10
k = 0    1.00  0.25  0.10    steep
k = 60   1.00  0.95  0.87    almost flat
""",
        topic="fusion", level=3),
    mcq("Scores are scaled per query with min-max, so the best keyword result always gets 1.0. For one query, no "
        "document fits the words well and the best raw score is very low. What goes wrong in a weighted sum?",
        ["A poor keyword match enters the sum as if it were a perfect one",
         "The keyword scores all become zero and drop out of the final sum",
         "The dense scores are pushed above 1.0 to make up the difference",
         "The keyword list becomes longer and adds documents by accident"], 0,
        "What does 1.0 say about the match, and what does it not say?",
        "Min-max keeps only the relative position within this query's list, so 'best of a bad lot' looks the same as 'a "
        "perfect hit'. Scaling with limits fixed over many queries, or a model that sees the raw scores, keeps that "
        "information.",
        topic="fusion", level=3),
    mcq("Each search returns its top 100, and the scores are scaled and added. A document that is first in the keyword "
        "list was 101st in dense search, so it counts as 0 on the dense side and drops down. What is the best repair?",
        ["Compute its true dense score from its stored vector before adding",
         "Give it the highest dense score, as it is first in the other list",
         "Remove from both lists all documents that only one search returned",
         "Use its keyword score for both sides, so that no value is missing"], 0,
        "Is the dense score of that document really unknown?",
        "Missing from the top 100 means 'not returned', not 'score zero'. Its vector is in the index and one dot product "
        "gives the real value. The same works the other way round for keyword scores, or fetch longer lists.",
        topic="fusion", level=4),
    mcq("Reciprocal rank fusion merges one keyword list with the lists of two dense models that were trained on nearly "
        "the same data. Searches for names and codes get worse than with one dense model. Why?",
        ["The two alike lists vote together and outweigh the keyword list",
         "The two alike lists cancel out and leave only the keyword list",
         "The sum of three terms goes above 1, which breaks the ranking",
         "The formula is defined for two lists and ignores the third one"], 0,
        "Count how many votes each point of view has.",
        "Fusion gains from searches that make different mistakes. Two near-copies add little new and double the weight "
        "of one opinion. Give the lists weights, drop one copy, or replace it with a search that errs in another way.",
        analogy="A jury of three in which two members always copy each other.",
        topic="fusion", level=4),

    # ------------------------------------------------------------------ cascade
    mcq("A careful model needs 5 ms to score one document for a query, and it scores documents one after the other. How "
        "long would one search take if it scored all 1,000,000 documents of a collection?",
        ["about 83 minutes", "about 83 seconds", "about 14 hours", "about 5 seconds"], 0,
        "Turn the milliseconds into seconds first, then into something larger.",
        "1,000,000 x 5 ms = 5,000 seconds, or about 83 minutes for a single search. If a cheap first stage picks 100 "
        "candidates, the same model needs only half a second. That is the idea of a cascade; scoring in batches brings "
        "the time down further.",
        topic="cascade", level=1),
    mcq("A plain dual encoder stores one vector per document. What does a late-interaction model store for each "
        "document?",
        ["One vector for each token (word piece) in it",
         "One vector for each query it has answered",
         "One score for each word in the vocabulary",
         "One longer vector made from two encoders"], 0,
        "It wants to compare single words of the query with single words of the document.",
        "Keeping a vector per token preserves detail that one summary vector loses. At search time each query token looks "
        "for its best match among them. The price is much more storage.",
        diagram="""
dual encoder:      document -> [ v ]
late interaction:  document -> [v1][v2][v3]...[vn]
""",
        topic="cascade", level=1),
    out("""
fast = {"a": 0.9, "b": 0.8, "c": 0.7, "d": 0.6}   # stage 1
slow = {"a": 0.2, "b": 0.5, "c": 0.9, "d": 1.0}   # stage 2
kept = sorted(fast, key=fast.get, reverse=True)[:3]
print(sorted(kept, key=slow.get, reverse=True))
""",
        ["['c', 'b', 'a']", "['d', 'c', 'b']", "['a', 'b', 'c']", "['d', 'c', 'b', 'a']"], 0,
        "Which documents does the second stage get to see?",
        "Stage one keeps a, b, c, and stage two reorders them. Document d is the best in the eyes of the careful model, "
        "but it was dropped before that model could read it. Keeping four candidates would have put it first.",
        diagram="""
all documents --fast model--> a b c --slow model--> c b a
                              d dropped here
""",
        topic="cascade", level=2),
    fill("A search has 140 ms in total. The first stage takes 20 ms. The reranker scores candidates in batches of 10, "
         "one batch after another, at 8 ms per batch. It can rerank at most ____ candidates. (Whole number.)",
         "150",
         "First the time that is left, then the number of batches.",
         "140 - 20 = 120 ms are left. 120 / 8 = 15 batches of 10 candidates make 150. In a real system, leave room for "
         "slow moments too: the budget usually applies to the slowest few per cent of queries.",
         topic="cascade", level=2),
    tf("Results 1 to 50 were scored again by a cross-encoder, and results 51 to 100 keep their first-stage scores. It is "
       "safe to sort all 100 by whatever score each one now has.",
       False,
       "Do the two models use the same scale?",
       "The two models produce unrelated numbers, so a first-stage 0.7 may jump over a reranked 0.4 for no reason. Keep "
       "the reranked block on top in its new order and append the rest in the old order.",
       topic="cascade", level=2),
    out("""
import numpy as np
Q = np.array([[1, 0], [0, 1]])            # 2 query tokens
A = np.array([[1, 0], [0, 1]])            # doc A, 2 tokens
B = np.array([[0.6, 0.6], [0.6, 0.6]])    # doc B, 2 tokens
def tokens(D): return (Q @ D.T).max(axis=1).sum()
def pooled(D): return Q.mean(axis=0) @ D.mean(axis=0)
for f in (tokens, pooled):
    print("A" if f(A) > f(B) else "B")
""",
        ["A\nB", "B\nA", "A\nA", "B\nB"], 0,
        "Work out both sums by hand: best match per query token, and then the dot product of the averages.",
        "By tokens, A has a perfect match for each query token (1 + 1 = 2) and B has 0.6 + 0.6 = 1.2. Averaged, A becomes "
        "(0.5, 0.5) and scores 0.5, while B scores 0.6. Averaging blurred A's two sharp matches.",
        question="Two documents are scored first by best match per query token, and then with one averaged vector per "
                 "text. What does this print?",
        topic="cascade", level=3),
    out("""
docs = 1_000_000
one = docs * 768 * 4           # one vector, 4 bytes a number
many = docs * 150 * 128 * 2    # 150 token vectors, 2 bytes
print(round(one / 1e9, 1), "GB")
print(round(many / 1e9, 1), "GB")
""",
        ["3.1 GB\n38.4 GB", "3.1 GB\n0.3 GB", "3.1 GB\n460.8 GB", "0.8 GB\n19.2 GB"], 0,
        "Work out the bytes for one document first, in each of the two cases.",
        "Even with shorter vectors and 2-byte numbers, a vector per token needs over 12 times the space. That is why "
        "late-interaction indexes compress strongly, or use token vectors only to rerank a short list.",
        question="Storage for one vector per document, against one vector per token. What does this print?",
        topic="cascade", level=3),
    mcq("A reranker was trained on correct documents against random ones and separates them almost perfectly. In the live "
        "search it hardly improves the order. What should change in its training data?",
        ["Take the wrong documents from the first stage's own top results",
         "Take a larger number of random documents for each of the queries",
         "Take only queries for which the first stage was already correct",
         "Take the correct documents from the first stage's lowest results"], 0,
        "What kind of wrong documents does it meet in the live search?",
        "After the first stage there are no random documents left: every candidate looks relevant. The reranker has "
        "to learn that harder distinction, so its negatives should come from the lists it will reorder, with unlabelled "
        "correct ones filtered out.",
        topic="cascade", level=3),
    mcq("Reranking the top 100 improves a search. Reranking the top 2,000 of the same first stage gives a worse top 10, "
        "though more correct documents are among the candidates. The final order uses only the reranker's scores, and every "
        "result shown has been judged by hand. What is the most likely reason?",
        ["More candidates means more wrong ones that the reranker overrates by mistake",
         "More candidates means the first stage has less time to find the correct ones",
         "More candidates means the reranker's scores are divided among more documents",
         "More candidates means the correct ones lose the rank they had in the first stage"], 0,
        "Even a small error rate matters if there are enough chances to make the error.",
        "The reranker rarely scores a bad document very high, but with 2,000 tries a few get through, and it takes only "
        "ten to fill the page. It was also trained on lists that look like the top of the ranking, not on deep, odd ones. "
        "Treat the depth as a setting to be tuned, or mix in the first-stage score.",
        topic="cascade", level=4),
    mcq("A late-interaction model is to search 10 million documents directly, not just rerank. Scoring all token vectors "
        "of all documents is too slow. How is a short list usually found?",
        ["Look up near document tokens for each query token; score only their documents",
         "Look up near documents by title words; score only those with the most tokens",
         "Look up the longest documents first; stop when each query token has a match",
         "Look up one random token per document; score those that are near the query"], 0,
        "Nearest-neighbour search also works on token vectors.",
        "All document tokens go into one approximate index that remembers which document each belongs to. Each query token "
        "fetches its nearest tokens, the documents behind them become the candidates, and only these get the full "
        "best-match sum. A document with no token near any query token could not score well anyway.",
        topic="cascade", level=4),
]
