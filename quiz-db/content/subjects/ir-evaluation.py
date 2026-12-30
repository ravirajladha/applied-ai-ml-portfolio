from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ir-evaluation"

TOPICS = [
    ("relevance", "Relevance and the information need"),
    ("precision-recall-k", "Precision and recall at k"),
    ("average-precision", "Average precision and MAP"),
    ("reciprocal-rank", "Reciprocal rank and MRR"),
    ("ndcg", "Graded relevance, DCG and NDCG"),
    ("test-collections", "Test collections, judgements and pooling"),
    ("judge-agreement", "Agreement between judges"),
    ("click-data", "Click data and its biases"),
    ("online-tests", "Interleaving and online tests"),
    ("significance-choice", "Significance across queries and choosing a metric"),
]

LESSONS = {
    "relevance": lesson(
        "Before you can score a search engine you must decide what a good result is. That depends on what the "
        "person wanted, which is more than the few words they typed.",
        ["The information need is what the person wants to know or do. The query is the short text they type to "
         "express it.",
         "A document is relevant if it helps with the need. Containing the query words is neither required nor "
         "enough.",
         "The same query can come from different needs, so people who judge results are given a written "
         "description of the need, not only the query.",
         "Judges usually rate each document on its own, so a copy of a good page is also marked relevant even "
         "though it adds nothing for the reader."],
        example="""
query: mercury level
need:  how much mercury is safe in the fish I eat?

page                              has words?  relevant?
"Safe fish for pregnant women"    no          yes
"Mercury, the closest planet"     half        no
"Mercury level in thermometers"   yes         no
""",
        lang="text",
        trap="Marking a page relevant because the words match. The third page has both query words and is "
             "useless for this need."),
    "precision-recall-k": lesson(
        "People look at the first few results, not at everything. Precision and recall at k score only the "
        "top k results, where k is a cut-off you choose, such as 10.",
        ["Precision at k (P@k) is the share of the top k results that are relevant: hits in the top k, divided "
         "by k.",
         "Recall at k is the share of all relevant documents that made it into the top k: hits in the top k, "
         "divided by the number of relevant documents.",
         "Neither looks at the order inside the top k. A hit at rank 1 counts the same as a hit at rank k.",
         "With a larger k, recall can only stay or rise, while precision can move either way.",
         "If a query has fewer relevant documents than k, P@k cannot reach 1. If the engine returns fewer than "
         "k results, the usual rule still divides by k."],
        example="""
flags = [1, 0, 0, 1, 0, 0, 1, 0]  # 1 = relevant, by rank
total_relevant = 5                # in the whole collection
for k in (2, 4, 8):
    hits = sum(flags[:k])
    print(k, hits / k, hits / total_relevant)
# 2 0.5 0.2
# 4 0.5 0.4
# 8 0.375 0.6
""",
        trap="Dividing by the number of results returned. An engine that returns one good page and stops would "
             "then score 1.0, however much it missed."),
    "average-precision": lesson(
        "Precision at k ignores order. Average precision (AP) repairs that: it rewards putting relevant "
        "documents early and finding all of them, in one number per query.",
        ["Walk down the list. At each rank that holds a relevant document, write down the precision so far.",
         "AP is the sum of those precisions divided by the number of relevant documents in the collection. A "
         "relevant document that was never retrieved adds 0.",
         "Some tools divide by the relevant documents that were retrieved. That gives higher scores and hides "
         "what was missed, so always say which rule you use.",
         "MAP, mean average precision, is the plain mean of AP over the queries. Each query counts once, "
         "including those with AP 0."],
        example="""
flags = [0, 1, 0, 0, 1]     # relevant at ranks 2 and 5
total_relevant = 3          # one was never found
hits, precisions = 0, []
for rank, rel in enumerate(flags, start=1):
    if rel:
        hits += 1
        precisions.append(hits / rank)
print(precisions)                    # [0.5, 0.4]
ap = sum(precisions) / total_relevant
print(round(ap, 2))                  # 0.3
""",
        trap="Averaging the precision at every rank. Only the ranks that hold a relevant document count."),
    "reciprocal-rank": lesson(
        "Often there is one right answer: a login page, a train's timetable, a fact. Then only one thing "
        "matters: how far down the user must look to find it.",
        ["The reciprocal rank of a query is 1 / (rank of the first relevant result). It is 0 if no relevant "
         "result is returned.",
         "Everything after the first relevant result is ignored, good or bad.",
         "MRR, the mean reciprocal rank, is the mean over all queries, including those that score 0.",
         "The score falls fast near the top and slowly further down: from rank 1 to 2 costs 0.5, from rank 10 "
         "to 11 costs less than 0.01.",
         "MRR@10 uses a cut-off: a first relevant result below rank 10 counts as 0."],
        example="""
first_relevant = [1, 5, None, 2]   # rank per query
rr = [1 / r if r else 0.0 for r in first_relevant]
print(rr)                          # [1.0, 0.2, 0.0, 0.5]
print(round(sum(rr) / len(rr), 3)) # 0.425
""",
        trap="Turning MRR back into a rank. A mean of 0.425 does not say that the answer is usually near rank 2 "
             "or 3: here the ranks were 1, 2, 5 and never."),
    "ndcg": lesson(
        "Results are not just right or wrong: one page is perfect, another is slightly useful. NDCG uses such "
        "grades and gives more credit to good pages near the top.",
        ["A grade says how relevant a document is, for example 0 (useless) to 3 (perfect). The gain is the "
         "credit for it: the grade itself, or 2^grade - 1.",
         "DCG adds up gain / log2(rank + 1). The divisor is 1 at rank 1, about 1.58 at rank 2, and 2 at rank 3, "
         "so later results count less.",
         "NDCG is DCG divided by the DCG of the ideal order: all judged documents for the query sorted from best "
         "to worst. It lies between 0 and 1.",
         "The gain 2^grade - 1 puts far more weight on top grades. The two versions give different numbers, so "
         "state which one you use."],
        example="""
import math
def dcg(grades):          # gain = grade
    return sum(g / math.log2(rank + 1)
               for rank, g in enumerate(grades, start=1))
ranked = [1, 3, 0]
ideal = [3, 1, 0]
print(round(dcg(ranked), 2))               # 2.89
print(round(dcg(ideal), 2))                # 3.63
print(round(dcg(ranked) / dcg(ideal), 2))  # 0.8
""",
        trap="Sorting only the returned documents to get the ideal. If the best page was never returned, it is "
             "missing from the ideal too, and a poor list can score 1.0."),
    "test-collections": lesson(
        "To compare search engines fairly you need the same documents, the same questions and an answer key. "
        "That package is a test collection, and its answer key always has gaps.",
        ["A test collection has three parts: a fixed set of documents, a set of information needs with their "
         "queries, and judgements that say which documents are relevant.",
         "Nobody can judge every document for every query. Pooling takes the top results of several systems, "
         "merges them, and judges only that union.",
         "A document outside the pool is unjudged, which means unknown. Common scoring tools count it as "
         "irrelevant.",
         "A system that did not help to build the pool can therefore score too low. Check what share of its top "
         "results has been judged.",
         "Once built, the collection can be used again to compare later systems at almost no cost."],
        example="""
top_a = ["d4", "d1", "d9"]
top_b = ["d1", "d6", "d4"]
pool = sorted(set(top_a) | set(top_b))
print(pool)                       # ['d1', 'd4', 'd6', 'd9']
new_system = ["d1", "d8", "d6"]
print([d in pool for d in new_system])
# [True, False, True]
""",
        trap="Reading a low score for a new system as proof that it is worse. It may be returning good documents "
             "that nobody has judged."),
    "judge-agreement": lesson(
        "Relevance labels come from people, and people differ. Before you trust the labels, measure how often "
        "two judges agree and how much of that is luck.",
        ["Raw agreement is the share of documents that two judges label the same way.",
         "Two judges who guess also agree sometimes. Chance agreement is the rate you would expect from how "
         "often each one uses each label.",
         "Cohen's kappa = (observed - chance) / (1 - chance). It is 1 for perfect agreement and 0 for no better "
         "than chance.",
         "Some disagreement is normal even between careful judges. Clear guidelines with examples reduce it.",
         "Changing the judge can move the scores of all systems a lot. The order of the systems usually changes less, "
         "but two close systems may swap places."],
        example="""
observed = 0.85
# judge 1 says "relevant" for 20% of pages, judge 2 for 30%
both_yes = 0.2 * 0.3
both_no = 0.8 * 0.7
chance = both_yes + both_no
print(round(chance, 2))                              # 0.62
print(round((observed - chance) / (1 - chance), 2))  # 0.61
""",
        trap="Quoting raw agreement alone. If nearly every page is irrelevant, two judges who always say 'no' "
             "agree almost every time and have told you nothing."),
    "click-data": lesson(
        "Clicks are free, fresh and plentiful, unlike paid judgements. But a click says as much about the page "
        "layout as about relevance, so it has to be read with care.",
        ["Click-through rate (CTR) is clicks divided by impressions, where an impression is one time the result "
         "was shown.",
         "Position bias: users look at the top results most, so the same document gets more clicks at rank 1 "
         "than at rank 5.",
         "Presentation bias: a picture, a bold title or a good snippet attracts clicks whatever the page is "
         "worth.",
         "Dividing the CTR by the chance that users look at that rank gives a fairer estimate of how appealing "
         "the result is.",
         "No click is not always bad: the user may have read the answer on the results page itself."],
        example="""
ctr = {"doc A": 0.18, "doc B": 0.09}
looked_at = {"doc A": 0.9, "doc B": 0.3}  # rank 1, rank 4
for doc in ctr:
    print(doc, round(ctr[doc] / looked_at[doc], 2))
# doc A 0.2
# doc B 0.3
""",
        trap="Ranking documents by raw clicks. The current top result collects clicks because it is on top, "
             "which keeps it on top."),
    "online-tests": lesson(
        "Offline scores say what judges prefer. Online tests watch what real users do. Two are common in search: "
        "the A/B test and interleaving.",
        ["Offline evaluation scores saved queries against judgements. Online evaluation measures live users.",
         "An A/B test gives each group of users one ranker and compares the groups on a metric such as the share "
         "of successful searches.",
         "Interleaving merges the results of two rankers into one list. Each click is credited to the ranker "
         "that supplied the result.",
         "In team-draft interleaving the rankers take turns like team captains: a coin decides who picks first "
         "in each round, and each adds its best result not yet in the list.",
         "Interleaving needs less traffic to find the better ranking, but only an A/B test shows the effect on "
         "speed, sales or return visits."],
        example="""
ranker A: p q r s        ranker B: q t p u

round 1, coin says B first:  B adds q,  A adds p
round 2, coin says A first:  A adds r,  B adds t

user sees:  q(B)  p(A)  r(A)  t(B)
clicks on p and r  ->  A wins this search 2 to 0
""",
        lang="text",
        trap="Letting the same ranker go first every time. It would own rank 1, where most clicks fall, and win "
             "even against an identical copy of itself."),
    "significance-choice": lesson(
        "A new ranker scores a little higher on your test queries. Is it better, or lucky? And was that the right "
        "score to look at? These two questions decide what gets shipped.",
        ["Scores vary a lot from query to query, so a small gain in the mean over a few queries may be luck.",
         "Run both systems on the same queries and look at the difference per query. A paired test asks how "
         "easily such differences could arise by chance.",
         "A small p-value says that luck alone is an unlikely explanation. It does not say that the gain is big "
         "enough to matter.",
         "Choose the metric from the way people use the results: one right answer, a few good ones, or every "
         "relevant document."],
        example="""
old = [0.2, 0.9, 0.5, 0.4]      # one score per query
new = [0.3, 0.9, 0.7, 0.3]
diff = [round(n - o, 1)
        for n, o in zip(new, old)]
print(diff)               # [0.1, 0.0, 0.2, -0.1]
print(round(sum(diff) / len(diff), 2))    # 0.05
print(sum(d > 0 for d in diff))           # 2 (improved)
""",
        trap="Testing many variants and announcing the best one. With enough tries, one will look significant by "
             "luck. Confirm the winner on fresh queries."),
}

QUESTIONS = [
    # --- relevance
    mcq("Someone types `cheap flights goa` into a search box. What is the information need?",
        ["What the person wants to find out or get done",
         "The three words, once spelling has been fixed",
         "The list of pages that contain all three words",
         "The page that most people click for this query"], 0,
        "Think about the person before they started typing.",
        "The need is the goal in the person's head, say a low fare for a certain weekend. The query is only a short, incomplete hint of it, and results are judged against the need.",
        analogy="A support ticket titled 'login broken' is the query. What the customer is trying to do is the need.",
        topic="relevance", level=1),
    mcq("A search for `python bite treatment` returns a page about treating Python programming errors, titled 'When Python bites'. The person was bitten by a snake. How should a judge label the page?",
        ["Not relevant, as it does nothing for the need",
         "Relevant, as it matches two of the query words",
         "Relevant, as the search engine chose to return it",
         "Not relevant, as one query word is missing from it"], 0,
        "Ask whether the bitten person is any better off after reading it.",
        "Relevance is about the need, not the words. Matching words are a clue the engine uses to guess relevance; they are not relevance itself.",
        topic="relevance", level=1),
    tf("Two people can type exactly the same query and need different documents.",
       True,
       "Think of a one-word query such as `mercury`.",
       "One may want the planet and the other the metal. The query is the same, the needs differ, so the same page can be relevant for one and useless for the other.",
       topic="relevance", level=1),
    mcq("People are hired to judge results for the query `apple storage`. Why should they also get a sentence describing what the searcher wants?",
        ["Without it, each judge may assume a different meaning",
         "Without it, the engine cannot look up the query words",
         "It lets judges finish without opening the documents",
         "It makes sure every document gets the same label"], 0,
        "Fruit, phones or cloud space?",
        "The short query could be about keeping fruit fresh or about disk space on a phone. A written need makes all judges answer the same question, so their labels can be compared.",
        topic="relevance", level=2),
    out("""docs = {
    "d1": "reset your upi pin in the app",
    "d2": "upi pin history and design",
    "d3": "forgot the secret code for payments",
    "d4": "upi limits per day",
}
helpful = {"d1", "d3"}          # for: I forgot my UPI PIN
match = [d for d, t in docs.items() if {"upi", "pin"} <= set(t.split())]
print(match, [d for d in match if d in helpful])""",
        ["['d1', 'd2'] ['d1']", "['d1', 'd2', 'd4'] ['d1']", "['d1', 'd2'] ['d1', 'd3']", "['d1'] ['d1']"], 0,
        "`<=` between sets asks whether every query word is in the document.",
        "d1 and d2 contain both words, but only d1 helps. d2 matches and is not relevant; d3 is relevant and does not match, so word matching misses it.",
        diagram="""
           has both words     lacks a word
helpful         d1                d3
not helpful     d2                d4
""",
        topic="relevance", level=2),
    tf("If judges rate each document on its own, a result list with three copies of one relevant page has a higher precision than a list with that page once and two irrelevant pages.",
       True,
       "Count the relevant labels in each list of three.",
       "Each copy is labelled relevant, so the first list scores 3/3 and the second 1/3. For the reader both lists hold one useful page, which is why search products remove near-duplicates or use measures that reward new information.",
       topic="relevance", level=3),
    mcq("Labels for `metro timings today` were collected in Delhi in January. In June they are used to score an engine for users in Bengaluru. What is the main problem?",
        ["Relevance here depends on place and date, so the labels no longer hold",
         "The labels are fine, since the words in the query have not changed",
         "Labels expire after a few months, whatever the query was about",
         "The scores need a larger cut-off k to allow for the older labels"], 0,
        "Would a judge sitting in Bengaluru today give the same labels?",
        "Some needs are tied to where and when the person asks. Labels for such queries need the place and date recorded and regular renewal. Labels for a query like `binary search proof` stay valid for years.",
        topic="relevance", level=3),
    out("""share = {"fruit": 0.4, "phone": 0.6}      # what users of one query want
lists = {"A": ["phone", "phone", "phone"],
         "B": ["phone", "fruit", "phone"]}
for name, docs in lists.items():
    avg_precision_at_3 = sum(share[d] for d in docs) / 3
    served = sum(share[need] for need in set(docs))
    print(name, round(avg_precision_at_3, 2), round(served, 2))""",
        ["A 0.6 0.6\nB 0.53 1.0", "A 0.6 1.0\nB 0.53 0.6", "A 1.0 0.6\nB 0.67 1.0", "A 0.6 0.6\nB 0.6 1.0"], 0,
        "A result of one kind is relevant only to the share of users who want that kind.",
        "A: each result suits 60% of users, so mean precision is 0.6, and 40% of users find nothing. B: (0.6 + 0.4 + 0.6) / 3 = 0.53, yet every user finds something. Precision alone favours A and hides the users it fails.",
        diagram="""
list   fruit users (40%)   phone users (60%)
 A       nothing             3 good results
 B       1 good result       2 good results
""",
        topic="relevance", level=4),
    mcq("Logs show that most people who type `cobra` want a plumbing tool sold under that name. Judges see only the bare query and label snake pages relevant. The team tunes its ranker on these labels. What is the likely outcome?",
        ["Offline scores rise while most real searchers get worse results",
         "Offline scores rise, and most real searchers get better results too",
         "Offline scores fall, while most real searchers get better results",
         "Offline scores stay level, as judges and searchers cancel each other"], 0,
        "The metric can only be as good as the question the judges answered.",
        "The judges answered for a need that few searchers have. Tuning then moves the ranker towards it, and the metric reports progress. Judges need a description of the need, taken from evidence such as follow-up queries.",
        topic="relevance", level=4),
    # --- precision-recall-k
    out("""relevant = [1, 1, 0, 1]     # results in rank order, 1 = relevant
k = 4
print(sum(relevant[:k]) / k)""",
        ["0.75", "3", "1.0", "0.25"], 0,
        "Count the relevant results, then divide by the cut-off.",
        "Precision at 4 is the share of the top 4 results that are relevant: 3 / 4 = 0.75.",
        topic="precision-recall-k", level=1),
    mcq("In the whole collection, 20 documents are relevant to a query. An engine has recall@10 = 0.4 for it. What does this tell you?",
        ["8 of the 20 relevant documents are in the top 10",
         "4 of the top 10 results are relevant documents",
         "4 of the 20 relevant documents are in the top 10",
         "8 of the top 20 results are relevant documents"], 0,
        "Recall is a share of the relevant documents, not of the results.",
        "Recall@10 = relevant in the top 10 / all relevant, so the top 10 holds 0.4 x 20 = 8 of them. '4 of the top 10' would be a precision of 0.4.",
        topic="precision-recall-k", level=1),
    tf("Swapping the results at rank 1 and rank 5 changes precision@5.",
       False,
       "Which results are in the top 5 before and after the swap?",
       "The same five results are in the top 5, so the count of relevant ones is unchanged. Precision at k ignores order inside the cut-off, which is why order-aware metrics such as average precision exist.",
        analogy="Counting the ripe mangoes in a box of five: the count is the same however you arrange them.",
       topic="precision-recall-k", level=1),
    mcq("You raise the cut-off from k = 10 to k = 20 for the same ranked list. What can happen to precision and recall?",
        ["Recall stays or rises; precision can rise or fall",
         "Recall stays or rises; precision must fall",
         "Both of them must fall, as k is the divisor",
         "Recall can rise or fall; precision stays put"], 0,
        "Which of the two divides by k?",
        "Recall divides by a fixed number, and the hit count can only grow. Precision divides by k: if ranks 11 to 20 are richer in relevant results than ranks 1 to 10, it goes up.",
        diagram="""
ranks 1-10 : 3 relevant     P@10 = 0.30
ranks 11-20: 5 relevant     P@20 = 8/20 = 0.40   (up)
""",
        topic="precision-recall-k", level=2),
    out("""returned = ["d8", "d2", "d5"]     # the engine found only 3 results
relevant = {"d2", "d5"}
k = 5
hits = sum(d in relevant for d in returned[:k])
print(hits / k, round(hits / len(returned), 2))""",
        ["0.4 0.67", "0.67 0.4", "0.4 0.4", "1.0 0.67"], 0,
        "The first number treats the empty places as wrong results.",
        "Two hits. Dividing by k = 5 gives 0.4, the usual convention: a missing result counts as not relevant. Dividing by the 3 returned gives 0.67 and rewards an engine for returning little.",
        diagram="""
rank      1     2     3     4      5
result    no    yes   yes   empty  empty
P@5 = 2/5          share of returned = 2/3
""",
        topic="precision-recall-k", level=2),
    fill("A query has 4 relevant documents in the whole collection. Precision@10 is the number of relevant results in the top 10, divided by 10. Its highest possible value here, as a decimal with one place, is ____.",
         "0.4",
         "Imagine a perfect engine. What fills the rest of its top 10?",
         "Even a perfect engine can put only 4 relevant documents in the top 10, so the ceiling is 4/10 = 0.4.",
         topic="precision-recall-k", level=2),
    mcq("A query has R relevant documents and an engine returns a long ranked list. At which cut-off k are precision@k and recall@k always equal?",
        ["At k = R", "At k = 1", "At k = 2R", "At k = R / 2"], 0,
        "Both have the same number on top. Compare what each divides by.",
        "Precision is hits / k and recall is hits / R. They are equal when k = R. That value is called R-precision, a cut-off that adapts to each query. (With no hits, both are 0 at any k.)",
        topic="precision-recall-k", level=3),
    out("""hits     = [1, 2]        # relevant documents found in the top 10, per query
relevant = [1, 9]        # relevant documents that exist, per query
per_query = [h / r for h, r in zip(hits, relevant)]
print(round(sum(per_query) / 2, 2), round(sum(hits) / sum(relevant), 2))""",
        ["0.61 0.3", "0.3 0.61", "0.61 0.61", "0.55 0.3"], 0,
        "One number averages two ratios; the other puts all documents in one pot.",
        "Mean of the ratios: (1 + 2/9) / 2 = 0.61. Pooled: 3 / 10 = 0.3, ruled by the query with many relevant documents. Search evaluation usually averages per query, so that each query counts once.",
        diagram="""
query    found / exist    recall
q1          1 / 1          1.00
q2          2 / 9          0.22
mean of the two recalls:   0.61
pooled:     3 / 10         0.30
""",
        topic="precision-recall-k", level=3),
    out("""relevant = {"doc1", "doc2"}
# search returns passages; each one is mapped back to its document
returned = ["doc1", "doc1", "doc2", "doc1", "doc7"]
k = 4
a = sum(d in relevant for d in returned[:k]) / len(relevant)
b = len(relevant & set(returned[:k])) / len(relevant)
print(a, b)""",
        ["2.0 1.0", "1.0 1.0", "2.0 0.5", "1.0 0.5"], 0,
        "How often is each document counted in the two versions?",
        "The first version counts doc1 three times: 4 / 2 = 2.0, an impossible recall. The second counts distinct documents: 2 / 2 = 1.0. When passages are mapped to documents, remove repeats before scoring. A recall above 1 gives this bug away, but a value such as 0.8 would hide it.",
        topic="precision-recall-k", level=4),
    mcq("Most queries on a company wiki have 1 to 3 relevant pages. Mean precision@10 is 0.17, and a manager sets a target of 0.60. What is the best reply?",
        ["Even a perfect engine cannot reach 0.60 here; use recall@10 or NDCG@10",
         "Set the target at 0.60, but return only 3 results so that precision goes up",
         "The target is fair, since precision@10 can reach 1.0 for any query",
         "Judge fewer pages for each query, so that more of the top 10 is relevant"], 0,
        "Work out the score of a perfect engine first.",
        "With 1 to 3 relevant pages, perfect precision@10 is 0.1 to 0.3, so 0.17 may already be close to the ceiling. Metrics that divide by what is achievable, such as recall@10 or NDCG@10, show how much room is left.",
        diagram="""
relevant pages     best possible P@10
      1                  0.1
      2                  0.2
      3                  0.3
""",
        topic="precision-recall-k", level=3),
    # --- average-precision
    mcq("What does average precision reward that precision@10 does not?",
        ["Placing the relevant results nearer the top",
         "Returning a list with fewer results in it",
         "Finding documents that nobody has judged",
         "Giving every result a well-scaled score"], 0,
        "Shuffle the top 10. Which of the two metrics notices?",
        "Precision@10 only counts relevant results in the top 10. Average precision takes the precision at the rank of each relevant result, so moving one up raises the score.",
        topic="average-precision", level=1),
    out("""flags = [1, 0, 1, 1]      # rank order, 1 = relevant
hits = 0
for rank, rel in enumerate(flags, start=1):
    if rel:
        hits += 1
        print(rank, round(hits / rank, 2))""",
        ["1 1.0\n3 0.67\n4 0.75", "1 1.0\n2 0.5\n3 0.67\n4 0.75", "1 1.0\n3 0.33\n4 0.25", "1 1.0\n3 0.5\n4 0.67"], 0,
        "Something is printed only at ranks that hold a relevant result.",
        "At rank 1: 1/1. At rank 3: 2 relevant so far, 2/3 = 0.67. At rank 4: 3/4 = 0.75. These are the precisions that average precision adds up; rank 2 is skipped because its result is not relevant.",
        topic="average-precision", level=1),
    fill("A query has exactly 2 relevant documents, and an engine puts them at ranks 1 and 4. Its average precision, as a decimal with two places, is ____.",
         "0.75",
         "Find the precision at rank 1 and at rank 4, then take the mean.",
         "Precision at rank 1 is 1/1 = 1.0 and at rank 4 is 2/4 = 0.5. The mean over the 2 relevant documents is 0.75.",
         diagram="""
rank       1     2     3     4
relevant   yes   no    no    yes
precision  1/1               2/4
""",
         topic="average-precision", level=2),
    out("""flags = [1, 0, 1, 0, 0]     # relevant at ranks 1 and 3
total_relevant = 4          # two more were never retrieved
s, hits = 0, 0
for rank, rel in enumerate(flags, start=1):
    if rel:
        hits += 1
        s += hits / rank
print(round(s / total_relevant, 2), round(s / hits, 2))""",
        ["0.42 0.83", "0.83 0.42", "0.42 0.42", "0.5 0.83"], 0,
        "The sum is the same in both. Only the divisor changes.",
        "The sum is 1/1 + 2/3 = 1.67. Divided by all 4 relevant documents it is 0.42, the standard definition. Divided by the 2 that were retrieved it is 0.83, which hides the two missing documents.",
        diagram="""
rank        1     2     3     4     5
relevant    yes         yes
precision   1/1         2/3
sum = 1.67     / 4 = 0.42     / 2 = 0.83
""",
        topic="average-precision", level=2),
    mcq("Average precision for three queries is 0.9, 0.3 and 0 (no relevant document was found for the third). What is MAP?",
        ["0.4", "0.6", "0.3", "1.2"], 0,
        "All three queries were asked.",
        "(0.9 + 0.3 + 0) / 3 = 0.4. Leaving out the failed query gives 0.6 and flatters the engine; 0.3 is the median; 1.2 is the sum.",
        topic="average-precision", level=2),
    out("""def ap(flags):               # every relevant document is in the list
    hits, s = 0, 0
    for rank, rel in enumerate(flags, start=1):
        if rel:
            hits += 1
            s += hits / rank
    return round(s / hits, 2)
a, b = [0, 1, 1, 0], [1, 0, 0, 1]
print(sum(a) / 4 == sum(b) / 4, ap(a), ap(b))""",
        ["True 0.58 0.75", "True 0.75 0.58", "True 0.5 0.5", "False 0.58 0.75"], 0,
        "Precision@4 sees two counts. AP sees four positions.",
        "Both lists have 2 relevant results in 4, so precision@4 is equal. AP(a) = (1/2 + 2/3) / 2 = 0.58 and AP(b) = (1/1 + 2/4) / 2 = 0.75. A relevant result at rank 1 is worth a lot to AP.",
        diagram="""
rank   1     2     3     4       AP
a      -    1/2   2/3    -      0.58
b     1/1    -     -    2/4     0.75
""",
        topic="average-precision", level=3),
    tf("Suppose a tool divides the sum of precisions only by the number of relevant documents that were retrieved. Then removing a relevant document from the end of the result list can raise the score.",
       True,
       "Try relevant results at ranks 1 and 10, then cut the list after rank 9.",
       "Ranks 1 and 10 give (1 + 0.2) / 2 = 0.6. Without the hit at rank 10 the score is 1/1 = 1.0. The engine found less and scored more, which is why the standard definition divides by all relevant documents.",
       topic="average-precision", level=3),
    out("""from math import prod
A = [0.01, 0.81]          # average precision on two queries
B = [0.25, 0.36]
mean = lambda v: sum(v) / len(v)
gmean = lambda v: prod(v) ** (1 / len(v))
print(mean(A) > mean(B), gmean(A) > gmean(B))""",
        ["True False", "False True", "True True", "False False"], 0,
        "The geometric mean multiplies. What does a value near 0 do to a product?",
        "Means: 0.41 against 0.305, so A wins. Geometric means: sqrt(0.0081) = 0.09 against sqrt(0.09) = 0.3, so B wins. A geometric mean over queries punishes a system that nearly fails on some of them; the ordinary MAP lets a strong query pay for a failed one.",
        analogy="A service that is up 100% of the time in one region and down in another has a fine average uptime and one furious region.",
        topic="average-precision", level=4),
    mcq("A query has 50 relevant documents. All of an engine's top 10 are relevant, yet your tool reports AP@10 = 0.20. What is going on?",
        ["It divides by all 50, so 0.20 is the ceiling at a cut-off of 10",
         "It divides by 10, so 8 of the results must have been marked wrong",
         "It ignores order, so AP@10 falls back to recall at rank 50",
         "It has a bug, since a perfect top 10 has an AP@10 of 1.0 in any tool"], 0,
        "Add up the ten precisions, then look for a divisor that gives 0.20.",
        "Every precision is 1.0, so the sum is 10, and 10 / 50 = 0.20. Other tools divide by min(relevant, k), here 10, and report 1.0. Both rules are in use, so check which one applies before comparing numbers.",
        topic="average-precision", level=4),
    # --- reciprocal-rank
    out("""results = ["d9", "d4", "d7", "d1"]
right_answer = "d4"
rank = results.index(right_answer) + 1
print(rank, 1 / rank)""",
        ["2 0.5", "1 1.0", "2 2.0", "1 0.5"], 0,
        "Lists count from 0, ranks count from 1.",
        "d4 is at index 1, so its rank is 2 and the reciprocal rank is 1/2 = 0.5.",
        topic="reciprocal-rank", level=1),
    tf("Adding a second relevant result further down the list raises a query's reciprocal rank.",
       False,
       "Which result does the formula look at?",
       "Reciprocal rank uses only the first relevant result. Anything after it changes nothing. If later results matter to your users, use average precision or NDCG.",
       topic="reciprocal-rank", level=1),
    mcq("For which search is reciprocal rank a natural score?",
        ["Finding the login page of a bank",
         "Finding every law on food safety",
         "Finding ideas for a trip to Kerala",
         "Finding all papers on one disease"], 0,
        "In which case does the user stop at the first good result?",
        "One page satisfies the user, so what matters is how far down it is. The other searches need many results, and reciprocal rank would ignore all but the first.",
        analogy="A dictionary lookup: once you reach the word, the rest of the page is of no interest.",
        topic="reciprocal-rank", level=1),
    fill("An evaluation has two queries, and MRR is 0.75. For one query the right answer is at rank 1. For the other it is at rank ____ (a whole number).",
         "2",
         "The two reciprocal ranks add up to 2 x 0.75.",
         "The sum of the reciprocal ranks is 1.5. One of them is 1.0, so the other is 0.5, which is rank 2.",
         topic="reciprocal-rank", level=2),
    out("""ranks = [2, 20, 5]        # rank of the first relevant result, per query
full = sum(1 / r for r in ranks) / 3
at_10 = sum(1 / r if r <= 10 else 0 for r in ranks) / 3
print(round(full, 3), round(at_10, 3))""",
        ["0.25 0.233", "0.25 0.35", "0.233 0.25", "0.25 0.25"], 0,
        "With a cut-off, one query scores 0 but is still counted.",
        "Full: (0.5 + 0.05 + 0.2) / 3 = 0.25. With a cut-off of 10, rank 20 counts as 0: 0.7 / 3 = 0.233. The gap is small, as ranks that deep add almost nothing to MRR anyway.",
        analogy="A search timeout: an answer that arrives after the limit counts the same as no answer.",
        topic="reciprocal-rank", level=2),
    mcq("Every query in a test set has exactly one relevant document. Which metric then gives the same value as reciprocal rank on each query?",
        ["Average precision", "Precision at rank 10", "Recall at rank 10", "Precision at rank 1"], 0,
        "Work out each one for a single relevant document at rank 4.",
        "With one relevant document at rank r, AP is the precision at that rank, 1/r, divided by 1. That is the reciprocal rank. At rank 4, precision@10 is 0.1, recall@10 is 1 and precision@1 is 0.",
        topic="reciprocal-rank", level=2),
    out("""A = [1, 1, 100]          # rank of the right answer, per query
B = [3, 3, 3]
mean = lambda v: sum(v) / len(v)
mrr = lambda v: mean([1 / r for r in v])
print(mean(A) < mean(B), mrr(A) > mrr(B))""",
        ["False True", "True False", "True True", "False False"], 0,
        "A low mean rank is good, and a high MRR is good. One value here is extreme.",
        "Mean rank: 34 against 3, so A looks far worse. MRR: 0.67 against 0.33, so A looks better. One lost answer dominates a mean rank, while in MRR it costs at most one query's worth. Most users of A are served at rank 1.",
        topic="reciprocal-rank", level=3),
    tf("If MRR over a set of queries is 0.5, the first relevant result is at rank 2 on average.",
       False,
       "Try two queries: one answered at rank 1, one never answered.",
       "Ranks 1 and 'never' also give (1 + 0) / 2 = 0.5, and so does a mix such as 1, 4 and 4. An average of reciprocals cannot be turned back into an average rank.",
       topic="reciprocal-rank", level=3),
    mcq("Change X moves the right answer from rank 5 to rank 2 for 100 queries. Change Y moves it from rank 2 to rank 1 for 100 other queries. Which change raises MRR more?",
        ["Y: each query gains 0.5, against 0.3 for X",
         "X: each query gains three ranks, against one for Y",
         "Neither: both help the same number of queries",
         "X: low ranks have more room, so gains count more"], 0,
        "Work out 1/rank before and after for each change.",
        "X: 1/2 - 1/5 = 0.3 per query. Y: 1 - 1/2 = 0.5 per query. MRR is steep at the top, so the single step from 2 to 1 beats a jump of three ranks below it.",
        diagram="""
rank    1     2     3     4     5
1/rank  1.00  0.50  0.33  0.25  0.20
""",
        topic="reciprocal-rank", level=3),
    out("""old = [1, 2, 4, None]       # rank of the right answer, None = not found
new = [1, 2, None, None]
def answered_only(v):
    s = [1 / r for r in v if r]
    return sum(s) / len(s)
def all_queries(v):
    return sum(1 / r for r in v if r) / len(v)
print(answered_only(new) > answered_only(old),
      all_queries(new) > all_queries(old))""",
        ["True False", "False True", "True True", "False False"], 0,
        "The new system lost an answer. Which function notices?",
        "Answered only: 1.75 / 3 = 0.58 for old and 1.5 / 2 = 0.75 for new, so the system that finds less looks better. Over all queries: 0.44 against 0.38, so it is worse. A metric that drops failures rewards failing on the hard queries.",
        topic="reciprocal-rank", level=3),
    mcq("A voice assistant reads out only its top answer. A new ranker raises MRR@10 from 0.50 to 0.56, yet fewer users now hear the right answer. What best explains this?",
        ["Many right answers rose to rank 2, while a few slipped from rank 1",
         "Many right answers rose to rank 1, while a few slipped to rank 2",
         "MRR@10 cannot rise when rank 1 gets worse, so one number is wrong",
         "Many right answers fell out of the top 10, so they left the mean"], 0,
        "Which ranks earn credit in MRR@10, and which ones can the user hear?",
        "Example with 100 queries: 45 answers at rank 1 and 10 at rank 2 give 0.50; 42 at rank 1 and 28 at rank 2 give 0.56. The listener hears only rank 1, so success fell from 45% to 42%. For this product, measure success at rank 1.",
        diagram="""
          rank 1   rank 2   not found   MRR@10   heard right
old         45       10        45        0.50        45%
new         42       28        30        0.56        42%
""",
        topic="reciprocal-rank", level=4),
    # --- ndcg
    mcq("Judges label results 0, 1, 2 or 3 instead of only 'relevant' or 'not relevant'. What does this make possible?",
        ["Telling a perfect result from a slightly useful one",
         "Scoring an engine without asking judges for labels",
         "Finding relevant documents that the engine missed",
         "Comparing two engines that use different documents"], 0,
        "What information does a yes/no label throw away?",
        "Graded relevance says how good each result is. Metrics such as DCG use the grades, so an engine that puts the perfect page first scores higher than one that puts a so-so page first.",
        analogy="Star ratings against a thumbs-up: four stars and two stars might both be a thumbs-up.",
        topic="ndcg", level=1),
    fill("One version of DCG uses the gain 2^grade - 1. With this version, a document of grade 3 has a gain of ____ (a whole number).",
         "7",
         "Work out the power first, then subtract.",
         "2^3 - 1 = 8 - 1 = 7. Grade 1 has a gain of 1, so a grade 3 document is worth seven grade 1 documents at the same rank.",
         topic="ndcg", level=1),
    out("""import math
grades = [2, 0, 4]      # grades of the results at ranks 1, 2, 3
# DCG with gain = grade, discount = log2(rank + 1)
dcg = 0
for rank, g in enumerate(grades, start=1):
    dcg += g / math.log2(rank + 1)
print(dcg)""",
        ["4.0", "6.0", "3.0", "2.0"], 0,
        "log2(2) = 1 and log2(4) = 2.",
        "Rank 1: 2 / 1 = 2. Rank 2: 0. Rank 3: 4 / log2(4) = 4 / 2 = 2. The total is 4.0. Without the discount it would be 6.",
        diagram="""
rank   grade   log2(rank+1)   grade / log2(rank+1)
 1       2         1                 2
 2       0         1.58              0
 3       4         2                 2
                                DCG = 4
""",
        topic="ndcg", level=1),
    tf("In DCG with the discount 1 / log2(rank + 1), the result at rank 1 keeps its full gain.",
       True,
       "What is log2(1 + 1)?",
       "log2(2) = 1, so the gain at rank 1 is divided by 1. The + 1 is there because log2(1) = 0, and dividing by 0 is not possible.",
       topic="ndcg", level=1),
    mcq("The top 3 results have grades 2, 0 and 3, and no other document is relevant. DCG uses gain = grade and divides by log2(rank + 1), with log2(3) = 1.585. What is NDCG@3?",
        ["0.82", "1.0", "0.70", "0.73"], 0,
        "The ideal order is 3, 2, 0. Work out its DCG as well.",
        "DCG = 2/1 + 0 + 3/2 = 3.5. Ideal DCG = 3/1 + 2/1.585 + 0 = 4.26. NDCG = 3.5 / 4.26 = 0.82. Without the discount both lists sum to 5 and give 1.0; dividing 3.5 by that sum gives 0.70; the gain 2^grade - 1 would give 0.73.",
        topic="ndcg", level=2),
    mcq("Why is DCG divided by the DCG of the ideal order before scores are averaged over queries?",
        ["Queries differ in how high a DCG they allow",
         "It stops long documents from scoring higher",
         "It removes the effect of rank from the score",
         "It turns all of the grades into yes/no labels"], 0,
        "Compare a query with ten perfect pages to one with a single fair page.",
        "A query with many good pages can reach a large DCG, one with a single fair page cannot. Dividing by the best possible value puts each query on a scale from 0 to 1, so no query dominates the mean just because it has many good pages.",
        analogy="Comparing test results as a percentage of the marks available, since one paper is out of 20 and another out of 100.",
        topic="ndcg", level=2),
    fill("Only one document is relevant to a query, and an engine puts it at rank 3. With the discount 1 / log2(rank + 1), NDCG is ____ (a decimal with one place).",
         "0.5",
         "The ideal has that document at rank 1. The gain cancels out.",
         "DCG = gain / log2(4) = gain / 2. Ideal DCG = gain / log2(2) = gain. The ratio is 0.5 whatever the grade. Reciprocal rank would give 1/3: NDCG falls more gently with rank.",
         topic="ndcg", level=2),
    out("""import math
def dcg(grades, gain):       # discount: log2(rank + 1)
    return sum(gain(g) / math.log2(r + 1) for r, g in enumerate(grades, 1))
linear = lambda g: g
power = lambda g: 2 ** g - 1
A, B = [4, 0, 0], [2, 2, 2]
print(dcg(A, linear) > dcg(B, linear), dcg(A, power) > dcg(B, power))""",
        ["False True", "True False", "True True", "False False"], 0,
        "The three discounts, 1/log2(rank + 1), add up to about 2.13.",
        "Gain = grade: A scores 4, B scores 2 x 2.13 = 4.26, so B wins. Gain = 2^grade - 1: A scores 15, B scores 3 x 2.13 = 6.39, so A wins. The choice of gain says how many fair results one perfect result is worth.",
        topic="ndcg", level=3),
    out("""import math
def dcg(grades):          # gain = grade, discount = log2(rank + 1)
    return sum(g / math.log2(r + 1) for r, g in enumerate(grades, 1))
returned = [1, 0]                 # grades of the top 2 results
judged = [3, 1, 0, 0]             # grades of all judged documents
a = dcg(returned) / dcg(sorted(returned, reverse=True)[:2])
b = dcg(returned) / dcg(sorted(judged, reverse=True)[:2])
print(round(a, 2), round(b, 2))""",
        ["1.0 0.28", "0.28 1.0", "1.0 1.0", "0.33 0.28"], 0,
        "Which of the two ideals knows about the grade 3 document?",
        "a compares the list with its own best order, which it already has: 1.0. b compares with the best that was possible: 1 / (3 + 0.63) = 0.28. An ideal built from the returned results only cannot see what was missed.",
        diagram="""
              rank 1   rank 2    DCG
returned        1        0       1.00
best returned   1        0       1.00   -> 1.00
best judged     3        1       3.63   -> 0.28
""",
        topic="ndcg", level=3),
    tf("When every grade is 0 or 1, NDCG with gain = grade and NDCG with gain = 2^grade - 1 are always equal.",
       True,
       "Put 0 and 1 into both formulas.",
       "2^0 - 1 = 0 and 2^1 - 1 = 1, the same as the grades. The two versions part only from grade 2 upwards, so a check on yes/no labels will not reveal which one a tool uses.",
       topic="ndcg", level=3),
    mcq("A shopping query has one perfect product and nothing else that is relevant. Engine A returns only that product. Engine B returns it first, followed by nine useless ones. How does NDCG@10 compare them?",
        ["Both get 1.0, as useless results after the good one cost nothing",
         "A gets 1.0 and B about 0.1, as only a tenth of B's list is useful",
         "B gets more than A, as a full list collects more gain than a short one",
         "A cannot be scored, as NDCG@10 needs a full list of ten results"], 0,
        "What gain does a result of grade 0 add, and what does it take away?",
        "A useless result has gain 0: it adds nothing and subtracts nothing, just like an empty place in the list. Both lists reach the ideal DCG. If junk harms your users, track it separately, for example with precision or the share of queries with a bad result in the top 10.",
        topic="ndcg", level=4),
    mcq("Your NDCG@10 is 0.74. A partner's tool reports 0.71 for the same results and the same judgements. Both divide the gain at every rank by a logarithm of rank + 1. Which check is LEAST likely to explain the gap?",
        ["Whether the logarithm in the discount is base 2 or base 10",
         "Whether the gain is the grade itself or 2^grade - 1",
         "Whether queries with no relevant documents are skipped or count as 0",
         "Whether the ideal uses all judged documents or the returned ones"], 0,
        "Ask of each choice whether it cancels when DCG is divided by the ideal DCG.",
        "Changing the base multiplies every discount by the same constant, in the DCG and in the ideal DCG, so it cancels. The other three change the ratio or the mean, and all of them differ between real tools.",
        topic="ndcg", level=4),
    # --- test-collections
    tf("Once a test collection has been built, it can be used again to score other search systems without paying for a complete new set of judgements.",
       True,
       "Do the documents, queries and labels depend on one engine?",
       "The labels belong to query and document pairs, not to an engine, so the same collection can compare many systems. The limit is gaps: a new system may return documents that nobody has judged.",
       analogy="A fixed set of regression tests that every new build runs against.",
       topic="test-collections", level=1),
    mcq("A collection has two million documents. In pooling, which documents do the judges look at for a query?",
        ["The top results of several systems, merged",
         "A random sample drawn from all documents",
         "All the documents that contain a query word",
         "The top results of the newest system alone"], 0,
        "Where are the relevant documents most likely to be?",
        "Several different systems each hand in their top results, and the merged set is judged. Good systems put relevant documents near the top, so this small pool holds many of them. A random sample would hold almost none.",
        topic="test-collections", level=1),
    out("""runs = {"S1": ["d3", "d1", "d8"],
        "S2": ["d1", "d5", "d3"],
        "S3": ["d7", "d3", "d2"]}
depth = 2
pool = set()
for ranked in runs.values():
    pool |= set(ranked[:depth])
print(len(pool), sorted(pool))""",
        ["4 ['d1', 'd3', 'd5', 'd7']", "6 ['d1', 'd1', 'd3', 'd3', 'd5', 'd7']", "6 ['d1', 'd2', 'd3', 'd5', 'd7', 'd8']", "2 ['d1', 'd3']"], 0,
        "Take the first two from each run and count a document once.",
        "The top 2 are d3 d1, d1 d5 and d7 d3. The union has four documents: d1, d3, d5, d7. d2 and d8 are only at rank 3, so they stay unjudged.",
        diagram="""
S1:  d3  d1 | d8
S2:  d1  d5 | d3
S3:  d7  d3 | d2
     judged | below the pool depth
""",
        topic="test-collections", level=2),
    mcq("A scoring tool finds a result with no judgement and counts it as irrelevant. What is the danger?",
        ["A good document that nobody judged lowers the score",
         "The recall rises above 1, as the divisor is too small",
         "The document is marked irrelevant for all queries",
         "The query is dropped from the mean without a warning"], 0,
        "No judgement means that nobody knows.",
        "Unjudged is not the same as irrelevant. The rule is convenient, and fair enough when the pool is wide, but it punishes a system for finding good documents that the pooled systems missed.",
        analogy="Code that no test covers is not known to be broken. It is simply untested.",
        topic="test-collections", level=2),
    out("""judged = {"d1": 1, "d2": 0, "d3": 1, "d4": 1}     # 1 = relevant
old = ["d1", "d2", "d3", "d4"]
new = ["d1", "d7", "d8", "d3"]
for run in (old, new):
    p = sum(judged.get(d, 0) for d in run) / 4
    known = sum(d in judged for d in run) / 4
    print(p, known)""",
        ["0.75 1.0\n0.5 0.5", "0.75 1.0\n1.0 0.5", "0.75 0.75\n0.5 0.5", "0.75 1.0\n0.5 1.0"], 0,
        "The second number is the share of results that anyone has judged.",
        "Old: 3 of 4 relevant, all judged. New: 2 of 4 known to be relevant and d7, d8 unknown. The precision of new lies between 0.5 and 1.0, so the lower score proves nothing yet.",
        diagram="""
new system    d1    d7    d8    d3
judgement     yes   ?     ?     yes
precision@4 is at least 2/4 and at most 4/4
""",
        topic="test-collections", level=3),
    mcq("A pool was built from keyword engines only. A new embedding-based engine scores lower on it: 97% of the old engine's top 10 results are judged, but only 58% of the new one's. What should you do first?",
        ["Get the unjudged top 10 results judged, then score both engines again",
         "Reject the new engine, since the same labels were used to score both",
         "Count each unjudged result as relevant, then score both engines again",
         "Remove the queries on which the new engine has the lowest scores"], 0,
        "Do you know that the new engine is worse, or only that its results are unknown?",
        "Embedding search finds documents with other words than the query, which keyword engines never put in the pool. Counting them all as relevant is as biased as counting none. Judging the gaps settles it at a modest cost.",
        topic="test-collections", level=3),
    tf("Judges extend a pool from depth 20 to depth 100. The recall@10 measured for an unchanged engine can go down.",
       True,
       "What happens to the number that recall divides by?",
       "Deeper judging usually finds more relevant documents, so the divisor grows. If none of the new ones are in the engine's top 10, its recall@10 falls although the engine is the same. Recall is always relative to the relevant documents known so far.",
       topic="test-collections", level=3),
    mcq("You want to know if a pooled collection is fair to systems that did not help to build it. Which test gives the best evidence?",
        ["Drop the judgements only one system added, rescore it, and see if its place changes",
         "Score each pooled system twice, and see if both of the runs give the same number",
         "Ask the judges to label the pool again, and see if they give the same labels",
         "Add more queries on the same topics, and see if the mean score stays the same"], 0,
        "Pretend that one of the systems you already have is the newcomer.",
        "Leave-one-out: remove the judgements that exist only thanks to system S, then score S as if it were new. If its place barely moves, the pool is wide enough for similar newcomers. The test says little about a very different kind of system.",
        topic="test-collections", level=4),
    mcq("You can pay for 5,000 judgements, and the goal is to tell reliably which of two engines has the better precision@10 on average. Which plan is usually the better one?",
        ["250 queries with about 20 judgements each",
         "10 queries with about 500 judgements each",
         "1 query with 5,000 judgements, all by experts",
         "25 queries with about 200 judgements each"], 0,
        "What varies more: the depth of one query or the difference from query to query?",
        "The difference between two engines changes a lot from query to query, so more queries make its mean more certain. Precision@10 needs only the top 10 of both engines: at most 20 documents a query. Deep judging pays off when recall itself is the goal.",
        topic="test-collections", level=4),
    # --- judge-agreement
    mcq("Why have some of the documents judged by two people instead of one?",
        ["To see how far the labels depend on who gave them",
         "To double the number of documents that get a label",
         "To make sure that every label in the set is correct",
         "To let the search engine choose the label it prefers"], 0,
        "What would you learn if the two people often gave different answers?",
        "If two careful people often differ, the labels are shaky and so are the scores built on them. Double judging measures this. It does not prove the labels right, since both people can share a mistake.",
        topic="judge-agreement", level=1),
    fill("Two judges label the same 20 documents and give the same label to 18 of them. Their raw agreement is ____ percent (a whole number).",
         "90",
         "Same labels divided by all documents.",
         "18 / 20 = 0.9, or 90 percent. Raw agreement does not yet say how much of this is luck.",
         topic="judge-agreement", level=1),
    tf("If two trained judges give different relevance labels to a document, one of them must have been careless.",
       False,
       "Is relevance always clear-cut?",
       "Relevance is a matter of judgement: a page may half answer the need, or two readers may know different things. Some disagreement is normal. It should be measured and reduced with clear guidelines, not assumed to be zero.",
       topic="judge-agreement", level=1),
    mcq("Judges A and B agree on 90% of the documents, where chance alone would give 80%. Judges C and D agree on 76%, where chance alone would give 40%. Which pair has the higher Cohen's kappa?",
        ["C and D: 0.6 against 0.5", "A and B: 0.9 against 0.76", "C and D: 0.36 against 0.1", "A and B: 0.72 against 0.3"], 0,
        "For each pair: what share of the room above chance did they use?",
        "A and B: (0.90 - 0.80) / (1 - 0.80) = 0.5. C and D: (0.76 - 0.40) / (1 - 0.40) = 0.6. The pair with the lower raw agreement did better, since far less of it was to be expected by luck. Forgetting to divide gives 0.36 and 0.1.",
        diagram="""
pair      chance   observed   above chance   room   kappa
A and B    0.80      0.90         0.10       0.20    0.5
C and D    0.40      0.76         0.36       0.60    0.6
""",
        topic="judge-agreement", level=2),
    out("""a = 0.4      # share of documents that judge A calls relevant
b = 0.3      # the same for judge B
# agreement expected if each one labelled at random at these rates
both_yes = a * b
both_no = (1 - a) * (1 - b)
print(round(both_yes, 2), round(both_yes + both_no, 2))""",
        ["0.12 0.54", "0.12 0.42", "0.7 0.54", "0.12 0.5"], 0,
        "They agree when both say yes and also when both say no.",
        "Both yes: 0.4 x 0.3 = 0.12. Both no: 0.6 x 0.7 = 0.42. Chance agreement is 0.12 + 0.42 = 0.54, the number that goes into kappa.",
        topic="judge-agreement", level=2),
    out("""a  = [0, 0, 1, 1, 2, 2, 3, 3]     # grades from judge A
b1 = [0, 1, 1, 2, 2, 3, 3, 2]
b2 = [0, 3, 1, 3, 2, 0, 3, 0]
for b in (b1, b2):
    same = sum(x == y for x, y in zip(a, b)) / 8
    gap = sum(abs(x - y) for x, y in zip(a, b)) / 8
    print(same, gap)""",
        ["0.5 0.5\n0.5 1.25", "0.5 0.5\n0.5 0.5", "0.5 0.0\n0.5 1.25", "0.5 1.0\n0.5 2.5"], 0,
        "Count the equal pairs, then add up how far apart the others are.",
        "Both pairs of judges agree exactly on 4 of 8. In the first pair every miss is one grade (4 / 8 = 0.5); in the second the gaps are 3, 2, 2 and 3 (10 / 8 = 1.25). Exact agreement and plain kappa treat 2 against 3 like 0 against 3, so a weighted kappa suits graded labels better.",
        topic="judge-agreement", level=3),
    out("""docs_a = ["d1", "d2", "d3", "d4"]         # top 4 of engine A
docs_b = ["d5", "d1", "d6", "d7"]         # top 4 of engine B
judge_1 = {"d1", "d2", "d3", "d5", "d6"}  # judged relevant
judge_2 = {"d1", "d2", "d8"}
for rel in (judge_1, judge_2):
    print(len(rel & set(docs_a)) / 4, len(rel & set(docs_b)) / 4)""",
        ["0.75 0.75\n0.5 0.25", "0.75 0.5\n0.5 0.25", "0.75 0.75\n0.5 0.5", "0.6 0.6\n0.67 0.33"], 0,
        "For each judge, count how many of an engine's four results are in that judge's set.",
        "Judge 1: A has d1, d2, d3 and B has d5, d1, d6, so 0.75 each. Judge 2: A has d1, d2 and B has d1. One query can be a tie for one judge and a win for the other. Averaged over many queries, the order of engines is usually steadier than their scores, though two close engines can still swap.",
        topic="judge-agreement", level=3),
    mcq("A language model labels relevance for your test set. The same model reranks the results in engine B, but not in engine A. On these labels B wins clearly. What is the main worry?",
        ["The judge may favour B because the two share the same preferences and mistakes",
         "The judge must be wrong, as only people are able to say what is relevant",
         "The judge cannot be used at all, unless its labels are given on a graded scale",
         "The judge may favour A because a model is strict about output of its own"], 0,
        "Who set the exam, and who sat it?",
        "If the model overrates a kind of page, B puts such pages on top and the judge approves them. The errors line up instead of cancelling. Check a sample of the results where A and B differ with human judges, or use an unrelated judge.",
        analogy="Letting a developer approve their own pull request.",
        topic="judge-agreement", level=3),
    mcq("You score human judge 2 as if she were a search engine: her own ranking of the results gets an NDCG@10 of 0.85 on judge 1's labels. On the same labels engine X gets 0.86 and engine Y 0.88. A colleague says that Y must serve users better than X. What is the best objection?",
        ["The extra 0.02 may only be a closer match to judge 1's own taste",
         "The extra 0.02 must be luck, however many queries were scored",
         "An engine cannot score above a person, so the scoring has a bug",
         "Judge 2 scored lowest, so all her labels should be thrown away"], 0,
        "Whose opinion do all three scores measure agreement with?",
        "A second careful person reaches only 0.85, so part of these labels is judge 1's personal view. Above that level, a gain can come from fitting this view and not from serving users in general. Y may still be better: check with labels from several judges, or with real users.",
        topic="judge-agreement", level=4),
    # --- click-data
    out("""shown = 600       # times the result was displayed
clicked = 30      # times it was clicked
print(clicked / shown)""",
        ["0.05", "20.0", "0.5", "0.3"], 0,
        "Click-through rate is clicks per time shown.",
        "30 / 600 = 0.05: one display in twenty led to a click. Upside down, 600 / 30 = 20 is the number of displays per click.",
        topic="click-data", level=1),
    mcq("What is position bias in click data?",
        ["Results near the top get more clicks just for being there",
         "Results near the top are always the most relevant ones",
         "Users in some places click more often than users elsewhere",
         "Search engines put the results with the most clicks on top"], 0,
        "Imagine shuffling the same ten results. Would each one keep its number of clicks?",
        "People read from the top and many stop early, so a result at rank 1 is seen far more than one at rank 8. Part of its clicks come from the place, not from its quality.",
        analogy="Goods at eye level in a shop sell better than the same goods on the bottom shelf.",
        topic="click-data", level=1),
    tf("A click on a search result shows that the user found the page useful.",
       False,
       "When you click, what have you seen so far?",
       "At the moment of the click the user has seen only the title and the snippet. The page may disappoint and the user comes straight back. A long stay or the end of the search is stronger evidence than the click alone.",
       topic="click-data", level=1),
    mcq("For `usd to inr`, the engine shows the exchange rate above the results. 80% of these searches end with no click. What is the most sensible reading?",
        ["Many users got their answer on the page and had no need to click",
         "The ranking for this query is poor and should be fixed quickly",
         "The click log is broken, since each search should have a click",
         "The rate should be hidden, so that users click on a result again"], 0,
        "What did these users come for, and did they get it?",
        "A search without a click can be a success, which is called good abandonment. For such queries, look for other signs of failure, for example whether the user soon types the query again in other words.",
        analogy="A help page that answers the question gets no support ticket, and that is a success.",
        topic="click-data", level=2),
    fill("A result was shown 500 times at rank 4, where users look only 40% of the time. It got 50 clicks. Of the times that users looked at it, they clicked ____ percent (a whole number).",
         "25",
         "First work out how many times it was really looked at.",
         "It was looked at about 500 x 0.4 = 200 times, and 50 / 200 = 25 percent. The raw rate of 10 percent mixes 'not interested' with 'never seen'.",
         topic="click-data", level=2),
    mcq("A user reads the results from the top, clicks only the one at rank 3, and does not return. What is the most careful conclusion for training a ranker?",
        ["The result at rank 3 seemed better than those at ranks 1 and 2",
         "The results at ranks 1, 2, 4 and 5 are irrelevant to the query",
         "The result at rank 3 seemed better than those at ranks 4 and 5",
         "The result at rank 3 is surely relevant, since it was clicked"], 0,
        "Which results did the user most likely see and pass over?",
        "Someone who reads downwards has most likely seen ranks 1 and 2 and skipped them: judging by title and snippet, rank 3 was preferred to both. Ranks 4 and 5 may never have been seen, so they tell us nothing. Such comparisons are safer than absolute labels.",
        diagram="""
rank 1   seen, skipped   |
rank 2   seen, skipped   |  3 preferred to 1 and 2
rank 3   CLICKED         |
rank 4   maybe not seen     no conclusion
rank 5   maybe not seen     no conclusion
""",
        topic="click-data", level=3),
    mcq("Two results take turns at rank 2 for the same query, in equal shares. The one with a large photo gets twice the clicks. Judges rate both pages as equally relevant. What best explains the clicks?",
        ["Presentation bias: the photo draws the eye to one of them",
         "Position bias: one of them was displayed higher up the page",
         "Judge bias: raters tend to give low grades to pages with photos",
         "Selection bias: only one of the two was shown to the users"], 0,
        "The rank was the same. What was different on the results page?",
        "Rank and judged relevance are equal, so the difference comes from the way the result looks. Correcting for position alone would leave this bias in the data.",
        topic="click-data", level=3),
    mcq("You need to know how much less often users look at rank 2 than at rank 1. Which experiment measures it most cleanly?",
        ["Swap ranks 1 and 2 for a random half of searches; compare a result's clicks",
         "Compare the average clicks on all results at rank 1 with those at rank 2",
         "Ask judges to grade the results at both ranks, and compare their grades",
         "Put the better result at rank 2 for one week, and count all of its clicks"], 0,
        "Keep the document the same and change only the rank.",
        "With a random swap, the same documents appear at both ranks, so the click ratio reflects the rank alone. Comparing average clicks by rank mixes position with quality, since better documents are usually ranked higher.",
        topic="click-data", level=3),
    out("""p_look = {1: 1.0, 2: 0.5, 5: 0.1}        # chance that a rank is seen
clicks = [("d1", 1)] * 6 + [("d2", 2)] * 4 + [("d3", 5)] * 1
raw, weighted = {}, {}
for doc, rank in clicks:
    raw[doc] = raw.get(doc, 0) + 1
    weighted[doc] = weighted.get(doc, 0) + 1 / p_look[rank]
print(max(raw, key=raw.get), max(weighted, key=weighted.get))
print(weighted["d3"])""",
        ["d1 d3\n10.0", "d1 d2\n10.0", "d1 d1\n0.1", "d3 d1\n10.0"], 0,
        "Each click is worth 1 divided by the chance that its rank was seen.",
        "Weighted totals: d1 = 6 x 1 = 6, d2 = 4 x 2 = 8, d3 = 1 x 10 = 10. The order turns round. But d3's win rests on a single click with a weight of 10: the correction removes bias on average and makes the estimate noisy.",
        topic="click-data", level=3),
    mcq("You train on clicks weighted by 1 / (chance that the rank was seen). Rank 40 has a chance of 0.002. Results swing widely between runs, so you cap the weight at 50. What does the cap do?",
        ["It cuts the variance, but lets some position bias back in",
         "It cuts the bias, but makes the variance a little higher",
         "It cuts both bias and variance, so a lower cap is better",
         "It changes neither, as weights matter only in proportion"], 0,
        "Without a cap, how much would one lucky click at rank 40 weigh?",
        "One click there would count as 500, so a handful of them decides the model. A cap limits their influence, at the cost of undervaluing clicks at deep ranks. The cap is a trade-off between bias and variance to be tuned.",
        topic="click-data", level=4),
    mcq("After direct answers are added to the results page, clicks per search drop by 15%. Which further evidence best tells you if users are better or worse off?",
        ["Whether users now rephrase and repeat their searches more or less often",
         "Whether the click-through rate at rank 1 fell more than the one at rank 2",
         "Whether the ranker's loss on last month's clicks has gone up or down",
         "Whether the pages in the results are now longer or shorter than before"], 0,
        "A satisfied user and one who gives up both leave without a click. What do they do next?",
        "Fewer clicks fit both stories. Users who failed tend to try again in other words, while satisfied users move on. Fewer repeated searches means that the answers work; more means that they get in the way.",
        topic="click-data", level=4),
    # --- online-tests
    mcq("Two rankers are compared by interleaving. What does a single user see for one search?",
        ["One list that mixes results from both rankers",
         "Two lists side by side, one from each ranker",
         "One list from a ranker that was picked by chance",
         "One list now, and the other ranker's list tomorrow"], 0,
        "The word means putting layers of two things together, like cards when you shuffle.",
        "The two rankings are merged into one ordinary-looking list. The system remembers which ranker supplied each result, and the clicks then vote for one or the other. Showing one ranker picked by chance is an A/B test.",
        topic="online-tests", level=1),
    tf("Scoring a ranker on saved queries with relevance judgements needs live users.",
       False,
       "Where do the queries and the labels come from?",
       "That is offline evaluation: the queries and labels are stored, so it can run at any time without risk to users. Online evaluation, such as an A/B test or interleaving, watches real users.",
       topic="online-tests", level=1),
    out("""runs = {"A": ["a", "b", "c", "d"], "B": ["b", "e", "a", "f"]}
shown = []
for first, second in [("A", "B"), ("B", "A")]:   # coin: who picks first
    for name in (first, second):
        # the ranker adds its best result that is not in the list yet
        shown.append(next(d for d in runs[name] if d not in shown))
print(shown)""",
        ["['a', 'b', 'e', 'c']", "['a', 'b', 'c', 'e']", "['a', 'b', 'b', 'e']", "['a', 'b', 'e', 'b']"], 0,
        "Two rounds with two picks each. In the second round B goes first.",
        "Round 1: A adds a, B adds b. Round 2: B goes first, b is taken, so it adds e; A has a and b in the list already, so it adds c. Clicks on a and c count for A, clicks on b and e for B.",
        diagram="""
round   picks first   picks second   list so far
  1       A: a           B: b         a b
  2       B: e           A: c         a b e c
""",
        topic="online-tests", level=2),
    fill("In an interleaving test, ranker A won 210 searches, ranker B won 90, and 300 were ties. Of the searches that had a winner, A won ____ percent (a whole number).",
         "70",
         "Leave the ties out of the divisor.",
         "210 / (210 + 90) = 0.7, or 70 percent. With two equally good rankers you would expect about 50 percent, so the test asks if 70 is too far from 50 to be luck.",
         topic="online-tests", level=2),
    mcq("Why does interleaving usually need far fewer searches than an A/B test to find the better of two rankers?",
        ["Each user compares both rankers at once, so user differences cancel",
         "Each user clicks more often, since a mixed list has more results in it",
         "It uses judges as well as clicks, so each search gives two signals",
         "It leaves out searches with no click, so its data has no noise in it"], 0,
        "In an A/B test, what else differs between the two groups apart from the ranker?",
        "Some people click a lot and some hardly ever. In an A/B test that spread lies between the groups and hides small effects. In interleaving the same person, with the same query, chooses between the two rankers.",
        analogy="Tasting two teas side by side against asking one crowd about tea A and another crowd about tea B.",
        topic="online-tests", level=3),
    out("""# clicks on A's results and on B's results, one pair per search
searches = [(5, 0), (0, 1), (0, 1), (1, 1)]
total_a = sum(a for a, b in searches)
total_b = sum(b for a, b in searches)
wins_a = sum(a > b for a, b in searches)
wins_b = sum(b > a for a, b in searches)
print(total_a, total_b, wins_a, wins_b)""",
        ["6 3 1 2", "6 3 2 2", "6 3 2 3", "5 2 1 2"], 0,
        "The first two numbers count clicks. The last two count searches, and a tie counts for nobody.",
        "A gets 6 clicks against 3, but 5 of them come from one search. Counted by search, B wins 2 to 1 with one tie. Interleaving usually scores each search as one vote, so that one heavy clicker cannot decide the test.",
        topic="online-tests", level=3),
    mcq("As a check, a ranker is interleaved with an exact copy of itself. The copy named A wins 64% of the decided searches, over 100,000 searches. What is the likeliest cause?",
        ["A always adds the first result, so it owns rank 1 in each list",
         "The number of searches is too small, so 64% is within the noise",
         "The users like A more, since its results are of a better quality",
         "The two copies agree too often, so most searches end in a tie"], 0,
        "What can still differ between two rankers that return the same results?",
        "Identical rankers must come out near 50%. If one of them always picks first, it is credited with the clicks that rank 1 attracts by position. A fair coin before each round removes this. Such a same-against-same check should come before any real comparison.",
        diagram="""
always A first:   A B A B    A owns rank 1 every time
coin per round:   A B ...    in about half of the lists
             or   B A ...    in the other half
""",
        topic="online-tests", level=4),
    mcq("Ranker B beats A clearly in interleaving. In the A/B test that follows, the group with B completes fewer searches successfully and leaves sooner. What fits both results?",
        ["B ranks better but answers more slowly, which interleaving cannot show",
         "B ranks worse, and interleaving is unable to compare the order of results",
         "A and B are equal, and both of the tests picked a winner by pure chance",
         "A ranks better, and interleaving always favours the newer of two rankers"], 0,
        "What do the two rankers share in interleaving that they do not share in an A/B test?",
        "Both users and rankers share one page in interleaving, so load time, layout and long-term habits are the same for both sides. An A/B test exposes the whole experience. Interleaving finds the better order; the A/B test decides on the launch.",
        topic="online-tests", level=4),
    # --- significance-choice
    mcq("A patent lawyer must find every earlier patent that could block a new one. Missing one is very costly, and she reads hundreds of results. Which measure matters most?",
        ["Recall at a deep cut-off", "Precision at the top rank", "Reciprocal rank of hits", "Click-through rate at 10"], 0,
        "What is the expensive mistake here?",
        "The costly error is a relevant patent that was not found, and recall measures just that. She is willing to read a lot, so the cut-off should be deep. Precision at 1 and reciprocal rank look only at the first good result.",
        topic="significance-choice", level=1),
    fill("Engines A and B are compared on 50 queries. A scores higher on 31 of them, and 4 are ties. B scores higher on ____ queries (a whole number).",
         "15",
         "Every query is a win for A, a win for B, or a tie.",
         "50 - 31 - 4 = 15. Counting wins per query is a simple first look beside the mean: it shows whether a gain is spread over many queries or comes from a few.",
         topic="significance-choice", level=1),
    tf("Engine A has a higher mean score than engine B on five test queries. This is enough to say that A is the better engine.",
       False,
       "Could one unusual query change the result?",
       "Scores jump around from query to query, so with five queries a single one can decide the mean. Another five queries might reverse the order. Use many more queries and check whether the difference could be luck.",
       topic="significance-choice", level=1),
    out("""old = [40, 90, 10, 70]        # NDCG x 100, per query
new = [45, 95, 15, 45]
diff = [n - o for n, o in zip(new, old)]
print(sum(diff) / len(diff), sum(d > 0 for d in diff))""",
        ["-2.5 3", "2.5 3", "-2.5 1", "-10.0 3"], 0,
        "Work out new minus old for each query first.",
        "The differences are 5, 5, 5 and -25: three queries improve and one collapses, so the mean falls by 2.5. The mean and the number of wins can point in opposite directions, and the query that collapsed deserves a look.",
        topic="significance-choice", level=2),
    mcq("Two engines are run on the same 100 queries. Why should the test compare them query by query (paired) and not as two separate groups of 100 scores?",
        ["Some queries are hard for both, and pairing removes that shared spread",
         "Pairing doubles the number of queries, which makes the averages larger",
         "Separate groups can be tested only if the engines use the same documents",
         "Pairing guarantees that the engine with the higher mean is significant"], 0,
        "Where does most of the spread in the 100 scores come from?",
        "Scores may range from 0 to 1 because queries differ in difficulty, while the engines differ by a few hundredths. Taking the difference on each query cancels its difficulty, so a real but small gain becomes visible.",
        diagram="""
query   A      B      B - A
q1      0.90   0.93   +0.03
q2      0.20   0.24   +0.04
q3      0.55   0.57   +0.02
spread across queries: large     of B - A: small
""",
        topic="significance-choice", level=2),
    out("""from itertools import product
diffs = [1, 2, 3, 1, 2]     # new minus old, per query (points)
seen = abs(sum(diffs))
# if the engines were equal, each sign could as well be reversed
totals = [sum(s * d for s, d in zip(signs, diffs))
          for signs in product([1, -1], repeat=len(diffs))]
extreme = sum(abs(t) >= seen for t in totals)
print(len(totals), extreme, extreme / len(totals))""",
        ["32 2 0.0625", "32 1 0.03125", "10 2 0.2", "32 5 0.15625"], 0,
        "How many ways are there to choose five signs, and which of them give a total as far from 0 as 9?",
        "2^5 = 32 sign patterns. Only all plus (9) and all minus (-9) are as extreme, so p = 2/32 = 0.0625. Even when the new engine wins on every query, five queries cannot get this two-sided test below 0.05.",
        topic="significance-choice", level=3),
    tf("You test 20 variants of a ranker, all of them truly just as good as the current one, each at the 5% level. On average, about one of them will look significantly different.",
       True,
       "How often does a test at the 5% level raise a false alarm?",
       "20 x 0.05 = 1 false alarm expected. Picking the best of many variants and quoting its p-value hides this. Correct for the number of tests, or confirm the winner on fresh queries.",
       topic="significance-choice", level=3),
    out("""searches = [900, 50, 50]        # how often each query is typed
old = [0.80, 0.40, 0.40]        # NDCG per query
new = [0.70, 0.60, 0.60]
def by_query(s):
    return sum(s) / len(s)
def by_search(s):
    return sum(n * x for n, x in zip(searches, s)) / sum(searches)
print(by_query(new) > by_query(old), by_search(new) > by_search(old))""",
        ["True False", "False True", "True True", "False False"], 0,
        "One of the averages is ruled by a single very common query.",
        "By query: 0.63 against 0.53, so new wins. By search: 0.69 against 0.76, so new loses, since the query behind 90% of the traffic got worse. Decide which one matches the goal, and report common and rare queries separately.",
        diagram="""
query     searches   old    new
common      900      0.80   0.70   worse
rare 1       50      0.40   0.60   better
rare 2       50      0.40   0.60   better
""",
        topic="significance-choice", level=3),
    mcq("On 30 queries, a new ranker gains 0.03 in NDCG, with a 95% confidence interval from -0.02 to 0.08. A gain of 0.02 would be worth shipping. What follows?",
        ["Undecided: no gain and a useful gain both fit, so test more queries",
         "Equal: the interval contains zero, so the rankers are equally good",
         "Ship: most of the interval lies above zero, so the gain is proven",
         "Reject: the interval contains zero, so no useful gain is possible"], 0,
        "Which true gains would not be surprising, given this interval?",
        "The interval holds 0 and even a small loss, but also gains well above 0.02. The result is not significant, which is not the same as equal: the test is too small to tell. More queries narrow the interval until it settles the question.",
        diagram="""
-0.02      0      0.02   0.03            0.08
  |--------+-------+------*---------------|
        no gain  worth   measured
                shipping
""",
        topic="significance-choice", level=4),
    mcq("A photo search fills the screen with a grid of 20 pictures. Logs show that users look over the whole grid and usually pick several pictures, about equally often from every place. Labels are yes or no. Which offline metric matches this use best?",
        ["Precision at 20, as a good picture is worth the same at any place",
         "Reciprocal rank, as what counts is the place of the first good one",
         "NDCG at 20, as the last picture in the grid is hardly ever noticed",
         "Recall at 1000, as users want every good picture that there is"], 0,
        "Each metric assumes something about how people look at results. Which assumption holds here?",
        "A metric carries a model of the user. Reciprocal rank assumes that people stop at the first hit, NDCG that attention fades with rank. Here place hardly matters, so the number of good pictures on the screen is what the user gets. Check this with data: in many grids some places draw more attention.",
        diagram="""
metric            assumes that users ...
reciprocal rank   stop at the first good result
NDCG              pay less attention further down
precision at k    look at all k places equally
""",
        topic="significance-choice", level=3),
]
