from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ir-indexing"

TOPICS = [
    ("search-task", "The search task and why scanning fails"),
    ("inverted-index", "The inverted index: terms, postings, ids"),
    ("building", "Building the index: tokenise, sort, merge"),
    ("boolean-merge", "AND, OR and NOT by merging postings"),
    ("order-skips", "Query order and skip pointers"),
    ("phrase-positional", "Phrase and positional queries"),
    ("normalising", "Normalising terms, and what each step loses"),
    ("tolerant", "Wildcards, spelling and edit distance"),
    ("compression", "Compressing postings: gaps and variable-byte"),
    ("updates-shards", "Updating the index and splitting it over machines"),
]

LESSONS = {
    "search-task": lesson(
        "Search means finding, in a large pile of texts, the few that answer someone's need. Once you see what "
        "reading the whole pile costs, the reason for every index is clear.",
        ["A document is the unit that search returns: a web page, an email, a product. The collection is all of "
         "them, and the query is what the user types.",
         "A scan opens every document for every query, so its cost grows with the size of the collection, even "
         "when only one document matches.",
         "An index is a lookup structure prepared in advance. Building it costs time and space once; each query "
         "then reads only a small part of it.",
         "A search has two jobs: matching decides which documents qualify, and ranking decides their order.",
         "Spreading a scan over many machines shortens the wait, but the total work per query stays the same."],
        example="""
Collection: 12 GB of text. One machine reads 3 GB a second.

scan, one query            12 / 3 = 4 seconds
scan, 10 queries in turn   40 seconds
index                      read only the entries of the
                           query's words: far less data
""",
        lang="text",
        trap="Testing for a word with a substring check. `\"art\" in \"start here\"` is true in Python, although "
             "the word 'art' is not there. Search compares whole words (tokens)."),
    "inverted-index": lesson(
        "The inverted index is the data structure behind keyword search. It turns 'document -> its words' into "
        "'word -> its documents', so a query can jump straight to the matches.",
        ["The dictionary holds every distinct term (a word after cleaning) of the collection.",
         "Each term points to its posting list: the ids of the documents that contain it, in increasing order.",
         "A document appears once in a term's list, however often the word occurs there. The number of "
         "occurrences can be stored beside the id.",
         "The length of a posting list is the term's document frequency: how many documents contain it.",
         "Documents get short integer ids because these take little space and are quick to compare and sort."],
        example="""
docs = {1: "ticket cancel", 2: "ticket refund refund"}
index = {}
for doc_id, text in docs.items():
    for term in sorted(set(text.split())):
        index.setdefault(term, []).append(doc_id)
print(index["ticket"])        # [1, 2]
print(index["refund"])        # [2]
print(len(index["ticket"]))   # 2
""",
        trap="Confusing two counts. A word written 50 times in one document has a document frequency of 1: the "
             "document frequency counts documents, not occurrences."),
    "building": lesson(
        "Building an index is mostly sorting. The same three steps work for ten documents in memory and for "
        "billions on disk.",
        ["First tokenise: cut each document into terms and note a (term, document id) pair for each one.",
         "Then sort the pairs by term and, inside a term, by document id. Equal terms now stand together.",
         "Then group: drop repeated pairs and write one posting list per term.",
         "If the pairs do not fit in memory, sort one memory-sized part at a time, write it to disk as a sorted "
         "run, and merge the runs at the end.",
         "Merging sorted runs needs only the front of each run in memory, because the smallest remaining pair is "
         "always at one of the fronts."],
        example="""
docs = {1: "rail fare", 2: "bus fare"}
pairs = sorted((w, d) for d, t in docs.items()
               for w in t.split())
print(pairs)
# [('bus', 2), ('fare', 1), ('fare', 2), ('rail', 1)]
index = {}
for w, d in pairs:
    index.setdefault(w, []).append(d)
print(index)
# {'bus': [2], 'fare': [1, 2], 'rail': [1]}
""",
        trap="Forgetting repeats. If a word occurs twice in a document, the plain recipe makes the pair twice, "
             "and the id would land in the list twice. Remove duplicates while grouping."),
    "boolean-merge": lesson(
        "A Boolean query combines words with AND, OR and NOT. With sorted posting lists, each of these is one "
        "walk along two lists.",
        ["AND keeps the ids found in both lists, OR the ids found in at least one, and AND NOT the ids of the "
         "first list that are missing from the second.",
         "Merge for AND: put a pointer at the start of each list. Equal ids: keep it and move both. Otherwise "
         "move the pointer at the smaller id. Stop when a list ends.",
         "Moving the smaller side is safe because the other list only gets larger from here, so the smaller id "
         "cannot turn up there.",
         "Every comparison moves at least one pointer, so the work is at most about the two lengths added "
         "together.",
         "A Boolean match is yes or no. AND over many words often returns nothing, and OR often returns far too "
         "much."],
        example="""
bus:  3  6  11        goa:  6  10  11

3  vs 6    move bus
6  vs 6    keep 6, move both
11 vs 10   move goa
11 vs 11   keep 11, move both -> a list ended, stop

bus AND goa     = 6, 11
bus OR goa      = 3, 6, 10, 11
bus AND NOT goa = 3
""",
        lang="text",
        trap="Merging lists that are not sorted. Nothing fails; some matches are simply missing from the "
             "result."),
    "order-skips": lesson(
        "Two tricks make AND queries much faster without changing the answer: start with the rarest word, and "
        "jump over parts of long lists that cannot match.",
        ["The result of an AND is never longer than its shortest list, because every id in it must be in all the "
         "lists.",
         "So intersect the two shortest lists first and carry the small result to the longer ones. The document "
         "frequencies in the dictionary tell you the order.",
         "A skip pointer is a shortcut stored inside a posting list: it shows the id a number of places ahead and "
         "leads there.",
         "Take the skip only if the id it leads to is not beyond the id you are looking for. Otherwise walk on "
         "step by step.",
         "Many skips mean short jumps and many checks; few skips mean long jumps that are rarely possible. "
         "A common rule spaces them the square root of the list length apart."],
        example="""
Looking for id 70 in a long list:

12 -> 15 -> 21 -> 34 -> 52 -> 66 -> 70 -> 88
|--- skip to 52 ------->|

at 12: the skip leads to 52, and 52 <= 70, so jump
at 52: walk 66, 70: found after passing over 15, 21, 34
""",
        lang="text",
        trap="Expecting skips to speed up OR. An OR has to output every id of both lists, so there is nothing it "
             "may jump over."),
    "phrase-positional": lesson(
        "A search for \"credit card\" in quotes should not return a page about a card shop that gives credit. "
        "For that, the index must know where each word stands.",
        ["A positional index stores, for each term and document, the positions of the word: 1st word, 2nd word "
         "and so on.",
         "A two-word phrase matches where the second word's position is exactly one more than the first word's, "
         "in the same document.",
         "For longer phrases, the third word must be two places after the first, and so on. A looser version "
         "accepts words within k places of each other.",
         "The other way is to index word pairs as terms. That is quick for two words, but for longer phrases the "
         "pairs can all be present without the phrase.",
         "Positions cost space: one entry per occurrence, not one per document."],
        example="""
from collections import defaultdict
text = "credit card or debit card"
pos = defaultdict(list)
for i, w in enumerate(text.split()):
    pos[w].append(i)
print(dict(pos))
# {'credit': [0], 'card': [1, 4], 'or': [2], 'debit': [3]}
print(pos["debit"][0] + 1 in pos["card"])    # True
print(pos["card"][0] + 1 in pos["debit"])    # False
""",
        trap="Treating 'both words occur' as 'the phrase occurs'. An AND on document ids only finds candidates; "
             "the positions decide."),
    "normalising": lesson(
        "Should a search for 'Train' find 'trains'? Normalising decides which spellings count as the same term. "
        "Each rule lets more texts match or makes the index smaller, and each one throws something away.",
        ["Whatever is done to the documents must also be done to the query. Otherwise the two sides hold "
         "different terms and do not meet.",
         "Lower-casing joins 'Bus' and 'bus', but it also joins names with ordinary words, such as the company "
         "'Apple' and the fruit.",
         "Stemming cuts word endings so that 'booking' and 'booked' share the term 'book'. It finds more, and it "
         "sometimes joins words that are not related.",
         "Stop words are very common words such as 'the' or 'of'. Leaving them out saves many postings, but "
         "queries that consist of them stop working.",
         "A distinction removed while indexing cannot be brought back by the query; the text must be indexed "
         "again."],
        example="""
def norm(w):
    w = w.lower().strip(".,!?")
    return w[:-1] if w.endswith("s") else w

print([norm(w) for w in "Hotels, hotel HOTEL!".split()])
# ['hotel', 'hotel', 'hotel']
print(norm("Paris"), norm("bus"))    # pari bu
""",
        trap="Changing the rules on one side only. A query that is stemmed while the index is not returns too "
             "little, and no error message tells you why."),
    "tolerant": lesson(
        "People type 'resturant' and search for 'comput*'. Tolerant search first finds the dictionary terms that "
        "could be meant and then runs a normal search with them.",
        ["Edit distance is the smallest number of single-character insertions, deletions and replacements that "
         "turns one word into another.",
         "In a wildcard pattern, `*` stands for any run of characters, including none.",
         "In a sorted dictionary all terms with the same beginning stand next to each other, so `comput*` is one "
         "range found by binary search.",
         "A pattern that starts with `*` has no fixed beginning. Keeping a second dictionary of reversed terms "
         "turns it into a prefix again.",
         "A k-gram is a run of k characters. `$` marks the ends of the word, so the 2-grams of 'goa' are `$g`, "
         "`go`, `oa` and `a$`. Similar words share many of them."],
        example="""
resturant -> restaurant    insert 'a'                1
hotal     -> hotel         replace 'a' by 'e'        1
bookng    -> booking       insert 'i'                1
teh       -> the           replace twice             2
                           (a swap is not one edit)
""",
        lang="text",
        trap="Allowing the same distance for every word. Two edits leave a ten-letter word recognisable, but "
             "they can turn a three-letter word into many unrelated ones."),
    "compression": lesson(
        "Posting lists are long rows of sorted numbers. Storing the differences instead of the numbers makes them "
        "small enough for one or two bytes each.",
        ["A gap is the difference between an id and the one before it. The first id is stored as it is.",
         "To get the ids back, add the gaps up from the start of the list.",
         "Common words occur in many documents, so their gaps are tiny. Rare words have large gaps, but also "
         "very short lists.",
         "Variable-byte code uses 7 bits of each byte for the number and 1 bit to say 'this is the last byte'. "
         "One byte holds up to 127, two bytes up to 16,383.",
         "Split a larger number by dividing by 128: 1,000 = 7 x 128 + 104, so its two bytes carry 7 and 104."],
        example="""
ids:    500   504   511   900
gaps:   500     4     7   389

fixed 4-byte ids      4 x 4         = 16 bytes
variable-byte gaps    2 + 1 + 1 + 2 =  6 bytes

500 = 3 x 128 + 116  -> bytes carry 3, then 116 (last)
""",
        lang="text",
        trap="Starting to read gaps in the middle. The number 7 means nothing without the id before it, so long "
             "lists are cut into blocks that each store a full starting id."),
    "updates-shards": lesson(
        "Real collections change every second and outgrow one machine. Search engines handle the first with small "
        "extra indexes and the second by splitting the index into shards.",
        ["Many engines never edit a large index file in place. New documents go into a small new index, called a "
         "segment, and a query searches all segments.",
         "A deleted document is only marked. Results leave it out, and its postings disappear when segments are "
         "merged.",
         "A changed document is handled as a deletion of the old version plus the addition of the new one.",
         "Each extra segment is one more place to look, so small segments are merged into larger ones in the "
         "background.",
         "Sharding by document gives each machine a full index of some documents. Sharding by term gives each "
         "machine the full lists of some terms."],
        example="""
query: bus AND goa          3 machines

by document                 by term
  A: docs 1-100               A: terms a-f   (bus)
  B: docs 101-200             B: terms g-m   (goa)
  C: docs 201-300             C: terms n-z
  ask A, B and C;             ask A and B only;
  each merges locally         one must send its whole
                              list to the other
""",
        lang="text",
        trap="Expecting a delete to free disk space at once. The marked documents keep their postings until a "
             "merge writes a new segment without them."),
}

QUESTIONS = [
    # ---- search-task
    mcq("The search box of an online shop returns product pages. In search terms, what is the 'document' here?",
        ["One product page, the unit that is returned",
         "The whole catalogue that is being searched",
         "The words that the shopper types in the box",
         "The full list of results shown for a search"], 0,
        "Think of the smallest thing that can appear as one result.",
        "A document is the unit a search returns: a page, an email, a product. The whole catalogue is the "
        "collection, and the typed words are the query.",
        analogy="The table is the collection, a row is a document, and the WHERE clause is the query.",
        topic="search-task", level=1),
    out('docs = {1: "masala dosa", 2: "plain dosa",\n        3: "masala chai"}\n'
        'print([d for d, text in docs.items()\n       if "masala" in text.split()])',
        ["[1, 3]", "[1]", "[1, 2]", "['masala dosa', 'masala chai']"], 0,
        "The loop opens every document and keeps something for each match: is it the key or the text?",
        "Documents 1 and 3 contain the word, and the list keeps their ids. This is a scan: every text was "
        "read, including document 2, which did not match.",
        topic="search-task", level=1),
    tf("Without an index, a search that finds one matching document can take about as long as a search that finds "
       "thousands.",
       True,
       "How does a scan know that a document does not match?",
       "A scan has to read every document to find all the matches, so its cost follows the size of the "
       "collection and hardly depends on the number of matches.",
       topic="search-task", level=1),
    fill("A company holds 60 GB of emails. One machine can read 2 GB per second. Scanning all the emails for one "
         "query takes ____ seconds. (Whole number.)",
         "30", "Divide the amount of text by the reading speed.",
         "60 / 2 = 30 seconds, for every single query. An index avoids this by reading only the entries of the "
         "query's words.",
         topic="search-task", level=1),
    out('text = "fresh cardamom tea"\nprint("car" in text, "car" in text.split())',
        ["True False", "True True", "False False", "False True"], 0,
        "One test looks at characters, the other at whole words.",
        "`in` on a string looks for the characters 'car' anywhere, and 'cardamom' contains them. `in` on the list "
        "of words needs a whole word equal to 'car'. Word search works on tokens for this reason.",
        topic="search-task", level=2),
    mcq("In which case is a plain scan (like `grep`) a better choice than building an index first?",
        ["One search through a few small log files",
         "Hourly searches over all company emails",
         "A search box used by thousands of buyers",
         "Repeated lookups in a large legal archive"], 0,
        "Building an index is work too. When is that work never earned back?",
        "An index pays off when its building cost is spread over many queries or when the collection is large. For "
        "one search over a little text, the scan is finished before an index would be built.",
        topic="search-task", level=2),
    mcq("A system receives a flood of new log lines all day, and engineers search it about ten times a day, "
        "nearly always for the last few minutes of one service. Why might it skip a full word index?",
        ["Every line would pay the indexing cost for very few queries",
         "Log lines are too short for a posting list to refer to them",
         "An index can only be built after all the data has stopped arriving",
         "A word index would return fewer matching lines than a scan"], 0,
        "Compare how often the index would be written with how often it would be read.",
        "An index moves work from query time to write time. With heavy writes and few queries, each over a "
        "small slice of time, scanning that slice can be cheaper overall.",
        analogy="Adding a database index to a table that is written all day and hardly ever read.",
        topic="search-task", level=3),
    tf("Splitting a scan over 100 machines makes each query need about 100 times less total work.",
       False,
       "Separate how long the user waits from how much text gets read.",
       "The wait may drop to about a hundredth, but the machines together still read the whole collection for each "
       "query. An index reduces the work itself.",
       topic="search-task", level=2),
    mcq("Every query scans a whole collection that is spread over 40 machines. Each machine scans its part in 0.5 seconds and "
        "handles one query at a time. Next year both the collection and the traffic double, to 200 queries per second. "
        "If each machine keeps the same amount of data, about how many machines are needed then?",
        ["8,000", "4,000", "2,000", "16,000"], 0,
        "Work out how many machine-seconds one query will use next year.",
        "The doubled collection fills 80 machines, so one query uses 80 x 0.5 = 40 machine-seconds, and 200 queries per "
        "second need 200 x 40 = 8,000 machines. 4,000 doubles only one of the two, 2,000 is this year's need, and 16,000 "
        "also doubles the time of a scan.",
        diagram="""
            machines   seconds   queries/s   needed
this year      40    x   0.5   x    100    =  2,000
next year      80    x   0.5   x    200    =  8,000
""",
        topic="search-task", level=4),

    # ---- inverted-index
    mcq("What does an inverted index map?",
        ["Each term to the documents containing it",
         "Each document to the terms it contains",
         "Each query to the results it returned",
         "Each document to the disk block that holds it"], 0,
        "What do you have in hand when a query arrives?",
        "The query gives you words, so the index is keyed by word and leads to documents. The map from a document "
        "to its words is the forward direction, which 'inverted' turns around.",
        analogy="The index at the back of a book: look up a word, get the page numbers.",
        topic="inverted-index", level=1),
    out('docs = {1: "hot chai", 2: "cold coffee", 3: "hot coffee"}\nindex = {}\n'
        'for d, text in docs.items():\n    for w in text.split():\n        index.setdefault(w, []).append(d)\n'
        'print(sorted(index.items()))',
        ["[('chai', [1]), ('coffee', [2, 3]), ('cold', [2]), ('hot', [1, 3])]",
         "[('hot', [1, 3]), ('chai', [1]), ('cold', [2]), ('coffee', [2, 3])]",
         "[('chai', 1), ('coffee', 3), ('cold', 2), ('hot', 3)]",
         "[(1, ['hot', 'chai']), (2, ['cold', 'coffee']), (3, ['hot', 'coffee'])]"], 0,
        "The keys are words, the values are lists, and sorted() orders the pairs by key.",
        "Each word collects the ids of its documents: 'coffee' is in 2 and 3, 'hot' in 1 and 3. sorted() puts the "
        "terms in alphabetical order.",
        diagram="""
chai    -> 1
coffee  -> 2, 3
cold    -> 2
hot     -> 1, 3
""",
        topic="inverted-index", level=1),
    fill("The document frequency of a term is the number of documents that contain it. In this index, the document "
         "frequency of 'chai' is ____. (Whole number.)",
         "4", "Each number in a list is the id of one document.",
         "The list of 'chai' has four entries (1, 4, 6 and 9), so four documents contain it. The ids themselves "
         "are not counts.",
         code="chai  -> 1, 4, 6, 9\ndosa  -> 2, 4\nidli  -> 3, 6, 8", lang="text",
         topic="inverted-index", level=1),
    out('from collections import Counter\ndocs = {1: "dosa dosa chai", 2: "chai dosa"}\nindex = {}\n'
        'for d, text in docs.items():\n    for w, n in Counter(text.split()).items():\n'
        '        index.setdefault(w, []).append((d, n))\nprint(index["dosa"])',
        ["[(1, 2), (2, 1)]", "[(1, 1), (1, 1), (2, 1)]", "[(2, 1), (1, 2)]", "[1, 2]"], 0,
        "Each posting is a pair: the document id, then how often the word occurs in it.",
        "'dosa' occurs twice in document 1 and once in document 2. The Counter gives one entry per different word, "
        "so each document adds one posting.",
        topic="inverted-index", level=2),
    mcq("Why does an index number its documents 0, 1, 2, ... and keep the URLs in a separate table?",
        ["Small integers are compact and quick to compare",
         "URLs contain characters an index cannot store",
         "Integers show which document is most relevant",
         "URLs change their length when a page is edited"], 0,
        "An id is repeated in the list of every term of the document.",
        "An id appears in hundreds of posting lists, and merging compares ids all the time. A short integer saves "
        "space on every copy; the URL is needed once, when the result is shown.",
        analogy="The same reason you use an integer foreign key and not the full address in every row.",
        topic="inverted-index", level=2),
    out('docs = ["chai chai chai", "chai dosa", "dosa idli dosa"]\ntokens = sum(len(t.split()) for t in docs)\n'
        'postings = sum(len(set(t.split())) for t in docs)\nprint(tokens, postings)',
        ["8 5", "8 3", "8 8", "5 3"], 0,
        "A posting is one (term, document) pair, counted once per document.",
        "There are 3 + 2 + 3 = 8 tokens. The documents hold 1, 2 and 2 different words, so 5 postings. Three is the "
        "number of different terms in the whole collection.",
        topic="inverted-index", level=2),
    mcq("A collection has 1 million documents and 500,000 different terms. No document has more than 1,000 different "
        "terms. In a table with one row per term and one column per document, what share of the cells can be filled "
        "at most?",
        ["0.2%", "2%", "0.1%", "20%"], 0,
        "Look at one column: how many of its cells can be filled?",
        "Each column has 500,000 cells and at most 1,000 are filled: 1,000 / 500,000 = 0.2%. An inverted index "
        "stores only the filled cells.",
        topic="inverted-index", level=3),
    mcq("The dictionary of terms is moved from a sorted array to a hash table. Which operation becomes much harder?",
        ["Listing all the terms that begin with 'comp'",
         "Finding the posting list of the term 'compile'",
         "Checking that the term 'compil' does not exist",
         "Adding the new term 'compiler' to the dictionary"], 0,
        "What does a good hash function do to words that look alike?",
        "A hash table finds one exact term quickly but scatters similar terms, so a prefix search must look at all "
        "of them. In sorted order the terms with one prefix stand together.",
        topic="inverted-index", level=3),
    mcq("Assume that the number of different terms in a collection grows with the square root of the number of tokens. The "
        "collection becomes 100 times larger with documents of the same kind. What happens to the index?",
        ["Terms grow about 10 times, postings about 100 times",
         "Terms grow about 100 times, postings about 10 times",
         "Both terms and postings grow about 100 times",
         "Both terms and postings grow about 10 times"], 0,
        "Each new document brings its own postings, but how many words that were never seen before?",
        "The square root of 100 is 10, so the dictionary grows about 10 times. Each document still adds about the "
        "same number of postings, so these grow with the collection. In real text the exponent varies, but the "
        "vocabulary does grow more slowly than the text.",
        topic="inverted-index", level=3),

    # ---- building
    mcq("You build a small inverted index by sorting. Which order of steps works?",
        ["Tokenise, make (term, id) pairs, sort, group",
         "Sort the documents, group, tokenise, make pairs",
         "Make (term, id) pairs, group, tokenise, sort",
         "Group the documents, sort, make pairs, tokenise"], 0,
        "You cannot sort terms before you have them.",
        "Terms come first, then one pair per term and document. Sorting puts equal terms side by side, so "
        "grouping can read them off in one pass.",
        topic="building", level=1),
    out('pairs = [("dosa", 1), ("chai", 3), ("dosa", 2), ("chai", 1)]\nprint(sorted(pairs))',
        ["[('chai', 1), ('chai', 3), ('dosa', 1), ('dosa', 2)]",
         "[('chai', 3), ('chai', 1), ('dosa', 1), ('dosa', 2)]",
         "[('chai', 1), ('dosa', 1), ('dosa', 2), ('chai', 3)]",
         "[('dosa', 1), ('dosa', 2), ('chai', 1), ('chai', 3)]"], 0,
        "Tuples are compared by their first item, and ties are settled by the second.",
        "Sorting by term and then by id puts the ids of each term together and in order: chai 1, 3 and dosa 1, 2. "
        "Those are already the posting lists.",
        topic="building", level=1),
    tf("Documents are read in increasing id order, and each id is added at the end of its terms' lists. The lists "
       "are then already sorted.",
       True,
       "Can a smaller id arrive after a larger one?",
       "Ids arrive in increasing order, so each list grows in increasing order too. Many index builders use this to "
       "avoid sorting the ids.",
       topic="building", level=1),
    mcq("This builder is meant to list each document once per term. For the text \"tea or tea\" with id 1, `index[\"tea\"]` "
        "becomes [1, 1]. Which change fixes it?",
        ["Loop over `set(text.split())`",
         "Loop over `sorted(text.split())`",
         "Sort each list after the loops",
         "Start the document ids from 0"], 0,
        "The inner loop runs once per occurrence. How often should it run?",
        "With `set(...)` each different word of a document is handled once. Sorting keeps the repeated word, and so "
        "the repeated id.",
        code="index = {}\ndocs = {1: \"tea or tea\"}\nfor d, text in docs.items():\n    for w in text.split():\n"
             "        index.setdefault(w, []).append(d)",
        topic="building", level=2),
    out('import heapq\nrun1 = [("bus", 1), ("tea", 2)]\nrun2 = [("bus", 5), ("cab", 4), ("tea", 7)]\nindex = {}\n'
        'for term, d in heapq.merge(run1, run2):\n    index.setdefault(term, []).append(d)\nprint(index)',
        ["{'bus': [1, 5], 'cab': [4], 'tea': [2, 7]}",
         "{'bus': [1, 5], 'tea': [2, 7], 'cab': [4]}",
         "{'bus': [1], 'tea': [2], 'cab': [4]}",
         "{'bus': [5], 'cab': [4], 'tea': [7]}"], 0,
        "heapq.merge gives the smallest remaining pair each time. The dict keeps the order in which terms arrive.",
        "The merged order is bus 1, bus 5, cab 4, tea 2, tea 7. All pairs of one term come together, so its list can "
        "be finished and written before the next term starts.",
        topic="building", level=2),
    mcq("Why can 40 sorted runs of 8 GB each be merged on a machine with only 8 GB of memory?",
        ["Only the front part of each run is needed at one time",
         "Merging needs only one run at a time in memory",
         "The runs become much smaller while they are being merged",
         "The terms are kept in memory and the ids are thrown away"], 0,
        "Where can the smallest remaining pair be?",
        "Every run is sorted, so the next pair to output is at the front of one of the runs. A small read buffer per "
        "run is enough, and the output is written as it is made.",
        diagram="""
run 1:  [bus cab] fan tea ...
run 2:  [bat bus] goa tea ...   -> smallest front -> output
run 3:  [cab car] dal zoo ...
        in memory | still on disk
""",
        analogy="Merging sorted exports with a cursor on each file, not by loading the files.",
        topic="building", level=3),
    mcq("In a distributed build, all (term, id) pairs of one term go to one reducer, which sorts them. The reducer that gets "
        "'the' runs for hours longer than the others, so its pairs are split over four reducers. Which split lets the four "
        "sorted outputs be joined end to end into one correct posting list?",
        ["By ranges of the document id, one range per reducer",
         "By the remainder of the document id divided by four",
         "By the order in which the pairs arrive for this term",
         "By chance, so that all four get equally many pairs"], 0,
        "For a plain join, how must the last id of one part compare with the first id of the next?",
        "With ranges, every id of part 1 is smaller than every id of part 2, so the parts can simply be placed one after the "
        "other. The other splits also share the load, but their id ranges overlap, so a further merge would be needed.",
        diagram="""
by range        1 4 9 | 12 15 20 | 23 ...   join end to end
by remainder    4 12 20 | 1 9 | ...         must be merged
""",
        topic="building", level=4),
    mcq("Two workers index separate document ranges. To save space, each numbers its own terms 0, 1, 2, ... in the order "
        "it meets them. After the blocks are merged by term number, a search for 'rail' returns pages about mangoes. "
        "What went wrong?",
        ["One number stands for different terms in the two blocks",
         "The document ranges of the two blocks were not the same",
         "Terms were numbered as they appeared, not alphabetically",
         "Numbers of terms take more space than the terms themselves"], 0,
        "What does term number 17 mean to worker A, and to worker B?",
        "Number 17 can be 'rail' in one block and 'mango' in the other, so their lists were joined. Merge on the "
        "term itself, or map each block's numbers to one shared numbering first.",
        analogy="Like merging two databases on auto-increment ids: row 17 is a different customer in each.",
        topic="building", level=4),

    # ---- boolean-merge
    mcq("Which documents match the query `rail AND pune`?",
        ["5, 8", "2, 5, 8, 9", "2", "9"], 0,
        "AND asks for both words in the same document.",
        "Only 5 and 8 are in both lists. 2, 5, 8, 9 is the OR; 2 has only 'rail' and 9 has only 'pune'.",
        code="rail -> 2, 5, 8\npune -> 5, 8, 9", lang="text",
        analogy="AND is an inner join on the document id; OR is a UNION.",
        topic="boolean-merge", level=1),
    fill("The query `goa OR kerala` matches ____ documents. (Whole number.)",
         "4", "Count each document once, even if it is in both lists.",
         "The union is 1, 4, 7, 9: four documents. Adding the lengths gives 5, because document 4 would be counted "
         "twice.",
         code="goa    -> 1, 4, 7\nkerala -> 4, 9", lang="text",
         topic="boolean-merge", level=1),
    out('chai = [1, 3, 4, 8]\nsugar = [3, 8, 9]\nprint([d for d in chai if d not in sugar])',
        ["[1, 4]", "[1, 4, 9]", "[3, 8]", "[9]"], 0,
        "Which list does the loop go through?",
        "This is `chai AND NOT sugar`: the ids of the first list that are missing from the second. 9 is not in "
        "`chai`, so it is never looked at.",
        topic="boolean-merge", level=1),
    out('a, b, hits = [2, 4, 9, 12], [4, 10, 12], []\ni = j = steps = 0\nwhile i < len(a) and j < len(b):\n'
        '    steps += 1\n    if a[i] == b[j]:\n        hits.append(a[i])\n        i, j = i + 1, j + 1\n'
        '    elif a[i] < b[j]:\n        i += 1\n    else:\n        j += 1\nprint(hits, steps)',
        ["[4, 12] 5", "[4, 12] 7", "[4, 12] 12", "[4, 12] 2"], 0,
        "Write down the pair of ids that is compared in each round.",
        "The rounds compare 2-4, 4-4, 9-10, 12-10 and 12-12: five steps. Seven would be the two lengths added, and "
        "twelve is what comparing every pair would cost.",
        diagram="""
round   a    b
1       2    4    a moves
2       4    4    match, both move
3       9   10    a moves
4      12   10    b moves
5      12   12    match, both move, lists end
""",
        topic="boolean-merge", level=2),
    tf("The two-pointer AND merge still finds every match if only one of the two lists is sorted.",
       False,
       "The rule 'pass the smaller id' relies on a promise about what comes later. Which list makes it?",
       "Passing an id is safe only if the other list has no smaller ids later on. Each list plays that role at some "
       "point, so both must be sorted.",
       topic="boolean-merge", level=2),
    mcq("A help-centre search joins all the words of a query with AND. Users who type six or seven words mostly get no "
        "results, though good pages exist. What is the main reason?",
        ["One word missing from a page is enough to reject that page",
         "AND queries with more than five words are too slow to be merged",
         "Long queries have to use OR between the rare words",
         "Pages with all of the words come too far down the list"], 0,
        "What must be true of a page before it is returned?",
        "With AND, every extra word can only remove pages. A page that has six of the seven words is dropped just "
        "like one that has none. Engines often require most of the words and rank by how well a page fits.",
        topic="boolean-merge", level=2),
    fill("Two sorted lists of 300 and 500 ids are intersected. One step compares the two current ids and moves one or "
         "both pointers; the merge stops when a list ends. It takes at most ____ steps. (Whole number.)",
         "799", "Count the ids that can be passed before one of the lists has ended.",
         "Each step passes at least one id, and there are 800 ids. When the last step begins, both lists still have an id left, "
         "so at most 798 were passed before it: 799 steps. The worst case occurs when the largest ids of the two lists stand "
         "next to each other in the common order and no ids match.",
         topic="boolean-merge", level=3),
    out('a, b, hits = [2, 8, 5], [2, 5, 8], []\ni = j = 0\nwhile i < len(a) and j < len(b):\n'
        '    if a[i] == b[j]:\n        hits.append(a[i])\n        i, j = i + 1, j + 1\n    elif a[i] < b[j]:\n'
        '        i += 1\n    else:\n        j += 1\nprint(hits)',
        ["[2, 8]", "[2, 5, 8]", "[2, 8, 5]", "[2]"], 0,
        "One of the lists is not sorted. Follow the pointers and do not trust the idea of the algorithm.",
        "2 matches. Then 8 against 5 moves j past the 5, and 8 matches 8. b has ended, so the 5 in `a` is never "
        "matched. The lost id causes no error, which makes this bug hard to notice.",
        topic="boolean-merge", level=3),
    mcq("In a large collection on many subjects, why is a query that is only `NOT cricket` both costly and of little use?",
        ["It matches nearly every document in the collection",
         "The index has no posting list for the word 'cricket'",
         "Its result would depend on the order of the lists",
         "Posting lists cannot be used for any query with NOT"], 0,
        "How many documents do not mention cricket?",
        "Most documents lack any given word, so the result is almost the whole collection and hardly helps the user. "
        "Joined to another word (`score AND NOT cricket`), NOT only filters a list that is already limited.",
        topic="boolean-merge", level=3),
    fill("A bitmap for a term uses 1 bit for every document of the collection; a posting list uses 32 bits for every "
         "document that contains the term. With 3,200,000 documents, the bitmap is the smaller one for terms found in "
         "more than ____ documents. (Digits only, no commas.)",
         "100000", "For which list length are the two sizes equal?",
         "The bitmap always takes 3,200,000 bits. A list of n ids takes 32n bits, which is the same at n = 100,000, or "
         "1 document in 32. Some engines use bitmaps for very common terms and lists for the rest.",
         topic="boolean-merge", level=3),
    mcq("In a collection of 8 million documents, a rare term has a sorted list of 50 ids. A very common term is stored as a "
        "bitmap: bit number d is 1 if document d contains the term. Which way to compute the AND of the two terms does the "
        "least work?",
        ["Look up the bit of each of the 50 ids in the bitmap",
         "Turn the bitmap into a list of ids and merge the two",
         "Turn the 50 ids into a bitmap and AND all of the bits",
         "Go through the bitmap and look up each id in the list"], 0,
        "What can you do with a bitmap at once, without reading what comes before?",
        "Bit d stands at a known place, so each of the 50 ids costs one direct look-up. The other three ways go through the "
        "whole bitmap: 8 million bits, or 125,000 words of 64 bits.",
        analogy="Checking 50 seat numbers on a seating plan, not reading the plan row by row.",
        topic="boolean-merge", level=4),

    # ---- order-skips
    mcq("The query is `visa AND embassy AND passport AND apostille`, and the engine merges two lists at a time. The table gives the "
        "number of documents for each word. Which two lists should be merged first?",
        ["apostille and passport", "visa and embassy", "passport and embassy", "apostille and visa"], 0,
        "You want the intermediate result, and the lists read for it, to be as small as possible.",
        "Merge the two shortest lists first: 40 and 3,000. At most 40 ids are left to be checked against the two "
        "long lists. The answer is the same in any order, but the work is not.",
        code="visa       90000\nembassy    20000\npassport    3000\napostille     40", lang="text",
        analogy="A database planner also applies the most selective filter first.",
        topic="order-skips", level=1),
    tf("The query `metro AND tickets AND delhi` cannot match more documents than the shortest of the three posting "
       "lists has.",
       True,
       "Where must every matching document appear?",
       "A match must be in all three lists, so also in the shortest one. That list is a ceiling for the size of the "
       "result.",
       topic="order-skips", level=1),
    mcq("What is a skip pointer in a posting list?",
        ["A shortcut from one posting to a later one in the same list",
         "A mark on a posting whose document has since been deleted",
         "A link from one term's list to the list of the next term",
         "A note that a term is too common to be used in a query"], 0,
        "It helps when the other list is already far ahead.",
        "A skip pointer shows an id some places ahead and leads there. If that id is not beyond the target, all the "
        "postings in between can be passed without being read.",
        analogy="Express stops on a metro line: ride past the small stations, then change to the slow train.",
        topic="order-skips", level=2),
    fill("A common rule places skip pointers √P postings apart in a list of P postings. In a list of 10,000 postings, "
         "each skip leads ____ postings ahead. (Whole number.)",
         "100", "Which number times itself gives 10,000?",
         "√10,000 = 100, so there are about 100 skips of 100 postings each. An id is then found with at most about 100 "
         "skips and 100 single steps, not 10,000 steps.",
         topic="order-skips", level=2),
    out('size = {"a": 1000, "b": 10, "c": 500}\ndef cost(order):\n    kept, total = size[order[0]], 0\n'
        '    for t in order[1:]:\n        total += kept + size[t]\n        kept = min(kept, size[t])\n    return total\n'
        'print(cost("bca"), cost("acb"))',
        ["1520 2010", "1510 1510", "2010 1520", "1520 3000"], 0,
        "A merge costs the two lengths added. Afterwards, at most the shorter length is kept.",
        "b, c, a: (10 + 500) + (10 + 1000) = 1520. a, c, b: (1000 + 500) + (500 + 10) = 2010. The long list is read in "
        "full either way here; with skips the difference becomes much larger.",
        topic="order-skips", level=2),
    mcq("Two lists are intersected. The pointer in A is at 16, where a skip leads to 28. The pointer in B is at 20. What "
        "should the merge do?",
        ["Step to 19, since the skip goes beyond 20",
         "Skip to 28, since that saves two steps",
         "Move B on, since A has a skip pointer",
         "Skip to 28, then walk B back to 16"], 0,
        "Which ids of A would the jump leave unread, and could one of them be 20?",
        "Jumping to 28 could pass an id 20 in A without seeing it. A skip is safe only when the id it leads to is not "
        "beyond the current id of the other list.",
        code="A: 16  19  23  28  34  41     (skip: 16 -> 28)\nB: 20  41  60", lang="text",
        topic="order-skips", level=3),
    out('from bisect import bisect_left\nlong = list(range(0, 3000, 3))     # 0, 3, 6, ...\n'
        'short, hits, lo = [7, 300, 2001], [], 0\nfor d in short:\n    lo = bisect_left(long, d, lo)\n'
        '    if lo < len(long) and long[lo] == d:\n        hits.append(d)\nprint(hits)',
        ["[300, 2001]", "[7, 300, 2001]", "[300]", "[100, 667]"], 0,
        "Which of the three short-list ids are in the long list?",
        "The long list holds the multiples of 3 below 3000. 300 and 2001 are multiples of 3, 7 is not. Each lookup is a "
        "binary search that starts where the last one stopped, so three ids need a few dozen comparisons and not a walk "
        "over 1,000 postings.",
        topic="order-skips", level=2),
    tf("Skip pointers speed up `tea OR coffee` as much as they speed up `tea AND coffee`.",
       False,
       "Which postings may be left out of the answer to an OR?",
       "An OR returns every id of both lists, so none can be jumped over. An AND may jump over ids that the other "
       "list cannot match.",
       topic="order-skips", level=3),
    mcq("The query is `(tea OR coffee) AND (delhi OR goa) AND monsoon`. The engine estimates the size of an OR by adding "
        "the document frequencies. In which order should it combine the three parts?",
        ["(tea OR coffee), then monsoon, then (delhi OR goa)",
         "(delhi OR goa), then (tea OR coffee), then monsoon",
         "monsoon, then (delhi OR goa), then (tea OR coffee)",
         "monsoon, then (tea OR coffee), then (delhi OR goa)"], 0,
        "Turn each part into one estimated length first.",
        "The estimates are 500, 1,000 and 600, so the order is tea/coffee, monsoon, delhi/goa. Starting with "
        "delhi/goa because 'goa' is the rarest word is wrong: the OR also brings in the 900 of 'delhi'.",
        code="tea 300    coffee 200    delhi 900    goa 100    monsoon 600", lang="text",
        diagram="""
tea OR coffee    300 + 200 =  500   first
monsoon                       600   second
delhi OR goa     900 + 100 = 1000   last
""",
        topic="order-skips", level=3),
    mcq("Posting lists are compressed in blocks of 128 ids. Outside the compressed data, the index keeps the last id of "
        "each block. What does this make possible for `rare AND common`?",
        ["Passing over whole blocks without decompressing them",
         "Reading the ids of a block without decompressing them",
         "Merging the lists without having to sort them by id",
         "Dropping the blocks of the rare term from the result"], 0,
        "You look for id 5,000 and see that a block ends at 4,310.",
        "If the last id of a block is smaller than the id being looked for, nothing in it can match. Only the few blocks "
        "that may hold a match are read and decompressed.",
        diagram="""
looking for 5000
 last=1207    last=4310    last=5630    last=8001
[ 128 ids ]  [ 128 ids ]  [ 128 ids ]  [ 128 ids ]
   pass         pass        decode      not needed
""",
        topic="order-skips", level=4),
    mcq("Two words each occur in half of several million documents, independently of each other. Skip pointers that lead "
        "hundreds of postings ahead did not make `word1 AND word2` faster. Why?",
        ["The next possible match is nearly always a few ids away",
         "Skip pointers work only when both lists are very short",
         "The two lists have no document in common to skip to",
         "Skip pointers need lists that are not sorted by their id"], 0,
        "How far does a pointer have to move before it reaches the other pointer's id?",
        "With both lists this dense, the pointers stay close together, so almost every skip would land beyond the "
        "target. Checking the skips is then extra work. They pay off when one list is much shorter than the other.",
        topic="order-skips", level=4),

    # ---- phrase-positional
    mcq("What does a positional index store for a term, in addition to the ids of its documents?",
        ["The places in each document where it occurs",
         "Where on the disk each document is kept",
         "Where in the results a document was shown",
         "Where in the dictionary the term is stored"], 0,
        "It is needed to check that two words stand next to each other.",
        "For each document of a term it keeps the word positions, such as 3, 17 and 40. With these the engine can test "
        "word order and distance.",
        topic="phrase-positional", level=1),
    out('words = "chai garam chai piyo chai".split()\nprint([i for i, w in enumerate(words) if w == "chai"])',
        ["[0, 2, 4]", "[1, 3, 5]", "[0]", "3"], 0,
        "enumerate starts counting at 0.",
        "The word is the 1st, 3rd and 5th of the text, which are the positions 0, 2 and 4. This is the list that a "
        "positional index stores for the term in this document.",
        topic="phrase-positional", level=1),
    out('pos = {"garam": [3, 9], "chai": [1, 4, 12]}    # in one document\n'
        'print([p for p in pos["garam"] if p + 1 in pos["chai"]])',
        ["[3]", "[4]", "[3, 9]", "[]"], 0,
        "For the phrase 'garam chai', where must 'chai' be if 'garam' is at p?",
        "'garam' at 3 is followed by 'chai' at 4, so the phrase starts at 3. After 9, position 10 is not 'chai'.",
        topic="phrase-positional", level=2),
    mcq("An index stores only pairs of neighbouring words as terms. The phrase \"indian rail network\" is run as "
        "`\"indian rail\" AND \"rail network\"`. Which text is returned although the phrase is not in it?",
        ["indian rail adds a line to the rail network",
         "map of the indian rail network for tourists",
         "the rail network now reaches an indian port",
         "an indian city plans its own network of rail"], 0,
        "Look for a text that has both pairs, but not the three words in a row.",
        "The first text contains 'indian rail' and 'rail network' in different places. The second has the real phrase, "
        "and the other two miss at least one pair.",
        diagram="""
text 1   [indian rail] adds a line to the [rail network]
          pair found                       pair found
         the three words are never in a row
""",
        topic="phrase-positional", level=2),
    out('fast = [2, 20, 41]     # positions in one document\ntrain = [5, 19, 60]\n'
        'print([(f, t) for f in fast for t in train if abs(f - t) <= 3])',
        ["[(2, 5), (20, 19)]", "[(2, 5)]", "[(20, 19)]", "[(2, 5), (20, 19), (41, 60)]"], 0,
        "abs() ignores which word comes first.",
        "The distances are 3 for (2, 5) and 1 for (20, 19), and both are at most 3. 41 and 60 are 19 apart. This is a "
        "proximity query: within k words, in either order.",
        topic="phrase-positional", level=2),
    mcq("An indexer drops stop words and then numbers the remaining words 0, 1, 2, ... As a result, the phrase query "
        "\"delhi goa\" matches the text \"flights to delhi from goa\". Which change avoids this and still leaves stop words "
        "out of the index?",
        ["Give each word its position in the original text",
         "Number the remaining words from 1 instead of 0",
         "Store the positions in sorted order for each word",
         "Store a word's position only once per document"], 0,
        "Which numbers would 'delhi' and 'goa' get before the stop words were dropped?",
        "In the original text 'delhi' is at 2 and 'goa' at 4, so they are not adjacent. The gap in the numbers shows that "
        "something stood in between.",
        diagram="""
text         flights  to  delhi  from  goa
renumbered       0     -     1     -     2   adjacent
original         0     -     2     -     4   not adjacent
""",
        topic="phrase-positional", level=3),
    tf("Every document is made twice as long by repeating its own text. The lists of document ids stay the same, but the "
       "number of stored positions doubles.",
       True,
       "Which of the two counts documents, and which counts occurrences?",
       "No document gains a new word, so the ids do not change. Every occurrence has its own position, and there are twice "
       "as many. Positional data grows with the length of the text.",
       topic="phrase-positional", level=3),
    out('pos = {"to": [1, 7, 20], "be": [2, 8, 15], "or": [3, 21]}\nstarts = None\n'
        'for k, w in enumerate(["to", "be", "or"]):\n    s = {p - k for p in pos[w]}\n'
        '    starts = s if starts is None else starts & s\nprint(sorted(starts))',
        ["[1]", "[1, 7]", "[1, 20]", "[1, 2, 3]"], 0,
        "Subtracting k turns each position into the place where the phrase would have to start.",
        "The possible starts are {1, 7, 20}, {1, 7, 14} and {1, 19}. Only 1 is in all three. 7 has 'to be' but no 'or' at "
        "9.",
        diagram="""
word  shift  positions     possible starts
to      0    1  7  20      1  7  20
be      1    2  8  15      1  7  14
or      2    3  21         1  19
                 in all three:  1
""",
        topic="phrase-positional", level=4),
    mcq("A job record has a list field with two values: \"data science\" and \"engineer trainee\". The engine numbers the "
        "words of the whole field one after another, so the phrase query \"science engineer\" matches. What is a good fix?",
        ["Add a large jump in position between the values",
         "Remove the positions from this field's postings",
         "Sort the values before their words are numbered",
         "Start each value again from the same position 0"], 0,
        "The last word of one value and the first word of the next must not look adjacent.",
        "With 'science' at 1 and 'engineer' at 102, say, no phrase can cross the border. Restarting at 0 creates new "
        "false matches, because words of different values then share positions.",
        analogy="Like joining CSV values without a separator: the end of one runs into the start of the next.",
        topic="phrase-positional", level=4),
    mcq("A positional index is given extra entries for a few chosen two-word phrases, each with its own posting list. For "
        "which phrases does this save the most time per query?",
        ["Two very common words that seldom stand together",
         "Two rare words that nearly always stand together",
         "A very rare word followed by a very common word",
         "Two rare words with no document in common at all"], 0,
        "Compare the work done without the entry with the length of the entry's own list.",
        "Without the entry, two very long lists and all their positions are merged for a small result, as for \"the who\". "
        "With a rare word in the phrase, the rare list already limits the work.",
        topic="phrase-positional", level=4),

    # ---- normalising
    mcq("An index stores all its terms in lower case, but queries are looked up exactly as typed. What does a search for "
        "'Pune' return?",
        ["Nothing, since the index has only 'pune'",
         "All the pages with 'pune' in any case form",
         "Only the pages that write it as 'Pune'",
         "Only the pages that write it as 'pune'"], 0,
        "Which exact string is looked for in the dictionary?",
        "The dictionary has the term 'pune' and no term 'Pune', so the lookup fails. The query must go through the same "
        "steps as the documents.",
        analogy="Storing emails in lower case but checking the login with the text as typed: the user is never found.",
        topic="normalising", level=1),
    out('words = ["Rail", "rail", "RAIL", "Bus"]\nprint(len(set(words)), len({w.lower() for w in words}))',
        ["4 2", "4 4", "2 2", "4 3"], 0,
        "A set keeps each different string once.",
        "The four strings are all different, so without case folding they are four terms. In lower case only 'rail' and "
        "'bus' are left.",
        topic="normalising", level=1),
    tf("A search for 'cleaning' usually returns more pages after stemming is added to both the documents and the query.",
       True,
       "How many different words share one stem?",
       "Pages with 'cleaned', 'cleans' or 'clean' now have the same term as the query. More pages match, and some of the "
       "new ones may be about something else.",
       topic="normalising", level=1),
    mcq("An index leaves out the words 'to', 'be', 'or' and 'not'. Which search suffers the most?",
        ["The phrase \"to be or not to be\"",
         "The phrase \"train to mysuru\"",
         "The query `hamlet AND speech`",
         "The query `play OR theatre`"], 0,
        "Remove the four words from each query. What is left?",
        "The famous line consists only of dropped words, so nothing is left to look up. The other queries still have "
        "words that the index knows.",
        topic="normalising", level=2),
    mcq("Which distinction is lost when all text is put in lower case?",
        ["'US' the country and 'us' the pronoun",
         "'colour' and 'color' for the same thing",
         "'bank' of a river and 'bank' for money",
         "'train' the vehicle and 'trains', plural"], 0,
        "Find the pair that differs only in capital letters.",
        "'US' and 'us' become one term. 'colour' and 'color' stay different, the two meanings of 'bank' were never "
        "separate terms, and 'trains' keeps its s.",
        topic="normalising", level=2),
    out('def stem(w):\n    for end in ("ity", "al", "e"):\n        if w.endswith(end):\n'
        '            return w[:-len(end)]\n    return w\nprint(stem("university") == stem("universe"))',
        ["True", "False", "None", "univers"], 0,
        "Write down what is left of each word after its ending is cut.",
        "Both become 'univers', so a search for 'universe' also returns pages about universities. Cutting endings joins "
        "some words that are not related in meaning.",
        topic="normalising", level=2),
    fill("Before case folding, 'Rail' is in 40 documents and 'rail' in 100. 20 documents contain both forms. After "
         "folding, the posting list of 'rail' has ____ documents. (Whole number.)",
         "120", "A document that has both forms is in both of the old lists.",
         "40 + 100 - 20 = 120. The new list is the OR of the two old lists, and a document is listed once.",
         topic="normalising", level=2),
    tf("Leaving the 30 most common words out of an index mainly saves space in the dictionary of terms.",
       False,
       "How many dictionary entries disappear, and how long are their lists?",
       "The dictionary loses only 30 entries. The saving is in the postings: these words occur in a large share of the "
       "documents, so their lists are among the longest.",
       topic="normalising", level=3),
    mcq("Some pages store 'é' as one character, others as an 'e' followed by a combining accent. Both look the same on the "
        "screen. Pages and queries are lower-cased and split at spaces, nothing else. A search for 'café' misses some pages "
        "that show this word. Which extra step on both sides fixes it?",
        ["Bring the text into one Unicode normal form",
         "Turn all letters into capitals on both sides",
         "Cut the usual endings off with a stemmer",
         "Remove the most common words from the text"], 0,
        "Two words that look the same can be two different strings.",
        "The two spellings are different character sequences, so they become two terms. A normal form such as NFC writes both "
        "in the same way. It has to run on the pages and on the query, like every other step.",
        topic="normalising", level=3),
    mcq("A search for 'tv' should also find 'television'. The team adds the synonym to the query (`tv OR television`) and "
        "not to the indexed documents. What is the main advantage?",
        ["The synonym list can change without a new index",
         "Each query has fewer posting lists to be merged",
         "Pages that use both of the words are counted twice",
         "The documents no longer need to be tokenised"], 0,
        "What has to be done again when a synonym is added next month?",
        "Query-side synonyms take effect at once. The price is longer queries with more lists to merge. Synonyms stored at "
        "index time make queries short, but each change means indexing again.",
        topic="normalising", level=3),
    mcq("A stemmer that turns 'policies' into 'polici' and 'trains' into 'train' is switched on for queries only. The index "
        "still holds unstemmed words. What do users see?",
        ["'policies' finds nothing, and 'trains' finds only pages with 'train'",
         "'policies' finds nothing, and 'trains' finds only pages with 'trains'",
         "'policies' finds pages with 'policy', and 'trains' pages with 'train'",
         "Both words find the same pages as before, only in another order"], 0,
        "Look up the stemmed query word in a dictionary of full words.",
        "No document contains the string 'polici'. 'train' is an ordinary word, so that search seems to work, but it misses "
        "the pages that write 'trains'. Such half-working queries hide the bug.",
        topic="normalising", level=4),
    mcq("Quoted searches must match the exact word form, and all other searches should match any form of the word. How can "
        "one positional index support both?",
        ["Store the exact word and a marked stem at the same position",
         "Store the exact word and a marked stem at two positions in a row",
         "Store only the stem, and compare quoted words with it",
         "Store only the exact word, and stem the quoted searches"], 0,
        "Both kinds of term are needed, and phrases must still work.",
        "Quoted queries look up exact terms and the others look up stems; the mark keeps the two kinds apart. Sharing one "
        "position keeps neighbours adjacent; separate positions would push words apart and break phrases. The price is a "
        "larger index.",
        topic="normalising", level=4),

    # ---- tolerant
    fill("Edit distance is the smallest number of single-character insertions, deletions and replacements that turns one "
         "word into another. The edit distance between 'bus' and 'buses' is ____. (Whole number.)",
         "2", "What has to be added to the shorter word?",
         "Insert 'e' and 's': two edits. The words differ in length by two, so fewer edits cannot be enough.",
         topic="tolerant", level=1),
    tf("In a search where `*` stands for any run of characters, the pattern `rail*` matches 'railway' but not 'rail'.",
       False,
       "Can a run of characters be empty?",
       "`*` also stands for no characters at all, so 'rail' matches too, together with 'rails' and 'railway'.",
       topic="tolerant", level=1),
    out('from bisect import bisect_left\nvocab = ["radio", "rail", "rails", "railway", "rain", "rate"]\n'
        'lo = bisect_left(vocab, "rail")\nhi = bisect_left(vocab, "raim")   # l -> m, the next letter\n'
        'print(vocab[lo:hi])',
        ["['rail', 'rails', 'railway']", "['rails', 'railway']", "['rail', 'rails', 'railway', 'rain']", "['rail']"], 0,
        "Where would 'raim' stand in this sorted list?",
        "'rail' is at index 1, and 'raim' would go between 'railway' and 'rain'. The slice between them holds every term "
        "that starts with 'rail': a trailing wildcard costs two binary searches.",
        topic="tolerant", level=2),
    out('def dist(a, b):\n    if not a or not b:\n        return len(a) + len(b)\n'
        '    return min(dist(a[1:], b) + 1,                     # delete\n'
        '               dist(a, b[1:]) + 1,                     # insert\n'
        '               dist(a[1:], b[1:]) + (a[0] != b[0]))    # replace\nprint(dist("kota", "goa"))',
        ["2", "3", "1", "4"], 0,
        "Do not trace the recursion. Find the fewest edits by hand.",
        "Replace 'k' by 'g' and delete 't': kota, gota, goa. One edit is not enough: the lengths differ, so one deletion is "
        "needed, and no single deletion gives 'goa'.",
        diagram="""
k o t a
| | | |
g o - a      replace k -> g, delete t: 2 edits
""",
        topic="tolerant", level=2),
    mcq("A dictionary is stored in sorted order. Which addition makes the pattern `*pur` (jaipur, nagpur, raipur) fast to "
        "look up?",
        ["A second sorted list with every term written backwards",
         "A second sorted list with the terms ordered by length",
         "A hash table that maps every term to its posting list",
         "A table with the document frequency of every term"], 0,
        "Sorted order helps when the start of the word is known.",
        "Written backwards, the three terms are 'rupiaj', 'rupgan' and 'rupiar', and the pattern becomes `rup*`: one range in "
        "the sorted list. The other three would still have to look at every term.",
        diagram="""
reversed list
  ...
  rupgan   -> nagpur
  rupiaj   -> jaipur     rup* is one range
  rupiar   -> raipur
  ...
""",
        topic="tolerant", level=2),
    out('def grams(s):\n    return {s[i:i+2] for i in range(len(s) - 1)}\nneed = grams("$red")     # for the pattern red*\n'
        'words = ["redo", "retired", "bored", "reader"]\nprint([w for w in words if need <= grams("$" + w + "$")])',
        ["['redo', 'retired']", "['redo']", "['redo', 'retired', 'bored']", "['redo', 'retired', 'reader']"], 0,
        "`<=` asks whether `$r`, `re` and `ed` all occur somewhere in the word.",
        "'retired' starts with 'r' and contains 're' and 'ed', only not in one piece. 'bored' lacks `$r`, and 'reader' lacks "
        "'ed'. K-grams give candidates, which must then be checked against the pattern `red*`.",
        diagram="""
         $r   re   ed
redo      x    x    x    candidate, matches red*
retired   x    x    x    candidate, does NOT match red*
bored     -    x    x
reader    x    x    -
""",
        analogy="Like a hash comparison: it rules most items out quickly, and the survivors still need a full check.",
        topic="tolerant", level=3),
    mcq("A spelling corrector suggests every dictionary term within edit distance 2 of the typed word. It works for long "
        "words, but for three-letter words it offers dozens of unrelated terms. What is a sensible fix?",
        ["Allow fewer edits when the typed word is short",
         "Allow more edits when the typed word is short",
         "Compare only the terms that have the same length",
         "Leave out all the short terms from the dictionary"], 0,
        "What share of a three-letter word do two edits change?",
        "Two edits can replace most of a short word, so many unrelated words count as 'close'. A common choice is to allow no "
        "edits for the shortest words, one for medium ones and two only for long ones.",
        topic="tolerant", level=2),
    mcq("For every term, an index stores all rotations of the term plus an end mark `$`: for 'goa' these are goa$, oa$g, a$go "
        "and $goa. Prefix lookup on the rotations is fast. Which lookup answers the pattern `s*ing`?",
        ["`ing$s*`", "`s$ing*`", "`$sing*`", "`gni$s*`"], 0,
        "Turn the pattern `s*ing$` round until the star is at the end.",
        "Rotating `s*ing$` puts the star last: `ing$s*`. For 'sailing', the rotation 'ing$sail' has this prefix. The price is "
        "a much larger dictionary, with one entry per character of every term plus one.",
        diagram="""
pattern with end mark    s * i n g $
rotate until * is last   i n g $ s *
term 'sailing'           i n g $ s a i l    match
""",
        topic="tolerant", level=4),
    mcq("Users of a shop often type 'recieve', and no correction is offered, because a few product reviews contain the same "
        "misspelling. Which rule handles this best?",
        ["Suggest a close term if it is far more frequent",
         "Suggest a close term only if a word is not indexed",
         "Suggest a close term for every word that is typed",
         "Suggest a close term if it is longer than the word"], 0,
        "Being in the dictionary does not prove that a word is spelled correctly.",
        "The index also holds its authors' mistakes. If 'receive' is a small change away and occurs thousands of times more "
        "often, it is probably what was meant. Suggesting for every word would disturb correct queries.",
        topic="tolerant", level=3),

    # ---- compression
    out('ids = [3, 7, 8, 20]\ngaps = [ids[0]] + [b - a for a, b in zip(ids, ids[1:])]\nprint(gaps)',
        ["[3, 4, 1, 12]", "[4, 1, 12]", "[3, 4, 5, 17]", "[3, 7, 8, 20]"], 0,
        "The first id stays. After that, each number is a difference between neighbours.",
        "7 - 3 = 4, 8 - 7 = 1 and 20 - 8 = 12. [3, 4, 5, 17] subtracts the first id each time and not the previous one.",
        diagram="""
ids     3      7      8      20
           +4     +1     +12
gaps    3      4      1      12
""",
        topic="compression", level=1),
    fill("A posting list is stored as a first id followed by gaps: 5, 2, 10. The last document id in the list is ____. "
         "(Whole number.)",
         "17", "Rebuild the ids one after another.",
         "The ids are 5, then 5 + 2 = 7, then 7 + 10 = 17.",
         topic="compression", level=1),
    mcq("Why does storing gaps save the most space for very common words?",
        ["Their documents lie close together, so gaps are small",
         "Their documents have small ids at the front of the index",
         "Their posting lists contain fewer ids than other lists",
         "Their posting lists do not have to be kept in order"], 0,
        "If a word is in every second document, how far apart are its ids?",
        "A word in half the documents has an average gap of about 2, which needs very few bits. A rare word has large gaps, "
        "but its list is short, so there is little to save.",
        topic="compression", level=1),
    fill("Variable-byte code puts 7 bits of the number into each byte. The number 20,000 needs ____ bytes. (Whole number.)",
         "3", "What is the largest number that fits into 7 bits, and into 14 bits?",
         "One byte reaches 127 and two bytes reach 128 x 128 - 1 = 16,383. 20,000 is larger, so it needs three bytes, which "
         "reach about 2 million.",
         diagram="""
bytes   bits   largest number
  1       7              127
  2      14           16,383
  3      21        2,097,151
""",
         topic="compression", level=2),
    out('def encode(n):                   # variable-byte\n    out = [n % 128 + 128]        # +128 marks the last byte\n'
        '    n //= 128\n    while n:\n        out.insert(0, n % 128)\n        n //= 128\n    return out\n'
        'print(encode(5), encode(300))',
        ["[133] [2, 172]", "[5] [2, 44]", "[133] [172, 2]", "[133] [130, 172]"], 0,
        "Write 300 as a number of 128s plus a rest. Only the last byte gets the mark.",
        "5 fits into one byte, which is also the last: 5 + 128 = 133. 300 = 2 x 128 + 44, so the bytes are 2 and "
        "44 + 128 = 172. The decoder knows that a number ends at a byte of 128 or more.",
        diagram="""
300 = 2 x 128 + 44

byte 1    0 0000010      2, more to come
byte 2    1 0101100     44, last byte (128 + 44)
""",
        topic="compression", level=2),
    tf("An index with compressed posting lists must answer queries more slowly than the same index without compression, "
       "because the lists have to be decoded.",
       False,
       "Decoding is one cost. What else takes time when a long list is used?",
       "The lists also have to be brought from disk or main memory. Smaller lists mean less to read and more of them in the "
       "cache, and this often saves more time than fast decoding costs.",
       topic="compression", level=2),
    out('def size(n):          # bytes in variable-byte code\n    return 1 if n < 128 else 1 + size(n // 128)\n'
        'ids = [1000, 1005, 1010, 1300]\ngaps = [1000, 5, 5, 290]\nprint(sum(map(size, ids)), sum(map(size, gaps)))',
        ["8 6", "8 5", "16 6", "4 4"], 0,
        "One byte is enough up to 127. Which of the eight numbers are larger than that?",
        "All four ids need 2 bytes: 8 in total. Of the gaps, 1000 and 290 need 2 bytes and the two fives need 1 each: 6 in "
        "total. The saving comes from the gaps, not from the byte code alone.",
        analogy="Like a git history: small diffs take less room than a full copy of every version.",
        topic="compression", level=3),
    fill("A block holds 128 gaps, and the largest is 13. All gaps are stored with the same number of bits, as few as "
         "possible. The block takes ____ bytes. (Whole number.)",
         "64", "How many bits does the number 13 need?",
         "13 is 1101 in binary: 4 bits. 128 x 4 = 512 bits = 64 bytes, half a byte per posting. Variable-byte code would take "
         "one byte per gap: 128 bytes.",
         topic="compression", level=3),
    mcq("A posting list is stored as variable-byte gaps with no other data. Why does a binary search for id 9,000 not work "
        "on it?",
        ["An id is known only after adding all the gaps before it",
         "The gaps are in decreasing order from start to end",
         "A list of gaps leaves out some of the document ids",
         "Variable-byte code cannot represent ids above 8,191"], 0,
        "You land in the middle and read the number 6. What does it tell you?",
        "A gap has no meaning without the id before it. The numbers also differ in length, so the middle one is hard to find. "
        "Storing a full id at the start of each block makes jumps possible again.",
        topic="compression", level=3),
    mcq("A block of 256 gaps is stored with one bit width for all. All the gaps are below 8 except one, which is 3,000, so the "
        "block grows from 96 to 384 bytes. Which change keeps the block small?",
        ["Use 3 bits for all, and store the one large gap separately",
         "Use 12 bits for all, and sort the gaps from small to large",
         "Use 3 bits for all, and cut the one large gap down to 7",
         "Use 32 bits for all, so that no gap needs special handling"], 0,
        "One gap decides the width for all 256.",
        "3,000 needs 12 bits, so every gap is given 12. Storing the few outliers as exceptions keeps the others at 3 bits. "
        "Sorting the gaps, or cutting one down, would destroy the ids.",
        diagram="""
256 gaps x  3 bits =  96 bytes  (+ a few bytes for 3,000)
256 gaps x 12 bits = 384 bytes
""",
        topic="compression", level=4),
    mcq("A team gives out document ids in the order of the sorted page URLs, no longer at random. The gap-coded posting lists "
        "become much smaller, with the same documents and terms. Why?",
        ["Similar pages get neighbouring ids, so many gaps are small",
         "Each term is now found in fewer pages, so lists are shorter",
         "The ids themselves are smaller numbers than they were before",
         "Sorted URLs let the index leave out the ids of similar pages"], 0,
        "Pages in one folder of a site often share the same words.",
        "The number of postings has not changed. Pages of one site stand together and share vocabulary, so a term's ids come "
        "in clusters: many gaps of 1 or 2 and a few large ones cost less than evenly spread gaps.",
        topic="compression", level=4),

    # ---- updates-shards
    out('main = [2, 5, 9]      # list in the large index\nfresh = [12]          # list in the small new index\n'
        'deleted = {5}\nprint([d for d in main + fresh if d not in deleted])',
        ["[2, 9, 12]", "[2, 5, 9, 12]", "[2, 9]", "[12]"], 0,
        "The query reads both lists and then applies the marks.",
        "Document 5 is still in the stored list but is marked as deleted, so it is left out. Document 12 is found at once "
        "through the small index.",
        diagram="""
main  -> 2, 5, 9  --+
                    +--> 2, 5, 9, 12 --> drop marked 5
fresh -> 12       --+                    = 2, 9, 12
""",
        topic="updates-shards", level=1),
    tf("Before a new document can be found, the inverted index of the whole collection has to be built again.",
       False,
       "Could a query look in two places?",
       "New documents go into a small extra index that is quick to build, and queries read both. The parts are merged later, "
       "in the background.",
       analogy="Like a write-ahead buffer in a database: recent rows live in a small structure until they are merged.",
       topic="updates-shards", level=1),
    mcq("A product text is changed from 'on sale' to 'sold out'. The engine adds the new version as a new document and does "
        "nothing else. What is the effect?",
        ["A search for 'sale' still finds the old version",
         "A search for 'sold' cannot find the new version",
         "A search for 'sale' now finds the new version",
         "A search for either word finds nothing any more"], 0,
        "Which postings still point to the old text?",
        "The postings of the old version are still there. A change has two halves: mark the old version as deleted, and add the "
        "new one.",
        topic="updates-shards", level=2),
    tf("If small segments are never merged, a collection with constant updates gets slower to query, although each segment "
       "is fast.",
       True,
       "How many dictionaries does one query word have to be looked up in?",
       "Each segment has its own dictionary and lists, and a query visits all of them. Merging keeps their number low.",
       topic="updates-shards", level=2),
    mcq("An index is split over 8 machines by document: each machine fully indexes one eighth of the documents. Which machines "
        "must work on the query `goa AND beach` to find all the matches?",
        ["All 8, since any of them may hold a match",
         "Only 1, the machine that indexes both words",
         "At most 2, one machine for each of the words",
         "Exactly 4, since half of them can be left out"], 0,
        "Where could a document with both words be stored?",
        "Documents are spread over all the machines, whatever words they contain. Each machine intersects its own two short "
        "lists, and the partial results are put together. At most 2 is the answer for sharding by term.",
        diagram="""
goa AND beach --> shard 1: own AND --+
              --> shard 2: own AND --+--> join the results
              --> ...              --+
              --> shard 8: own AND --+
""",
        topic="updates-shards", level=2),
    out('segs = []                     # segment sizes\nfor _ in range(11):           # 11 small segments arrive\n'
        '    segs.append(1)\n    while len(segs) > 1 and segs[-1] == segs[-2]:\n        last = segs.pop()\n'
        '        segs[-1] += last      # merge two equal ones\nprint(segs)',
        ["[8, 2, 1]", "[11]", "[4, 4, 2, 1]", "[1, 2, 8]"], 0,
        "Two equal neighbours never stay. Follow the list for the first four arrivals and look for the pattern.",
        "The sizes behave like the binary digits of 11 = 8 + 2 + 1. After n arrivals there are at most about log2(n) segments, and "
        "each document has been copied at most about log2(n) times.",
        diagram="""
1 -> [1]        4 -> [4]
2 -> [2]        8 -> [8]
3 -> [2, 1]    10 -> [8, 2]    11 -> [8, 2, 1]
""",
        analogy="The game 2048: two equal tiles become one of double size.",
        topic="updates-shards", level=3),
    mcq("An index is sharded by term, and 'covid' and 'vaccine' are on different machines. What makes `covid AND vaccine` "
        "expensive?",
        ["Many posting ids must be sent from one machine to another",
         "Each machine has to read the lists of all its other terms",
         "Every machine of the cluster has to take part in the query",
         "The document ids on the two machines cannot be compared"], 0,
        "A merge needs both lists in one place.",
        "Only two machines are involved, but the ids of one word must travel to the other machine before they can be "
        "intersected. For common words that is a lot of network traffic. With sharding by document, both lists are local.",
        topic="updates-shards", level=3),
    out('docs = range(20)      # going from 4 to 5 shards\nmoved = [d for d in docs if d % 4 != d % 5]\nprint(len(moved), "of", len(docs))',
        ["16 of 20", "4 of 20", "5 of 20", "20 of 20"], 0,
        "For which ids below 20 are the two remainders the same?",
        "Only 0, 1, 2 and 3 have the same remainder for 4 and 5. The other 16 documents move, although moving a fifth would be "
        "enough to fill the new shard. Many systems therefore fix a larger number of shards in advance, or use consistent "
        "hashing.",
        topic="updates-shards", level=3),
    mcq("Each query is sent to 100 document shards and waits for all of them. On every shard a small share of the requests is "
        "slow, independently of the other shards. At most about 1% of the queries may be slow. What share of slow requests "
        "can a single shard be allowed?",
        ["0.01%", "0.10%", "1.00%", "0.63%"], 0,
        "For very rare events, the chance that at least one of 100 happens is close to the sum of their chances.",
        "With a small share p per shard, a query meets a slow one with probability 1 - (1 - p)^100, about 100p. For 1% that "
        "gives p = 0.01%. With 1% on every shard, about 63% of the queries would be slow. So engines send a second request to "
        "a copy of a late shard, or answer without it.",
        diagram="""
slow per shard     slow queries, 100 shards
   1.00%                  63%
   0.10%                  10%
   0.01%                   1%
""",
        topic="updates-shards", level=4),
    mcq("An engine keeps its index in segments that are never edited: a deletion only marks the page, and a merge writes a new "
        "segment. Nearly all pages with 'budget' were deleted, and nothing has been merged since. For `budget AND railway`, "
        "the engine still treats 'budget' as the longer list. Why?",
        ["The stored document frequency still counts deleted pages",
         "Deleted pages are returned until the next merge is done",
         "Marking a page as deleted adds one more posting to the list",
         "The length of a list is measured anew for each of the queries"], 0,
        "Which number does the engine use to order the lists, and when is that number written?",
        "The postings and the counts in the segment stay as they were, so the order in which the lists are combined is "
        "chosen from old numbers, and the dead postings are read and dropped. A merge writes new lists and new counts.",
        topic="updates-shards", level=4),
    # END
]
