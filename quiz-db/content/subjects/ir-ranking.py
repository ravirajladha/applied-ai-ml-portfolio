from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ir-ranking"

TOPICS = [
    ("why-rank", "Why rank at all"),
    ("term-freq", "Term frequency and saturation"),
    ("idf", "Inverse document frequency"),
    ("length-norm", "Length normalisation"),
    ("bm25", "BM25 by hand"),
    ("query-likelihood", "Query likelihood and smoothing"),
    ("fields-boosts", "Fields and boosts"),
    ("feedback-expansion", "Relevance feedback and query expansion"),
    ("learning-to-rank", "Learning to rank"),
    ("diagnosis", "Diagnosing a bad ranking"),
]

LESSONS = {
    "why-rank": lesson(
        "A search box that only says 'match' or 'no match' leaves the reader with nothing or with thousands of "
        "pages. Ranking puts the most promising pages first, and that is what makes search usable.",
        ["A Boolean query gives a set: each document is in or out. AND asks for every word, OR for at least one.",
         "Each extra AND word can only shrink the set; each extra OR word can only grow it. Strict AND often "
         "returns too little, OR too much.",
         "A ranked search gives every candidate a score and sorts by it, so a document that has only some of the "
         "words can still appear, lower down.",
         "Yes/no conditions such as a city or a date range are filters. Typed words are matters of degree, so "
         "they are scored.",
         "A score only orders the results of one query. It is not a probability, and its size depends on the "
         "query's words."],
        example="""
query: monsoon trek kerala
  page P: monsoon trek kerala guide   3 of 3 words
  page Q: kerala trek                 2 of 3 words
  page R: monsoon umbrella            1 of 3 words

AND returns    P
OR returns     P, Q, R in no useful order
ranked search  1. P   2. Q   3. R
""",
        lang="text",
        trap="Joining all the words of a long question with AND. One unusual word that a good page happens to lack "
             "is enough to throw that page out."),
    "term-freq": lesson(
        "If a page mentions your word several times, it is probably more about it than a page that mentions it "
        "once. The question is how much more, and the answer is: less and less with every repeat.",
        ["Term frequency (tf) is the number of times a word occurs in one document.",
         "Raw tf is a poor score: 30 mentions do not make a page 30 times as useful, and repeats are easy to "
         "fake.",
         "Saturation means that each extra occurrence adds less than the one before.",
         "1 + log10(tf) slows the growth: every tenfold increase in tf adds 1. It never stops growing.",
         "tf x (k + 1) / (tf + k) is 1 for one occurrence and never passes k + 1, so each word has a ceiling."],
        example="""
k = 1
for tf in (1, 3, 7):
    print(tf, tf * (k + 1) / (tf + k))
# 1 1.0
# 3 1.5
# 7 1.75
""",
        trap="Scoring by the raw count. A page that repeats one query word many times then beats a page that has "
             "all the query words once."),
    "idf": lesson(
        "In the query 'the kabaddi final', the word 'the' tells you nothing and 'kabaddi' nearly everything. "
        "Inverse document frequency puts a number on that difference.",
        ["Document frequency (df) is the number of documents that contain the word. A document counts once, "
         "however often it repeats the word.",
         "A common formula is idf = log(N / df), with N the number of documents. A word in every document gets "
         "log(1) = 0.",
         "A tf-idf score adds up tf x idf (or a saturated tf x idf) over the query words, so one rare word can "
         "outweigh several common ones.",
         "The base of the logarithm multiplies every score by the same constant, so it does not change the "
         "order.",
         "idf belongs to the collection, not to a document: add or remove documents and it changes."],
        example="""
import math
N = 100_000
for word, df in [("final", 10_000), ("kabaddi", 10)]:
    print(word, math.log10(N / df))
# final 1.0
# kabaddi 4.0
""",
        trap="Adding up all occurrences to get df. A word used 40 times in one report and nowhere else has df 1, "
             "and it is a rare word."),
    "length-norm": lesson(
        "A 300-page manual contains almost any word a few times. Without a correction for length, it turns up "
        "in every search. Too strong a correction does the reverse and favours tiny pages.",
        ["Longer documents collect higher counts simply because they have more words.",
         "Dividing tf by the length is a full correction. It is usually too strong: a tiny page needs only one "
         "match to get a very high rate.",
         "BM25 compares the length L with the average length avg through the factor 1 - b + b x L / avg.",
         "The factor is 1 for an average document, above 1 for a longer one and below 1 for a shorter one. A "
         "larger factor lowers the score.",
         "b goes from 0 (ignore length) to 1 (full correction). 0.75 is a common starting value, not a law."],
        example="""
b, avg = 0.5, 400
for L in (200, 400, 1200):
    print(L, 1 - b + b * L / avg)
# 200 0.75
# 400 1.0
# 1200 2.0
""",
        trap="Multiplying the score by the length factor. In BM25 the factor stands below the line, next to k1, so a "
             "document with a larger factor gets a lower score, not a higher one."),
    "bm25": lesson(
        "BM25 joins the last three ideas in one formula: rare words count more, repeats count less and less, and "
        "length is corrected in part. You can work out a score with a pencil.",
        ["For each query word: idf x tf x (k1 + 1) / (tf + k1 x F), where F = 1 - b + b x L / avg. Add up the "
         "results over the query words.",
         "A query word that is not in the document has tf 0 and adds nothing.",
         "k1 sets how fast repeats stop helping: a small k1 flattens at once, a large one goes on rewarding "
         "repeats.",
         "One word can never add more than idf x (k1 + 1), however often it occurs.",
         "BM25 treats a document as a bag of words: it does not see the order of the words or how close they "
         "are."],
        example="""
k1, F = 1, 1        # F = 1: a document of average length
words = {"ola": (2, 6), "fare": (1, 2)}      # idf, tf
total = 0
for w, (idf, tf) in words.items():
    part = idf * tf * (k1 + 1) / (tf + k1 * F)
    total += part
    print(w, round(part, 2))
print(round(total, 2))
# ola 3.43
# fare 1.33
# 4.76
""",
        trap="Comparing BM25 numbers from two systems. Published variants differ in the idf and in constant "
             "factors, so the same documents get different scores."),
    "query-likelihood": lesson(
        "Here is another way to rank: treat each document as a small random writer and ask how likely it is to "
        "write your query. The one thing it needs is a rule for words the document does not have.",
        ["The simplest model of a document gives each word its share: count in the document / number of words in "
         "it.",
         "The score of a query is the product of the shares of its words. Documents are sorted by it.",
         "A missing word has share 0, and one 0 makes the product 0. Smoothing prevents that.",
         "Smoothing mixes in the word's share of the whole collection, for example w x P(word | doc) + "
         "(1 - w) x P(word | collection).",
         "Dirichlet smoothing uses (count + mu x P(word | collection)) / (L + mu), as if mu background words "
         "were added to each document."],
        example="""
query: metro pass        weight 0.8 / 0.2
                    in doc   in collection   mixed
  metro              0.05        0.010       0.042
  pass               0.00        0.005       0.001

without smoothing   0.05  x 0.00  = 0
with smoothing      0.042 x 0.001 = 0.000042
""",
        lang="text",
        trap="Leaving out the smoothing. A page with nine of ten query words then ties at 0 with a page that has "
             "none of them."),
    "fields-boosts": lesson(
        "A word in the title usually says more than the same word deep in the text. Fields let a search engine "
        "score the parts of a document separately, and boosts say how much each part counts.",
        ["A field is a named part of a document, such as title, body or tags, with its own counts and lengths.",
         "A boost is a number that multiplies a field's score: title boost 3 makes a title match count three "
         "times as much.",
         "A boost changes the order, not the set of results. To remove documents, use a filter.",
         "Field scores can be added, or only the best field can be kept. The choice can change the winner.",
         "If one word is scored separately in each field and the scores are added, it is rewarded as if it were "
         "several words."],
        example="""
query: paneer tikka        score = 4 x title + body

                       title   body   total
  "Paneer tikka"        1.5     2.0     8.0
  "My food diary"       0.0     5.0     5.0
""",
        lang="text",
        trap="Raising a boost until one query looks right. A very large title boost lets a weak title match beat "
             "a page whose text answers the question."),
    "feedback-expansion": lesson(
        "People type two or three words, and good pages may use others. Expansion adds words to the query, either "
        "from a list or from pages that already look right.",
        ["Query expansion adds related words, such as 'cab' for 'taxi', so that pages with other wording can "
         "match.",
         "Relevance feedback learns from results the user marks as good or bad, then searches again with a "
         "changed query.",
         "Pseudo-relevance feedback asks nobody: it assumes that the top few results are good and takes words "
         "from them.",
         "Query drift is the danger: words from off-topic pages pull the search to another subject.",
         "Added words usually get a lower weight than the user's own words."],
        example="""
query        python habitat
top pages    3 on the snake, 0 on the language
added words  forest 0.3, reptile 0.3
new query    python 1.0, habitat 1.0,
             forest 0.3, reptile 0.3
""",
        lang="text",
        trap="Assuming that more words always help. If the first results are about the wrong subject, the added "
             "words make the second search worse."),
    "learning-to-rank": lesson(
        "With BM25, title match, freshness and popularity on the table, setting the weights by hand gets hard. "
        "Learning to rank fits them from examples of good and bad results.",
        ["Each training row describes one query with one document: features such as the BM25 score or the page's "
         "age, plus a relevance grade.",
         "Pointwise learning predicts the grade of one document at a time, then sorts by the prediction.",
         "Pairwise learning takes two documents of the same query with different grades and learns which one "
         "belongs higher.",
         "Listwise learning looks at the whole result list of a query at once, not at single pages or pairs.",
         "Grades come from human judges or are guessed from clicks. Clicks are cheap, but they are a noisy sign of "
         "relevance."],
        example="""
query      page   bm25   age_days   grade
gst rate   d1     9.1       12        2
gst rate   d2     9.8     2100        0

pointwise: predict 2 for d1 and 0 for d2
pairwise:  learn "d1 above d2"
""",
        lang="text",
        trap="Using a feature that is known only after the search, such as how long this visitor then stayed on the "
             "page. Training looks excellent, but the value does not exist when the live results are sorted."),
    "diagnosis": lesson(
        "'The search is bad' is not something you can fix. 'For this query, page P beats page Q because of this "
        "word' is. A score is a sum, so it can be taken apart.",
        ["First check that the right page is matched at all. If it is not, the problem is in the words or the "
         "index, not in the weights.",
         "Then print the score of the wrong page and of the right page word by word, and look for the largest "
         "difference.",
         "A word that adds 0 everywhere is often written differently in the query and in the index, for example "
         "in its ending or its case.",
         "Change one setting at a time, and measure it on many queries with known good results.",
         "Look at the queries that got worse, not only at the average."],
        example="""
query: pan card lost
             pan    card   lost   total
  page P     0.9    0.8    0.0     1.7
  page Q     0.7    0.6    3.1     4.4
gap         +0.2   +0.2   -3.1    -2.7

Q is ahead because of one word: lost
""",
        lang="text",
        trap="Fixing the one query somebody complained about and shipping it. The same change touches every other "
             "query, and nobody looks at those until the next complaint."),
}

QUESTIONS = [
    # ---- why-rank ----
    mcq("A Boolean search (each document either matches the query or does not) for `train AND delay AND refund` "
        "returns 4,000 documents. What does ranking add to this result?",
        ["An order that puts the documents most likely to be useful first",
         "A guarantee that the first document fully answers the question",
         "Extra documents that have none of the three words in them",
         "A smaller index, since documents with low scores are deleted"], 0,
        "Think of the person who will read ten results, not 4,000.",
        "A match list treats all 4,000 documents alike. Ranking gives each one a score and sorts, so the few that "
        "get read are the most promising ones. It is a best guess, not a guarantee.",
        analogy="Like `ORDER BY` on top of a `WHERE`: the rows are the same, but page one becomes worth reading.",
        topic="why-rank", level=1),
    out("""
docs = ["cheap goa hotel", "goa beach", "cheap phone", "hotel in pune"]
q = {"cheap", "goa", "hotel"}
all_words = sum(q <= set(d.split()) for d in docs)
any_word = sum(bool(q & set(d.split())) for d in docs)
print(all_words, any_word)
""",
        ["1 4", "4 1", "1 3", "0 4"], 0,
        "`q <= s` asks whether every query word is in s; `q & s` keeps the shared words.",
        "Only the first text has all three words (AND), while every text has at least one of them (OR). One strict "
        "rule gives too little, the other gives everything.",
        question="AND asks for every query word, OR for at least one. What does this print?",
        diagram="""
                  cheap  goa  hotel   AND   OR
cheap goa hotel     x     x     x     yes   yes
goa beach                 x           no    yes
cheap phone         x                 no    yes
hotel in pune                   x     no    yes
""",
        topic="why-rank", level=1),
    tf("In a ranked search, a document can appear in the results although one of the query words is missing "
       "from it.", True,
       "A score can be built from the words that are there.",
       "Ranking adds up evidence. A document with three of four query words still collects a score from those "
       "three, and it usually lands below similar documents that have all four.",
       topic="why-rank", level=1),
    out("""
docs = [{"goa", "flight"}, {"goa", "flight", "refund"},
        {"refund", "form"}, {"goa", "beach"}]
q = {"goa", "flight", "refund"}
print([sum(len(q & d) >= m for d in docs) for m in (1, 2, 3)])
""",
        ["[4, 2, 1]", "[1, 2, 4]", "[2, 1, 1]", "[4, 3, 2]"], 0,
        "Count the shared words of each document first, then apply each limit.",
        "The documents share 2, 3, 1 and 1 words with the query. At least 1: all four. At least 2: two. At least "
        "3: one. The rule 'at least m words' sits between OR (m = 1) and AND (m = all).",
        question="A search keeps a document if it has at least m of the query words. How many documents are kept "
                 "for m = 1, 2 and 3?",
        diagram="""
                      shared   m=1   m=2   m=3
goa flight              2      yes   yes   no
goa flight refund       3      yes   yes   yes
refund form             1      yes   no    no
goa beach               1      yes   no    no
""",
        topic="why-rank", level=2),
    mcq("On a job site a user ticks the boxes 'Bengaluru' and 'posted this week', and types 'data engineer'. How "
        "should the search treat these inputs?",
        ["Ticked boxes as yes/no filters, typed words as a relevance score",
         "Typed words as yes/no filters, ticked boxes as a relevance score",
         "All of them as parts of one score, so a Delhi job can still appear",
         "All of them as strict filters, with the matches in a random order"], 0,
        "Which inputs are facts about a job, and which are a matter of degree?",
        "A job is in Bengaluru or it is not, and the user asked for it explicitly. How well a job fits 'data "
        "engineer' is a matter of degree, so it is scored and sorted.",
        topic="why-rank", level=2),
    tf("If the best result scores 14 for one query and 7 for another query under the same BM25 index, the first "
       "result is about twice as relevant as the second.", False,
       "What is a BM25 score a sum over?",
       "The score is a sum over the query's own words, weighted by their rarity. A longer query or a rarer word "
       "gives larger numbers without better results. Compare scores within one query only.",
       topic="why-rank", level=3),
    mcq("A team tested its search with queries of three to five words and then decided to hide every result that "
        "has a BM25 score below 8. Now many one-word queries return nothing. What is the reason?",
        ["The score is a sum over query words, so one word often stays below 8",
         "BM25 needs at least two words, so one-word queries always score 0",
         "One-word queries match fewer documents, which lowers every score",
         "The limit removes long documents, and one-word queries need those"], 0,
        "How many terms are added up for each kind of query?",
        "With one query word there is one contribution, and it has a ceiling. A fixed limit that suits longer "
        "queries therefore cuts off good results of short ones. Scores have no common scale between queries.",
        analogy="A pass limit of 40 points, set for a test with 100 points and then used for a test with 25.",
        topic="why-rank", level=3),
    mcq("A shop finds products that contain at least one query word and ranks them with BM25. By 'relevance' the "
        "results look good. When a user picks 'lowest price first' for 'gaming laptop bag', page one shows pens and "
        "stickers. What is the best explanation?",
        ["Weak one-word matches were always in the list, and the score hid them",
         "Sorting by price runs a new search in which the query words are lost",
         "BM25 gives cheap products higher scores, and the sort then doubles this",
         "The price sort only sees the first page, which holds the cheapest items"], 0,
        "What did the OR query return beyond the first page?",
        "The match list contains everything with 'gaming', 'laptop' or 'bag' in its text. Ordering by score keeps "
        "the weak matches at the bottom; ordering by price does not. Before such a sort, keep only strong "
        "matches, for example those with most of the query words.",
        topic="why-rank", level=4),
    # ---- term-freq ----
    mcq("What is the term frequency (tf) of the word 'metro' in a document?",
        ["How many times 'metro' occurs in that document",
         "How many documents contain 'metro' at least once",
         "How many times 'metro' occurs in all documents",
         "How many different words occur next to 'metro'"], 0,
        "It is a property of one word in one document.",
        "tf counts occurrences inside a single document. The number of documents with the word is the document "
        "frequency, which is used for a different purpose: judging how rare the word is.",
        topic="term-freq", level=1),
    out("""
text = "Dosa batter for one dosa or ten dosas"
words = text.lower().split()
print(words.count("dosa"))
""",
        ["2", "3", "1", "0"], 0,
        "`count` on a list compares whole items.",
        "Lower-casing makes 'Dosa' equal to 'dosa', which gives 2. 'dosas' is a different item in the list, so it "
        "is not counted unless plural endings are removed first.",
        question="What term frequency does this print?",
        topic="term-freq", level=1),
    tf("A page that mentions a query word 20 times is, in general, 20 times as relevant as a page that mentions "
       "it once, so the raw count can be used as the score without any change.", False,
       "Think about the 2nd mention, and then about the 20th.",
       "More mentions are evidence, but each repeat tells you less than the one before. Raw counts also reward "
       "long pages and pages that repeat a word on purpose.",
       analogy="A guest who says your name twenty times is not twenty times as good a friend.",
        topic="term-freq", level=1),
    mcq("BM25 is said to have term-frequency saturation. What does that mean?",
        ["Each further occurrence of a word adds less than the previous one",
         "Each word is counted once, and later occurrences are thrown away",
         "Counting stops as soon as the document reaches its length limit",
         "Words that occur in many documents have their counts set to zero"], 0,
        "Compare going from 1 to 2 occurrences with going from 50 to 51.",
        "The score still rises with every occurrence, but by smaller and smaller steps. Counting a word only once "
        "is the extreme case, not the usual one.",
        diagram="""
score
  |                 _______________  ceiling
  |          ___----
  |      _--
  |    /
  |  /
  +---------------------------------- tf
""",
        analogy="The first glass of water when you are thirsty helps a lot, the fifth hardly at all.",
        topic="term-freq", level=2),
    out("""
import math
print([1 + math.log10(tf) for tf in (1, 10, 100, 1000)])
""",
        ["[1.0, 2.0, 3.0, 4.0]", "[0.0, 1.0, 2.0, 3.0]", "[1.0, 10.0, 100.0, 1000.0]", "[1.0, 1.1, 1.2, 1.3]"], 0,
        "log10(1) is 0, and each factor of 10 adds the same amount.",
        "Multiplying the count by 10 adds just 1 to the weight, so 1,000 mentions weigh 4 times as much as one "
        "mention, not 1,000 times. The 1 in front keeps a single mention from getting weight 0.",
        question="A common way to dampen counts is 1 + log10(tf). What does this print?",
        topic="term-freq", level=2),
    out("""
docs = {"A": [1, 1], "B": [20, 0]}     # counts of the 2 query words
def damped(tf, k=0.5):
    return tf * (k + 1) / (tf + k)     # never above k + 1
raw = {d: sum(c) for d, c in docs.items()}
sat = {d: sum(damped(t) for t in c) for d, c in docs.items()}
print(max(raw, key=raw.get), max(sat, key=sat.get))
""",
        ["B A", "B B", "A B", "A A"], 0,
        "With the dampened counts, how much can one word give at most?",
        "Raw counts give A 2 and B 20, so B wins. Dampened, one occurrence is worth 1, so A gets 2, while B's "
        "single word stays below its ceiling of 1.5. A has both query words, and now it is first.",
        question="Two equally rare query words, two documents. Which document wins with raw counts, and which with "
                 "dampened counts?",
        topic="term-freq", level=2),
    fill("A ranker uses tf / (tf + 2) as the weight of a word that occurs tf times. The weight can approach 1 but "
         "never reach it. For the weight to be exactly 0.75, the word must occur ____ times (a whole number).", "6",
         "Set tf / (tf + 2) equal to 3/4 and solve.",
         "tf = 0.75 x (tf + 2) gives 0.25 x tf = 1.5, so tf = 6. Half of the ceiling is reached at tf = 2, the "
         "constant itself; the next quarter already takes four more occurrences.",
         diagram="""
tf        0     2     6     14
weight    0    1/2   3/4    7/8
steps       +2    +4    +8
""",
         topic="term-freq", level=3),
    out("""
import math
tf, k = 1_000_000, 1.2
log_weight = 1 + math.log10(tf)
ratio_weight = tf * (k + 1) / (tf + k)
print(log_weight > k + 1, ratio_weight > k + 1)
""",
        ["True False", "False False", "True True", "False True"], 0,
        "Rewrite the ratio as (k + 1) x tf / (tf + k). How large can the last part get?",
        "The logarithm gives 7 and would go on growing. The ratio tf / (tf + k) is always below 1, so the second "
        "weight stays under k + 1 = 2.2. Both dampen repeats, but only the ratio puts a ceiling on one word.",
        question="Two ways to dampen a count, tried on a page that repeats a word a million times. What does this "
                 "print?",
        topic="term-freq", level=3),
    mcq("A search over product titles of about six words scores a word by idf x tf x (k1 + 1) / (tf + k1), with no "
        "length correction. Moving k1 from 0.5 to 2 changes almost none of the rankings. Why?",
        ["Nearly every tf is 1, and for tf = 1 the count part is 1 for any k1",
         "Titles are so short that every idf is 0, so no setting has any effect",
         "k1 only changes the weight of words that are missing from the title",
         "k1 multiplies all scores alike, so it can never alter a ranking"], 0,
        "Put tf = 1 into the formula.",
        "For tf = 1 the count part is (k1 + 1) / (1 + k1) = 1, whatever k1 is. Saturation can only matter where "
        "words repeat, as in long texts. For titles, the idf values and the number of matched words decide.",
        topic="term-freq", level=4),
    # ---- idf ----
    mcq("Someone searches a news archive for 'the monsoon forecast'. Which word should count least in the ranking, "
        "and why?",
        ["'the', because nearly every article has it, so it separates nothing",
         "'monsoon', because it is found in few articles and so is a weak clue",
         "'forecast', because it comes last and later words always matter less",
         "None of them, because all the words of a query are equally useful"], 0,
        "Which word would leave you with almost the whole archive?",
        "A word that is in nearly every article cannot tell a good article from a bad one. The rarer a word is in "
        "the collection, the more a match on it says.",
        analogy="Describing a suspect as 'has two eyes' against 'has a snake tattoo on the left hand'.",
        topic="idf", level=1),
    fill("Inverse document frequency can be defined as idf = log10(N / df), where N is the number of documents and "
         "df the number of documents that contain the word. For N = 50,000 and df = 50 the idf is ____ (a whole "
         "number).", "3",
         "First do the division, then count the zeros.",
         "50,000 / 50 = 1,000, and log10(1,000) = 3. A word in all 50,000 documents would get log10(1) = 0.",
         topic="idf", level=1),
    out("""
docs = ["chai chai chai", "chai samosa", "samosa chutney", "samosa"]
for word in ("chai", "samosa"):
    print(word, sum(word in d.split() for d in docs))
""",
        ["chai 2\nsamosa 3", "chai 4\nsamosa 3", "chai 1\nsamosa 1", "chai 3\nsamosa 2"], 0,
        "Each document answers yes or no.",
        "'chai' occurs 4 times but in only 2 documents; 'samosa' is in 3. Document frequency counts documents, so "
        "'chai' is the rarer word here and gets the larger idf.",
        question="Document frequency is the number of documents that contain a word. What does this print?",
        diagram="""
                 chai   samosa
document 1         3       0
document 2         1       1
document 3         0       1
document 4         0       1
occurrences        4       3
documents (df)     2       3
""",
        topic="idf", level=1),
    out("""
import math
N = 64
df = {"payment": 16, "failed": 8, "upi": 1}
idf = {w: math.log2(N / n) for w, n in df.items()}
docs = {"A": ["payment", "failed"], "B": ["upi"]}
print({d: sum(idf[w] for w in ws) for d, ws in docs.items()})
""",
        ["{'A': 5.0, 'B': 6.0}", "{'A': 2.0, 'B': 1.0}", "{'A': 24.0, 'B': 1.0}", "{'A': 5.0, 'B': 0.0}"], 0,
        "64 = 2 to the power 6; 64 / 16 = 4 and 64 / 8 = 8.",
        "The idf values are 2, 3 and 6. A has two of the three query words and gets 5; B has only the rarest one "
        "and gets 6. With idf, which words match can matter more than how many.",
        question="Query: 'upi payment failed'. Each document is scored by the sum of idf = log2(N / df) over the "
                 "query words it has. What does this print?",
        topic="idf", level=2),
    mcq("A ranker scores a document by adding tf x log(N / df) over the query words. A colleague replaces the "
        "natural logarithm by log base 10 everywhere. What happens to the order of the results?",
        ["Nothing changes, because every score is divided by the same number",
         "Rare words gain weight, because base 10 stretches the large values",
         "Common words gain weight, because base 10 shrinks the small values",
         "Long documents rise, because their sums have more words to rescale"], 0,
        "How do you turn a natural logarithm into a base-10 one?",
        "log10(x) = ln(x) / ln(10), so each term and therefore each sum is divided by 2.303. The numbers change "
        "and the order does not. This is also why scores from different systems cannot be compared directly.",
        topic="idf", level=2),
    tf("With idf = log(N / df), adding a million new documents that do not contain the word 'kabaddi' raises the "
       "idf of 'kabaddi'.", True,
       "Which of the two numbers in the formula moves?",
       "N grows and df stays the same, so N / df and its logarithm grow. The weight of a word belongs to the "
       "collection, so it can change although no document with the word was touched.",
       topic="idf", level=2),
    out("""
import math
N = 100
signs = []
for df in (10, 50, 90):
    v = math.log((N - df + 0.5) / (df + 0.5))
    signs.append("zero" if v == 0 else "plus" if v > 0 else "minus")
print(*signs)
""",
        ["plus zero minus", "plus plus plus", "minus zero plus", "plus plus zero"], 0,
        "A logarithm is 0 at 1. When is the fraction exactly 1?",
        "The fraction compares documents without the word to documents with it. Above half of the collection it "
        "drops below 1 and the logarithm turns negative, so matching such a word would LOWER a score. A common "
        "fix is to add 1 inside the logarithm.",
        question="One published idf variant is ln((N - df + 0.5) / (df + 0.5)). What is its sign for a word in 10, "
                 "50 and 90 of 100 documents?",
        diagram="""
df    fraction       logarithm
10    90.5 / 10.5    above 0
50    50.5 / 50.5    0
90    10.5 / 90.5    below 0
""",
        topic="idf", level=3),
    tf("Documents are scored by adding idf x count part over the query words, where the count part does not use the "
       "idf. For a query of one single word, replacing its idf by any other positive number leaves the order of the "
       "results unchanged.", True,
       "Write down the scores of two documents and look at what they share.",
       "Every score is the same idf times the document's own count part, so the idf is a common factor. idf only "
       "decides something when words compete with each other, that is, from two query words on.",
       topic="idf", level=3),
    mcq("A news index is split by year over ten machines. Each machine computes idf from its own articles, and the "
        "ten result lists are merged by score. For 'vaccine booking', weak articles from a year in which 'vaccine' "
        "was hardly used come out on top. Why?",
        ["In that year's part the word is rare, so its idf and the scores are higher",
         "That machine holds fewer articles, so each score is divided by less",
         "Older articles are shorter on average, and idf rewards short articles",
         "Merging adds up the ten scores, so words from quiet years count double"], 0,
        "Which number in the score depends on where the article is stored?",
        "The same text would get a different score on another machine, because df and N are local. Merged scores "
        "are only comparable with shared statistics: collect df and N over all parts first, or spread articles "
        "at random so that the local values are similar.",
        diagram="""
part 2015   vaccine in    20 of 100,000   idf high
part 2021   vaccine in 9,000 of 100,000   idf low
                    |
            merge by score  ->  2015 looks better
""",
        topic="idf", level=4),
    # ---- length-norm ----
    mcq("Why do ranking formulas correct for the length of a document?",
        ["A long text has room for more matches, relevant or not",
         "A long text takes more time to read from the disk",
         "A long text always covers its subject less well",
         "A long text has fewer different words than a short one"], 0,
        "Imagine searching for a word in a text message and in a 500-page book.",
        "The more words a text has, the more likely it is to contain any given word, and to contain it often. "
        "Without a correction, long documents would crowd the top of many searches.",
        analogy="A bigger net catches more fish, and more old boots as well.",
        topic="length-norm", level=1),
    out("""
docs = {"note": (3, 100), "report": (6, 1000)}   # matches, length
raw = {d: m for d, (m, n) in docs.items()}
rate = {d: m / n for d, (m, n) in docs.items()}
print(max(raw, key=raw.get), max(rate, key=rate.get))
""",
        ["report note", "note report", "report report", "note note"], 0,
        "Compare 3 with 6, then 3 in 100 with 6 in 1,000.",
        "The report has more matches (6 against 3), but the note has 3 per 100 words against 0.6 per 100 for the "
        "report. The note is far more about the subject for its size.",
        question="Which document wins by number of matches, and which by matches per word?",
        topic="length-norm", level=1),
    fill("Length corrections often use the ratio of a document's length to the average length. A collection has "
         "three documents of 100, 100 and 400 words. For the longest one the ratio is ____ (a whole number).", "2",
         "Work out the average of the three lengths first.",
         "The average is 600 / 3 = 200 words, and 400 / 200 = 2: this document is twice as long as the average "
         "one. A ratio of 1 would mean exactly average.",
         topic="length-norm", level=1),
    out("""
b, avg = 0.75, 100
print([round(1 - b + b * L / avg, 2) for L in (100, 200, 20)])
""",
        ["[1.0, 1.75, 0.4]", "[1.0, 2.0, 0.2]", "[0.75, 1.5, 0.15]", "[1.0, 0.62, 4.0]"], 0,
        "Start with the document of average length: both parts add up to 1.",
        "An average document gets 0.25 + 0.75 = 1. Twice the length gives 0.25 + 1.5 = 1.75, not 2, because only "
        "three quarters of the difference count. A fifth of the length gives 0.25 + 0.15 = 0.4.",
        question="BM25 corrects for length with the factor 1 - b + b x L / avg, where L is the document's length. "
                 "What does this print?",
        diagram="""
factor
 1.75 |              *
 1.00 |       *
 0.40 | *
      +-+-----+------+---  L
        20   100    200
""",
        topic="length-norm", level=2),
    tf("BM25 uses the length factor 1 - b + b x L / avg. With b = 0, if two documents contain the only query word "
       "equally often, the longer one still gets a lower score.", False,
       "Put b = 0 into the factor.",
       "With b = 0 the factor is 1 for every document, so the length drops out and the two scores are equal. A "
       "penalty for the longer document needs b above 0.",
       topic="length-norm", level=2),
    mcq("A ranker divides the number of matches by the document's length. For the query 'pune', a page with only "
        "the words 'Contact: Pune office' beats an 800-word guide to Pune with 30 mentions. What is the usual "
        "remedy?",
        ["Correct for length only in part, so that very short pages gain less",
         "Stop correcting for length, so that the page with most matches wins",
         "Divide by the squared length, so that long guides are treated fairly",
         "Remove 'pune' from the query, since it is found in both of the pages"], 0,
        "1 in 3 words against 30 in 800: is the correction too weak or too strong?",
        "Full division gives 0.33 against 0.04, which is far too kind to tiny pages. No correction at all brings "
        "back the bias for long pages. BM25 blends the two with its parameter b.",
        topic="length-norm", level=2),
    mcq("In collection A, long documents say the same thing in more words. In collection B, long documents are "
        "manuals that cover many subjects, each as thoroughly as a short page would. How should the length "
        "correction differ?",
        ["Stronger in A, where extra words add nothing; weaker in B",
         "Stronger in B, where every subject is diluted; weaker in A",
         "Equally strong in both, since only the word count matters",
         "Switched off in both, since long texts are always better"], 0,
        "For which collection is extra length a sign of padding?",
        "If length is padding, higher counts are not real evidence and should be discounted. If length comes from "
        "covering more subjects, a manual that answers the query should not lose for having other chapters. That "
        "is why b is tuned per collection.",
        topic="length-norm", level=3),
    out("""
def score(tf, L, b, k1=1, avg=200):
    return tf / (tf + k1 * (1 - b + b * L / avg))
docs = {"short": (2, 50), "long": (5, 400)}     # tf, length
print(*[max(docs, key=lambda d: score(*docs[d], b)) for b in (0, 1)])
""",
        ["long short", "short long", "long long", "short short"], 0,
        "For b = 0 the length plays no part. For b = 1 the factors are 0.25 and 2.",
        "b = 0: 2/3 against 5/6, so the long document wins on its higher count. b = 1: 2 / 2.25 = 0.89 against "
        "5 / 7 = 0.71, and the short one wins. The same documents, another b, another order.",
        question="One query word, two documents. Which document wins without a length correction (b = 0), and which "
                 "with the full one (b = 1)?",
        diagram="""
b    short (tf 2)             long (tf 5)
0    2 / (2 + 1)    = 0.67    5 / (5 + 1) = 0.83
1    2 / (2 + 0.25) = 0.89    5 / (5 + 2) = 0.71
""",
        topic="length-norm", level=3),
    mcq("A help index has pages of 50 to 300 words, 120 on average. Someone adds a few giant log files, and the "
        "average length jumps to 2,000 words. BM25 uses the factor 1 - b + b x L / avg with b = 0.75. What "
        "happens among the normal pages?",
        ["They all count as very short, so length hardly separates them now",
         "They all count as very long, so each of them is heavily penalised",
         "Nothing, because the giant files never match the same queries",
         "Nothing, because b was not changed and it alone sets the effect"], 0,
        "Work out the factor for 50 and for 300 words, with each average.",
        "Before, the factor ran from 0.56 to 2.13. Now it runs from 0.27 to 0.36, so the correction between normal "
        "pages has nearly vanished. The average is shared by all documents; keep odd content in an index or field "
        "of its own.",
        analogy="When a billionaire moves into a village, the average income suddenly makes everybody else look poor.",
        topic="length-norm", level=4),
    # ---- bm25 ----
    mcq("BM25 is a widely used formula for ranking documents by keywords. Which three things does it combine?",
        ["Count of a word in the document, rarity of the word, document length",
         "Order of the query words, date of the document, document length",
         "Count of a word in the document, meaning of the word, reader's history",
         "Rarity of the word, number of links to the document, its file size"], 0,
        "All three can be found by counting words.",
        "BM25 needs only word counts: how often a query word occurs in the document, how many documents have it, "
        "and how long the document is compared with the average. It knows nothing about meaning, links or readers.",
        topic="bm25", level=1),
    tf("BM25 adds up one contribution for each query word that a document contains. A document with none of the "
       "query words therefore scores 0.", True,
       "What is the sum of no terms?",
       "Words that are absent have a count of 0 and add nothing. A page that says the same thing in other words "
       "also gets 0, which is the main weakness of keyword ranking.",
       topic="bm25", level=1),
    fill("BM25 adds one contribution per query word. For the query 'aadhaar address change', a page gets 2.5 from "
         "'aadhaar' and 1.5 from 'change', and it does not contain 'address'. Its score is ____ (a whole number).",
         "4",
         "A missing word is not punished; it just adds nothing.",
         "2.5 + 0 + 1.5 = 4. A page that has 'address' as well would collect a third contribution, and that is "
         "how BM25 favours pages with more of the query words.",
         topic="bm25", level=1),
    out("""
idf, tf, L, avg = 2, 3, 200, 100
k1, b = 2, 0.5
length = 1 - b + b * L / avg
print(idf * tf * (k1 + 1) / (tf + k1 * length))
""",
        ["3.0", "3.6", "6.0", "1.0"], 0,
        "Work out the length factor first: the document is twice as long as the average.",
        "The length factor is 0.5 + 0.5 x 2 = 1.5. Then 2 x 3 x 3 / (3 + 2 x 1.5) = 18 / 6 = 3.0. At average length "
        "the same count would give 18 / 5 = 3.6, and the raw product idf x tf would be 6.",
        question="The BM25 score of one query word, by hand. What does this print?",
        diagram="""
       tf x (k1 + 1)            3 x 3
idf x ---------------- = 2 x ----------- = 3.0
      tf + k1 x length       3 + 2 x 1.5
""",
        topic="bm25", level=2),
    mcq("In BM25 the count part of the score is tf x (k1 + 1) / (tf + k1) for a document of average length. What "
        "changes when you raise k1 from 0.5 to 3?",
        ["Repeats of a word go on adding to the score for longer",
         "Repeats of a word stop adding to the score much sooner",
         "Rare words gain weight compared with the common words",
         "Long documents are corrected less than the short ones"], 0,
        "Work out tf = 1 and tf = 5 for both values.",
        "For tf = 5 the count part rises from 1.36 to 2.5, while for tf = 1 it is 1 in both cases. A larger k1 "
        "means later saturation. Rarity is the job of idf, and length is the job of b.",
        diagram="""
count part
tf           1      2      5     20
k1 = 0.5   1.00   1.20   1.36   1.46
k1 = 3     1.00   1.60   2.50   3.48
""",
        topic="bm25", level=2),
    tf("Of two documents with the same length and the same word counts, plain BM25 scores the one higher in which "
       "the query words stand next to each other.", False,
       "Which inputs does the formula have?",
       "BM25 sees counts, document frequencies and lengths, not positions, so the two scores are equal. To reward "
       "'power bank' as a phrase, add a separate phrase or proximity score.",
       topic="bm25", level=2),
    fill("In BM25 one query word contributes idf x tf x (k1 + 1) / (tf + k1) to a document of average length. With "
         "idf = 2 and k1 = 1.5, the contribution approaches ____ (a whole number) as tf grows without limit.", "5",
         "What does tf / (tf + k1) tend to?",
         "tf / (tf + k1) tends to 1, which leaves idf x (k1 + 1) = 2 x 2.5 = 5. No amount of repetition of this "
         "word can bring in more, so repeating one word cannot outweigh everything else.",
         analogy="A contest in which each judge can give at most 5 points: one keen judge cannot decide it alone.",
        topic="bm25", level=3),
    out("""
idf, k1 = 2.0, 0
print([idf * tf * (k1 + 1) / (tf + k1) for tf in (1, 5, 50)])
""",
        ["[2.0, 2.0, 2.0]", "[2.0, 10.0, 100.0]", "[0.0, 0.0, 0.0]", "[1.0, 0.2, 0.02]"], 0,
        "With k1 = 0, what is left above and below the line?",
        "tf cancels and only idf remains: the word is either there or not. k1 = 0 switches counts off, and with "
        "them the length factor, which k1 multiplies. At the other end, as k1 grows without limit, the count part "
        "tf x (k1 + 1) / (tf + k1) approaches the raw count tf.",
        question="BM25's count part with k1 set to 0. What does this print?",
        topic="bm25", level=3),
    out("""
idf = {"tatkal": 3, "railway": 1}
docs = {"A": {"tatkal": 1, "railway": 1},
        "B": {"railway": 4}, "C": {"tatkal": 4}}
def score(doc, k1=1):
    return sum(idf[w] * tf * (k1 + 1) / (tf + k1)
               for w, tf in doc.items())
print([round(score(d), 1) for d in docs.values()])
""",
        ["[4.0, 1.6, 4.8]", "[4.0, 4.0, 12.0]", "[2.0, 1.6, 1.6]", "[4.0, 4.8, 1.6]"], 0,
        "For k1 = 1 the count part is 1 for tf = 1. What is it for tf = 4?",
        "The count part is 1 for tf = 1 and 8 / 5 = 1.6 for tf = 4. A gets 3 + 1 = 4, B 1 x 1.6, C 3 x 1.6 = 4.8. "
        "So C beats A although it lacks one query word: BM25 leans towards pages with all the words but does not "
        "require it.",
        question="Query 'tatkal railway', all documents of average length. What are the BM25 scores of A, B and C?",
        diagram="""
      tatkal (idf 3)   railway (idf 1)   score
A       3 x 1.0           1 x 1.0         4.0
B          -              1 x 1.6         1.6
C       3 x 1.6              -            4.8
""",
        topic="bm25", level=3),
    mcq("Some search libraries leave out the factor (k1 + 1) in BM25 and score a word as idf x tf / (tf + k1 x F), "
        "where F is the length factor. How does that change the ranking for a query?",
        ["Not at all, because every document's score shrinks by the same factor",
         "Repeated words lose their ceiling, so documents that repeat them rise",
         "Long documents fall, because their length factor is no longer balanced",
         "Rare words count for less, because idf is no longer multiplied by k1"], 0,
        "Does the left-out factor depend on the document?",
        "(k1 + 1) is the same for every word and every document, so it comes out of the sum. The order stays, but "
        "the numbers differ: a score limit or a sum with another signal, tuned on one variant, breaks on the "
        "other.",
        topic="bm25", level=3),
    mcq("BM25 scores a word as idf x tf x (k1 + 1) / (tf + k1 x (1 - b + b x L / avg)), with k1 = 1.2 and b = 0.75. "
        "A relevant report mentions the rare query word once and is 50 times as long as the average document. "
        "What goes wrong?",
        ["Its count part falls to about 0.05, almost like having no match at all",
         "Its count part goes above k1 + 1, so it beats every shorter document",
         "Its idf falls with its length, so the rare word is treated as common",
         "Its score turns negative, so it ranks below documents without the word"], 0,
        "Put tf = 1 and L / avg = 50 into the formula.",
        "The length factor is 0.25 + 37.5 = 37.75, and 2.2 / (1 + 45.3) = 0.048. A real match is worth nearly "
        "nothing. Ways out: split very long documents, lower b, or use a variant that adds a small constant for "
        "every word that is present.",
        topic="bm25", level=4),
    mcq("A home-made BM25 has this scoring line. `dl` is the length of the document, `avg` the average length. The "
        "other parts of the program are correct. What will users notice?",
        ["Long documents with a few chance matches rise to the top",
         "Short documents with a single match rise to the top",
         "Documents that repeat a word rise without any ceiling",
         "Documents of average length get wrong scores, others not"], 0,
        "What happens to the denominator when dl gets larger?",
        "The ratio is upside down: it should be `dl / avg`. As written, a longer document gets a smaller "
        "denominator and so a higher score. For dl = avg both forms give 1, so a test with equal lengths passes: "
        "test with a short and a long document.",
        code="s += idf[w] * tf * (k1 + 1) / (tf + k1 * (1 - b + b * avg / dl))", lang="text",
        topic="bm25", level=4),
    # ---- query-likelihood ----
    mcq("Query-likelihood ranking builds a small language model, a table of word probabilities, from each document. "
        "By what does it then sort the documents?",
        ["The probability that the document's model produces the query",
         "The probability that the document has no spelling mistakes",
         "The number of documents that a word of the query is found in",
         "The number of words the document and the query do not share"], 0,
        "The document is the writer. What is it asked to write?",
        "A document in which the query words make up a large share of the text is a likely source of that query, so "
        "it ranks high. It is a different road to a result much like tf-idf ranking.",
        analogy="You find a note that says 'yorker, googly' and ask which of your friends is most likely to have "
                "written it.",
        topic="query-likelihood", level=1),
    out("""
doc = "train late train full".split()
p = 1
for word in ["train", "late"]:
    p *= doc.count(word) / len(doc)
print(p)
""",
        ["0.125", "0.75", "0.5", "0.0625"], 0,
        "What share of the four words is 'train', and what share is 'late'?",
        "'train' is 2 of 4 words and 'late' 1 of 4: 0.5 x 0.25 = 0.125. The probabilities are multiplied, because "
        "the document has to produce the first word and the second one.",
        question="The probability of a query is the product of its words' shares in the document. What does this "
                 "print?",
        topic="query-likelihood", level=1),
    tf("If a word's probability is simply its share of the document's words, then a document that lacks one of five "
       "query words gets probability 0 for the whole query.", True,
       "The five shares are multiplied.",
       "One factor of 0 makes the product 0, however well the other four words fit. Smoothing gives the missing "
       "word a small probability above 0, so a near miss still ranks above a page with nothing in common.",
       analogy="One missing item on your shopping list should lower a shop's rating, not set it to zero.",
        topic="query-likelihood", level=1),
    out("""
w = 0.5
in_doc = {"metro": 0.10, "strike": 0.0}
in_all = {"metro": 0.02, "strike": 0.004}
for q in in_doc:
    print(q, round(w * in_doc[q] + (1 - w) * in_all[q], 3))
""",
        ["metro 0.06\nstrike 0.002", "metro 0.12\nstrike 0.004", "metro 0.05\nstrike 0.0", "metro 0.1\nstrike 0.004"],
        0,
        "Half of one number plus half of the other, for each word.",
        "0.05 + 0.01 = 0.06 for 'metro' and 0 + 0.002 = 0.002 for 'strike'. The missing word now costs a factor "
        "but no longer wipes out the product.",
        question="Smoothing mixes a word's share of the document with its share of the whole collection. What does "
                 "this print?",
        topic="query-likelihood", level=2),
    mcq("In query-likelihood ranking, a query word that a document lacks gets a small probability from a background "
        "model. Where do the background probabilities usually come from?",
        ["The word's share of all the words in the whole collection",
         "The same fixed number for every word of the vocabulary",
         "The word's share of the words in the user's own query",
         "The word's share of the words in the best document"], 0,
        "Which body of text says how common a word is in general?",
        "The collection is a large sample of how often each word is used. A common word then gets a larger "
        "background probability than a rare one. A single fixed number would treat 'and' and 'aadhaar' alike.",
        topic="query-likelihood", level=2),
    fill("Dirichlet smoothing estimates a word's probability in a document of L words as (count + mu x p) / (L + "
         "mu), where p is the word's share of the whole collection. With mu = 2,000 and p = 0.003, the word is "
         "treated as if it occurred ____ extra times in the document (a whole number).", "6",
         "Which term is added to the count?",
         "mu x p = 2,000 x 0.003 = 6. It is as if 2,000 words of average text were pasted into each document, 6 of "
         "which are this word. Even a document without it has a count above 0.",
         topic="query-likelihood", level=2),
    out("""
mu = 100
for L in (100, 1900):
    from_doc = L / (L + mu)
    print(round(from_doc, 2), round(1 - from_doc, 2))
""",
        ["0.5 0.5\n0.95 0.05", "0.5 0.5\n0.05 0.95", "0.95 0.05\n0.5 0.5", "1.0 0.0\n1.0 0.0"], 0,
        "Compare mu with each document length.",
        "The smoothed value is a mix of the document's own share (weight L / (L + mu)) and the collection's share. "
        "A 100-word page is judged half on its own words, a 1,900-word page almost entirely: a longer text is a "
        "larger sample, so it needs less help.",
        question="In Dirichlet smoothing, (count + mu x p) / (L + mu), how much weight do the document and the "
                 "collection get for a short and for a long document?",
        topic="query-likelihood", level=3),
    tf("Query likelihood scores a word as 0.5 x its share of the document + 0.5 x its share of the collection, and "
       "multiplies over the query. A rare word (0.02% of the collection) and a common one (2%) each make up 5% of a "
       "page. As the formula has no idf, both matches raise the page's score by the same factor, compared with a page "
       "that lacks the word.", False,
       "For each word, divide the value of the page that has it by the value of a page that does not.",
       "Common word: (0.05 + 0.02) / 0.02 = 3.5. Rare word: (0.05 + 0.0002) / 0.0002 = 251. A missing word falls back "
       "to its share of the collection, which is tiny for a rare word, so having it matters far more. The effect of "
       "idf comes in through the smoothing.",
       topic="query-likelihood", level=3),
    out("""
docs = {"A": [0.01, 0.01, 0.01], "B": [0.10, 0.10, 0.00]}
background = 0.001
winners = []
for w in (0.99, 0.5):
    score = {}
    for d, ps in docs.items():
        score[d] = 1
        for p in ps:
            score[d] *= w * p + (1 - w) * background
    winners.append(max(score, key=score.get))
print(*winners)
""",
        ["A B", "B A", "B B", "A A"], 0,
        "Which factor does the missing word contribute when w is 0.99, and when it is 0.5?",
        "w = 0.99: the missing word costs B a factor of 0.00001, and A wins. w = 0.5: it costs 0.0005, and B's two "
        "strong words more than make up for that. A weight near 1 acts almost like AND; a lower one "
        "forgives missing words, which suits long queries.",
        question="Each list holds the shares of the three query words in a document. They are mixed "
                 "as w x document + (1 - w) x background. Which document wins for "
                 "w = 0.99, and which for w = 0.5?",
        diagram="""
        A (three weak)       B (two strong, one missing)
0.99    0.00991^3 = 9.7e-7   0.099^2  x 0.00001 = 9.8e-8
0.50    0.0055^3  = 1.7e-7   0.0505^2 x 0.0005  = 1.3e-6
""",
        topic="query-likelihood", level=4),
    # ---- fields-boosts ----
    mcq("Search engines often give a match in the title more weight than a match in the body text. What is the "
        "reason?",
        ["A title is a short summary, so its words tend to name the subject",
         "A title is stored first, so its words can be read more quickly",
         "A title has more words, so a match in it is less of an accident",
         "A title never repeats the body, so a match in it counts as new"], 0,
        "What does an author choose the words of a title for?",
        "A page that has 'visa' in its title is probably about visas. A page with 'visa' somewhere in 2,000 words "
        "may only mention it in passing.",
        topic="fields-boosts", level=1),
    out("""
pages = {"A": {"title": 2, "body": 1},
         "B": {"title": 0, "body": 6}}
for name, f in pages.items():
    print(name, 3 * f["title"] + f["body"])
""",
        ["A 7\nB 6", "A 3\nB 6", "A 9\nB 18", "A 5\nB 18"], 0,
        "Only the title score is multiplied.",
        "A gets 3 x 2 + 1 = 7 and B gets 0 + 6 = 6, so the title match puts A first. Without the boost it would be "
        "3 against 6.",
        question="The scores of two fields are added, and the title has a boost of 3. What does this print?",
        diagram="""
     3 x title   +   body   =   score
A    3 x 2           1            7
B    3 x 0           6            6
""",
        topic="fields-boosts", level=1),
    tf("A boost of 5 on the title field means that pages without a query word in the title are left out of the "
       "results.", False,
       "Does multiplying a score remove a page?",
       "A boost only makes title matches count more. A page that matches in the body alone keeps its body score "
       "and usually appears lower. To leave pages out you need a filter or a required condition.",
       topic="fields-boosts", level=1),
    mcq("A recipe site wants newer recipes to come higher, but a ten-year-old recipe that fits the query much better "
        "should still be found near the top. What should it do?",
        ["Add a modest boost for recent recipes to the text score",
         "Filter out all of the recipes older than a fixed date",
         "Sort all matching recipes by date and drop the text score",
         "Store old recipes in an index that is searched on request"], 0,
        "Is being recent a condition here or a preference?",
        "A preference belongs in the score, where a much better text match can outweigh it. A filter or a sort by "
        "date makes age decide on its own, and the old favourite is lost.",
        analogy="Hiring: 'Kannada is a plus' adds points, 'must have a licence' removes candidates.",
        topic="fields-boosts", level=2),
    out("""
docs = {"A": {"title": 5, "body": 0, "tags": 0},
        "B": {"title": 2, "body": 2, "tags": 2}}
print(*[max(docs, key=lambda d: combine(docs[d].values()))
        for combine in (sum, max)])
""",
        ["B A", "A B", "B B", "A A"], 0,
        "Work out both the total and the best field for each document.",
        "The sums are 5 and 6, so B wins; the best fields are 5 and 2, so A wins. Adding rewards agreement between "
        "fields, taking the best field rewards one strong match. Some engines take the best field plus a small "
        "part of the others.",
        question="Field scores are combined first by adding them, then by keeping only the best field. Which document "
                 "wins each time?",
        topic="fields-boosts", level=2),
    fill("A page's score is boost x title score + body score. Page X has title score 2 and body score 0; page Y has "
         "title score 0 and body score 9. The smallest whole-number boost that puts X above Y is ____.", "5",
         "Find where 2 x boost passes 9.",
         "A boost of 4 gives X 8 points, still below 9; a boost of 5 gives 10. A boost is a rate of exchange between "
         "fields, so its effect depends on the size of the scores it multiplies.",
         topic="fields-boosts", level=2),
    out("""
def damp(tf, k1=1):
    return tf * (k1 + 1) / (tf + k1)
counts = {"title": 1, "body": 1, "tags": 1}      # one query word
print(sum(damp(c) for c in counts.values()))     # field by field
print(damp(sum(counts.values())))                # counts added first
""",
        ["3.0\n1.5", "1.5\n1.5", "3.0\n3.0", "1.5\n3.0"], 0,
        "damp(1) is 1. What is damp(3)?",
        "Field by field, the word gets the full reward for a first occurrence three times: 3. Adding the counts "
        "first lets saturation work across fields: 3 x 2 / 4 = 1.5. In the first case a page with ONE query word "
        "in three fields beats a page with two query words in its body. BM25F therefore adds weighted counts first.",
        question="The same word occurs once in each of three fields. Compare dampening each field separately with "
                 "dampening the total count. What does this print?",
        topic="fields-boosts", level=3),
    mcq("A staff directory has the fields `name` and `department`. The search requires that a single field contains "
        "all query words. 'asha physics' finds nothing, although Asha works in Physics. What fixes this and keeps "
        "both words required?",
        ["Require each word in at least one field, not all words in one field",
         "Raise the boost on `name`, so that a match on 'asha' is sufficient",
         "Search only `department`, since it is the more specific field here",
         "Switch to OR inside each of the fields, so any single word will do"], 0,
        "Which field could possibly contain both words?",
        "No field has both words, so the condition fails before any score is worked out, and a boost cannot help. "
        "Checking word by word across fields, or indexing one combined field, finds Asha. OR would return all "
        "Ashas and the whole department as well.",
        topic="fields-boosts", level=3),
    mcq("A people search scores the fields `first_name` and `last_name` separately with BM25, each with its own "
        "document frequencies, and adds the results; idf = ln(1 + (N - df + 0.5) / (df + 0.5)). For 'arjun kapoor', a "
        "man whose FIRST name is Kapoor ranks above the many people called Arjun Kapoor. The table shows the document "
        "frequencies. Why does this happen?",
        ["As a first name 'kapoor' is so rare that its idf beats the other two added",
         "As a last name 'kapoor' is so long that the length factor cuts its score",
         "First names are scored first, so ties are always broken in their favour",
         "Two matches in two fields saturate, so they add up to less than one"], 0,
        "In which field is 'kapoor' surprising?",
        "Rarity is worked out per field. Each name occurs once in its one-word field, so the count part is 1 and the "
        "idf decides: 12.6 for the odd record against 5.3 + 3.2 = 8.5. Remedy: use shared statistics for the two "
        "fields, or search one combined name field.",
        code="""
N = 1,000,000 people     df in first_name   df in last_name
arjun                          5,000                  0
kapoor                             3             40,000
(every name field holds exactly one word)
""",
        lang="text",
        diagram="""
idf values
  Arjun Kapoor    arjun (first) 5.3 + kapoor (last) 3.2 =  8.5
  the odd record  kapoor (first)                        = 12.6
""",
        topic="fields-boosts", level=4),
    # ---- feedback-expansion ----
    mcq("What is query expansion in a search engine?",
        ["Adding related words to the query, so that more good pages match",
         "Adding more pages to the index, so that the query has more to match",
         "Showing more results per page, so that good pages are not missed",
         "Removing words from the query, so that more of the pages match it"], 0,
        "A user types 'cab', but many pages say 'taxi'.",
        "Keyword search only finds pages that share words with the query. Adding synonyms or closely related words "
        "bridges the gap between the user's wording and the author's.",
        topic="feedback-expansion", level=1),
    out("""
synonyms = {"bike": ["motorcycle", "two-wheeler"]}
query = "cheap bike".split()
expanded = [w for q in query for w in [q] + synonyms.get(q, [])]
print(len(expanded), expanded[0])
""",
        ["4 cheap", "3 motorcycle", "2 cheap", "3 cheap"], 0,
        "Each query word is kept, and its synonyms, if any, are added after it.",
        "'cheap' has no entry, so it stays alone; 'bike' stays and brings two more: 1 + 3 = 4 words. The user's own "
        "words are kept, since they are the best evidence there is.",
        question="A search adds synonyms from a small table to the query. What does this print?",
        topic="feedback-expansion", level=1),
    tf("In relevance feedback the user marks some of the first results as good or bad, and the system uses the words "
       "of those documents to build a better query.", True,
       "What can a marked result tell the system that two typed words cannot?",
       "Good results show which other words go with the subject, and bad ones show which to avoid. Few users take "
       "the trouble, so many systems guess instead or use clicks as a hint.",
       topic="feedback-expansion", level=1),
    mcq("Pseudo-relevance feedback improves a query without asking the user anything. What does it assume?",
        ["That the top few results of the first search are relevant",
         "That the last few results of the first search are relevant",
         "That the user's previous queries were about the same subject",
         "That every synonym in a dictionary suits the user's query"], 0,
        "It needs some documents to learn from and picks them itself.",
        "It takes the top results as if they had been marked as good, picks typical words from them, and searches "
        "again with the longer query. It works as well as the first results are good.",
        diagram="""
query -> search -> top 10 -> pick typical words
  ^                                |
  +------ query + new words <------+
""",
        topic="feedback-expansion", level=2),
    mcq("For the query 'jaguar habitat', most of the top results are car reviews. The system adds the typical words "
        "of these results, such as 'engine' and 'sedan', and searches again. What is the likely effect?",
        ["The results drift further towards cars and away from the animal",
         "The results balance out, as the new words cover both meanings",
         "The results stay as they were, since the user's words are kept",
         "The results get fewer, since each page must have the new words"], 0,
        "What do the added words have in common?",
        "This is query drift: feedback strengthens whatever the first search found, right or wrong. Keeping a high "
        "weight on the user's words and adding only a few new ones limits the damage.",
        analogy="A rumour: each person repeats what they heard a little louder, including the mistake.",
        topic="feedback-expansion", level=2),
    tf("Adding synonyms to a query cannot make the first page of results worse, because the user's own words are "
       "still in the query.", False,
       "Think of 'bank' and its possible synonyms.",
       "The added words score points too. A synonym that fits another meaning of the word can lift off-topic pages "
       "above good ones. Expansion finds more of the good documents, at the risk of more noise.",
       topic="feedback-expansion", level=2),
    out("""
import numpy as np
words = ["visa", "student", "card"]
query = np.array([1.0, 0.0, 0.0])
good = np.array([1.0, 2.0, 0.0])      # mean of the good results
bad = np.array([0.0, 0.0, 4.0])       # mean of the bad results
new = query + 0.5 * good - 0.25 * bad
print(np.maximum(new, 0).tolist())
""",
        ["[1.5, 1.0, 0.0]", "[1.5, 1.0, 1.0]", "[1.0, 1.0, 0.0]", "[2.0, 2.0, 0.0]"], 0,
        "Work through one word at a time, and look at what the last line does to negative weights.",
        "visa: 1 + 0.5 = 1.5; student: 0.5 x 2 = 1; card: -0.25 x 4 = -1, cut to 0. The query moves towards the "
        "good results and away from the bad ones, so 'student' joins although the user never typed it. This is "
        "Rocchio's method.",
        question="Feedback moves the query's word weights towards good results and away from bad ones. What does "
                 "this print?",
        topic="feedback-expansion", level=3),
    mcq("After pseudo-relevance feedback is switched on, search quality rises on average, but the queries that "
        "already had poor results mostly get worse. What is the best explanation?",
        ["Their top results were mostly off topic, so the added words were too",
         "Their queries were too long, so there was no room for any added words",
         "Their top results were all relevant, so the added words changed nothing",
         "Their words were rare, so the added words were left out of the index"], 0,
        "What does the method learn from, and what did it find for these queries?",
        "The method copies words from the first results. Good results yield good words, poor results yield "
        "misleading ones, so strong queries gain and weak ones lose. Some systems expand only when the first "
        "results look reliable.",
        topic="feedback-expansion", level=3),
    out("""
idf = {"car": 2, "automobile": 3, "vehicle": 2, "loan": 4}
groups = [["car", "automobile", "vehicle"], ["loan"]]
docs = {"A": {"car", "automobile", "vehicle"}, "B": {"car", "loan"}}
def separate(d):
    return sum(idf[w] for g in groups for w in g if w in docs[d])
def grouped(d):
    return sum(max([idf[w] for w in g if w in docs[d]], default=0)
               for g in groups)
print(max(docs, key=separate), max(docs, key=grouped))
""",
        ["A B", "B A", "A A", "B B"], 0,
        "In the second function, how much can a whole group of synonyms add?",
        "Separately A gets 2 + 3 + 2 = 7 and B 2 + 4 = 6: a page that lists synonyms beats the page about car loans. "
        "Grouped, the synonyms count as one idea: A gets 3, B 2 + 4 = 6. Expansion must not let one idea of the "
        "query vote several times.",
        question="The query 'car loan' is expanded with synonyms of 'car'. Which document wins if every word counts "
                 "separately, and which if each synonym group counts once?",
        diagram="""
             car   automobile   vehicle   loan   total
separate A    2        3           2        -      7
separate B    2        -           -        4      6
grouped  A    3 (best of the group)         -      3
grouped  B    2 (best of the group)         4      6
""",
        topic="feedback-expansion", level=4),
    # ---- learning-to-rank ----
    mcq("What does 'learning to rank' mean in a search system?",
        ["A model learns from examples how to combine many signals into an order",
         "A user learns from examples which words bring the best results on top",
         "An engineer sets the weight of each signal by hand and then tests them",
         "A model learns to write the answer, so that no results need to be shown"], 0,
        "What is learned, and from what?",
        "With many signals (text score, freshness, popularity, price) hand-set weights become guesswork. A model "
        "fits the combination to examples of queries with good and bad results.",
        topic="learning-to-rank", level=1),
    mcq("A ranking model gets one row per query-document pair. The features are its inputs, the grade is what it has "
        "to predict. Which of these is a sensible feature?",
        ["The BM25 score of the document's title for the query",
         "The grade that a human judge gave to this same pair",
         "The best position for the document, found by an expert",
         "A random number given to the document when it was stored"], 0,
        "It must be known when a user searches, and it should say something about the match.",
        "The title's BM25 score can be computed for any new query and says something about relevance. The grade and "
        "the ideal position are the answer itself, unknown in live use, and a random number tells nothing.",
        topic="learning-to-rank", level=1),
    tf("A pointwise ranking model predicts a relevance value for each document on its own, and the results are then "
       "sorted by the predicted values.", True,
       "'Point' stands for one document.",
       "It turns ranking into ordinary regression or classification, one document at a time. It is simple, but the "
       "training never looks at the order directly.",
       topic="learning-to-rank", level=1),
    mcq("What does a pairwise ranking model learn from?",
        ["Two documents for one query, and which of them should be higher",
         "Two queries for one document, and which of them was typed first",
         "One document for one query, and the exact grade it should be given",
         "One whole result list, and the quality measured over that full list"], 0,
        "What is being compared with what?",
        "Each training example says 'for this query, d3 belongs above d7'. The model needs to get differences right, "
        "not exact values. One document at a time is pointwise, a whole list is listwise.",
        diagram="""
pointwise   (q, d3) -> 2       (q, d7) -> 0
pairwise    (q, d3, d7) -> d3 above d7
listwise    (q, [d3, d7, d1, d9]) -> best order
""",
        topic="learning-to-rank", level=2),
    out("""
from itertools import combinations
grades = [2, 1, 0, 0]       # four documents of one query
print(sum(a != b for a, b in combinations(grades, 2)))
""",
        ["5", "6", "4", "12"], 0,
        "List all pairs of the four documents, then drop those that say nothing about order.",
        "Four documents form 6 pairs. The two documents with grade 0 are equally good, so their pair gives no "
        "order to learn: 5 remain.",
        question="Pairwise training uses the pairs of documents that have different grades. How many pairs does this "
                 "query give?",
        diagram="""
grades:  d1 = 2   d2 = 1   d3 = 0   d4 = 0

d1 > d2   d1 > d3   d1 > d4   d2 > d3   d2 > d4
d3 = d4   no order to learn
""",
        topic="learning-to-rank", level=2),
    tf("For pairwise training it is good practice to pair documents of different queries as well, for example a "
       "document graded 2 for 'gst rate' with a document graded 0 for 'pan card'.", False,
       "Would these two documents ever stand in the same result list?",
       "Ranking only orders documents for the same query. A pair across queries asks the model to learn an order "
       "nobody needs, and features such as BM25 scores are not comparable between queries.",
       topic="learning-to-rank", level=2),
    out("""
import numpy as np
grades = np.array([3, 2, 0])
models = {"X": np.array([2.1, 2.2, 0.2]), "Y": np.array([9, 7, 1])}
error = {m: ((p - grades) ** 2).mean() for m, p in models.items()}
print(min(error, key=error.get), end=" ")
print([m for m, p in models.items() if p[0] > p[1] > p[2]])
""",
        ["X ['Y']", "Y ['X']", "X ['X']", "Y ['X', 'Y']"], 0,
        "One line asks which numbers are closest, the other which numbers are in falling order.",
        "X is close to the grades but puts the second document first. Y is far off in value, yet its order is "
        "perfect. A ranking needs the order only, which is why pairwise and listwise losses exist.",
        question="Which model has the smaller squared error, and which models put the documents in the right order?",
        topic="learning-to-rank", level=3),
    mcq("A plain pairwise loss counts every wrongly ordered pair the same. What can a listwise method, or a pairwise "
        "one weighted by a ranking metric, do better?",
        ["Make a mistake at the top cost more than one far down the list",
         "Train without any relevance grades, using only the page texts",
         "Predict the exact grade of each document with a smaller error",
         "Remove irrelevant documents from the index before the search"], 0,
        "Which wrongly ordered pair would a user notice?",
        "Swapping places 1 and 2 matters to nearly every user, swapping 91 and 92 to almost none. Looking at the "
        "whole list lets the training put its effort where people look.",
        topic="learning-to-rank", level=3),
    mcq("A team trains a new ranker on the click logs of its current search: clicked results are labelled good, the others bad. The new model "
        "turns out to be almost a copy of the old ranking. What is the main reason?",
        ["Results shown at the top get more clicks, whatever their quality",
         "Results shown at the top are always the best ones for the query",
         "Clicks are too rare to train on, so the model kept its start values",
         "Clicks are recorded per user, so the model learns only one person"], 0,
        "Who sees the result in tenth place?",
        "People look at the first places most, so a click says 'seen and liked', not just 'liked'. Unseen good "
        "results are labelled bad, and the model learns the old positions. This position bias has to be corrected "
        "or broken up with some randomised results.",
        analogy="Judging which snack is best by sales, when one of them lies next to the till.",
        topic="learning-to-rank", level=3),
    mcq("A learning-to-rank data set has 200 queries with 50 graded documents each. The 10,000 rows are split at "
        "random into training and test. Why is the test result too good?",
        ["Rows of the same query land in both parts, so no test query is new",
         "Rows are too few, so the test part cannot hold all of the grades",
         "Rows in the test part have no grades, so all predictions count as right",
         "Rows are sorted by grade, so the test part holds only good documents"], 0,
        "What will be new when a real user searches: the row or the query?",
        "With 50 rows per query, nearly every query appears on both sides, and the model can profit from what is "
        "particular to it. Split by query, so that the test asks what users will ask: a query never seen before.",
        analogy="Practising on half of the questions about a story and being tested on the other half: you already know the story.",
        topic="learning-to-rank", level=3),
    mcq("A ranker is trained on graded documents from the top 20 of a BM25 search, and it reorders such lists well. "
        "The team then uses it to score all 5 million documents directly. Odd, useless pages appear on top. What is "
        "the best explanation?",
        ["It never saw ordinary bad pages, so its scores for them mean little",
         "It was trained on grades, so it can only score pages that a judge graded",
         "It needs the BM25 order as its target, which is missing for most pages",
         "It can sort at most 20 pages, so the others are left in a random order"], 0,
        "Compare the training documents with the documents it now has to judge.",
        "Every training document was among the best BM25 matches, so the model only learned the differences among "
        "such candidates. Pages without any match are new to it. Add random bad pages to the training data, or "
        "keep the first-stage search in front.",
        topic="learning-to-rank", level=4),
    # ---- diagnosis ----
    fill("A search engine explains a page's score of 12 as a sum over the three query words. 'visa' adds 3, 'fee' "
         "adds 2, and 'apply' adds the rest. The contribution of 'apply' is ____ (a whole number).", "7",
         "The three contributions add up to the score.",
         "12 - 3 - 2 = 7. More than half of the score comes from 'apply', the least specific of the three words. "
         "Taking a score apart like this is the first step in understanding a ranking.",
         topic="diagnosis", level=1),
    mcq("A page you expected at the top is in ninth place. The engine can show how each score was put together. "
        "What is the most useful first step?",
        ["Compare the score parts of that page and of the page in first place",
         "Raise the weight of the title until the page moves to first place",
         "Delete the eight pages above it, since they are clearly not relevant",
         "Build the index again, since a wrong order means that it is damaged"], 0,
        "Find out why before you change anything.",
        "The two breakdowns show which word, field or length effect makes the difference. Then you know what to "
        "change. Turning a weight until one query looks right disturbs all the others.",
        analogy="Reading the `EXPLAIN` output of a slow SQL query before adding an index.",
        topic="diagnosis", level=1),
    out("""
parts = {"A": {"passport": 1.0, "renewal": 0.5, "online": 4.0},
         "B": {"passport": 2.5, "renewal": 2.0, "online": 0.2}}
total = {d: sum(p.values()) for d, p in parts.items()}
best = max(total, key=total.get)
print(best, max(parts[best], key=parts[best].get))
""",
        ["A online", "B passport", "B online", "A passport"], 0,
        "Add up each page first, then look for the largest part of the winner.",
        "A gets 5.5 and B 4.7. A wins through 'online' alone, although B matches the two words that matter. Next "
        "question: why is 'online' worth so much here? Look at its idf and at how often A repeats it.",
        question="Score parts of two pages for the query 'passport renewal online'. Which page wins, and which word "
                 "decides it?",
        topic="diagnosis", level=2),
    mcq("For the query 'Bookings', the score breakdown shows 0 for every page, although many pages visibly contain "
        "the word. What should you check first?",
        ["Whether query words and page words are normalised in the same way",
         "Whether k1 is so small that repeated words no longer add anything",
         "Whether the pages are so long that their scores are rounded to 0",
         "Whether the word is so common that no page can stand out by it"], 0,
        "A search compares the stored form of a word, not the one you see on the page.",
        "If pages are stored with 'booking' and the query keeps 'Bookings', the two never meet, and no weight can "
        "help. Case, endings and accents must be handled alike on both sides.",
        topic="diagnosis", level=2),
    mcq("Raising the title boost from 2 to 8 fixes the one query that a manager complained about. What should happen "
        "before the change goes live?",
        ["Run a set of queries with known good results and see which get worse",
         "Raise the boost a little further, so that similar queries are safe too",
         "Ask the manager to try the same query again and confirm the new order",
         "Raise the body boost to 8 as well, so that the two fields stay balanced"], 0,
        "The boost applies to every query, not only to this one.",
        "A setting that helps one query can hurt hundreds. A fixed set of judged queries, run before and after, "
        "shows both sides. Repeating the one query proves nothing new, and raising both boosts alike would undo the "
        "change.",
        analogy="A bug fix without the regression tests: the ticket is closed and three others are on their way.",
        topic="diagnosis", level=2),
    mcq("Query 'iphone case'. The table shows how two pages of average length were scored; the count part is "
        "tf x (k1 + 1) / (tf + k1) with k1 = 3. Page P is about the phone and never mentions cases. Which change "
        "puts page Q first?",
        ["Lower k1 to 1, so that repeating one word is worth less",
         "Raise k1 to 9, so that repeating one word is worth more",
         "Lower b to 0, so that the page lengths are no longer used",
         "Raise both idf values by half, so that rare words weigh more"], 0,
        "P has one word many times, Q has both words once. Which setting trades one against the other?",
        "With k1 = 1, four mentions are worth 1.6 and P drops to 4.8, while Q keeps 5.9, since tf = 1 always gives "
        "1. A higher k1 widens P's lead. Both pages have average length, so b does nothing, and scaling both idf "
        "values changes no order.",
        code="""
            iphone (idf 3.0)     case (idf 2.9)     total
page P      tf 4  ->  6.86       tf 0  ->  0.0       6.86
page Q      tf 1  ->  3.00       tf 1  ->  2.9       5.90
""",
        lang="text", topic="diagnosis", level=3),
    out("""
before = [0.9, 0.8, 0.7, 0.1]
after = [0.6, 0.5, 0.6, 1.0]
print(sum(after) > sum(before))
print(sum(a < b for a, b in zip(after, before)))
""",
        ["True\n3", "True\n1", "False\n3", "False\n1"], 0,
        "Compare the totals, then compare the queries one by one.",
        "The total rises from 2.5 to 2.7 because one query gains 0.9, while the other three all lose. An average can "
        "hide that most queries got worse, so list the losers before you decide.",
        question="Quality of the results (0 to 1) for four queries, before and after a change. Did the total go up, "
                 "and how many queries got worse?",
        diagram="""
query      1      2      3      4     total
before    0.9    0.8    0.7    0.1     2.5
after     0.6    0.5    0.6    1.0     2.7
         worse  worse  worse  better
""",
        topic="diagnosis", level=3),
    out("""
import math
bm25 = {"A": 12, "B": 3}
views = {"A": 2_000, "B": 90_000}
plain = {p: bm25[p] + views[p] / 1000 for p in bm25}
damped = {p: bm25[p] + math.log10(views[p]) for p in bm25}
print(max(plain, key=plain.get), max(damped, key=damped.get))
""",
        ["B A", "A B", "B B", "A A"], 0,
        "What range does each popularity term cover?",
        "Plain: 14 against 93, so popularity drowns the text score, and B would win nearly every query it matches. "
        "Damped: 15.3 against about 8, so the better text match wins and popularity only nudges. Check the scale of "
        "a signal before adding it to a score.",
        question="A site mixes page views into the text score in two ways. Which page wins each time?",
        topic="diagnosis", level=3),
    mcq("A BM25 index held 500,000 help pages. Last night two million customer e-mails were added to it. Most of them "
        "contain 'refund', hardly any contain 'laptop'. Nobody changed the code, the settings or the help pages, yet "
        "for 'laptop refund' the help pages now stand in another order among themselves. What is the best explanation?",
        ["'refund' is now a common word, so its idf fell and 'laptop' decides more",
         "'refund' now occurs more often, so its idf rose and it decides much more",
         "The old pages got longer, so their length factor lowered all their scores",
         "The query is now matched by meaning, so the word counts have lost their role"], 0,
        "Which parts of a score come from the collection and not from the page?",
        "'refund' is now in a large share of all documents, so its idf dropped for every page, old ones included. The average length may have "
        "moved as well. Different kinds of content do better in separate indexes, and it pays to watch such "
        "statistics over time.",
        topic="diagnosis", level=4),
    mcq("For 'flights without stopover', BM25 puts pages that praise long stopovers on top. An engineer plans to tune "
        "k1, b and the field boosts. What is the best advice?",
        ["Tuning will not help: BM25 rewards the word 'stopover' in any sense",
         "Tune b first: pages about stopovers are longer than the other pages",
         "Tune k1 to 0: then the word 'without' counts more than 'stopover'",
         "Boost the title: page titles seldom mention a word such as 'without'"], 0,
        "What does a bag of words know about 'without'?",
        "To BM25, 'stopover' is just a word to match, and every setting only changes how strongly it is rewarded. "
        "The need has to be recognised in the query and turned into a condition, such as a filter on the number of "
        "stops. Knowing which problems weights cannot solve saves weeks of tuning.",
        topic="diagnosis", level=4),
]
