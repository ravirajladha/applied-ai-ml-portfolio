from helpers import mcq, tf, out, fill, lesson

SUBJECT = "nlp-parsing"

TOPICS = [
    ("why-structure", "Why sentence structure matters"),
    ("constituency", "Constituency and phrase structure"),
    ("cfg", "Context-free grammars and derivations"),
    ("ambiguity", "Structural ambiguity"),
    ("dependency", "Dependency grammar"),
    ("const-vs-dep", "Constituency vs dependency"),
    ("projectivity", "Projectivity and free word order"),
    ("algorithms", "Parsing algorithms: CKY and shift-reduce"),
    ("evaluation", "Evaluating parsers"),
    ("uses-transformers", "Uses of parsing and syntax in transformers"),
]

LESSONS = {
    "why-structure": lesson(
        "Words alone do not make meaning: their arrangement does. Knowing this tells you when counting "
        "words is enough and when a system needs structure.",
        ["Syntax is the set of rules for how words combine into phrases and sentences. Parsing means "
         "recovering that structure for one sentence.",
         "In a plain sentence the subject is the one doing the action, the object is the one it is done to, "
         "and "
         "the verb is the action word. English puts the subject before the verb and the object after it.",
         "A bag of words records which words occur and how often. Every reordering of a sentence has the "
         "same bag, so the bag cannot say who did what to whom.",
         "Related words can be far apart: a verb agrees with its subject even when a long clause stands "
         "between them. A fixed window of neighbouring words misses such links.",
         "Topic labelling mostly survives without structure. Tasks that depend on relations between words, "
         "such as "
         "extracting facts, do not."],
        example="""
from collections import Counter
a = "the cat chased the rat"
b = "the rat chased the cat"
print(Counter(a.split()) == Counter(b.split()))  # True
print(a == b)                                    # False
""",
        trap="Assuming the first noun is the doer. In 'The rat was chased by the cat' the rat comes first, "
             "yet the cat does the chasing. Position is a clue to structure, not the structure itself."),
    "constituency": lesson(
        "Words group into phrases, and phrases group into bigger phrases. Reading and writing these groups "
        "as brackets or trees is the first skill in parsing.",
        ["A constituent, or phrase, is a group of words that acts as one unit: it can often be replaced by "
         "a single word such as 'it' or 'they'.",
         "A phrase is named after its head, the main word in it. A noun phrase (NP) is built round a noun "
         "(a naming word), a verb phrase (VP) round a verb (an action word).",
         "Phrases nest: a VP can contain an NP, which can contain another phrase. The sentence (S) is the "
         "outermost phrase.",
         "Bracket notation writes one labelled bracket per phrase, as in `(S (NP ...) (VP ...))`. A tree "
         "drawing shows the same thing with one node per phrase.",
         "Two phrases are either separate or one lies inside the other. Brackets that partly overlap do not "
         "form a tree."],
        example="""
 Riya sold her old scooter

 (S (NP Riya) (VP sold (NP her old scooter)))

 NP = 'Riya'                 a one-word noun phrase
 NP = 'her old scooter'      head: scooter
 VP = 'sold her old scooter'
""",
        lang="text",
        trap="Thinking a phrase needs several words. A single name or pronoun fills the same slot as 'the "
             "tall girl from Pune', so it is a complete noun phrase too."),
    "cfg": lesson(
        "A context-free grammar is a small set of rewrite rules that can produce, and check, a whole "
        "language of sentences. It is the formal object that classic parsers are built on.",
        ["A rule `A -> B C` says the symbol A can be rewritten as B followed by C. Non-terminals (S, NP, VP) "
         "get rewritten; terminals are the actual words.",
         "A derivation starts from S and applies rules until only words are left. The record of which rule "
         "was used where is the parse tree.",
         "'Context-free' means a rule applies to its left-hand symbol wherever that symbol occurs, without "
         "looking at the neighbouring words.",
         "A rule whose left-hand symbol appears again on its right, such as `NP -> NP PP`, is recursive: "
         "finitely many rules then give unboundedly many sentences.",
         "A grammar checks form, not sense, and a plain one produces too much. Agreement ('this book', "
         "'these books') needs symbols split by number, or added features."],
        example="""
 S -> NP VP      VP -> V NP      V -> likes
 NP -> Riya | mangoes

 S
 NP VP
 Riya VP
 Riya V NP
 Riya likes NP
 Riya likes mangoes
""",
        lang="text",
        trap="Reading the arrow backwards. `VP -> V NP` does not say a verb turns into a verb phrase; it says "
             "a verb phrase can be made of a verb followed by a noun phrase."),
    "ambiguity": lesson(
        "One string of words can have several structures, each with its own meaning. Ambiguity is the main "
        "reason parsing is hard, and knowing its usual forms tells you where a parser will go wrong.",
        ["Structural ambiguity means the same words in the same order have more than one tree. It is not the "
         "same thing as one word having two meanings.",
         "Attachment ambiguity: a prepositional phrase (a group starting with 'with', 'in', 'on' and so on) "
         "can describe the verb or a nearby noun.",
         "Coordination ambiguity: with 'and' it can be unclear how much each joined part covers, as in "
         "'fresh fruit and vegetables'.",
         "Choices multiply. The number of ways to bracket words into nested pairs follows the Catalan "
         "numbers, which grow very fast: 42 ways for 6 words and 1,430 for 9.",
         "Picking the right tree needs knowledge about the particular words and the situation, not only "
         "about their categories."],
        example="""
 He watched the girl with binoculars

 A: watched [the girl] [with binoculars]
    -> he was using the binoculars

 B: watched [the girl with binoculars]
    -> the girl had the binoculars
""",
        lang="text",
        trap="Expecting one more phrase to add one more parse. Each new prepositional phrase can attach at "
             "several places, and these choices combine with all the earlier ones, so the count explodes."),
    "dependency": lesson(
        "Dependency grammar describes a sentence by linking each word to the word it depends on. The result "
        "is compact, easy to store as a list, and tells you subjects and objects directly.",
        ["Every word except one has exactly one head, the word it depends on. A head can have any number of "
         "dependents.",
         "The one word without a head in the sentence is the root. By convention it is the main verb or main "
         "predicate.",
         "Arcs are labelled with the relation. Common labels are `nsubj` for the subject of a verb and `obj` "
         "for its object.",
         "A tree over n words has n - 1 arcs between words. It has a single root and no cycles, so every "
         "word reaches the root by following heads.",
         "Schemes differ on details, such as whether a helper verb or the content word is the head. Know "
         "which scheme your data follows."],
        example="""
words = ["Riya", "quickly", "wrote", "letters"]
heads = [3, 3, 0, 3]     # 0 marks the root
for w, h in zip(words, heads):
    print(w, "<-", words[h - 1] if h else "ROOT")
# Riya <- wrote
# quickly <- wrote
# wrote <- ROOT
# letters <- wrote
""",
        trap="Reading the grammatical subject as the doer. In 'The letter was written by Riya' the subject is "
             "'letter'; schemes such as Universal Dependencies give it a separate passive-subject label."),
    "const-vs-dep": lesson(
        "Constituency and dependency are two pictures of the same sentence. Knowing what each makes easy "
        "lets you pick the right one and convert between them.",
        ["A constituency tree adds labelled phrase nodes above the words. A dependency tree has only the "
         "words, each linked to its head.",
         "Constituency makes phrase boundaries easy to read: where a noun phrase starts and ends. Dependency "
         "makes relations easy: which word is the subject of which verb.",
         "To convert constituency to dependency, choose a head child in every phrase by rule; the head words "
         "of the other children then depend on that head word.",
         "The way back needs extra conventions: one set of arcs can fit several bracketings, and it does not "
         "say what the phrases are called."],
        example="""
 (S (NP Riya) (VP wrote (NP two letters)))

 head rules:   S  -> its VP      VP -> its verb
               NP -> its noun

 wrote -> Riya         wrote -> letters
 letters -> two
""",
        lang="text",
        trap="Thinking a label such as NP tells you the subject. NP only names the kind of phrase; subject or "
             "object depends on where the phrase sits in the tree, or on the arc label in a dependency tree."),
    "projectivity": lesson(
        "Languages order their words differently, and some allow a lot of freedom. Projectivity is the "
        "property that tells you whether a tree fits the simple parsing algorithms.",
        ["English is mostly subject-verb-object. Hindi and most other major Indian languages are mostly "
         "subject-object-verb, with the verb last.",
         "Hindi marks roles with small words after the noun, such as `ne` and `ko`, so phrases can change "
         "places. The dependency arcs stay the same, which suits languages with freer order.",
         "A tree is projective when its arcs, drawn above the sentence, do not cross. The arc from an "
         "artificial ROOT, placed before the first word, counts as well.",
         "Put another way: in a projective tree each word together with its descendants covers one unbroken "
         "stretch.",
         "Crossing arcs appear when a word is separated from its head by words from outside that head's "
         "subtree. Simple transition-based parsers cannot build them."],
        example="""
 projective: the arcs nest
   w1   w2   w3   w4
   |______________|       w1 - w4
        |____|            w2 - w3

 non-projective: the arcs cross
   w1   w2   w3   w4
   |_________|            w1 - w3
        |_________|       w2 - w4
""",
        lang="text",
        trap="Assuming free word order means crossing arcs. Moving the object in front of the subject keeps "
             "both attached straight to the verb, so the tree stays projective."),
    "algorithms": lesson(
        "Two families of algorithms do most parsing. CKY fills a table over all spans; a transition-based "
        "parser makes one pass with a stack. Knowing both explains the usual trade of accuracy against speed.",
        ["CKY works bottom-up: it labels single words, then every longer span by joining two shorter spans "
         "that are already in the table, trying each cut point.",
         "CKY needs rules with two symbols on the right (or one word), and its work grows roughly with the "
         "cube of the sentence length.",
         "A transition-based parser keeps a stack and a buffer. SHIFT moves the next word onto the stack; "
         "arc actions link the top two stack items and remove the dependent.",
         "A sentence of n words takes about 2n actions, so transition-based parsing is linear and fast.",
         "It is greedy: each action is chosen from the current state only, and a wrong action changes every "
         "later state, so errors propagate."],
        example="""
 action     stack               buffer
 (start)    [ROOT]              [Riya sings]
 SHIFT      [ROOT Riya]         [sings]
 SHIFT      [ROOT Riya sings]   []
 LEFT-ARC   [ROOT sings]        []

 LEFT-ARC  added  sings -> Riya
 RIGHT-ARC comes next and adds  ROOT -> sings
""",
        lang="text",
        trap="Attaching a word to its head too early. In the arc-standard system the dependent leaves the "
             "stack, so dependents of its own that arrive later can no longer be attached to it."),
    "evaluation": lesson(
        "A parser is judged by comparing its output with trees annotated by people. A few small formulas "
        "cover most of the numbers you will read in papers and model cards.",
        ["Unlabelled attachment score (UAS) is the share of words that were given the correct head.",
         "Labelled attachment score (LAS) also requires the correct arc label, so it is never higher than "
         "UAS.",
         "Constituency parsers are scored on brackets: precision = matched / predicted, recall = matched / "
         "in the reference. F1 combines the two.",
         "A score holds for text like the test set and for one annotation scheme. Check the domain, the "
         "scheme, and whether the average is over words or over sentences."],
        example="""
 word    reference       predicted
 The     birds / det     birds / det
 small   birds / adj     sang  / adj     head wrong
 birds   sang  / subj    sang  / obj     label wrong
 sang    ROOT  / root    ROOT  / root

 UAS = 3 / 4        LAS = 2 / 4
""",
        lang="text",
        trap="Mixing up the two bracket scores. Precision divides the matches by what the parser predicted; "
             "recall divides them by what the reference contains."),
    "uses-transformers": lesson(
        "Parsers still power tools that need explicit relations, and the same ideas are used to ask what "
        "large language models have learned about grammar without being shown any trees.",
        ["Information extraction reads facts off a parse: the subject and object arcs of a verb give who did "
         "what to what.",
         "Grammar checkers use structure to find a verb's real subject, which may be far from the verb, "
         "before testing agreement.",
         "Many current systems skip the explicit parser: a transformer trained end to end on text handles "
         "much structure implicitly.",
         "Probing studies train a small classifier on a frozen model's vectors. They have found that much "
         "syntactic information can be decoded from those vectors.",
         "Analyses of attention have found heads that often line up with particular relations. These are "
         "findings about tendencies, not proof that a model builds or uses a tree."],
        example="""
 'The report on the new phones is ready'

 word before 'is':    phones  (plural)
                      -> 'is' looks wrong
 subject by parse:    report  (singular)
                      -> 'is' is right
""",
        lang="text",
        trap="Reading a high probe score as 'the model uses syntax'. It shows the information can be "
             "decoded. A strong probe may learn the task by itself, so baselines and causal tests are needed."),
}

QUESTIONS = [
    # ---- why-structure ----
    mcq("A travel app receives 'flights from Delhi to Goa' and 'flights from Goa to Delhi'. Both contain "
        "exactly the same five words. What must the app work out that a plain list of the words cannot tell "
        "it?",
        ["Which city goes with 'from' and which goes with 'to'",
         "Which of the five words happen to be names of cities",
         "Which words occur more than once in each request",
         "Which general topic the two requests have in common"], 0,
        "Write the words of each request in alphabetical order and compare the two lists.",
        "The word lists are identical, so they can show that Delhi and Goa are mentioned but not which is the "
        "start of the trip. That lies in how the words are put together: 'from Delhi' and 'to Goa' are units.",
        analogy="Like function arguments: book(origin, destination) and book(destination, origin) use the "
                "same values but do different things.",
        topic="why-structure", level=1),
    out("""
from itertools import permutations

words = ["Meena", "helped", "Kabir"]
orders = [" ".join(p) for p in permutations(words)]
print(len(orders), orders[0] == "Meena helped Kabir")
""",
        ["6 True", "3 True", "9 True", "6 False"], 0,
        "Three different words can be lined up in 3 x 2 x 1 ways.",
        "3 words have 6 orders, and permutations() gives the original order first. All 6 share one bag of "
        "words, yet 'Meena helped Kabir' and 'Kabir helped Meena' mean different things, and some orders are "
        "not normal English sentences at all.",
        question="A bag of words keeps which words occur and throws away their order. What does this print?",
        topic="why-structure", level=1),
    tf("Syntax is the set of rules for how words combine into phrases and sentences, and parsing means "
       "working out that structure for a given sentence.", True,
       "Think of what a compiler's parser does with source code.",
       "Syntax is about arrangement, not about what single words mean. A parser takes a sentence and returns "
       "its structure, for example which words group together or which word depends on which.",
       topic="why-structure", level=1),
    fill("In a plain sentence like this one, the subject is the one doing the action. In 'The teacher "
         "praised the student', type the single word (without 'The') that names the subject: ____",
         "teacher",
         "Who did the praising?",
         "The teacher does the praising, so 'teacher' is the subject. The student receives the action and is "
         "the object. Swap the two nouns and the roles swap with them.",
         topic="why-structure", level=1),
    out("""
def doer(sentence):
    return sentence.split()[0]      # guess: the first word acts

print(doer("Ravi called Meena"), doer("Meena was called by Ravi"))
""",
        ["Ravi Meena", "Ravi Ravi", "Meena Meena", "Ravi by"], 0,
        "The function never looks at anything but one position.",
        "The rule returns the first word, so the second call gives 'Meena', although Ravi made the call in "
        "both sentences. Position alone is not structure: a passive sentence puts the receiver first.",
        question="A quick rule guesses who did the action. What does this print?",
        topic="why-structure", level=2),
    mcq("A review classifier sees only how many times each word occurs (punctuation is dropped). Which two "
        "review endings look identical to it, although they say opposite things?",
        ["'good, not bad' and 'bad, not good'",
         "'good, not bad' and 'good, not good'",
         "'good, not bad' and 'good and not bad'",
         "'good, not bad' and 'not bad'"], 0,
        "Count each word in both endings.",
        "Both contain good, not and bad once each, so their counts match exactly. What differs is which word "
        "'not' applies to, and that is structure. Each of the other pairs differs in at least one count.",
        topic="why-structure", level=2),
    mcq("In 'The keys that the new manager ordered are missing', the verb 'are' agrees with 'keys', six "
        "words earlier. What does this show about features built from a fixed window, such as pairs of "
        "neighbouring words?",
        ["Related words can sit further apart than any fixed window reaches",
         "Word pairs fail only because there are too many pairs to store",
         "Agreement depends on the nearest noun, which a pair always covers",
         "A window of two words is enough once the text is lower-cased"], 0,
        "Which noun is nearest to 'are', and is it the one that decides the verb form?",
        "The nearest noun is 'manager' (singular), yet the verb is plural because its subject is 'keys'. The "
        "link follows the sentence structure, and a clause of any length can sit in between, so no fixed "
        "window is safe.",
        diagram="""
 The keys that the new manager ordered are missing
     ^^^^                              ^^^
     subject ......................... verb
""",
        topic="why-structure", level=3),
    mcq("A bag-of-words classifier reaches 93% accuracy at labelling news as sports or politics. The same "
        "approach fails at deciding, for sentences like 'the supplier shall pay the buyer', which party owes "
        "money. What is the best explanation?",
        ["Topic shows in which words occur; who owes whom lies in how the same words relate",
         "Legal sentences are longer, so their word counts become far too large to be compared",
         "Topic data sets are bigger, and with as much data the second task would work too",
         "Legal words are rare, so most of them fall outside the classifier's vocabulary"], 0,
        "Would 'the buyer shall pay the supplier' get different counts?",
        "Swapping buyer and supplier leaves every count unchanged, so no amount of data lets a count-based "
        "model separate the two. Topic rarely depends on arrangement, which is why the same model does well "
        "there. Choose features by what the task depends on.",
        topic="why-structure", level=3),
    # ---- constituency ----
    mcq("A noun is a naming word (dog, city) and a verb is an action word (run, chase). A noun phrase is a "
        "noun together with the words that describe it, acting as one unit. Which group of words is a noun "
        "phrase in 'The old dog chased a cat'?",
        ["The old dog", "old dog chased", "dog chased a", "chased a"], 0,
        "Which group could you replace with the single word 'It'?",
        "'The old dog' is the noun 'dog' with its describing words, and it can be swapped for 'It'. The other "
        "groups cut across unit boundaries: they mix part of one phrase with the verb.",
        topic="constituency", level=1),
    fill("Every phrase has a head: the main word that the other words describe. In the noun phrase 'the red "
         "bus', type the head word: ____",
         "bus",
         "Which word could stand for the whole thing if you had to drop the others?",
         "'the' and 'red' both describe 'bus'. A phrase is named after its head, so a phrase headed by a noun "
         "is a noun phrase.",
         topic="constituency", level=1),
    out("""
tree = "(S (NP the dog) (VP chased (NP a cat)))"
print(tree.count("("), tree.count(")"))
""",
        ["4 4", "3 3", "4 3", "5 5"], 0,
        "Count the phrase names.",
        "There are four phrases: S, NP, VP and the inner NP. Every phrase that opens must close, so the counts "
        "match. Unequal counts would mean a broken tree.",
        question="In bracket notation each '(' opens a phrase and writes its name: S (sentence), NP (noun "
                 "phrase), VP (verb phrase). What does this print?",
        analogy="Like parentheses in code: every one that opens must close, and what lies between belongs "
                "together.",
        topic="constituency", level=1),
    mcq("A verb phrase (VP) is the verb together with the words that complete it. In this tree, which words "
        "does the VP cover?",
        ["chased a cat", "dog chased a cat", "chased a", "the dog chased"], 0,
        "Follow every branch that hangs below the VP node down to the words.",
        "A phrase covers all the words under its node. Under VP are 'chased' and the NP 'a cat', so the VP is "
        "'chased a cat'. The inner NP is nested inside the VP.",
        code=r"""
           S
      _____|_____
     NP          VP
    /  \       /    \
  the  dog  chased   NP
                    /  \
                   a   cat
""",
        lang="text",
        analogy="Like nested HTML tags: an element covers everything between its opening and closing tag, "
                "including the elements inside it.",
        topic="constituency", level=2),
    out("""
tree = "(S (NP Asha) (VP likes (NP (Adj hot) (N tea))))"
depth = deepest = 0
for ch in tree:
    if ch == "(":
        depth += 1
        deepest = max(deepest, depth)
    elif ch == ")":
        depth -= 1
print(deepest, depth)
""",
        ["4 0", "5 0", "3 0", "4 1"], 0,
        "The depth goes up at '(' and down at ')'. Where is it highest?",
        "The words 'hot' and 'tea' sit inside four open brackets: S, VP, NP and then Adj or N. Every bracket "
        "closes, so the depth ends at 0. A final value other than 0 signals unbalanced brackets.",
        question="This walks through a bracketed tree and tracks how deeply the phrases are nested (Adj = "
                 "adjective, a describing word; N = noun). What does it print?",
        topic="constituency", level=2),
    tf("In phrase-structure trees, a single word, such as the name 'Asha' in 'Asha likes tea', cannot be a "
       "noun phrase by itself.", False,
       "What could stand in the place of 'Asha': 'the tall girl'? 'she'?",
       "A phrase is defined by the job it does, not by its length. 'Asha' fills the same slot as 'the tall "
       "girl', so it is a one-word noun phrase.",
       topic="constituency", level=2),
    mcq("Phrases in a constituency tree may sit side by side or one inside another, but they may not partly "
        "overlap. Which set of phrases can therefore NOT all belong to one tree of 'the dog chased a cat'?",
        ["'the dog', 'dog chased a', 'a cat'",
         "'the dog', 'chased a cat', 'a cat'",
         "'the dog', 'a cat', 'the dog chased a cat'",
         "'a cat', 'chased a cat', 'the dog chased a cat'"], 0,
        "Look for two groups that share a word while neither contains the other.",
        "'the dog' and 'dog chased a' share 'dog' but neither contains the other, so their brackets would "
        "cross. In the other sets every pair is either separate or nested.",
        topic="constituency", level=3),
    out("""
def spans(t, start=0):
    if isinstance(t, str):
        return start + 1, []
    end, found = start, []
    for child in t[1:]:
        end, sub = spans(child, end)
        found += sub
    return end, found + [(t[0], start, end)]

tree = ("S", ("NP", "the", "dog"), ("VP", "ran"))
print(spans(tree)[1])
""",
        ["[('NP', 0, 2), ('VP', 2, 3), ('S', 0, 3)]",
         "[('S', 0, 3), ('NP', 0, 2), ('VP', 2, 3)]",
         "[('NP', 0, 1), ('VP', 2, 2), ('S', 0, 2)]",
         "[('NP', 1, 2), ('VP', 3, 3), ('S', 1, 3)]"], 0,
        "A phrase is added after its children, and `end` is one past its last word.",
        "The function visits children first, so NP (words 0 to 2) and VP (2 to 3) are listed before S (0 to "
        "3). The end index is exclusive, like a Python slice, so a span's length is end - start.",
        question="Each phrase can be stored as (label, start, end), with positions counted in the gaps between "
                 "words from 0. What does this print?",
        topic="constituency", level=3),
    mcq("A treebank draws 'the big red bus' as one flat phrase. Your parser only handles two-child rules, so "
        "it outputs nested helper nodes X, as shown. Before computing bracket scores against the treebank, "
        "what must you do?",
        ["Remove the helper nodes, so that only phrases of the original scheme are compared",
         "Leave them in, because additional nodes can only ever increase the bracket precision",
         "Delete every phrase node from both trees, so that only the words are compared",
         "Leave them in, because brackets are matched by their label and never by span"], 0,
        "Which brackets exist in the parser's output but can never exist in the reference?",
        "Helper nodes are an artefact of the algorithm. Left in, each one is a predicted bracket with no "
        "partner in the reference, which lowers precision for a reason unrelated to parsing quality. Convert "
        "back to the reference scheme, then score.",
        code="""
 treebank:  (NP the big red bus)
 parser:    (NP the (X big (X red bus)))
""",
        lang="text",
        topic="constituency", level=4),
    # ---- cfg ----
    mcq("A context-free grammar (CFG) is a list of rewrite rules. What does the rule 'S -> NP VP' say? "
        "(S = sentence, NP = noun phrase, VP = verb phrase)",
        ["A sentence can be built from a noun phrase followed by a verb phrase",
         "A sentence must be followed by a noun phrase and then by a verb phrase",
         "A noun phrase and a verb phrase can each be rewritten as a sentence",
         "A sentence can be built from a noun phrase and a verb phrase in either order"], 0,
        "Read the arrow as 'can be rewritten as'.",
        "The left side is replaced by the right side: S becomes NP then VP, in that order. In the tree, S is "
        "the parent and NP and VP are its children.",
        diagram=r"""
 rule:   S -> NP VP

 tree:       S
            / \
          NP   VP
""",
        analogy="Like a type definition: a Sentence record is made of a NounPhrase field followed by a "
                "VerbPhrase field.",
        topic="cfg", level=1),
    mcq("A grammar has the rules 'NP -> Det N', 'Det -> the' and 'N -> dog' (Det = determiner, a word like "
        "'the' or 'a'). Terminals are the actual words that end up in the sentence; non-terminals are the "
        "category names that get rewritten. Which symbols are the terminals?",
        ["the, dog", "NP, Det, N", "Det, N", "NP, the, dog"], 0,
        "Which symbols never appear on the left of an arrow?",
        "'the' and 'dog' are never rewritten, so a derivation ends ('terminates') at them. NP, Det and N each "
        "appear on the left of a rule, so they are non-terminals.",
        diagram=r"""
      NP
     /  \
   Det    N
    |     |
   the   dog
""",
        topic="cfg", level=1),
    out("""
steps = [("S", "NP VP"), ("NP", "Asha"), ("VP", "V NP"),
         ("V", "likes"), ("NP", "tea")]
s = "S"
for left, right in steps:
    s = s.replace(left, right, 1)
print(s)
""",
        ["Asha likes tea", "tea likes Asha", "Asha likes NP", "Asha V tea"], 0,
        "Follow the string through the five replacements.",
        "S -> NP VP -> Asha VP -> Asha V NP -> Asha likes NP -> Asha likes tea. The first NP was used up by "
        "'Asha', so the last rule fills the NP that remains.",
        question="A derivation starts from S and applies one rule at a time. Each step here rewrites the first "
                 "matching symbol. What does this print?",
        topic="cfg", level=1),
    fill("The bar | means 'or'. How many different sentences can this grammar produce? Type the number: ____",
         "4",
         "Every sentence has two noun phrases. How many choices are there for each?",
         "Every sentence is NP eats NP. Each NP is 'the cat' or 'the fish', so there are 2 x 2 = 4 sentences, "
         "including odd ones such as 'the fish eats the fish'. A grammar checks form, not sense.",
         code="""
 S   -> NP VP        Det -> the
 NP  -> Det N        N   -> cat | fish
 VP  -> V NP         V   -> eats
""",
         lang="text",
         topic="cfg", level=2),
    mcq("A prepositional phrase (PP) is a group such as 'of the house' or 'in the city'. Which of "
        "these rules is recursive by itself, so that it can produce phrases of unlimited length?",
        ["NP -> NP PP, a noun phrase that contains a noun phrase",
         "NP -> Det N, a determiner that is followed by a noun",
         "S -> NP VP, a noun phrase followed by a verb phrase",
         "N -> house, a category rewritten as an actual word"], 0,
        "Look for a symbol that appears on both sides of its own arrow.",
        "In NP -> NP PP the NP on the right can be expanded by the same rule again: 'the roof', 'the roof of "
        "the house', 'the roof of the house in the city', and so on. A finite list of rules then describes "
        "unboundedly many phrases.",
        diagram="""
 [NP [NP the roof] [PP of [NP the house]]]
""",
        topic="cfg", level=2),
    tf("In a context-free grammar, the rule 'NP -> Det N' may be applied wherever an NP appears, whatever "
       "words stand around it.", True,
       "What does the name 'context-free' promise?",
       "'Context-free' means a rule looks only at the one symbol on its left side, never at its neighbours. "
       "That keeps parsing efficient, and it is also why plain CFGs need extra machinery for things like "
       "agreement.",
       analogy="Like a pure function: the same input symbol allows the same outputs, wherever it is called "
               "from.",
       topic="cfg", level=2),
    out("""
def np_words(pp_count):
    # NP -> Det N            2 words, e.g. 'the roof'
    # NP -> Det N PP         PP -> P NP adds 'of' + an NP
    if pp_count == 0:
        return 2
    return 2 + 1 + np_words(pp_count - 1)

print([np_words(k) for k in range(4)])
""",
        ["[2, 5, 8, 11]", "[2, 4, 6, 8]", "[2, 4, 8, 16]", "[2, 3, 4, 5]"], 0,
        "'the roof', 'the roof of the house', ... How many words does each extra layer add?",
        "Each use of the recursive rule adds a preposition and a two-word noun phrase: 3 words. So the "
        "lengths are 2, 5, 8, 11, with no upper limit.",
        question="A recursive rule lets a noun phrase contain another noun phrase. This returns the number of "
                 "words in such a phrase. What does it print?",
        topic="cfg", level=2),
    mcq("This grammar wrongly produces 'these book' and 'this books'. Staying within context-free rules, "
        "what is the standard repair?",
        ["Split the symbols by number, such as NP-sg and NP-pl, which multiplies the rules",
         "Add a rule that deletes a bad sentence once the derivation has produced it",
         "Put the singular rules first, so that they are always tried before plural ones",
         "Let the rule for N read the word before it, which the grammar already allows"], 0,
        "A context-free rule sees only the one symbol it rewrites, never the neighbouring words.",
        "Agreement is encoded in the symbols: NP-sg -> Det-sg N-sg and NP-pl -> Det-pl N-pl. It works, but "
        "every extra feature (person, gender, case) multiplies the rules again, which is why grammars with "
        "features were developed.",
        code="""
 NP  -> Det N
 Det -> this | these
 N   -> book | books
""",
        lang="text",
        topic="cfg", level=3),
    out("""
from math import prod

rules = {"S": [["NP", "VP"]], "NP": [["Det", "N"]],
         "VP": [["V", "NP"]], "Det": [["the"], ["a"]],
         "N": [["cat"], ["fish"], ["dog"]], "V": [["eats"]]}

def count(sym):
    if sym not in rules:
        return 1
    return sum(prod(count(p) for p in rhs) for rhs in rules[sym])

print(count("NP"), count("S"))
""",
        ["6 36", "5 10", "6 12", "5 25"], 0,
        "For one rule, multiply the counts of its parts; for alternatives, add.",
        "NP -> Det N gives 2 x 3 = 6 noun phrases. VP -> V NP gives 1 x 6 = 6, and S -> NP VP gives 6 x 6 = "
        "36 sentences. Choices multiply along a rule and add across alternative rules.",
        question="This counts how many different word strings each symbol of a small grammar can produce. What "
                 "does it print?",
        topic="cfg", level=3),
    mcq("A simple top-down parser always expands the leftmost symbol first, trying the rules in their "
        "listed order and following each one as deep as it goes. With 'NP -> NP PP' listed before 'NP -> "
        "Det N', it never finishes on any input. Why?",
        ["Expanding NP gives NP at the left edge again, before any word is read, without end",
         "The rule has two symbols on its right side, and top-down parsers accept only one",
         "PP has not been defined when the rule is read, so the parser keeps waiting for it forever",
         "The rule makes the grammar ambiguous, and top-down parsers reject ambiguous input"], 0,
        "Trace three expansions of the leftmost symbol and note how many words were consumed.",
        "NP -> NP PP -> NP PP PP -> ... The leftmost symbol is always NP and no input is consumed, so nothing "
        "stops the loop. This is left recursion. Rewrite the grammar to be right-recursive, or use a "
        "bottom-up or chart parser, which is not troubled by it.",
        analogy="Like a function whose first statement calls itself with the same arguments: it recurses "
                "forever before doing any work.",
        topic="cfg", level=4),
    # ---- ambiguity ----
    mcq("A prepositional phrase is a group that starts with a word like 'with', 'in' or 'on'. The sentence "
        "'I saw the man with the telescope' has the two readings shown. What is the difference between them?",
        ["Which word 'with the telescope' attaches to: 'saw' or 'man'",
         "Which meaning of 'saw' is chosen: seeing or cutting wood",
         "Which of 'I' and 'the man' is the subject of the whole sentence",
         "Which of the two nouns is the object of the word 'with'"], 0,
        "The words and their order are identical. Look at the brackets.",
        "In A the phrase describes the seeing; in B it sits inside the noun phrase and describes the man. "
        "This is prepositional-phrase attachment ambiguity: one string of words, two structures, two meanings.",
        code="""
 A: saw [the man] [with the telescope]
    -> I used the telescope to see him

 B: saw [the man with the telescope]
    -> the man was holding the telescope
""",
        lang="text",
        analogy="Like 'a - b - c' with no rule for grouping: (a - b) - c and a - (b - c) use the same "
                "symbols and give different results.",
        topic="ambiguity", level=1),
    fill("In 'She ate the cake on the table', the natural reading is that the cake was lying on the table. "
         "Type the single word that the phrase 'on the table' describes in that reading: ____",
         "cake",
         "Ask: what was on the table?",
         "In this reading 'on the table' tells us which cake, so it attaches to the noun 'cake'. In the "
         "other (odd) reading it would attach to 'ate' and say where the eating happened.",
         topic="ambiguity", level=1),
    mcq("'and' joins two parts, and it is not always clear how big each part is. In 'old men and women', "
        "what decides whether the women are old too?",
        ["Whether 'old' describes only 'men' or the whole group 'men and women'",
         "Whether 'and' is read as a naming word or as a joining word in the phrase",
         "Whether 'women' is the subject or the object of the describing word 'old'",
         "Whether the phrase stands before or after the main verb of its sentence"], 0,
        "Put brackets round the words that 'old' describes. Is there only one way to do it?",
        "This is coordination scope ambiguity. In bracketing 1 'old' is inside the first joined part, so only "
        "the men are old. In bracketing 2 'old' is outside and applies to both.",
        diagram="""
 1:  [old men] and [women]
 2:  old [men and women]
""",
        topic="ambiguity", level=2),
    fill("Three words x y z can be grouped into two-part brackets in 2 ways: ((x y) z) and (x (y z)). In how "
         "many ways can four words w x y z be grouped in the same manner? Type the number: ____",
         "5",
         "Cut the four words into a left and a right part at each of the three gaps, and count the ways "
         "inside each part.",
         "Cut 1|3: 1 x 2 = 2 ways. Cut 2|2: 1 x 1 = 1 way. Cut 3|1: 2 x 1 = 2 ways. Total 5. These counts (1, "
         "2, 5, 14, 42, ...) are the Catalan numbers, and they explain why a long sentence can have a huge "
         "number of parses.",
         topic="ambiguity", level=2),
    tf("A sentence ends with a verb, its object and then some prepositional phrases (such as 'in the park' or "
       "'with a camera'). Under a grammar that allows every attachment, each extra prepositional phrase adds "
       "exactly one more possible parse.", False,
       "Each new phrase can attach to several earlier words, and those choices combine with the earlier ones.",
       "With 1, 2 or 3 prepositional phrases after the object there are 2, 5 and 14 parses. The steps are 3 "
       "and then 9, not 1 and 1: the count grows faster and faster.",
       topic="ambiguity", level=2),
    mcq("The two sentences shown have the same sequence of word categories, yet their last phrases attach "
        "to different words. What does this tell you about resolving attachment?",
        ["It needs knowledge about the particular words, not only their categories",
         "It can be settled by always attaching to the nearest noun on the left",
         "It is settled once every word has been given its right word category",
         "It depends on sentence length, since longer sentences give much clearer cues"], 0,
        "What is the only thing that differs between the two sentences?",
        "Only the final noun differs. A fork is a tool for eating; olives are a topping. So a parser must use "
        "information about the words themselves, which is why lexicalised statistical parsers and neural "
        "parsers do better than grammars that see only categories.",
        code="""
 She ate [the pizza] [with a fork]
     -> 'with a fork' goes with 'ate'

 She ate [the pizza with olives]
     -> 'with olives' goes with 'pizza'
""",
        lang="text",
        topic="ambiguity", level=3),
    out("""
from math import comb

def bracketings(n_words):
    k = n_words - 1
    return comb(2 * k, k) // (k + 1)

print([bracketings(n) for n in (3, 5, 7)])
""",
        ["[2, 14, 132]", "[2, 8, 32]", "[6, 120, 5040]", "[3, 10, 21]"], 0,
        "comb(4, 2) = 6, comb(8, 4) = 70 and comb(12, 6) = 924.",
        "k = 2: 6 // 3 = 2. k = 4: 70 // 5 = 14. k = 6: 924 // 7 = 132. The count grows much faster than the "
        "sentence, so a parser cannot afford to list every tree one by one.",
        question="This counts the ways to group n words into nested two-part brackets (the Catalan numbers). "
                 "What does it print?",
        topic="ambiguity", level=3),
    mcq("In 'The old man the boats', 'old' is a noun (old people) and 'man' is a verb (to operate). A greedy "
        "left-to-right parser groups 'The old man' as a noun phrase as soon as it can. What happens next?",
        ["It is left with no verb for the sentence, because the early choice cannot be undone",
         "It recovers without help, because a later word always overrides an earlier choice",
         "It returns two complete parses, because the sentence has two equally valid readings",
         "It fails only if 'boats' is missing from the vocabulary that it was trained on"], 0,
        "After that grouping, which remaining word could be the verb?",
        "The sentence has one grammatical parse, but its beginning looks like the far more common pattern "
        "'the old man'. A parser that commits early and never goes back is stranded with 'the boats' and no "
        "verb. Chart parsers keep both options open; greedy ones need beam search or a way to revise.",
        diagram="""
 common pattern:  [The old man] ...
 this sentence:   [The old] [man [the boats]]
""",
        topic="ambiguity", level=4),
    out("""
p = {"VP -> V NP PP": 0.1, "VP -> V NP": 0.6, "NP -> NP PP": 0.2}
shared = 0.05     # product of the rules both trees use
verb_attach = shared * p["VP -> V NP PP"]
noun_attach = shared * p["VP -> V NP"] * p["NP -> NP PP"]
winner = "verb" if verb_attach > noun_attach else "noun"
print(winner, round(noun_attach / verb_attach, 2))
""",
        ["noun 1.2", "verb 1.2", "noun 0.83", "verb 0.83"], 0,
        "Compare 0.1 with 0.6 x 0.2.",
        "Verb attachment costs 0.1; noun attachment costs 0.6 x 0.2 = 0.12, so the noun reading wins by a "
        "factor of 1.2. Note the weakness: these rule probabilities ignore the words, so this grammar would "
        "choose noun attachment for every sentence of this shape.",
        question="A probabilistic grammar scores a tree by multiplying the probabilities of its rules. Two "
                 "trees for 'saw the man with the telescope' differ only in the rules shown. What does this "
                 "print?",
        topic="ambiguity", level=4),
    # ---- dependency ----
    mcq("In dependency grammar every word except one hangs from another word, called its head. In this tree "
        "for 'Asha reads books', which word is the head of 'books'?",
        ["reads", "Asha", "books", "No word"], 0,
        "Follow the line upward from 'books'.",
        "'books' hangs from 'reads': the reading is what the books are involved in. 'Asha' also depends on "
        "'reads'. The verb has no head, so it is the root.",
        code=r"""
        reads        <- root (no head)
       /     \
    Asha     books
""",
        lang="text",
        topic="dependency", level=1),
    fill("In 'The small boy laughed', the word 'small' depends on the word it describes. Type that head "
         "word: ____",
         "boy",
         "Who is small?",
         "'small' describes 'boy', so 'boy' is its head. 'The' also depends on 'boy', and 'boy' in turn "
         "depends on the verb 'laughed'.",
         topic="dependency", level=1),
    tf("In a dependency tree a word may have several dependents, but it never has more than one head.", True,
       "Think of 'Asha gave Ravi a book': what depends on 'gave', and what does 'book' depend on?",
       "At most one head per word is part of what makes the structure a tree. A verb can have a subject, an "
       "object and more "
       "as its dependents, while each of those points to one head only.",
       diagram=r"""
 'Asha gave Ravi a book'

            gave
          /   |   \
      Asha  Ravi  book
                    |
                    a
""",
       analogy="Like a file system: a folder can hold many items, but each item sits in exactly one parent "
               "folder.",
       topic="dependency", level=1),
    out("""
words = ["Asha", "reads", "books"]
heads = [2, 0, 2]      # head position of each word, 0 = root
root = words[heads.index(0)]
print(root, heads.count(2))
""",
        ["reads 2", "Asha 2", "reads 1", "books 2"], 0,
        "The root is the word whose head is 0.",
        "The 0 sits at the second place, so the root is 'reads'. Two words list position 2 as their head: "
        "'Asha' and 'books' are its dependents.",
        question="A dependency tree can be stored as one number per word: the position (counting from 1) of "
                 "its head. What does this print?",
        topic="dependency", level=1),
    mcq("Arcs carry a label that names the relation. 'nsubj' marks the subject (in a plain sentence like "
        "this one, who does the action) and 'obj' the object (what it is done to). An arc is written head "
        "-> dependent. Which pair is "
        "right for 'The cat chased a mouse'?",
        ["chased -> cat is nsubj, chased -> mouse is obj",
         "chased -> cat is obj, chased -> mouse is nsubj",
         "cat -> chased is nsubj, mouse -> chased is obj",
         "cat -> mouse is obj, chased -> cat is nsubj"], 0,
        "Who chased, and what was chased? Which word do both hang from?",
        "The verb is the head of both. The cat does the chasing (nsubj) and the mouse is chased (obj). Arcs "
        "run from the head to the dependent, so both start at 'chased'.",
        topic="dependency", level=2),
    fill("A dependency tree over an 8-word sentence has one root word. Every other word has its head inside "
         "the sentence. How many head-to-dependent arcs join the words? Type the number: ____",
         "7",
         "Each arc gives exactly one word its head.",
         "Each of the 7 non-root words receives exactly one arc. A tree over n words has n - 1 arcs between "
         "words (or n, if you also draw an arc from an artificial ROOT to the root word).",
         topic="dependency", level=2),
    tf("In a dependency tree, the root is always the first word of the sentence.", False,
       "Where is the main verb in 'Asha reads books'? And in a sentence that ends with its verb?",
       "By the usual convention the root is the main verb (or main predicate), wherever it stands: second in "
       "'Asha reads books', at or near the end in most Hindi sentences. Position does not decide it.",
       topic="dependency", level=2),
    out("""
def is_tree(heads):
    if heads.count(0) != 1:
        return False
    for i in range(1, len(heads) + 1):
        seen, node = set(), i
        while node != 0:
            if node in seen:
                return False
            seen.add(node)
            node = heads[node - 1]
    return True
print(is_tree([2, 0, 2]), is_tree([2, 3, 1, 0]), is_tree([0, 0, 2]))
""",
        ["True False False", "True True False", "True False True", "True True True"], 0,
        "For each list ask two things: how many zeros, and does every word reach the zero?",
        "[2, 0, 2] is fine. In [2, 3, 1, 0] words 1, 2 and 3 point around in a circle and never reach the "
        "root at word 4. [0, 0, 2] has two roots. Run a check like this on any parser output or treebank "
        "file you load.",
        question="A head list is a valid dependency tree only if it has exactly one root (head 0) and every "
                 "word reaches that root by following heads. What does this print?",
        analogy="Like checking a linked list for a loop before you trust a traversal of it.",
        topic="dependency", level=3),
    mcq("Annotation schemes differ on function words. In 'She is reading', scheme A makes the helper verb "
        "'is' the root, while scheme B (the choice of Universal Dependencies) makes the content word "
        "'reading' the root. What follows if you train a parser on one scheme and test it on the other?",
        ["Correct parses are marked wrong, since the two schemes store different heads",
         "Nothing changes, since the choice of head does not alter any arc of a tree",
         "Only the labels differ, since every head position is the same in both schemes",
         "Scores go up, since a second scheme acts like additional training data"], 0,
        "Write down the head of each of the three words under both schemes, then compare.",
        "All three heads differ, although both analyses are reasonable. Attachment scores are only meaningful "
        "within one scheme, so check which convention a treebank or parser follows before comparing numbers "
        "or mixing data.",
        diagram="""
 heads (0 = root)     She   is   reading
 scheme A              2     0      2
 scheme B              3     3      0
""",
        topic="dependency", level=3),
    mcq("A rule extracts 'who did what' by taking any word whose label starts with 'nsubj' (subject) as the "
        "doer. For 'The window was broken by Ravi' the parser gives the arcs shown; 'nsubj:pass' is the "
        "label for the subject of a passive verb. What goes wrong?",
        ["It reports the window as the doer, because a grammatical subject is not always the actor",
         "It reports nothing, because a passive sentence has no subject for a parser to label",
         "It reports Ravi twice, because 'by Ravi' is attached to the verb and also to 'window'",
         "It reports 'broken' as the doer, because the root always carries the subject label"], 0,
        "Who actually broke something here, and which word is the grammatical subject?",
        "In a passive sentence the subject is the thing acted on; the actor appears in the 'by' phrase. The "
        "separate label exists so that rules can tell the cases apart. Match labels exactly and handle "
        "passives explicitly.",
        code="""
 The window was broken by Ravi

 broken -> window    nsubj:pass
 broken -> Ravi      obl  (the 'by' phrase)
""",
        lang="text",
        topic="dependency", level=3),
    # ---- const-vs-dep ----
    mcq("The same sentence, 'Birds sing', is drawn in two ways (S = sentence, NP = noun phrase, VP = verb "
        "phrase). What is the basic difference between the pictures?",
        ["Left has named phrases above the words; right links the words directly",
         "Left links the words directly; right has named phrases above the words",
         "Left shows what the words mean; right shows how the words are spoken",
         "Left is a tree of the sentence; right is a list without any structure"], 0,
        "Which picture contains symbols that are not words of the sentence?",
        "A constituency tree adds phrase nodes (S, NP, VP) that group words. A dependency tree has no such "
        "nodes: each word hangs from its head. Both are trees over the same sentence.",
        code=r"""
 Constituency          Dependency
      S                  sing    <- root
     / \                  |
   NP   VP              Birds
   |    |
 Birds sing
""",
        lang="text",
        analogy="A constituency tree is like a folder tree that groups files; a dependency tree is like an "
                "org chart in which each person reports to one manager.",
        topic="const-vs-dep", level=1),
    tf("In a tree of nested phrases, both 'Kiran' and 'a mango' in 'Kiran peeled a mango' are labelled NP "
       "(noun phrase). So the label NP alone tells you which of the two did the peeling.", False,
       "Two phrases carry the same label. Do they play the same part in the sentence?",
       "NP only names the kind of phrase. Who did what comes from where the phrase sits in the tree, or, in a "
       "dependency tree, from arc labels such as 'subject' and 'object'.",
       topic="const-vs-dep", level=1),
    out("""
tree = "(S (NP (Det the) (N dog)) (VP (V barked)))"
tokens = tree.split()
words = [t.strip(")") for t in tokens if not t.startswith("(")]
labelled_nodes = tree.count("(")
arcs_needed = len(words) - 1      # in a dependency tree
print(len(words), labelled_nodes, arcs_needed)
""",
        ["3 6 2", "3 3 2", "3 6 3", "9 6 8"], 0,
        "Tokens that open a bracket are labels; the rest are words.",
        "There are 3 words and 6 labelled nodes above them (S, NP, Det, N, VP, V). A dependency tree of 3 "
        "words needs only 2 arcs: every word but the root gets one. Dependency structures are the more "
        "compact of the two.",
        question="One sentence in two notations: bracketed phrases here, and word-to-word arcs in a dependency "
                 "tree. What does this print?",
        topic="const-vs-dep", level=2),
    mcq("How is a constituency tree usually converted into a dependency tree?",
        ["Choose a head child in every phrase by rule; the other children's head words depend on its head word",
         "Link every word to the word on its left, then label that arc with the name of the smallest phrase",
         "Make the first word of every phrase its head, because a phrase always begins with its head word",
         "Keep the phrases as nodes and remove the words, so that each arc connects one phrase to another"], 0,
        "If one word had to stand for a whole phrase, which one would it be?",
        "Head rules (for example 'the head of an NP is its noun, the head of S is its VP') pass a head word "
        "up the tree. Every non-head child then hangs its own head word on the phrase's head word. Many "
        "dependency treebanks were first built this way.",
        diagram="""
 (S (NP the dog) (VP barked))

 head word of NP = dog     head word of VP = barked
 head word of S  = head word of VP = barked

 arcs:  dog -> the     barked -> dog
""",
        topic="const-vs-dep", level=3),
    out("""
head_child = {"S": "VP", "NP": "N", "VP": "V"}
def head(t, arcs):
    if isinstance(t[1], str):          # (tag, word)
        return t[1]
    tops = {c[0]: head(c, arcs) for c in t[1:]}
    top = tops[head_child[t[0]]]
    arcs += [(top, h) for h in tops.values() if h != top]
    return top

arcs = []
tree = ("S", ("NP", ("Det", "a"), ("N", "bird")), ("VP", ("V", "sang")))
print(head(tree, arcs), arcs)
""",
        ["sang [('bird', 'a'), ('sang', 'bird')]",
         "sang [('a', 'bird'), ('bird', 'sang')]",
         "bird [('bird', 'a'), ('bird', 'sang')]",
         "sang [('sang', 'a'), ('sang', 'bird')]"], 0,
        "Work out the head word of NP first, then of VP, then of S.",
        "NP's head child is N, so NP's head word is 'bird' and 'a' depends on it. S's head child is VP, whose "
        "head word is 'sang', so 'bird' (the head word of NP) depends on 'sang'. Only head words are linked, "
        "which is why 'a' is never attached to 'sang'.",
        question="Head rules turn a phrase-structure tree into dependency arcs, written (head, dependent). "
                 "What does this print?",
        topic="const-vs-dep", level=3),
    mcq("Going the other way, from a dependency tree to a constituency tree, has no single right answer. "
        "What is the main reason?",
        ["The arcs record neither phrase labels nor how deeply to nest a head's dependents",
         "The arcs allow one word to have several heads, which phrases cannot express",
         "A dependency tree has more nodes than any constituency tree of the sentence",
         "A dependency tree has no root, so nothing can be placed at the top as S"], 0,
        "From the arcs ate -> Ravi and ate -> rice, try to bracket 'Ravi ate rice'. Is there only one way?",
        "A verb with two dependents could become one flat phrase or a nested S and VP; the arcs do not say "
        "which, nor what the phrases are called. Converters add this by convention, so the result depends on "
        "the converter.",
        diagram="""
 arcs:    ate -> Ravi     ate -> rice

 flat:    (S Ravi ate rice)
 nested:  (S Ravi (VP ate rice))
""",
        topic="const-vs-dep", level=4),
    mcq("You must extract (feature, opinion) pairs such as (battery, lasts long) from product reviews written "
        "in English and in Hindi. Which syntactic representation is the better starting point, and why?",
        ["Dependencies: each relation is a direct arc, and arcs survive changes in word order",
         "Constituency: labels such as NP directly name the subject and object of each verb",
         "Constituency: bracketed trees look the same in every language, whatever its order",
         "Dependencies: they can be produced with no annotated data at all, unlike phrase trees"], 0,
        "What do you need: where phrases start and end, or which word relates to which?",
        "The task asks which word relates to which, and a dependency arc states that directly with a label. "
        "The same subject or modifier arc appears whether the words come in English or Hindi order. Phrase "
        "labels such as NP do not by themselves say subject or object, and both kinds of parser need "
        "training data.",
        topic="const-vs-dep", level=4),
    # ---- projectivity ----
    mcq("English usually orders a sentence as subject, verb, object: 'Meena eats an apple'. Look at the "
        "Hindi sentence and its word-for-word gloss. Which order does it follow? (S = subject, the one "
        "who does it; O = object, the thing it is done to; V = verb, the action)",
        ["S, then O, then V", "S, then V, then O", "O, then S, then V", "V, then S, then O"], 0,
        "Find the doer, the thing eaten and the action in the gloss line, from left to right.",
        "Meena (subject) comes first, the apple (object) second, and the verb 'khati hai' last: "
        "subject-object-verb. Hindi and most other major Indian languages put the verb last, so structure "
        "cannot be copied across from English by position.",
        code="""
 Hindi:   Meena   seb     khati   hai
 gloss:   Meena   apple   eats    is
 means:   'Meena eats an apple'
""",
        lang="text",
        topic="projectivity", level=1),
    mcq("Both Hindi sentences shown mean 'Ravi saw Meena' ('dekha' = saw; 'ne' and 'ko' are small words with "
        "no direct English translation here). What tells a Hindi reader who saw whom?",
        ["The small marker words 'ne' and 'ko' that follow each name",
         "The position of each name counted from the sentence start",
         "The verb 'dekha', which moves when the doer is changed",
         "The number of words that stand between the two names"], 0,
        "What stayed attached to each name when the names changed places?",
        "'ne' follows the one who saw and 'ko' the one who was seen. They travel with their names, so the "
        "roles survive reordering. English relies mostly on "
        "position instead. A language that marks roles on the words can afford a freer word order.",
        code="""
 Ravi ne    Meena ko   dekha
 Meena ko   Ravi ne    dekha

 both: 'Ravi saw Meena'
""",
        lang="text",
        topic="projectivity", level=1),
    fill("'Asha chai piti hai' is word for word 'Asha tea drinks is' and means 'Asha drinks tea'. By the "
         "usual convention the main verb, not the helper 'hai', is the root of the dependency tree. Type the "
         "Hindi word that is the root: ____",
         "piti",
         "Which Hindi word carries the action of drinking?",
         "'piti' (drinks) is the main verb, so it is the root; 'Asha', 'chai' and the helper 'hai' depend on "
         "it. The root stands near the end here because Hindi puts the verb last.",
         topic="projectivity", level=1),
    mcq("A dependency tree is projective when its arcs can be drawn above the sentence without crossing. "
        "Here 'on the issue' says what the hearing is about, and 'today' says when it is scheduled. Two arcs "
        "are drawn (convention: the noun 'issue' is the head of 'on the issue'). What does the picture show?",
        ["Non-projective: the arcs cross, since 'on the issue' is split from 'hearing'",
         "Projective: both arcs point to the right, so they are not able to cross",
         "Non-projective: 'today' has two heads, which breaks the one-head rule",
         "Projective: arcs may cross as long as each word has exactly one head"], 0,
        "Does one arc start inside the other and end outside it?",
        "Arc 2 starts under arc 1 and ends beyond it, so the two cross. The cause is a phrase separated from "
        "the word it describes: 'on the issue' belongs to 'hearing', but 'is scheduled' stands in between.",
        code="""
 A hearing is scheduled on the issue today
      |__________________________|            arc 1
                  |____________________|      arc 2

 arc 1: hearing -> issue    (a hearing on what?)
 arc 2: scheduled -> today  (scheduled when?)
""",
        lang="text",
        topic="projectivity", level=2),
    fill("Three arcs are drawn over five words. How many pairs of arcs cross? Type the number: ____",
         "1",
         "Two arcs cross when one starts inside the other and ends outside it. Sharing an end point is not "
         "crossing.",
         "Arc a (w1-w3) and arc b (w2-w4) cross: b starts inside a and ends outside it. Arc c only touches b "
         "at w4, which is not a crossing. One crossing is enough to make a tree non-projective.",
         code="""
 w1    w2    w3    w4    w5
 |___________|                  arc a
       |___________|            arc b
                   |_____|      arc c
""",
         lang="text",
         topic="projectivity", level=2),
    tf("In a projective dependency tree, each word together with all the words below it forms one unbroken "
       "stretch of the sentence.", True,
       "What would a gap in that stretch force some arc to do?",
       "This is another way to state projectivity: every subtree covers a continuous span. It matches 'no "
       "crossing arcs' exactly once the arc from an artificial ROOT in front of the sentence is drawn too: a "
       "gap in a stretch then always forces some pair of arcs to cross.",
       topic="projectivity", level=2),
    mcq("Why is dependency grammar the usual choice for languages with freer word order, such as Hindi, "
        "Tamil or Bengali?",
        ["Head-to-dependent links stay the same when the words are reordered",
         "Dependency trees require one fixed order, which these languages keep",
         "Phrase-structure trees cannot be drawn for a sentence ending in a verb",
         "Dependency labels are simply the case-marker words of these languages"], 0,
        "Compare 'Ravi ne Meena ko dekha' and 'Meena ko Ravi ne dekha': which word does each name depend on?",
        "In both orders the two names depend on the verb with the same labels. A phrase-structure tree ties "
        "structure to adjacency: when the object is no longer next to the verb, a verb phrase holding both "
        "has to be split or redrawn.",
        analogy="Like a dict against a list: lookups by key still work after the entries are shuffled, while "
                "lookups by position break.",
        topic="projectivity", level=2),
    out("""
arcs = [(3, 1), (3, 5), (2, 4), (5, 6)]    # (head, dependent)
crossings = 0
for i, first in enumerate(arcs):
    for second in arcs[i + 1:]:
        a, b = sorted(first)
        c, d = sorted(second)
        if a < c < b < d or c < a < d < b:
            crossings += 1
print(crossings, "projective" if crossings == 0 else "non-projective")
""",
        ["2 non-projective", "1 non-projective", "0 projective", "3 non-projective"], 0,
        "Sort each arc into (left, right), then test each of the six pairs.",
        "As spans the arcs are 1-3, 3-5, 2-4 and 5-6. Span 2-4 crosses 1-3 (1 < 2 < 3 < 4) and also 3-5 "
        "(2 < 3 < 4 < 5). Arcs that only share an end point, like 1-3 and 3-5, do not cross.",
        question="Some arcs of a sentence are given as (head, dependent) word positions. Two arcs cross when "
                 "one starts strictly inside the other and ends strictly outside it. What does this print?",
        topic="projectivity", level=3),
    mcq("In 'Meena ko Ravi ne dekha' ('Ravi saw Meena', with the object placed first) the object 'Meena' is "
        "separated from the verb by the subject. With the heads shown, is the tree projective?",
        ["Yes: the arc between 1 and 5 simply encloses the other arcs, so nothing crosses",
         "No: a sentence whose object comes before its subject always has some crossing arcs",
         "No: the arc between 1 and 5 passes over 'Ravi', and that counts as a crossing",
         "Yes: but only because arcs in a verb-final language are drawn right to left"], 0,
        "List the arcs as spans: 1-5, 1-2, 3-5 and 3-4. Does any span start inside another and end outside it?",
        "Spans 1-2, 3-4 and 3-5 all lie inside 1-5, so the arcs nest. Free word order by itself does not "
        "create crossings: both names still attach straight to the verb. Crossings arise when a word is "
        "separated from its own head by material from outside that head's subtree.",
        code="""
 position:   1      2    3     4    5
 word:       Meena  ko   Ravi  ne   dekha
 head:       5      1    5     3    0

 (0 = root; each marker depends on its name)
""",
        lang="text",
        topic="projectivity", level=3),
    mcq("A transition-based parser has only shift, left-arc and right-arc, and adds arcs only between the "
        "two topmost stack items. It scores well, yet its output never contains a crossing, although about 2% "
        "of the arcs in this team's Hindi test data cross another arc. What is the cause, and a standard "
        "remedy?",
        ["Such a system can only build projective trees; add a swap action or use a pseudo-projective "
         "conversion",
         "It has seen too few examples; crossing arcs are learned once the treebank is ten times as large",
         "Its search is too narrow; a wider beam lets the very same actions produce the crossing arcs",
         "It reads in the wrong direction; parsing each sentence right to left removes the crossings"], 0,
        "Is this a learning problem, or something the set of actions cannot express at all?",
        "With shift, left-arc and right-arc over neighbouring stack items, every tree the system can reach is "
        "projective, whatever the model or beam. Remedies change what is reachable: a swap action reorders "
        "words on the stack, and pseudo-projective parsing rewrites crossing arcs before training and "
        "restores them afterwards. Graph-based parsers are another option.",
        topic="projectivity", level=4),
    out("""
sentences, words_each = 1000, 20
missed_arcs = 400
affected_sentences = 250
best_uas = 1 - missed_arcs / (sentences * words_each)
best_exact = 1 - affected_sentences / sentences
print(round(best_uas, 2), round(best_exact, 2))
""",
        ["0.98 0.75", "0.98 0.98", "0.6 0.75", "0.75 0.98"], 0,
        "One score is counted per word, the other per whole sentence.",
        "400 of 20,000 arcs is 2%, so the best possible attachment score is 0.98. But a quarter of the "
        "sentences contain at least one missed arc, so at most 75% of sentences can be fully right. A small "
        "per-arc limit can be a large per-sentence limit.",
        question="A treebank has 1,000 sentences of 20 words each. Suppose that even a perfect projective-only "
                 "parser must miss 400 of its arcs, spread over 250 sentences, because of crossings. This "
                 "computes its best possible scores. What does it print?",
        topic="projectivity", level=4),
    # ---- algorithms ----
    mcq("A transition-based (shift-reduce) parser reads a sentence from left to right and keeps two holding "
        "areas. What are they?",
        ["A stack of words being worked on and a buffer of words not yet read",
         "A table with a cell per span and a list of the grammar's rewrite rules",
         "A queue of finished sentences and a dictionary holding word meanings",
         "A stack of grammar rules and a buffer of sentences still to be parsed"], 0,
        "One holds what has been read, the other what is still to come.",
        "SHIFT moves the next word from the buffer onto the stack. Arc actions link the top items of the "
        "stack and remove the one that is finished. The parse ends when the buffer is empty and only the "
        "root is left.",
        analogy="Like a cashier: items wait on the belt (the buffer), and the few just picked up are in hand "
                "(the stack).",
        topic="algorithms", level=1),
    mcq("CKY parsing fills a table with one cell for every span (a run of neighbouring words). It works "
        "bottom-up. What does that mean here?",
        ["Fill the single words first, then build longer spans out of shorter ones",
         "Begin from the symbol S, then rewrite it one step at a time down to the words",
         "Begin from the last word, then move one word to the left at each step",
         "Fill the longest span first, then cut it into shorter and shorter spans"], 0,
        "Which spans can be labelled without looking at any other cell?",
        "Single words get their categories directly. A longer span is then analysed by joining two shorter "
        "spans that are already in the table, until the cell for the whole sentence is filled.",
        diagram="""
 length 3:        [ she eats fish ]
 length 2:    [ she eats ]  [ eats fish ]
 length 1:   [she]    [eats]    [fish]
""",
        analogy="Like building with bricks: small walls first, then walls joined into rooms, then rooms into "
                "a house.",
        topic="algorithms", level=1),
    fill("CKY analyses a span by cutting it into a left part and a right part, each at least one word long. "
         "In how many places can a span of 4 words be cut? Type the number: ____",
         "3",
         "Cuts fall in the gaps between neighbouring words.",
         "Four words have three gaps, so three cut points: 1+3, 2+2 and 3+1 words. CKY tries every cut of "
         "every span, which is where much of its work goes.",
         topic="algorithms", level=2),
    mcq("A CKY table for 'she eats fish' is partly filled. A span gets a label when the two right-hand "
        "symbols of a rule are found in its left and right parts. What goes into the cells 1-3 and 0-3?",
        ["1-3 gets VP (from V + NP); 0-3 gets S (from NP + VP)",
         "1-3 gets S (from V + NP); 0-3 gets VP (from NP + S)",
         "1-3 stays empty; 0-3 gets S (from NP + V + NP)",
         "1-3 gets VP (from V + NP); 0-3 stays empty"], 0,
        "Fill 1-3 first by cutting it into 1-2 and 2-3. Then cut 0-3 into 0-1 and 1-3.",
        "Span 1-3 = V (1-2) + NP (2-3), which matches VP -> V NP. Span 0-3 = NP (0-1) + VP (1-3), which "
        "matches S -> NP VP. Cell 0-2 stays empty because no rule joins NP + V, so the other cut of 0-3 "
        "gives nothing.",
        code="""
 words:  she (0-1)   eats (1-2)   fish (2-3)
 rules:  S -> NP VP      VP -> V NP

 span 0-1: NP    span 1-2: V    span 2-3: NP
 span 0-2: (empty)              span 1-3: ?
 span 0-3: ?
""",
        lang="text",
        topic="algorithms", level=2),
    mcq("In this parser, arcs are built only between the two top items of the stack. In the trace, LEFT-ARC "
        "made 'She' a dependent of 'eats' and removed 'She' from the stack. 'fish' still has to become a "
        "dependent of 'eats'. Which action comes next?",
        ["SHIFT, which brings 'fish' onto the stack next to 'eats'",
         "RIGHT-ARC, which attaches 'eats' under ROOT straight away",
         "LEFT-ARC, which makes 'eats' a dependent of the word 'fish'",
         "Stop, since every remaining word has already got its head"], 0,
        "Where is 'fish' at this moment?",
        "'fish' is still in the buffer, and arcs are only built between stack items, so it must be shifted "
        "first. Then RIGHT-ARC makes 'fish' a dependent of 'eats', and a final RIGHT-ARC hangs 'eats' under "
        "ROOT.",
        code="""
 action     stack              buffer
 (start)    [ROOT]             [She eats fish]
 SHIFT      [ROOT She]         [eats fish]
 SHIFT      [ROOT She eats]    [fish]
 LEFT-ARC   [ROOT eats]        [fish]
 ?
""",
        lang="text",
        topic="algorithms", level=2),
    out("""
def transitions(n_words):
    shifts = n_words     # each word moves to the stack once
    arcs = n_words       # each word receives one head
    return shifts + arcs

print(transitions(3), transitions(10), transitions(40))
""",
        ["6 20 80", "9 100 1600", "5 19 79", "3 10 40"], 0,
        "No word is shifted twice, and no word gets two heads.",
        "n shifts plus n arcs = 2n actions: 6, 20 and 80. The work grows in a straight line with sentence "
        "length, which is why transition-based parsers are fast. A chart parser's work grows roughly with "
        "the cube of the length.",
        question="A shift-reduce parser takes one action per step: a shift, or an arc that gives one word its "
                 "head and removes that word. An artificial ROOT is the head of the root word. What does this "
                 "print?",
        topic="algorithms", level=2),
    out("""
lex = {"the": "Det", "dog": "N", "barks": "VP"}
rules = {("Det", "N"): "NP", ("NP", "VP"): "S"}
w = "the dog barks".split()
n = len(w)
T = {(i, i + 1): {lex[w[i]]} for i in range(n)}
for length in range(2, n + 1):
    for i in range(n - length + 1):
        j = i + length
        T[i, j] = {rules[a, b] for k in range(i + 1, j)
                   for a in T[i, k] for b in T[k, j] if (a, b) in rules}
print(sorted(T[0, 3]), sorted(T[0, 2]), sorted(T[1, 3]))
""",
        ["['S'] ['NP'] []", "['S'] ['NP'] ['VP']", "[] ['NP'] []", "['S'] [] ['NP']"], 0,
        "Fill the two-word spans first; a span that no rule can join stays empty.",
        "'the dog' is Det + N = NP. 'dog barks' is N + VP, which no rule joins, so that cell is empty. The "
        "whole sentence is cut as NP (0-2) + VP (2-3) = S. An S in the top cell means the grammar accepts "
        "the sentence.",
        question="A tiny CKY recogniser: T[i, j] holds the labels found for the words from position i up to "
                 "position j. What does this print?",
        topic="algorithms", level=3),
    out("""
stack, buffer, arcs = ["ROOT"], ["Small", "dogs", "bark"], []
for act in ["SH", "SH", "LA", "SH", "LA", "RA"]:
    if act == "SH":                 # next word goes on the stack
        stack.append(buffer.pop(0))
    elif act == "LA":               # top heads the item below it
        arcs.append((stack[-1], stack.pop(-2)))
    else:                           # item below heads the top
        arcs.append((stack[-2], stack.pop()))
print(arcs)
""",
        ["[('dogs', 'Small'), ('bark', 'dogs'), ('ROOT', 'bark')]",
         "[('Small', 'dogs'), ('dogs', 'bark'), ('bark', 'ROOT')]",
         "[('dogs', 'Small'), ('dogs', 'bark'), ('ROOT', 'dogs')]",
         "[('bark', 'Small'), ('bark', 'dogs'), ('ROOT', 'bark')]"], 0,
        "Write down the stack after every action.",
        "After two shifts the stack is ROOT Small dogs; LA gives dogs -> Small. Shift 'bark'; LA gives bark "
        "-> dogs. The last RA gives ROOT -> bark. Six actions for three words, and each word was looked at "
        "only when it was near the top of the stack.",
        question="A shift-reduce parser is run by hand with a fixed list of actions. Arcs are stored as "
                 "(head, dependent). What does this print?",
        topic="algorithms", level=3),
    mcq("The work CKY does on a sentence of n words grows roughly like n x n x n. Where do the three factors "
        "of n come from?",
        ["The start of a span, the end of the span, and the cut point inside it",
         "The words, the rules of the grammar, and the parse trees that exist",
         "The stack, the buffer, and the list of arcs that were built so far",
         "The rows of the table, its columns, and the labels that are kept in each cell"], 0,
        "Count the nested loops needed to visit every span and every way to cut it.",
        "There are about n x n / 2 spans (a start and an end), and each is tried at up to n - 1 cut points. "
        "The grammar size multiplies this further. For 40 words that is roughly ten thousand span-and-cut "
        "combinations, against 80 steps for a transition-based parser.",
        topic="algorithms", level=3),
    out("""
n = 5
cells = cuts = 0
for length in range(1, n + 1):
    for start in range(n - length + 1):
        cells += 1
        cuts += length - 1
print(cells, cuts)
""",
        ["15 20", "15 60", "25 20", "10 20"], 0,
        "There are 5 spans of length 1, 4 of length 2, and so on; a span of length L has L - 1 cut points.",
        "Cells: 5 + 4 + 3 + 2 + 1 = 15. Cuts: 4x1 + 3x2 + 2x3 + 1x4 = 20. The number of cells grows like n "
        "squared, and the number of cuts like n cubed.",
        question="This counts the cells of a CKY table for a 5-word sentence, and the total number of (span, "
                 "cut point) combinations it has to try. What does it print?",
        topic="algorithms", level=3),
    mcq("A greedy transition-based parser picks the single best-looking action at each step and never goes "
        "back. Compared with a chart parser such as CKY, what is the trade-off?",
        ["Time grows in line with sentence length, but one early wrong action can spoil later ones",
         "Time grows with the cube of sentence length, but it is sure to find the best-scoring tree",
         "Time grows in line with sentence length, and it always returns the best-scoring tree",
         "Time does not depend on sentence length, but it only parses sentences seen in training"], 0,
        "What does 'never goes back' cost you when the third step was a mistake?",
        "About 2n actions make it linear and fast. But each decision is made with only the stack, the buffer "
        "and the history in view, and a wrong arc changes every later state: errors propagate. A chart "
        "parser searches all trees and finds the best one under its model, at a much higher cost.",
        analogy="Like a chess player who never takes a move back, against one who analyses every line "
                "before moving.",
        topic="algorithms", level=3),
    tf("In its basic form, CKY requires every grammar rule to have either exactly two category symbols or "
       "exactly one word on its right-hand side.", True,
       "Each table cell is built by joining how many smaller spans?",
       "CKY joins exactly two neighbouring spans at a time, so rules must be binary (A -> B C) or lexical "
       "(A -> word). This is Chomsky normal form. Any context-free grammar can be converted into it "
       "(apart from producing the empty string), so the requirement does not limit what CKY can parse.",
       topic="algorithms", level=3),
    tf("Before each action, a transition-based parser examines every possible span of the sentence.", False,
       "What does the parser have in front of it at one step?",
       "It scores only the few actions possible in the current state: the stack, the buffer and the arcs "
       "built so far. (A neural version may read the whole sentence first, but it still does not compare all "
       "spans.) Examining every span is what a chart parser does.",
       topic="algorithms", level=3),
    mcq("A greedy transition-based parser is trained only on the correct action sequences from a treebank. "
        "At test time it does well until its first mistake, after which its choices become much worse than "
        "that one mistake explains. Why, and what is a standard remedy?",
        ["It never saw states that follow an error; train on such states too (a dynamic oracle) or use beam "
         "search",
         "It has overfitted to the correct sequences; train on the same sequences for fewer epochs, or "
         "prune it",
         "It meets words it has never seen after an error; enlarge its vocabulary or add pretrained vectors",
         "It runs out of its 2n actions after an error; allow extra steps so that it can still finish"], 0,
        "Compare the states it met in training with the states it meets after a wrong arc.",
        "Training on correct sequences shows the model only states reached by perfect parsing. After an "
        "error it is in unfamiliar territory. Training with exploration (letting it make mistakes and "
        "teaching the best action from there) or keeping several candidates with a beam both reduce the "
        "damage.",
        analogy="Like a driver who has only practised on empty roads and meets traffic for the first time.",
        topic="algorithms", level=4),
    mcq("In this parser state, RIGHT-ARC is allowed and would correctly create read -> books. Why is taking "
        "it now still a mistake?",
        ["'books' would leave the stack before 'India' could be attached to it",
         "'read' would leave the stack before it could be attached to ROOT",
         "'books' has to receive an arc from ROOT before any other arc is made",
         "RIGHT-ARC may only be used once the buffer is completely empty"], 0,
        "Which word gets removed, and does it still expect dependents of its own?",
        "RIGHT-ARC removes the dependent. Once 'books' is gone, 'India' can no longer attach to it and has to "
        "go elsewhere, for example to 'read'. In this arc-standard system a word must collect all its own "
        "dependents before it is attached to a head. The arc-eager system relaxes this: a word can be "
        "attached to a head on its left first and collect its own right-hand dependents later.",
        code="""
 sentence: I read books about India
 wanted:   read -> books, books -> India, India -> about
 stack:    [ROOT read books]     buffer: [about India]

 RIGHT-ARC: the item below becomes the head of the top
            item, and the top item is removed
""",
        lang="text",
        topic="algorithms", level=4),
    # ---- evaluation ----
    mcq("A dependency parser is reported to have an unlabelled attachment score (UAS) of 90%. What does that "
        "mean?",
        ["90% of the words were given the correct head word",
         "90% of the sentences were parsed without any error",
         "90% of the words got the right head and right label",
         "90% of the arc labels are right, whatever the heads"], 0,
        "'Attachment' is about where a word is attached; 'unlabelled' says what is ignored.",
        "UAS counts, word by word, whether the predicted head equals the reference ('gold') head, ignoring "
        "the arc label. The labelled score (LAS) also requires the right label. Neither is a per-sentence "
        "score.",
        diagram="""
 word:        She    eats    fish
 gold head:   eats   ROOT    eats
 predicted:   eats   ROOT    She      <- 2 of 3 right
""",
        topic="evaluation", level=1),
    out("""
gold = [2, 0, 2, 5, 3]
pred = [2, 0, 2, 3, 3]
right = sum(g == p for g, p in zip(gold, pred))
print(right, len(gold), right / len(gold))
""",
        ["4 5 0.8", "1 5 0.2", "4 5 0.75", "5 5 1.0"], 0,
        "Compare the two lists position by position.",
        "Four positions match; only the fourth word got head 3 where the reference says 5. The unlabelled "
        "attachment score is 4 / 5 = 0.8.",
        question="Two head lists for a 5-word sentence: the reference ('gold') and a parser's prediction. What "
                 "does this print?",
        topic="evaluation", level=1),
    out("""
gold = [(2, "nsubj"), (0, "root"), (4, "det"), (2, "obj")]
pred = [(2, "nsubj"), (0, "root"), (4, "det"), (2, "nsubj")]
uas = sum(g[0] == p[0] for g, p in zip(gold, pred)) / len(gold)
las = sum(g == p for g, p in zip(gold, pred)) / len(gold)
print(uas, las)
""",
        ["1.0 0.75", "0.75 1.0", "0.75 0.75", "1.0 1.0"], 0,
        "Which word has the right head but the wrong relation name?",
        "All four heads match, so the unlabelled score is 1.0. The last word is attached to the right head "
        "but called a subject where the reference says object, so only 3 of 4 pairs match: 0.75.",
        question="Each word has a (head, label) pair: 'nsubj' = subject, 'obj' = object, 'det' = determiner. "
                 "The first score ignores the labels and the second requires them. What does this print?",
        topic="evaluation", level=2),
    fill("A parser gives the right head to 18 of 20 words. For 16 of those 18 words the arc label is right "
         "as well. Type its labelled attachment score as a percentage (number only): ____",
         "80",
         "A word counts only if its head and its label are both right, out of all the words.",
         "16 of 20 words have head and label both correct: 80%. Dividing by 18 would leave out the words with "
         "a wrong head. The unlabelled score is 18 / 20 = 90%, and the labelled one can never be higher.",
         topic="evaluation", level=2),
    tf("Bracket precision is the share of the reference tree's phrases that the parser found.", False,
       "Precision and recall divide the same number of matches by different totals.",
       "That describes recall: matches / phrases in the reference tree. Precision is matches / phrases the "
       "parser predicted. A parser that outputs only a few safe brackets can have high precision and low "
       "recall.",
       topic="evaluation", level=3),
    out("""
gold = {(0, 6), (0, 2), (2, 6), (3, 6), (4, 6)}
pred = {(0, 6), (0, 2), (2, 6), (2, 4)}
match = len(gold & pred)
precision = match / len(pred)
recall = match / len(gold)
print(precision, recall)
""",
        ["0.75 0.6", "0.6 0.75", "0.75 0.75", "0.6 0.6"], 0,
        "Three spans appear in both sets.",
        "Precision = 3 matches / 4 predicted = 0.75. Recall = 3 matches / 5 in the reference = 0.6. The two "
        "are usually combined into an F1 score. (Real scorers also compare the phrase labels.)",
        question="Constituency parsers are scored on phrases, stored here as (start, end) spans. A predicted "
                 "span counts as a match when the reference has it too. What does this print?",
        topic="evaluation", level=3),
    mcq("Two parsers are scored on the same test set, as shown. Your application reads the subject and "
        "object relations off the parse. Judging by these numbers, which parser is the better choice?",
        ["B: more of its words have both the right head and the right relation label",
         "A: a higher unlabelled score means that its labels must be better as well",
         "A: labelled scores cannot be compared between two different parsers",
         "B: a lower unlabelled score shows that it builds fewer crossing arcs"], 0,
        "Which score checks the thing your application actually reads?",
        "The application needs head and label together, which is what LAS measures: 88 beats 85. A's extra "
        "unlabelled accuracy is lost again in labelling. Better still, compare the two on the subject and "
        "object arcs alone.",
        code="""
             UAS    LAS
 parser A     92     85
 parser B     90     88
""",
        lang="text",
        topic="evaluation", level=3),
    mcq("A dependency parser scores 94% UAS on its news test set. Users then run it on informal chat "
        "messages that mix Hindi and English, and report poor results. What is the most likely explanation, "
        "and the right check?",
        ["The test set resembles the training text, not the users' text; score annotated samples of real input",
         "Attachment scores do not look at heads, so they miss such errors; switch to measuring label accuracy",
         "A score of 94% is too low for practical use; keep training on the same news text until it is 99%",
         "Chat messages are short, and attachment scores apply to long sentences only; ignore the reports"], 0,
        "What kind of text produced the 94%?",
        "A score describes performance on text like the test set. Parsers lose a lot of accuracy on a "
        "different domain: new vocabulary, missing punctuation, mixed languages. Annotate a small sample of "
        "the real input, measure there, and adapt if needed.",
        analogy="Like a load test that only ever replayed last year's traffic pattern.",
        topic="evaluation", level=4),
    out("""
sents = [(2, 2), (3, 3), (10, 20)]     # (correct heads, words)
over_words = sum(c for c, n in sents) / sum(n for c, n in sents)
over_sents = sum(c / n for c, n in sents) / len(sents)
print(round(over_words, 2), round(over_sents, 2))
""",
        ["0.6 0.83", "0.83 0.6", "0.6 0.6", "0.75 0.83"], 0,
        "One average weights every word equally, the other every sentence.",
        "Over all words: 15 / 25 = 0.6. Averaging the per-sentence scores 1.0, 1.0 and 0.5 gives 0.83. The "
        "long, hard sentence counts once in the second average and twenty times in the first. Attachment "
        "scores are normally reported over words; always check which one a number is.",
        question="Two teams score the same parser output and report different attachment scores. Each tuple "
                 "is (correct heads, words) for one sentence. What does this print?",
        topic="evaluation", level=4),
    # ---- uses-transformers ----
    mcq("An app must pull facts of the form (who, did what) from 'Tata bought the firm that Infosys sold'. "
        "How does the parse shown help?",
        ["It links 'Tata' to 'bought' and 'Infosys' to 'sold' as their subjects",
         "It lists which words of the sentence are most likely to be misspelled",
         "It counts how often the name of each company occurs in the document",
         "It labels the sentence as business news and not as sports news"], 0,
        "Read the three arcs: who is the buyer, and who is the seller?",
        "Information extraction needs to know which name goes with which verb. The parse gives (Tata, "
        "bought) and (Infosys, sold) directly, so the app does not report that Infosys bought something.",
        code="""
 Tata bought the firm that Infosys sold

 bought --subject--> Tata
 bought --object---> firm
 sold   --subject--> Infosys
""",
        lang="text",
        topic="uses-transformers", level=1),
    out("""
words = ["Asha", "sent", "a", "parcel"]
heads = [2, 0, 4, 2]
labels = ["nsubj", "root", "det", "obj"]
verb = words[heads.index(0)]
subj = words[labels.index("nsubj")]
obj = words[labels.index("obj")]
print((subj, verb, obj))
""",
        ["('Asha', 'sent', 'parcel')", "('Asha', 'sent', 'a')",
         "('parcel', 'sent', 'Asha')", "('Asha', 'parcel', 'sent')"], 0,
        "Find the root first; then look up the two labels.",
        "The root (head 0) is 'sent'. The word labelled nsubj (subject) is 'Asha' and the one labelled obj "
        "(object) is 'parcel'; 'a' is only the determiner of 'parcel'. A lookup like this is the core of "
        "simple relation extraction.",
        question="A parse stored as three parallel lists is used to pull out a (subject, verb, object) fact. "
                 "What does this print?",
        topic="uses-transformers", level=2),
    mcq("Passage: 'The manager who the director praised promoted Kiran.' Question: 'Who did the manager "
        "promote?' A keyword matcher is tempted by 'the director', which stands close to 'the manager'. "
        "Which structural fact gives the right answer?",
        ["'Kiran' is the object of 'promoted', and its subject is 'the manager'",
         "'Kiran' is the subject of 'praised', and its object is 'the manager'",
         "'Kiran' is the object of 'praised', and its subject is 'the director'",
         "'Kiran' is the subject of 'promoted', and its object is 'the director'"], 0,
        "Set the clause 'who the director praised' aside and read what is left.",
        "Without the inner clause the sentence is 'The manager promoted Kiran'. The question asks for the "
        "object of 'promoted' whose subject is 'the manager', which is Kiran. The director only did the "
        "praising.",
        topic="uses-transformers", level=2),
    tf("Studies of language models show that a model has to be given parse trees during training before it "
       "can prefer 'The keys are here' over 'The keys is here'.", False,
       "What are large language models trained on?",
       "Evaluations of models trained on plain text alone have found that they usually prefer the "
       "grammatical verb form, even with other nouns in between, though not perfectly. That sensitivity to "
       "structure is picked up without any explicit trees.",
       topic="uses-transformers", level=2),
    out("""
words = ["The", "keys", "to", "the", "cabinet", "is", "missing"]
heads = [2, 7, 5, 5, 2, 7, 0]
plural = {"keys"}
verb = words.index("is")
nearest = words[verb - 1]
subject = [w for w, h in zip(words, heads)
           if h == 7 and w != "is"][0]
print(nearest in plural, subject in plural)
""",
        ["False True", "True True", "True False", "False False"], 0,
        "Which word stands just before 'is', and which word hangs from the root as its subject?",
        "The neighbour is 'cabinet' (singular), so the first check sees nothing wrong with 'is'. The parse "
        "says the subject is 'keys' (plural), so 'is' should be 'are'. Agreement follows structure, not "
        "nearness.",
        question="A grammar checker tests subject-verb agreement. One version looks at the word just before "
                 "the verb; the other uses the parse (convention here: 'missing' is the root, and both 'keys' "
                 "and 'is' depend on it). What does this print?",
        topic="uses-transformers", level=3),
    mcq("Researchers ask what the internal vectors of a trained language model encode about syntax. In this "
        "kind of work, what is a 'probe'?",
        ["A small classifier trained on the frozen model's vectors to predict, say, each word's head",
         "A large model fine-tuned on a treebank from end to end until it works as a full parser",
         "A test sentence containing a deliberate grammar error, which is shown to the model",
         "A tool that removes attention heads one at a time while the model is being trained"], 0,
        "The aim is to measure what the vectors already hold, not to teach the model something new.",
        "The model is frozen and a deliberately simple model is trained on its vectors. If the simple model "
        "can predict a syntactic property, that information is recoverable from the vectors. Probing studies "
        "have found that much syntactic information is recoverable this way from models such as BERT.",
        diagram="""
 sentence -> [frozen model] -> vectors -> [probe] -> head?
""",
        analogy="Like checking whether a service's logs hold enough to rebuild a request, without changing "
                "the service.",
        topic="uses-transformers", level=3),
    tf("Studies of attention in BERT-style models have found individual heads that often attend between a "
       "word and its syntactic partner for one relation (for example a verb and its object), though no "
       "single head tracks all of syntax.", True,
       "Is this reported as a tendency of some heads, or as a rule for all of them?",
       "This was reported from analyses of trained models: certain heads line up with specific dependency "
       "relations far more often than chance, without any training on trees. It is an observed tendency, "
       "not a guarantee that the model builds or uses a parse tree.",
       topic="uses-transformers", level=3),
    mcq("A probe trained on the layer-8 vectors of a language model predicts each word's dependency head "
        "with 85% accuracy. What is the careful conclusion?",
        ["Head information can be decoded from those vectors; whether the model uses it needs further tests",
         "The model builds a complete dependency tree at layer 8 and consults it for every prediction",
         "The model must have been trained on a treebank, as syntax cannot emerge from plain text",
         "Layer 8 is the only layer that holds syntax, so the remaining layers could be removed safely"], 0,
        "What else could explain a high probe score, and what would a baseline tell you?",
        "Decodable is not the same as used. A powerful probe can learn part of the task by itself, so "
        "results are compared with control tasks or untrained-model baselines, and causal tests (changing "
        "the vectors and watching the output) are needed before claiming the model relies on that "
        "information.",
        topic="uses-transformers", level=4),
    mcq("A colleague plots one attention head, sees each determiner ('the', 'a') attending to its noun in "
        "ten sentences, and concludes that the model 'parses like a linguist'. What is the best response?",
        ["One head's pattern on a few sentences is suggestive, not proof of a tree that the model relies on",
         "Attention weights are arbitrary numbers, so no pattern in them can ever reflect sentence structure",
         "Determiners carry no syntax, so a pattern that involves them says nothing about structure",
         "A head that tracks syntax should be removed, or the model will overfit to grammatical text"], 0,
        "How many heads, sentences and relations were checked, and was any effect on the output tested?",
        "The observation fits published findings that some heads align with some relations. But it covers "
        "one relation and ten sentences, and attention weights alone do not show what the output depends "
        "on. Measure agreement with a treebank over many sentences, compare with a simple baseline such as "
        "'attend to the next word', and test what happens when the head is disabled.",
        topic="uses-transformers", level=4),
]
