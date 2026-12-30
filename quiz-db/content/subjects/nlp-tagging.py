from helpers import mcq, tf, out, fill, lesson

SUBJECT = "nlp-tagging"

TOPICS = [
    ("seq-labelling", "Sequence labelling: one label per token"),
    ("pos-tags", "Part-of-speech tags and ambiguity"),
    ("bio-scheme", "Named entities and the BIO scheme"),
    ("spans", "Spans from tags and back"),
    ("baselines", "Baselines: most-frequent tag and gazetteers"),
    ("hmm", "Hidden Markov models for tagging"),
    ("viterbi", "Viterbi decoding by hand"),
    ("crf", "CRFs and feature-based taggers"),
    ("neural-taggers", "Neural taggers and sub-word alignment"),
    ("evaluation", "Evaluating taggers"),
]

LESSONS = {
    "seq-labelling": lesson(
        "Many language tasks come down to one move: give every word of a sentence its own label. Once you "
        "see a task in that shape, the same models, decoders and metrics apply to all of them.",
        ["A token is one unit of text, usually a word or a punctuation mark. Sequence labelling outputs "
         "exactly one label per token, so the input and the output have the same length.",
         "Part-of-speech tagging (noun, verb, ...) and named-entity recognition (person, place, ...) are the "
         "two classic examples; filling the slots of a chatbot request is a third.",
         "The right label depends on the neighbours: `Ganga` is a river in one sentence and a person's name "
         "in another, so looking each word up in a table is not enough.",
         "Labels also depend on each other: some label pairs are likely and some are impossible, so many "
         "taggers score the whole sequence, not each token alone."],
        example="""
words:   Kiran   moved   to   Jaipur   .
labels:  PER     O       O    LOC      O

5 tokens in, 5 labels out
O = "outside": not part of any name
""",
        lang="text",
        trap="Treating it as text classification. A classifier gives one label for the whole sentence; a "
             "tagger must return a label for every token, punctuation included."),
    "pos-tags": lesson(
        "A part-of-speech (POS) tag says what job a word does in its sentence. It is the simplest tagging "
        "task and the best place to see why one spelling can need different labels.",
        ["A noun names a person, place or thing (`train`, `Kochi`); a verb is an action or state (`runs`); "
         "an adjective describes a noun (`late`); a determiner such as `the` or `a` introduces a noun.",
         "Many common words are ambiguous: `play` is a verb in `they play` and a noun in `the play`. The "
         "neighbours decide, for example a determiner just before it points to a noun.",
         "Open classes (nouns, verbs, adjectives, adverbs) keep gaining new words. Closed classes "
         "(determiners, prepositions, pronouns, conjunctions) are short fixed lists of very frequent words.",
         "A universal tag set has fewer than twenty coarse tags (NOUN, VERB, ADJ, ADV, PRON, DET, ADP, ...) that "
         "work across languages; finer tag sets add detail such as tense or number."],
        example="""
They   play   cricket   .
PRON   VERB   NOUN      PUNCT

The    play   ended     .
DET    NOUN   VERB      PUNCT

PRON = pronoun, DET = determiner, PUNCT = punctuation
""",
        lang="text",
        trap="Tagging by the word alone. A dictionary can say which tags a word may take, but only the "
             "sentence says which one it has here."),
    "bio-scheme": lesson(
        "Names often span several words, yet a tagger gives one label per token. The BIO scheme is the "
        "trick that turns multi-word names into per-token labels and back.",
        ["A named entity is a stretch of text that names a real-world thing: a person (PER), a place (LOC), "
         "an organisation (ORG) and so on.",
         "`B-X` marks the first token of an entity of type X, `I-X` marks each further token of the same "
         "entity, and `O` marks a token outside any entity.",
         "Every entity starts with a B- tag, even when it is one word long, so the number of B- tags equals "
         "the number of entities.",
         "B is what separates two entities of the same type that sit side by side; with only I and O they "
         "would merge into one.",
         "With k entity types BIO has 2k + 1 labels. BIOES adds E- for the last token of an entity and S- "
         "for a single-token entity."],
        example="""
Leela  Nair   joined  Wipro  in  New    Delhi
B-PER  I-PER  O       B-ORG  O   B-LOC  I-LOC

3 entities:  Leela Nair / Wipro / New Delhi
""",
        lang="text",
        trap="Writing I- for a one-word entity or for the first word of a name. An I- tag only ever "
             "continues an entity that a B- tag of the same type has opened."),
    "spans": lesson(
        "Downstream code wants entities as spans (start, end, type), while models read and write tags. You "
        "need to convert both ways, and to know what to do when a model writes an impossible tag sequence.",
        ["A span is a run of consecutive tokens, usually stored as (start, end, type) with the end index one "
         "past the last token, like a Python slice.",
         "Tags to spans: open a span at each B-, extend it over the following I- tags of the same type, "
         "close it at anything else, and close a span that is still open when the sentence ends.",
         "Spans to tags: start with all O, write B- at each span's start and I- on the rest of the span.",
         "`O I-LOC` and `B-PER I-ORG` are illegal in BIO: an I- tag must follow a B- or I- of the same type. "
         "A model that picks each tag separately can still produce them.",
         "Decoders repair illegal tags in different ways (drop the stray I-, or treat it as a B-), so "
         "compare systems using one decoder."],
        example="""
words = "Rao met Leela Nair today".split()
tags = ["B-PER", "O", "B-PER", "I-PER", "O"]
names, cur = [], []
for w, t in zip(words, tags):
    if t[0] != "I" and cur:
        names.append(" ".join(cur)); cur = []
    if t != "O":
        cur.append(w)
if cur:
    names.append(" ".join(cur))
print(names)       # ['Rao', 'Leela Nair']
""",
        trap="Forgetting the entity that ends the sentence. A loop that closes a span only when it meets "
             "the next O or B- never closes the last one unless you also close it after the loop."),
    "baselines": lesson(
        "Before training anything clever, build the cheapest tagger that could work. A baseline tells you "
        "how hard the task really is and where a better model must earn its keep.",
        ["Most-frequent-tag baseline: for each word, remember the tag it carried most often in the training "
         "data and always output that tag.",
         "It is right on words that only ever take one tag and on the common reading of the rest, so it scores "
         "surprisingly high on POS tagging. A new tagger has to beat it.",
         "It ignores context, so it gets the rarer reading wrong every time, and it has no counts for a word "
         "it never saw, so it needs a rule for guessing those.",
         "A gazetteer is a list of known names (cities, companies). Looking tokens up in it finds listed "
         "names with no training, but misses new names and fires on look-alike ordinary words."],
        example="""
from collections import Counter
seen = {"play": ["VERB", "VERB", "NOUN"],
        "the": ["DET", "DET"]}
best = {w: Counter(t).most_common(1)[0][0]
        for w, t in seen.items()}
print(best["play"])                 # VERB
# a word with no counts falls back to a default
print(best.get("selfie", "NOUN"))   # NOUN
""",
        trap="Reporting a model's accuracy without the baseline next to it. 93% sounds strong until the "
             "most-frequent-tag baseline on the same data turns out to score 91%."),
    "hmm": lesson(
        "A hidden Markov model (HMM) is the classic probabilistic tagger. It needs little more than two "
        "tables of probabilities, and you can estimate them by counting in a tagged corpus.",
        ["The tags are the hidden states and the words are what you observe. The model imagines each tag "
         "being chosen from the previous tag, and each word from its own tag.",
         "Transition probability P(tag | previous tag) = count(previous tag, tag) / count(previous tag). It "
         "says which tag orders are likely.",
         "Emission probability P(word | tag) = count(word with that tag) / count(tag). It is conditioned on "
         "the tag, not on the word.",
         "The probability of a tagged sentence is a product: a start probability for the first tag, then "
         "one transition per following tag, and one emission per word.",
         "Two assumptions keep it small: a tag depends only on the previous tag, and a word depends only on "
         "its own tag."],
        example="""
from collections import Counter
tags = ["DET", "NOUN", "VERB", "DET", "NOUN"]
words = ["the", "dog", "saw", "the", "cat"]
pairs = Counter(zip(tags, tags[1:]))
n_det = tags[:-1].count("DET")
print(pairs[("DET", "NOUN")] / n_det)    # 1.0
emit = Counter(zip(words, tags))
n_noun = tags.count("NOUN")
print(emit[("dog", "NOUN")] / n_noun)    # 0.5
""",
        trap="Mixing up P(word | tag) and P(tag | word). If `dog` is always a noun, P(NOUN | dog) is 1, yet "
             "P(dog | NOUN) is small because thousands of other nouns share that probability."),
    "viterbi": lesson(
        "Given an HMM's tables, which tag sequence is the most probable for a sentence? Trying every "
        "sequence is hopeless; the Viterbi algorithm finds the best one by filling a small table left to "
        "right.",
        ["With K tags and n words there are K to the power n tag sequences, far too many to score one by one.",
         "Greedy decoding keeps the best tag at each word and moves on. It can be wrong, because a slightly "
         "worse tag now may allow a much better transition at the next word.",
         "Viterbi keeps, for every tag at every word, the probability of the best path that ends there: "
         "best over previous tags of (previous cell x transition), times the emission.",
         "Each cell also stores a backpointer, the previous tag that gave its value. The answer is read by "
         "starting at the best final cell and following the backpointers.",
         "The work is about n x K x K multiplications, so it grows in step with sentence length."],
        example="""
start A .5, B .5        emit w1: A .6, B .4
A->A .2  A->B .8        emit w2: A .1, B .6
B->A .5  B->B .5

      w1     w2
 A   .30    max(.30 x .2, .20 x .5) x .1 = .010
 B   .20    max(.30 x .8, .20 x .5) x .6 = .144

best end: B (.144), reached from A  ->  path A B
""",
        lang="text",
        trap="Taking the highest cell in each column and calling that the path. Those cells may not "
             "connect; only the backpointers from the best final cell give one consistent sequence."),
    "crf": lesson(
        "An HMM sees little more than the word itself and the previous tag. Feature-based taggers, and the "
        "conditional random field (CRF) in particular, let you describe each token with any clues you like "
        "and still score the whole tag sequence.",
        ["A feature is a small fact about a token in its sentence: it contains a digit, it ends in `-pur`, the "
         "next word is `Road`. Features may overlap freely.",
         "A CRF is discriminative: it models P(tag sequence | sentence) directly and never has to explain "
         "how the words were generated, which is why overlapping features are safe.",
         "A linear-chain CRF also learns a score for every pair of neighbouring labels, so it can make `O` "
         "followed by `I-LOC` very unlikely.",
         "Training normalises over all possible tag sequences of the sentence; decoding runs Viterbi with "
         "these scores in place of probabilities."],
        example="""
def features(words, i):
    w = words[i]
    return {"lower": w.lower(),
            "is_title": w.istitle(),
            "suffix3": w[-3:],
            "prev": words[i - 1].lower() if i else "<s>"}

f = features("Trains to Kanpur".split(), 2)
print(f["is_title"], f["suffix3"], f["prev"])
# True pur to
""",
        trap="Thinking a CRF is just a classifier per token. A per-token classifier with the same features "
             "picks each label alone; the CRF's label-pair scores are what keep the sequence consistent."),
    "neural-taggers": lesson(
        "Modern taggers let a neural encoder build a context-aware vector for every token and put a small "
        "classifier on top. The fiddly part is practical: models see sub-word pieces, but labels belong to "
        "words.",
        ["The encoder (a BiLSTM or a transformer such as BERT) turns each token into a vector that depends "
         "on the whole sentence; a linear layer turns that vector into one score per label.",
         "Taking the top label at each token is the simplest decoder. A CRF layer on top adds label-to-label "
         "scores and Viterbi decoding, so invalid sequences become very unlikely.",
         "A transformer's tokenizer may split one word into several pieces, so there are more positions "
         "than word labels.",
         "The usual recipe: give the word's label to its first piece and mark the other pieces and the "
         "special tokens with an ignore value (-100 in PyTorch) so the loss skips them.",
         "At prediction time read the label at each word's first piece, and evaluate on words, not pieces."],
        example="""
pieces = ["[CLS]", "Ko", "##chi", "is", "hot", "[SEP]"]
word_of = [None, 0, 0, 1, 2, None]
word_labels = ["B-LOC", "O", "O"]
row, last = [], None
for w in word_of:
    first = w is not None and w != last
    row.append(word_labels[w] if first else "-")
    last = w
print(row)
# ['-', 'B-LOC', '-', 'O', 'O', '-']
""",
        trap="Copying the word's label to every piece. `B-LOC` on three pieces reads as three entities; if "
             "you do label all pieces, the later ones need `I-LOC`, and scoring must still be per word."),
    "evaluation": lesson(
        "A tagger can score 97% and still be useless for finding names. Knowing which number to trust, "
        "token accuracy or entity-level F1, is what separates a demo from a system.",
        ["Token accuracy is the share of tokens with the right tag. It suits POS tagging, where every token "
         "carries a meaningful tag.",
         "In NER most tokens are `O`, so a tagger that finds no entity at all still gets high token "
         "accuracy. Score the entities instead.",
         "An entity counts as correct only on an exact match: same start, same end and same type as a gold "
         "(human-annotated) entity.",
         "Precision = correct predicted entities / predicted entities. Recall = correct predicted entities "
         "/ gold entities. F1 = 2PR / (P + R).",
         "A boundary mistake costs twice: the wrong span is a false positive and the gold span it missed is "
         "a false negative."],
        example="""
gold = {(0, 2, "PER"), (5, 6, "LOC")}
pred = {(0, 2, "PER"), (4, 6, "LOC"), (8, 9, "ORG")}
hit = len(gold & pred)
p, r = hit / len(pred), hit / len(gold)
print(round(p, 2), r)                  # 0.33 0.5
print(round(2 * p * r / (p + r), 2))   # 0.4
""",
        trap="Reporting token accuracy for NER. If 90% of the tokens are `O`, predicting `O` everywhere "
             "scores 90% accuracy and an entity F1 of zero."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- seq-labelling
    mcq("A token is one unit of text, usually a word or a punctuation mark. Which of these jobs is sequence "
        "labelling, meaning one label for every token?",
        ["Marking each word of a sentence as person, place or other",
         "Deciding whether a whole film review is positive or negative",
         "Translating an English sentence into a Hindi sentence",
         "Predicting the next word that follows a half-typed message"], 0,
        "Count the outputs: which job returns as many labels as there are words?",
        "Sequence labelling returns one label per token. A review gets a single label, a translation is new "
        "text of a different length, and next-word prediction returns one word.",
        topic="seq-labelling", level=1,
        analogy="A teacher marking attendance: one tick or cross against every name on the register, not one "
                "mark for the whole room."),
    tf("A part-of-speech tagger that is given a sentence of 7 tokens returns exactly 7 tags, and a "
       "punctuation token such as the full stop gets a tag of its own.", True,
       "Is any token allowed to go without a label?",
       "One label per token is the definition of the task. Punctuation is a token too, and tag sets have a "
       "tag for it.",
       topic="seq-labelling", level=1),
    fill("A tagger labels the sentence below, split on spaces. It outputs ____ labels (answer in digits).",
         "6",
         "Count the words; nothing is skipped.",
         "Asha, flew, from, Pune, to, Delhi: six tokens, so six labels. Small words such as `from` and `to` "
         "get a label too (here O, meaning 'not part of a name').",
         topic="seq-labelling", level=1,
         lang="text", code="""
Asha   flew   from   Pune   to   Delhi
 ?      ?      ?      ?     ?     ?
"""),
    out('words = "Ravi lives in Mysuru".split()\n'
        'tags = ["B-PER", "O", "O", "B-LOC"]\n'
        'pairs = list(zip(words, tags))\n'
        'print(len(words) == len(tags), pairs[-1])',
        ["True ('Mysuru', 'B-LOC')", "True ('Ravi', 'B-PER')", "False ('Mysuru', 'B-LOC')",
         "True ('in', 'O')"], 0,
        "zip pairs the first word with the first tag, the second with the second, and so on.",
        "There are 4 words and 4 tags, so the lengths match. `pairs[-1]` is the last pair: the last word "
        "with the last tag. Tagged data is often stored as two lists of equal length like this.",
        topic="seq-labelling", level=1),
    mcq("A tagger must label `Amazon` in `Amazon delivered the parcel` and in `The Amazon flows through "
        "Brazil`. Why can a table that stores one label per word not get both right?",
        ["The right label changes with the surrounding words, and a table sees only the word",
         "The word is too rare for a table to hold a reliable count for either of its labels",
         "The two sentences have different lengths, so their labels cannot share one table",
         "The word is capitalised in both sentences, and a table can only hold lower-case words"], 0,
        "What differs between the two sentences, given that the word itself is identical?",
        "The same spelling is a company in one sentence and a river in the other. Only the neighbours "
        "(`delivered the parcel`, `flows through`) tell them apart, and a per-word table cannot see them.",
        topic="seq-labelling", level=2,
        diagram="""
Amazon   delivered   the   parcel          <- a company
The   Amazon   flows   through   Brazil    <- a river
"""),
    out('words = ["Tata", "opened", "a", "plant"]\n'
        'pad = ["<s>"] + words + ["</s>"]\n'
        'context = [(pad[i], pad[i + 2]) for i in range(len(words))]\n'
        'print(context[0], context[3])',
        ["('<s>', 'opened') ('a', '</s>')", "('Tata', 'opened') ('a', 'plant')",
         "('<s>', 'Tata') ('plant', '</s>')", "('opened', 'a') ('a', '</s>')"], 0,
        "In `pad`, the word `words[i]` sits at index i + 1. Which items are on either side of it?",
        "`pad[i]` is the word before `words[i]` and `pad[i + 2]` is the word after it. The first word has "
        "the start marker on its left and the last word has the end marker on its right, so every token "
        "gets a left and a right neighbour.",
        topic="seq-labelling", level=2),
    mcq("A cab-booking bot receives `book a cab from Indiranagar to Whitefield` and must find the pickup "
        "point and the drop point. Which framing fits best?",
        ["Label every token, for example B-FROM on `Indiranagar`, B-TO on `Whitefield` and O elsewhere",
         "Classify the whole message into one of two classes, FROM or TO, and return that single class",
         "Classify the whole message once for each known locality, asking whether that locality occurs",
         "Predict the word that would follow the message, and read the two places from that prediction"], 0,
        "The answer has to say which words are the places, and which place plays which role.",
        "This is slot filling, a sequence labelling task: the labels point at the exact words and carry the "
        "role. One class per message cannot hold two places, and a per-locality check neither separates "
        "pickup from drop nor handles a locality it has never seen.",
        topic="seq-labelling", level=3),
    mcq("To 'clean' text before named-entity tagging, a developer deletes common words such as `from`, "
        "`to`, `in` and `the`. Entity F1 falls. What is the main reason, and what is the second cost?",
        ["Those words are strong clues about the names next to them, and the output no longer lines up "
         "with the original tokens",
         "Those words are usually part of the entity itself, so every span becomes shorter, and the tagger "
         "also runs more slowly",
         "Deleting words changes the set of labels the tagger was trained with, and its output layer then "
         "has the wrong size",
         "Common words carry most of the entity labels in a corpus, and without them too few positive "
         "examples are left"], 0,
        "Think about what `from ___ to ___` tells you about the blanks.",
        "`from` and `to` signal that a place is likely to follow. A tagger works from context, so removing "
        "the context hurts it. And once tokens are deleted, label number 4 no longer belongs to word "
        "number 4 of the user's sentence.",
        topic="seq-labelling", level=3),
    # ---------------------------------------------------------------- pos-tags
    mcq("A noun names a person, place or thing; a verb names an action. What is `book` in `book a ticket` "
        "and in `read a book`?",
        ["A verb in the first, a noun in the second",
         "A noun in the first, a verb in the second",
         "A noun in both, since the spelling is the same",
         "A verb in both, since both describe an action"], 0,
        "In which phrase is `book` something you do, and in which is it a thing?",
        "In `book a ticket`, booking is the action: a verb. In `read a book`, the book is the thing being "
        "read: a noun. The spelling is the same; the job in the sentence differs.",
        topic="pos-tags", level=1,
        diagram="""
book   a     ticket          read   a     book
 ?     DET   NOUN            VERB   DET    ?

DET = determiner (a, the)
"""),
    fill("A noun names a person, place or thing. In `the farmer grows rice`, ____ of the four words are nouns "
         "(answer in digits).",
         "2",
         "Which word is the action, and which word only introduces another?",
         "`farmer` (a person) and `rice` (a thing) are nouns. `grows` is the action, so it is a verb. `the` "
         "only introduces `farmer`: it is a determiner.",
         topic="pos-tags", level=1),
    mcq("English keeps gaining words such as `selfie`, `podcast` and `to google`. Which word classes take "
        "in new members like these?",
        ["Open classes such as nouns and verbs, which have no fixed list of members",
         "Closed classes such as determiners, which have a short list of members",
         "Closed classes such as prepositions, since most new words are short",
         "Every class equally, since a new word joins whichever class is smallest"], 0,
        "When did English last gain a new word like `the` or `of`?",
        "Nouns, verbs, adjectives and adverbs are open classes: new members arrive all the time. "
        "Determiners, prepositions, pronouns and conjunctions are closed: a short, stable list. So an "
        "unknown word is almost surely open-class.",
        topic="pos-tags", level=2,
        analogy="A WhatsApp group anyone can join versus a committee with a fixed list of members."),
    tf("Closed-class words such as `the`, `of` and `in` are few as dictionary entries, yet they make up a "
       "large share of the tokens in ordinary text.", True,
       "Look at how often `the` and `of` occur in any paragraph.",
       "The closed classes hold only a few hundred words, but they include the most frequent words of the "
       "language, so a tagger sees them constantly and learns them well.",
       topic="pos-tags", level=2),
    mcq("`walk` can be a noun or a verb. In `a walk` and in `can walk`, which clue lets a tagger decide?",
        ["The word before it: a determiner like `a` expects a noun, a helper like `can` expects a verb",
         "The spelling of `walk` itself, which differs slightly between its noun use and its verb use",
         "The length of the sentence: short sentences use the noun and long sentences use the verb",
         "The position in the sentence: the second word of an English sentence is a noun in most cases"], 0,
        "The word is identical in both phrases, so the evidence must be elsewhere.",
        "Tags come in likely orders. A determiner is normally followed by a noun (or an adjective, then a "
        "noun), and a helper verb such as `can` by a verb. Taggers learn these patterns from data.",
        topic="pos-tags", level=2,
        diagram="""
a     walk           can      walk
DET   NOUN           helper   VERB
"""),
    out('from collections import defaultdict\n'
        'corpus = [("book", "VERB"), ("a", "DET"), ("ticket", "NOUN"),\n'
        '          ("read", "VERB"), ("a", "DET"), ("book", "NOUN")]\n'
        'tags = defaultdict(set)\n'
        'for word, tag in corpus:\n'
        '    tags[word].add(tag)\n'
        'print(sorted(w for w in tags if len(tags[w]) > 1))',
        ["['book']", "['a', 'book']", "['a', 'book', 'read', 'ticket']", "[]"], 0,
        "A word is listed only if it was seen with more than one different tag.",
        "`book` was seen as VERB and as NOUN, so its set has two tags. `a` occurs twice but with the same "
        "tag both times, so its set has one. Occurring often is not the same as being ambiguous.",
        topic="pos-tags", level=2),
    mcq("The universal tag ADP (adposition) covers English prepositions such as `from` in `from Delhi`. "
        "In Hindi the matching word follows the noun: `Dilli se`. Why one tag ADP, and not PREP?",
        ["It names the job, linking a noun to the sentence, whichever side of the noun the word stands on",
         "It marks the word as closed-class, and a separate tag for Hindi would make that class an open one",
         "It lets a tagger treat `se` as a noun, since Hindi nouns can stand at the end of their phrase",
         "It records that the word was translated, so that English and Hindi corpora can be merged later"], 0,
        "`Pre-position` means 'placed before'. Is `se` placed before its noun?",
        "A preposition stands before its noun and a postposition after it; `adposition` covers both. A "
        "universal tag set names what a word does, so one tagger design and one set of tags can serve "
        "many languages.",
        topic="pos-tags", level=3,
        diagram="""
English:   from   Delhi          Hindi:   Dilli   se
           ADP    PROPN                   PROPN   ADP

PROPN = proper noun (a name)
"""),
    out('from collections import defaultdict\n'
        'corpus = [("the", "DET"), ("book", "NOUN"), ("fell", "VERB"), ("book", "VERB"),\n'
        '          ("the", "DET"), ("flight", "NOUN"), ("the", "DET"), ("book", "NOUN"),\n'
        '          ("fell", "VERB"), ("flight", "NOUN")]\n'
        'tags = defaultdict(set)\n'
        'for word, tag in corpus:\n'
        '    tags[word].add(tag)\n'
        'amb = [w for w in tags if len(tags[w]) > 1]\n'
        'share_tokens = sum(w in amb for w, _ in corpus) / len(corpus)\n'
        'print(len(amb) / len(tags), share_tokens)',
        ["0.25 0.3", "0.25 0.25", "0.3 0.3", "0.1 0.3"], 0,
        "First number: ambiguous words among the 4 distinct words. Second: their share of the 10 tokens.",
        "Only `book` has two tags: 1 of 4 distinct words (0.25). But `book` occurs 3 times in 10 tokens "
        "(0.3). In real corpora the gap is far wider: few words are ambiguous, but they are common ones, so "
        "a large share of running text needs context.",
        topic="pos-tags", level=3),
    mcq("A POS tagger scores 97% token accuracy on newspaper text. On code-mixed social posts such as "
        "`kal movie dekhne chalein? super excited yaar` it falls to about 80%. What is the most likely "
        "main cause?",
        ["The posts are full of words, spellings and word orders that were absent from its training text",
         "The posts are shorter than news sentences, and a tagger needs long sentences to reach its accuracy",
         "The tag set is too small for social posts, which need several hundred tags to describe them",
         "The accuracy on news was counted per token, while accuracy on posts can only be counted per post"], 0,
        "What did the tagger learn its word statistics and tag patterns from?",
        "A tagger's accuracy holds for text like its training data. New vocabulary, informal spelling and "
        "Hindi-English mixing mean many unknown words and unfamiliar tag orders. The usual fix is labelled "
        "data from the new domain, not a bigger tag set.",
        topic="pos-tags", level=3,
        analogy="A driver who learnt only on expressways and is then sent into old-city lanes: the skill is real, but the roads are not the ones it was learnt on."),
    # ---------------------------------------------------------------- bio-scheme
    mcq("In named-entity recognition (NER), what is a named entity?",
        ["A stretch of text that names a real-world thing, such as a person, a place or a company",
         "Any noun in the sentence, whether it is a common word like `ticket` or a name like `Pune`",
         "The single most important word of the sentence, chosen by how often it occurs in the text",
         "A word that the tagger has not seen before and therefore cannot give a part of speech to"], 0,
        "In `Asha flew from Pune to Delhi on Indigo`, which words would you put in an address book or a map?",
        "Named entities are names of particular things: `Asha` (person), `Pune` and `Delhi` (places), "
        "`Indigo` (organisation). Ordinary nouns such as `ticket` are not names, and an entity can be "
        "several words long.",
        topic="bio-scheme", level=1,
        diagram="""
Asha    flew  from  Pune   to  Delhi  on  Indigo
person              place      place      company
"""),
    fill("In BIO tagging, B- marks the first token of an entity, I- a later token of the same entity, and O "
         "a token outside any entity. `Sachin Tendulkar` is one person (type PER). The tag for `Tendulkar` "
         "is ____ (type the tag exactly, like B-LOC).",
         "I-PER",
         "Is `Tendulkar` the first token of the name or a later one?",
         "`Sachin` opens the entity, so it is B-PER. `Tendulkar` continues the same entity, so it is I-PER.",
         topic="bio-scheme", level=1,
         diagram="""
Sachin   Tendulkar   played   in   Mumbai
B-PER    ?           O        O    B-LOC
"""),
    out('tags = ["B-PER", "I-PER", "O", "O", "B-LOC", "O", "B-ORG", "I-ORG"]\n'
        'entities = sum(t.startswith("B-") for t in tags)\n'
        'print(tags.count("O"), entities)',
        ["3 3", "3 5", "5 3", "3 2"], 0,
        "Every entity has exactly one B- tag, however many tokens it covers.",
        "Three tokens are O. There are three B- tags, so three entities: a two-token PER, a one-token LOC "
        "and a two-token ORG. Counting B- and I- tags together (5) counts tokens, not entities.",
        topic="bio-scheme", level=1),
    mcq("A bus route is written as `Pune Mumbai Nashik`: three separate cities in a row. With only I-LOC "
        "and O tags (no B- tags), what goes wrong?",
        ["The three cities read as one three-word place, since nothing marks where a new entity starts",
         "The three cities read as three people, since an I- tag without a B- tag has no entity type",
         "The first city is dropped, since a decoder skips any entity whose first tag is not a B- tag",
         "The three cities read as two places, since each I- tag is joined to the tag on its right"], 0,
        "Write the three tags in a row and try to recover the cities from the tags alone.",
        "Three I-LOC tags in a row look exactly like one entity of three tokens. B- says 'a new entity "
        "starts here', which is the only way to split neighbours of the same type.",
        topic="bio-scheme", level=2,
        diagram="""
Pune    Mumbai   Nashik
I-LOC   I-LOC    I-LOC      IO tags:  1 entity or 3?
B-LOC   B-LOC    B-LOC      BIO tags: clearly 3
""",
        analogy="Words written withoutspaces: the letters are all there, but you cannot tell where one "
                "word stops and the next begins."),
    fill("A BIO tag set has a B- tag and an I- tag for each entity type, plus one O tag. With the 4 types "
         "PER, LOC, ORG and DATE it has ____ labels in total (answer in digits).",
         "9",
         "List them: B-PER, I-PER, B-LOC, ... and the one tag that has no type.",
         "2 x 4 = 8 typed tags (B-PER, I-PER, B-LOC, ...) plus O gives 9. This is the size of the tagger's "
         "output layer: 2k + 1 for k entity types.",
         topic="bio-scheme", level=2),
    tf("In BIO tagging, a one-word entity such as `Delhi` is tagged I-LOC, because no second token follows "
       "it.", False,
       "Which tag opens an entity?",
       "Every entity begins with B-, whatever its length. A one-word place is B-LOC. I-LOC is only for "
       "the second and later tokens of an entity that B-LOC has opened.",
       topic="bio-scheme", level=2),
    mcq("BIOES adds two tags to BIO: E- for the last token of a multi-token entity and S- for a "
        "single-token entity. How are `Navi Mumbai` (one place) and `Pune` tagged?",
        ["`Navi` B-LOC, `Mumbai` E-LOC, and `Pune` S-LOC",
         "`Navi` B-LOC, `Mumbai` I-LOC, and `Pune` E-LOC",
         "`Navi` S-LOC, `Mumbai` E-LOC, and `Pune` B-LOC",
         "`Navi` B-LOC, `Mumbai` E-LOC, and `Pune` B-LOC"], 0,
        "E = end of a longer entity, S = single.",
        "A two-token entity is B- then E- (I- is used only for tokens strictly inside a longer one). A "
        "one-token entity is S-. The extra tags make the model commit to where each entity ends, at the "
        "price of more labels to learn.",
        topic="bio-scheme", level=3,
        diagram="""
          Navi    Mumbai   and   Pune
BIO:      B-LOC   I-LOC    O     B-LOC
BIOES:    ?       ?        O     ?
"""),
    out('tags = ["B-LOC", "I-LOC", "O", "B-PER"]\n'
        'new = []\n'
        'for i, t in enumerate(tags):\n'
        '    nxt = tags[i + 1] if i + 1 < len(tags) else "O"\n'
        '    last = not nxt.startswith("I-")      # the entity ends here\n'
        '    if t.startswith("B-"):\n'
        '        t = ("S" if last else "B") + t[1:]\n'
        '    elif t.startswith("I-") and last:\n'
        '        t = "E" + t[1:]\n'
        '    new.append(t)\n'
        'print(new)',
        ["['B-LOC', 'E-LOC', 'O', 'S-PER']", "['B-LOC', 'I-LOC', 'O', 'S-PER']",
         "['B-LOC', 'E-LOC', 'O', 'B-PER']", "['S-LOC', 'E-LOC', 'O', 'S-PER']"], 0,
        "For each tag, ask: does the next tag continue this entity?",
        "`B-LOC` is followed by `I-LOC`, so it stays B-. `I-LOC` is followed by `O`, so it is the end: "
        "E-LOC. `B-PER` is the final tag with nothing after it, so it is a single: S-PER. The conversion "
        "needs only a one-token look ahead.",
        topic="bio-scheme", level=3),
    tf("The simpler IO scheme (I- tags and O only, no B- tags) loses no information on a dataset in which "
       "two entities of the same type never stand directly next to each other.", True,
       "What exactly is the B- tag needed for?",
       "B- only matters for splitting neighbours of the same type. If that never happens, each unbroken "
       "run of one I- type is one entity, and neighbours of different types are already split by their "
       "type. IO then needs fewer labels.",
       topic="bio-scheme", level=3),
    mcq("An annotation guide wants two entities in `University of Delhi`: the whole phrase as ORG, and "
        "`Delhi` inside it as LOC. Why can plain BIO tagging not represent this?",
        ["Each token holds one tag, so `Delhi` cannot be I-ORG and B-LOC at once; nesting needs another design",
         "BIO has no tag for the word `of`, so an entity containing a small word cannot be written down at all",
         "A B- tag may be used once per sentence, so the second entity has nowhere to begin in that sentence",
         "ORG and LOC share one I- tag in BIO, so a decoder cannot tell which of the two a token belongs to"], 0,
        "Write the tag row for the three tokens. What would you put under `Delhi`?",
        "One label per token means one entity per token. Nested or overlapping entities need something "
        "more: a separate tag row per nesting level or per type, or a model that scores candidate spans "
        "directly. Flat BIO silently keeps only one of the two.",
        topic="bio-scheme", level=4,
        diagram="""
University   of      Delhi
B-ORG        I-ORG   I-ORG     <- the ORG
                     B-LOC     <- the LOC
"""),
    # ---------------------------------------------------------------- spans
    fill("B- starts an entity and I- continues it. In the tag row below, the longest entity covers ____ "
         "tokens (answer in digits).",
         "3",
         "Find each B- and count it together with the I- tags that directly follow it.",
         "The entities are B-PER I-PER (2 tokens), B-LOC (1 token) and B-ORG I-ORG I-ORG (3 tokens). An "
         "entity's length is its B- plus the unbroken run of matching I- tags after it.",
         topic="spans", level=1,
         lang="text", code="""
B-PER  I-PER  O  B-LOC  O  B-ORG  I-ORG  I-ORG
"""),
    out('words = "Infosys opened an office in Navi Mumbai".split()\n'
        'start, end = 5, 7        # a span: end is one past the last token\n'
        'print(" ".join(words[start:end]), end - start)',
        ["Navi Mumbai 2", "in Navi Mumbai 2", "Navi Mumbai 3", "Navi 2"], 0,
        "Token indices start at 0, and a slice stops just before `end`.",
        "`words[5:7]` holds tokens 5 and 6: `Navi` and `Mumbai`. Storing the end as one past the last "
        "token makes the length simply `end - start` and lets the span be used as a slice.",
        topic="spans", level=1),
    out('tags = ["B-PER", "O", "B-ORG", "I-ORG", "O", "B-LOC"]\n'
        'spans, start = [], None\n'
        'for i, t in enumerate(tags + ["O"]):\n'
        '    if start is not None and not t.startswith("I-"):\n'
        '        spans.append((start, i, tags[start][2:]))\n'
        '        start = None\n'
        '    if t.startswith("B-"):\n'
        '        start = i\n'
        'print(spans)',
        ["[(0, 1, 'PER'), (2, 4, 'ORG'), (5, 6, 'LOC')]", "[(0, 1, 'PER'), (2, 3, 'ORG'), (5, 6, 'LOC')]",
         "[(0, 1, 'PER'), (2, 4, 'ORG')]", "[(0, 0, 'PER'), (2, 3, 'ORG'), (5, 5, 'LOC')]"], 0,
        "A span closes at the first tag that is not an I-. Why is an extra \"O\" added at the end?",
        "Each B- opens a span; the first following tag that is not I- closes it, and that tag's index is "
        "the end (one past the last token). The extra `O` appended to the list closes the LOC that ends "
        "the sentence.",
        topic="spans", level=2),
    out('words = "Asha joined Tata Motors in Pune".split()\n'
        'tags = ["O"] * len(words)\n'
        'for start, end, kind in [(0, 1, "PER"), (2, 4, "ORG"), (5, 6, "LOC")]:\n'
        '    tags[start] = "B-" + kind\n'
        '    for i in range(start + 1, end):\n'
        '        tags[i] = "I-" + kind\n'
        'print(tags)',
        ["['B-PER', 'O', 'B-ORG', 'I-ORG', 'O', 'B-LOC']", "['B-PER', 'O', 'B-ORG', 'B-ORG', 'O', 'B-LOC']",
         "['I-PER', 'O', 'B-ORG', 'I-ORG', 'O', 'I-LOC']", "['B-PER', 'O', 'B-ORG', 'I-ORG', 'I-ORG', 'B-LOC']"], 0,
        "Each span writes one B- at its start, then I- up to (not including) its end.",
        "Everything starts as O. The span (2, 4) covers tokens 2 and 3: `Tata` gets B-ORG and `Motors` "
        "I-ORG. One-token spans get only a B-. This is how annotated spans become training labels.",
        topic="spans", level=2),
    mcq("B- starts an entity and I- continues one of the same type. Which tag sequence is illegal in BIO?",
        ["O, I-PER, I-PER", "B-PER, B-LOC, O", "B-PER, I-PER, O", "O, B-LOC, I-LOC"], 0,
        "An I- tag continues something. Check what stands just before each I-.",
        "`O, I-PER` continues an entity that was never opened. `B-PER, B-LOC` is fine: two one-token "
        "entities in a row. A model that chooses every tag on its own can still output the illegal "
        "sequence, so decoders must decide what to do with it.",
        topic="spans", level=2,
        analogy="A train: the engine (B-) comes first and the coaches (I-) follow it. A coach standing on the track with no engine in front is going nowhere."),
    tf("The sequence B-PER, B-PER is illegal in BIO, because a B- tag has to be followed by an I- tag or "
       "by O.", False,
       "How would you tag two different one-word names that stand side by side?",
       "A B- tag may follow anything. Two B-PER tags in a row are simply two separate one-token people. "
       "The only rule concerns I-: it must follow a B- or I- of the same type.",
       topic="spans", level=2),
    fill("A model outputs `O I-ORG I-ORG O`. A lenient decoder repairs it by treating a stray I- as the "
         "start of an entity. The first I-ORG is then read as ____ (type the tag exactly, like B-LOC).",
         "B-ORG",
         "Which tag means 'an entity of this type starts here'?",
         "The lenient repair turns the stray I-ORG into B-ORG, giving `O B-ORG I-ORG O`: one two-token "
         "organisation. A strict decoder would throw the two tokens away. Both are in use, so say which "
         "one you used.",
         topic="spans", level=2,
        diagram="""
model output:    O    I-ORG    I-ORG    O
after repair:    O    ?        I-ORG    O
"""),
    out('def illegal(tags):\n'
        '    bad, prev = 0, "O"\n'
        '    for t in tags:\n'
        '        if t.startswith("I-") and prev[2:] != t[2:]:\n'
        '            bad += 1\n'
        '        prev = t\n'
        '    return bad\n'
        '\n'
        'print(illegal(["O", "I-LOC", "B-PER", "I-ORG", "I-ORG"]))',
        ["2", "1", "3", "0"], 0,
        "`prev[2:]` is the type of the previous tag (\"\" for O). When does an I- tag not match it?",
        "`I-LOC` after `O` has nothing to continue (1). `I-ORG` after `B-PER` continues an entity of "
        "another type (2). The last `I-ORG` follows an `I-ORG`, which this check accepts. A type switch "
        "inside an entity is as illegal as an I- after O.",
        topic="spans", level=3),
    out('tags = ["B-PER", "O", "B-LOC", "I-LOC"]\n'
        'spans, start = [], None\n'
        'for i, t in enumerate(tags):\n'
        '    if start is not None and not t.startswith("I-"):\n'
        '        spans.append((start, i))\n'
        '        start = None\n'
        '    if t.startswith("B-"):\n'
        '        start = i\n'
        'print(spans)',
        ["[(0, 1)]", "[(0, 1), (2, 4)]", "[(0, 1), (2, 3)]", "[(2, 4)]"], 0,
        "A span is appended only when a later tag closes it. Which later tag closes each of these two?",
        "The PER is closed by the O at index 1. The LOC opens at index 2 and is still open when the loop "
        "ends, so it is never appended. Every "
        "entity that ends a sentence is lost, which quietly lowers recall. Close an open span after the "
        "loop, or append a final `O` before looping.",
        topic="spans", level=3,
        question="This BIO decoder has a classic bug. What does it print?"),
    mcq("Gold entities are stored as character offsets. The text `She moved to Kochi.` is split on spaces, "
        "which gives the token `Kochi.` with the full stop attached. The gold span covers only `Kochi`. "
        "What happens when the spans are turned into BIO tags, and what is the habit that catches it?",
        ["The span ends inside a token, so the entity is dropped or stretched; check that spans survive a "
         "round trip to tags and back",
         "The span is copied to the next sentence, so one entity is counted twice; check that every "
         "sentence ends with an O tag",
         "The full stop gets its own I-LOC tag, so the entity has two tokens; check that no entity is "
         "longer than one token",
         "The offsets shift by one character, so every later span is wrong; check that offsets are "
         "counted from 1 and not from 0"], 0,
        "Can a BIO tag describe half of a token?",
        "A tag covers a whole token. If an entity boundary falls inside a token, the converter must either "
        "skip the entity or tag `Kochi.` including the full stop; both corrupt the training data without "
        "an error. Tokenise so that boundaries align, then assert spans -> tags -> spans gives the "
        "original spans.",
        topic="spans", level=4),
    out('def spans(tags, lenient):\n'
        '    found, s = [], None\n'
        '    for i, t in enumerate(tags + ["O"]):\n'
        '        begin = t.startswith("B-") or (lenient and t.startswith("I-") and s is None)\n'
        '        if s is not None and (begin or not t.startswith("I-")):\n'
        '            found.append((s, i)); s = None\n'
        '        if begin:\n'
        '            s = i\n'
        '    return found\n'
        '\n'
        'pred = ["O", "I-LOC", "I-LOC", "O", "B-PER"]\n'
        'print(spans(pred, True), spans(pred, False))',
        ["[(1, 3), (4, 5)] [(4, 5)]", "[(1, 3), (4, 5)] [(1, 3), (4, 5)]", "[(4, 5)] [(4, 5)]",
         "[(1, 2), (2, 3), (4, 5)] [(4, 5)]"], 0,
        "With `lenient=True`, an I- tag that has no open entity before it is allowed to open one.",
        "The lenient decoder lets the stray `I-LOC` open a span and the second one extend it: (1, 3). The "
        "strict decoder ignores both. The same model output gives 2 entities or 1, so precision, recall "
        "and F1 depend on the decoder; compare systems using a single one.",
        topic="spans", level=4),
    # ---------------------------------------------------------------- baselines
    mcq("What does the most-frequent-tag baseline do when it tags a sentence?",
        ["It gives each word the tag that word had most often in the training data",
         "It gives each word the tag that word had most recently in the training data",
         "It gives each word the tag of the word that most often came just before it",
         "It gives each word a tag drawn at random from the tags that word has been seen with"], 0,
        "The counting is done separately for each word.",
        "For every word it counts the tags seen in training and keeps the winner: `the` -> determiner, "
        "`book` -> noun if the noun use was more common. It looks at no context, which is what makes it a "
        "baseline to beat.",
        topic="baselines", level=1,
        analogy="Phone autocorrect that always suggests the word you typed most often after those letters, "
                "whatever the rest of the message says."),
    out('from collections import Counter\n'
        'seen = ["NOUN", "VERB", "NOUN", "NOUN"]    # tags of "book" in training\n'
        'tag, count = Counter(seen).most_common(1)[0]\n'
        'print(tag, count, len(seen))',
        ["NOUN 3 4", "NOUN 4 4", "VERB 1 4", "NOUN 3 3"], 0,
        "`most_common(1)` returns the top (item, count) pair in a list.",
        "`book` was a noun 3 times out of 4, so the baseline stores NOUN for it. On text like the training "
        "data it will then be right about 3 times in 4 for this word, and wrong every time `book` is a "
        "verb.",
        topic="baselines", level=1),
    out('from collections import Counter, defaultdict\n'
        'train = [("book", "NOUN"), ("book", "NOUN"), ("book", "VERB"),\n'
        '         ("a", "DET"), ("flight", "NOUN")]\n'
        'counts = defaultdict(Counter)\n'
        'for word, tag in train:\n'
        '    counts[word][tag] += 1\n'
        'best = {w: c.most_common(1)[0][0] for w, c in counts.items()}\n'
        'print([best[w] for w in ["book", "a", "flight"]])',
        ["['NOUN', 'DET', 'NOUN']", "['VERB', 'DET', 'NOUN']", "['NOUN', 'NOUN', 'NOUN']",
         "['NOUN', 'DET', 'VERB']"], 0,
        "`best` holds one tag per word: the one with the highest count for that word.",
        "`book` was NOUN twice and VERB once, so the baseline says NOUN. The sentence being tagged is "
        "`book a flight`, where `book` is the action, a verb. The baseline cannot know: it never looks at "
        "the other words.",
        topic="baselines", level=2),
    mcq("The most-frequent-tag baseline meets `podcast`, a word that never occurred in its training data. "
        "Which fallback is the most sensible?",
        ["Give it the tag most common among rare words, often noun, since new words are open-class",
         "Give it the tag of the most frequent word in the data, the determiner tag that `the` carries",
         "Give it the same tag as the word just before it, since neighbouring words tend to share a tag",
         "Give it no tag and delete the token, since a tagger may output only tags it has counts for"], 0,
        "Which kinds of words does a language keep adding?",
        "Unknown words are mostly names, nouns, verbs or adjectives, because the closed classes "
        "(determiners, prepositions) hardly ever gain members. Rare training words tend to behave like "
        "unknown ones, so their most common tag is a sensible rule of thumb, though only a guess. The "
        "word's suffix can refine it.",
        topic="baselines", level=2),
    tf("A gazetteer (a list of known names, such as all district names of India) can label a place that "
       "never occurred in any tagged training sentence, as long as the place is on the list.", True,
       "Does a list lookup need training examples?",
       "A gazetteer is knowledge supplied from outside, so it needs no tagged examples of the name. That "
       "is its strength. Its weakness is the other side of the same coin: a name missing from the list "
       "is never found.",
       topic="baselines", level=2,
       analogy="Caller ID from your saved contacts: it names a saved number at once, and shows only digits "
               "for a number that is not saved."),
    mcq("A company gazetteer (a list of known names) contains `Apple`. A tagger that labels every listed "
        "word as ORG reads `Apple slices were served at lunch`. What happens, and why?",
        ["It wrongly tags `Apple` as ORG, because a list lookup cannot see that the context is about fruit",
         "It rightly leaves `Apple` as O, because a gazetteer matches a name only in the middle of a sentence",
         "It wrongly tags `slices` as ORG, because a gazetteer match always extends to the following word",
         "It rightly leaves `Apple` as O, because a gazetteer stores the context each name was seen with"], 0,
        "A lookup compares strings. What does it know about meaning?",
        "A gazetteer is a list of strings. The string matches, so the lookup fires, although here the word "
        "is a fruit. Lists miss new names (lower recall) and fire on look-alike words (lower precision).",
        topic="baselines", level=2,
        diagram="""
gazetteer:  { Apple, Infosys, Wipro, ... }  ->  ORG
text:       Apple  slices  were  served  at  lunch
"""),
    out('gaz = {("Navi", "Mumbai"): "LOC", ("Mumbai",): "LOC", ("Tata", "Steel"): "ORG"}\n'
        'words = "Tata Steel moved to Navi Mumbai".split()\n'
        'i, found = 0, []\n'
        'while i < len(words):\n'
        '    for n in (2, 1):                  # try the longer match first\n'
        '        if tuple(words[i:i + n]) in gaz:\n'
        '            found.append(" ".join(words[i:i + n]))\n'
        '            i += n\n'
        '            break\n'
        '    else:\n'
        '        i += 1\n'
        'print(found)',
        ["['Tata Steel', 'Navi Mumbai']", "['Tata Steel', 'Mumbai']", "['Tata Steel', 'Navi Mumbai', 'Mumbai']",
         "['Tata', 'Steel', 'Navi', 'Mumbai']"], 0,
        "At each position the two-word match is tried before the one-word match, and a match skips ahead.",
        "At `Navi` the two-word entry `Navi Mumbai` matches first, and `i` jumps past both words, so the "
        "shorter entry `Mumbai` never fires. Longest match first is the standard rule for gazetteer "
        "lookup; shortest first would return the wrong city.",
        topic="baselines", level=3),
    mcq("A team has a list of 50,000 company names. Forcing every match to ORG raised recall, but precision "
        "fell, because `Target`, `Orange` and `Shell` are also ordinary words. Which design keeps most of "
        "the gain?",
        ["Give the tagger an `is on the company list` feature for each token, so context can overrule it",
         "Remove every one-word name from the list, so that only names of several words can match",
         "Run the list after the tagger, and let a list match overwrite whatever label the tagger chose",
         "Lower-case both the text and the list, so that every spelling of a name is matched alike"], 0,
        "Should the list be a judge, or a witness?",
        "As a feature, a list match is one piece of evidence that a trained tagger weighs with the "
        "context. Hard overrides keep the false alarms; dropping one-word names loses `Infosys` and "
        "`Wipro`; lower-casing adds even more look-alike matches.",
        topic="baselines", level=4),
    # ---------------------------------------------------------------- hmm
    mcq("A hidden Markov model (HMM) tagger treats a sentence as hidden states that give off visible "
        "observations. Which is which?",
        ["The tags are the hidden states, and the words are the observations",
         "The words are the hidden states, and the tags are the observations",
         "The sentences are the hidden states, and the words are the observations",
         "The tags are the hidden states, and the tag counts are the observations"], 0,
        "What do you actually get to see when a new sentence arrives?",
        "You see the words; the tags are what you want and cannot see. The model explains the visible "
        "words as produced by an unseen chain of tags, and tagging means recovering that chain.",
        topic="hmm", level=1,
        analogy="Sitting in an office with no window: you cannot see the weather (hidden), but you can see "
                "whether colleagues walk in with wet umbrellas (observed)."),
    mcq("An HMM tagger stores P(NOUN | DET) = 0.6: after a determiner such as `the`, the next tag is a "
        "noun 60% of the time. What kind of probability is this?",
        ["A transition probability: from one tag to the next tag",
         "An emission probability: from one tag to the word it gives",
         "A start probability: for the very first tag of a sentence",
         "A posterior probability: of one tag, given the word seen"], 0,
        "Both things in P(NOUN | DET) are tags.",
        "Transition probabilities link a tag to the following tag. Emission probabilities link a tag to a "
        "word, such as P(`book` | NOUN). An HMM tagger is just these two tables plus start probabilities.",
        topic="hmm", level=1,
        diagram="""
  DET  --- 0.6 --->  NOUN
   |                  |
   v                  v
 "the"             "train"
"""),
    tf("In an HMM tagger, the emission probability P(`chai` | NOUN) answers the question: when the tag is "
       "NOUN, how often is the word `chai`?", True,
       "Read the bar as 'given'.",
       "An emission probability is conditioned on the tag: of all the noun tokens, the share that are "
       "`chai`. It is small for any single word, because a tag's probability is shared among all the "
       "words that carry it.",
       topic="hmm", level=1),
    out('from collections import Counter\n'
        'sents = [["DET", "NOUN", "VERB"], ["DET", "ADJ", "NOUN"], ["NOUN", "VERB"]]\n'
        'trans = Counter()\n'
        'for s in sents:\n'
        '    for a, b in zip(s, s[1:]):\n'
        '        trans[(a, b)] += 1\n'
        'print(trans[("DET", "NOUN")], trans[("NOUN", "VERB")], trans[("VERB", "DET")])',
        ["1 2 0", "2 2 0", "1 2 1", "2 2 1"], 0,
        "`zip(s, s[1:])` gives the neighbouring tag pairs inside one sentence only.",
        "DET is directly followed by NOUN once (in the second sentence an ADJ comes between). NOUN is "
        "followed by VERB twice. No pair crosses a sentence boundary, so (VERB, DET) is 0. These counts "
        "are the raw material of the transition table.",
        topic="hmm", level=2),
    out('from collections import Counter\n'
        'tagged = [("the", "DET"), ("book", "NOUN"), ("flight", "NOUN"),\n'
        '          ("book", "VERB"), ("ticket", "NOUN"), ("book", "NOUN")]\n'
        'tag_n = Counter(tag for _, tag in tagged)\n'
        'pair_n = Counter(tagged)\n'
        'print(round(pair_n[("book", "NOUN")] / tag_n["NOUN"], 2))',
        ["0.5", "0.67", "0.33", "0.25"], 0,
        "Emission: of all the tokens tagged NOUN, what share are the word `book`?",
        "NOUN occurs 4 times and 2 of them are `book`, so P(book | NOUN) = 2 / 4 = 0.5. Dividing by the 3 "
        "occurrences of `book` instead (0.67) would give P(NOUN | book), which is a different question.",
        topic="hmm", level=2),
    fill("In a tagged corpus, the tag DET is followed by another tag 40 times, and 30 of those times the "
         "next tag is NOUN. The transition probability P(NOUN | DET) is ____% (type only the digits "
         "that go before the % sign).",
         "75",
         "Which of the two counts belongs to the 'given' side of the bar?",
         "30 / 40 = 0.75, so 75%. A transition probability is a share of the times the previous tag "
         "occurred, so the probabilities out of DET add up to 100%.",
         topic="hmm", level=2),
    mcq("In a tagged corpus the word `book` occurs 8 times as NOUN and 2 times as VERB. The corpus has 200 "
        "NOUN tokens and 20 VERB tokens in all. Which statement about the emission probabilities of `book` "
        "is right?",
        ["P(book | VERB) = 0.10 is larger than P(book | NOUN) = 0.04",
         "P(book | NOUN) = 0.80 is larger than P(book | VERB) = 0.20",
         "P(book | NOUN) = 0.04 is larger than P(book | VERB) = 0.01",
         "P(book | VERB) = 0.20 is larger than P(book | NOUN) = 0.04"], 0,
        "The condition after the bar decides the denominator, and it is different for the two tags.",
        "P(book | NOUN) = 8 / 200 = 0.04 and P(book | VERB) = 2 / 20 = 0.10. `book` is usually a noun, yet "
        "it takes a bigger share of the few verbs than of the many nouns. The tempting 0.80 and 0.20 are "
        "P(NOUN | book) and P(VERB | book). How common each tag is enters an HMM through the start and "
        "transition probabilities.",
        topic="hmm", level=3,
        analogy="Nearly every IPL player is a cricketer, but only a tiny share of all cricketers play in the IPL. Swapping the two sides of 'given' changes the number completely.",
        diagram="""
              NOUN   VERB
 "book"          8      2
 all words     200     20
"""),
    mcq("A bigram HMM assumes that a tag depends only on the tag just before it, and a word only on its "
        "own tag. Which piece of information can it therefore NOT use directly when scoring a tag?",
        ["The tag two words back, once the tag of the word just before is known",
         "The tag of the word just before, which selects the transition probability",
         "The identity of the current word, which selects the emission probability",
         "The position at the start of a sentence, which selects the start probability"], 0,
        "'Markov' means: the present depends on the recent past only. How recent?",
        "Given the previous tag, a bigram HMM treats everything earlier as irrelevant. That keeps the "
        "tables small, but patterns that span three or more tags have to be approximated through pairs.",
        topic="hmm", level=3,
        diagram="""
 t1 --> t2 --> t3 --> t4     each tag: from the tag before
 |      |      |      |
 w1     w2     w3     w4     each word: from its own tag
"""),
    out('start = {"NOUN": 0.5, "VERB": 0.1}\n'
        'trans = {("NOUN", "VERB"): 0.6, ("VERB", "NOUN"): 0.3}\n'
        'emit = {("NOUN", "birds"): 0.2, ("VERB", "sing"): 0.1}\n'
        'p = start["NOUN"] * emit[("NOUN", "birds")]\n'
        'p *= trans[("NOUN", "VERB")] * emit[("VERB", "sing")]\n'
        'print(round(p, 4))',
        ["0.006", "0.06", "0.01", "1.4"], 0,
        "Four factors are multiplied: one start, one transition and two emissions.",
        "P(tags NOUN VERB and words `birds sing`) = 0.5 x 0.2 x 0.6 x 0.1 = 0.006. An HMM scores a tagged "
        "sentence as start x emission, then transition x emission for each further word. The numbers get "
        "small quickly, which is normal.",
        topic="hmm", level=3,
        diagram="""
start --0.5--> NOUN --0.6--> VERB
                |             |
               0.2           0.1
                v             v
             "birds"        "sing"
"""),
    tf("In a bigram HMM tagger, the number of transition probabilities to estimate grows with the length "
       "of the longest training sentence.", False,
       "What are the rows and columns of the transition table?",
       "The transition table has one entry per (previous tag, tag) pair: K x K for K tags, plus K start "
       "probabilities. The same table is reused at every position, so sentence length does not matter.",
       topic="hmm", level=3),
    mcq("A team upgrades a bigram HMM tagger with 40 tags to a trigram one, in which each tag depends on "
        "the two tags before it. What is the main price of the extra context?",
        ["The transition table grows from 1,600 to 64,000 entries, so many counts are tiny or zero and "
         "need smoothing",
         "The emission table grows from 40 to 1,600 rows, since every word needs a count for each pair "
         "of tags",
         "The tagger can no longer be decoded with Viterbi, so it has to choose each tag greedily, "
         "left to right",
         "The tagger needs sentences of at least three words, so shorter sentences must be left out "
         "of training"], 0,
        "How many (tag, tag, tag) combinations are there, and how many did the corpus show?",
        "40 x 40 = 1,600 pairs become 40 x 40 x 40 = 64,000 triples, most of them rare or unseen, so the "
        "estimates need smoothing or back-off to pairs. Emissions are unchanged, and Viterbi still works "
        "(over pairs of tags, so it is slower).",
        topic="hmm", level=4),
    # ---------------------------------------------------------------- viterbi
    mcq("An HMM tagger can give a probability to any tag sequence for a sentence. What does Viterbi "
        "decoding return?",
        ["The one tag sequence with the highest probability for the whole sentence",
         "The most probable tag for each word, each chosen without the other words",
         "The total probability of the sentence, summed over all its tag sequences",
         "The first tag sequence it finds whose probability is greater than zero"], 0,
        "It optimises the sentence as a whole.",
        "Viterbi finds the single best path through the tags: the sequence whose product of transitions "
        "and emissions is largest. It does so without listing every sequence.",
        topic="viterbi", level=1,
        analogy="A maps app choosing the fastest whole route from Pune to Goa, not the fastest-looking "
                "road at each junction."),
    tf("Greedy decoding fixes the best-looking tag for the first word, then the best tag for the second "
       "word given that choice, and so on, and it never goes back to change an earlier tag.", True,
       "'Greedy' means taking what looks best right now.",
       "That is the definition of greedy decoding. It is fast and simple, but an early choice that "
       "looked best can force a poor transition later, and greedy has no way to undo it.",
       topic="viterbi", level=1),
    fill("A Viterbi table has one row per tag and one column per word. For 3 tags and a 4-word sentence it "
         "has ____ cells (answer in digits).",
         "12",
         "Picture a grid and count its boxes.",
         "3 rows x 4 columns = 12 cells. Each cell is filled once, which is why Viterbi is cheap: the "
         "table grows with the sentence length, not with the number of possible tag sequences (3 x 3 x 3 "
         "x 3 = 81 here).",
         topic="viterbi", level=1,
         diagram="""
         flights   to   Goa   resume
  NOUN  [   .   ][  . ][  . ][   .  ]
  VERB  [   .   ][  . ][  . ][   .  ]
  ADP   [   .   ][  . ][  . ][   .  ]
"""),
    mcq("In a Viterbi table, what number is stored in the cell for tag NOUN at the third word?",
        ["The probability of the best tag path that ends with NOUN at the third word",
         "The probability that the third word is a NOUN, added up over every tag path",
         "The emission probability of the third word from NOUN, with no history in it",
         "The probability of the best path for the full sentence, copied to each cell"], 0,
        "A cell summarises the paths that reach it. Which one of them does it keep?",
        "Each cell keeps the best way of arriving there: the highest value of (previous cell x transition) "
        "over all previous tags, times the emission of the current word. Summing instead of taking the "
        "maximum is a different algorithm with a different purpose.",
        topic="viterbi", level=2,
        diagram="""
            word 1    word 2    word 3
   NOUN     0.20      0.02     [ ?  ]  <- best path ending
   VERB     0.05      0.09      ...       in NOUN here
"""),
    out('start = {"N": 0.6, "V": 0.4}\n'
        'emit_fish = {"N": 0.3, "V": 0.6}        # P("fish" | tag)\n'
        'col = {t: round(start[t] * emit_fish[t], 2) for t in ("N", "V")}\n'
        'print(col["N"], col["V"], max(col, key=col.get))',
        ["0.18 0.24 V", "0.18 0.24 N", "0.9 1.0 V", "0.3 0.6 V"], 0,
        "The first column has no previous tag: it is start probability times emission.",
        "N: 0.6 x 0.3 = 0.18. V: 0.4 x 0.6 = 0.24. N is the more likely first tag in general, yet for the "
        "word `fish` the V cell is larger, because the emission also counts. This is how the first column "
        "of every Viterbi table is filled.",
        topic="viterbi", level=2),
    tf("Given the same probability tables, greedy decoding and Viterbi decoding are guaranteed to return "
       "the same tag sequence.", False,
       "Can the best first step lead into a dead end?",
       "They often agree, but not by guarantee. Greedy commits to the best tag so far; Viterbi keeps the "
       "best path into every tag and decides at the end, so it can prefer a path whose first step looked "
       "worse.",
       topic="viterbi", level=2,
       analogy="Taking the first train that leaves, only to miss the connection: the later direct train "
               "would have arrived earlier."),
    out('start = {"N": 0.5, "V": 0.5}\n'
        'trans = {"N": {"N": 0.1, "V": 0.9}, "V": {"N": 0.9, "V": 0.1}}\n'
        'emit = {"N": {"fish": 0.4, "swim": 0.1}, "V": {"fish": 0.5, "swim": 0.5}}\n'
        'v1 = {t: start[t] * emit[t]["fish"] for t in "NV"}\n'
        'first_greedy = max(v1, key=v1.get)\n'
        'paths = {a + b: v1[a] * trans[a][b] * emit[b]["swim"]\n'
        '         for a in "NV" for b in "NV"}\n'
        'best = max(paths, key=paths.get)\n'
        'print(first_greedy, best, round(paths[best], 4))',
        ["V NV 0.09", "V VN 0.0225", "N NV 0.09", "V VV 0.0125"], 0,
        "Score all four two-tag paths for `fish swim`, then compare with the tag greedy would fix first.",
        "For `fish` alone V wins (0.25 against 0.2), so greedy starts with V and can then reach at most "
        "0.25 x 0.9 x 0.1 = 0.0225 (path VN). The path NV scores 0.2 x 0.9 x 0.5 = 0.09, four times as "
        "much. The best path starts with the tag that looked worse.",
        topic="viterbi", level=3),
    out('prev = {"N": 0.12, "V": 0.2}        # best-path values at word 1\n'
        'trans = {"N": {"N": 0.3, "V": 0.7}, "V": {"N": 0.6, "V": 0.4}}\n'
        'emit2 = {"N": 0.5, "V": 0.1}        # P(word 2 | tag)\n'
        'for t in "NV":\n'
        '    cands = {p: prev[p] * trans[p][t] * emit2[t] for p in "NV"}\n'
        '    back = max(cands, key=cands.get)\n'
        '    print(t, back, round(cands[back], 4))',
        ["N V 0.06\nV N 0.0084", "N V 0.06\nV V 0.008", "N N 0.018\nV N 0.0084", "N V 0.12\nV N 0.084"], 0,
        "For each current tag, try both previous tags and keep the larger product and where it came from.",
        "Cell N: from N 0.12 x 0.3 x 0.5 = 0.018, from V 0.2 x 0.6 x 0.5 = 0.06, so it keeps 0.06 with "
        "backpointer V. Cell V: from N 0.0084, from V 0.008, so backpointer N. The larger previous cell "
        "(V) does not win automatically: the transition matters too.",
        topic="viterbi", level=3,
        diagram="""
          word 1        word 2
   N      0.12   --->   max(from N, from V) x 0.5
   V      0.20   --->   max(from N, from V) x 0.1
"""),
    mcq("With K tags and n words there are K^n tag sequences, yet Viterbi needs only about n x K x K "
        "steps. What makes this shortcut valid?",
        ["A tag depends only on the previous tag, so each cell needs just the best path into each earlier tag",
         "Most tag sequences have probability zero, so only a handful of them ever need to be scored at all",
         "The best tag for each word is fixed before moving on, so earlier words are never looked at again",
         "Probabilities are rounded at every step, so sequences with nearly equal scores merge into one"], 0,
        "If two paths arrive at the same tag at the same word, can the worse one ever win later?",
        "From a given tag onwards, the future score does not depend on how you got there. So of all the "
        "paths that reach a cell only the best can be part of the final answer, and the rest are dropped "
        "safely. That is dynamic programming; it is exact, not an approximation.",
        topic="viterbi", level=3,
        analogy="If the fastest road trip from Delhi to Chennai passes through Nagpur, it uses the fastest way from Delhi to Nagpur. Slower ways of reaching Nagpur can be forgotten."),
    fill("After the first column, each Viterbi cell compares one candidate for every previous tag. With 5 "
         "tags, filling one whole column therefore looks at ____ (previous tag, current tag) pairs (answer "
         "in digits).",
         "25",
         "How many cells does the column have, and how many candidates does each cell try?",
         "5 current tags x 5 previous tags = 25 pairs per column. For n words that is about n x K x K "
         "work: doubling the tag set makes decoding four times slower, doubling the sentence only twice.",
         topic="viterbi", level=3),
    mcq("A Viterbi tagger fills its table correctly, then builds its answer by taking the highest cell of "
        "each column. Now and then the output contains a tag pair whose transition probability is 0. "
        "What is wrong?",
        ["Column maxima need not lie on one path; start at the best final cell and follow the backpointers",
         "Zero transitions have to be smoothed first; replace each zero by a small value and fill it again",
         "The table should hold sums over paths, not maxima; switch every max to a sum and read it again",
         "The columns were filled left to right; fill them right to left so the last word is fixed first"], 0,
        "Each cell is the end of some best path. Do the top cells of two neighbouring columns belong to "
        "the same path?",
        "The top cell in column 2 may have been reached from a tag that is not the top cell of column 1. "
        "Only the backpointers record which cells connect. Read the best cell of the last column, then "
        "walk the backpointers to the first word.",
        topic="viterbi", level=4,
        diagram="""
          w1       w2       w3
   A    [0.30]    0.02    [0.05]
   B     0.10    [0.08]    0.01

   [ ] = highest cell of its column
"""),
    out('import numpy as np\n'
        'pi, A = np.array([0.6, 0.4]), np.array([[0.7, 0.3], [0.4, 0.6]])  # start; A[prev, cur]\n'
        'B = np.array([[0.1, 0.4, 0.5], [0.6, 0.3, 0.1]])   # B[tag, word]\n'
        'v = pi * B[:, 0]; back = []; tops = [int(v.argmax())]\n'
        'for w in (1, 2):\n'
        '    s = v[:, None] * A                             # s[prev, cur]\n'
        '    back.append(s.argmax(axis=0)); v = s.max(axis=0) * B[:, w]\n'
        '    tops.append(int(v.argmax()))\n'
        'path = [int(v.argmax())]\n'
        'for bp in reversed(back):\n'
        '    path.append(int(bp[path[-1]]))\n'
        'print(tops, path[::-1])',
        ["[1, 1, 0] [1, 0, 0]", "[1, 1, 0] [1, 1, 0]", "[1, 0, 0] [1, 0, 0]", "[1, 0, 0] [1, 1, 0]"], 0,
        "`tops` is the best cell of each column; `path` follows backpointers from the best last cell. "
        "Work out the three columns.",
        "Columns: [0.06, 0.24], then [0.0384, 0.0432], then [0.01344, 0.002592], so the top cells are tags "
        "1, 1, 0. But the best last cell (tag 0) was reached from tag 0 at word 2, which was reached from "
        "tag 1 at word 1: path 1, 0, 0. The column tops do not form the best path.",
        topic="viterbi", level=4),
    # ---------------------------------------------------------------- crf
    mcq("A feature-based tagger describes each token with features before it chooses a tag. Which of "
        "these is a typical feature for the token `Jaipur` in `She lives in Jaipur`?",
        ["The word starts with a capital letter and the previous word is `in`",
         "The word's correct tag in this sentence, copied from the answer key",
         "The number of sentences in the whole corpus the word was drawn from",
         "The probability that the tagger will make a mistake on this word"], 0,
        "A feature must be something you can read off the sentence before knowing the answer.",
        "Features are simple observable facts about a token and its neighbours: its spelling, its "
        "capitalisation, its suffix, the words around it. The tagger learns how strongly each fact points "
        "to each tag.",
        topic="crf", level=1,
        analogy="A doctor's checklist: fever yes/no, cough yes/no. Each item is easy to observe, and the "
                "diagnosis comes from weighing them together."),
    out('word = "Bengaluru"\n'
        'print(word[0].isupper(), word[-3:], word.isdigit())',
        ["True uru False", "True luru False", "True Ben False", "False uru False"], 0,
        "`word[-3:]` is the last three characters.",
        "The first letter is a capital (True), the last three letters are `uru`, and the word is not a "
        "number (False). Capitalisation and suffixes like these let a tagger make a good guess at a word "
        "it has never seen.",
        topic="crf", level=1),
    mcq("An HMM models how tags produce words, P(words, tags). A conditional random field (CRF) models "
        "P(tags | words) directly. What does this let a CRF do easily?",
        ["Use many overlapping clues about the words, with no need to model how those clues arise",
         "Train with no tagged sentences, since it learns the tags from raw text and nothing else",
         "Skip decoding altogether, since the tag of each word is fixed as soon as it is read in",
         "Generate new sentences word by word, since it holds a full model of how text is written"], 0,
        "The words are given; the CRF never has to explain them.",
        "Because the sentence is taken as given, any facts about it can be features, even ones that "
        "overlap, such as `is capitalised` and `is the first word`. An HMM would have to model how such "
        "facts are generated together, which is awkward. Both still need tagged data and decoding.",
        topic="crf", level=2),
    out('def feats(words, i):\n'
        '    w = words[i]\n'
        '    nxt = words[i + 1] if i + 1 < len(words) else "</s>"\n'
        '    return [w.lower(), w[0].isupper(), w[-2:], nxt]\n'
        '\n'
        'print(feats("Meena works at Wipro Ltd".split(), 3))',
        ["['wipro', True, 'ro', 'Ltd']", "['wipro', True, 'ro', 'at']", "['at', False, 'at', 'Wipro']",
         "['wipro', True, 'pro', 'Ltd']"], 0,
        "Token 3 is the fourth word. `nxt` is the word after it.",
        "The token is `Wipro`: lower-cased `wipro`, capitalised, suffix `ro`, and followed by `Ltd`. The "
        "next word is a strong clue that this token belongs to a company name, and a feature-based tagger "
        "is free to look at it.",
        topic="crf", level=2),
    mcq("A logistic-regression classifier applied to each token and a linear-chain CRF are given the "
        "same features. What does the CRF add?",
        ["Scores for neighbouring label pairs, with the whole tag sequence scored and decoded together",
         "Features of the neighbouring words, which a per-token classifier is unable to take as input",
         "A probability for each label, which a per-token classifier cannot produce from its scores",
         "Hidden layers between the features and the labels, which make the decision non-linear"], 0,
        "Both can look at neighbouring words. Only one looks at neighbouring labels.",
        "A per-token classifier can use any features of the sentence, but it picks each label alone, so "
        "it can output I-LOC after O. The CRF adds a weight for each label-to-label step and chooses the "
        "best sequence as a whole. Both are linear in their features.",
        topic="crf", level=3,
        analogy="Picking a cricket eleven: choosing the best player for each slot separately can leave the team without a wicket-keeper; choosing the eleven as a whole cannot.",
        diagram="""
per-token classifier        linear-chain CRF
 x1    x2    x3              x1    x2    x3
 |     |     |               |     |     |
 y1    y2    y3              y1 -- y2 -- y3
"""),
    out('from sklearn.feature_extraction import DictVectorizer\n'
        'X = [{"cap": True, "suf": "ai"}, {"cap": False, "suf": "ed"}]\n'
        'vec = DictVectorizer(sparse=False)\n'
        'M = vec.fit_transform(X)\n'
        'print(M.shape, vec.get_feature_names_out().tolist())',
        ["(2, 3) ['cap', 'suf=ai', 'suf=ed']", "(2, 2) ['cap', 'suf']",
         "(2, 4) ['cap=False', 'cap=True', 'suf=ai', 'suf=ed']", "(2, 3) ['cap', 'ai', 'ed']"], 0,
        "A string-valued feature becomes one 0/1 column per distinct value; a True/False feature stays "
        "one column.",
        "`cap` is kept as a single numeric column (1.0 or 0.0). `suf` has two different string values, so "
        "it becomes two columns, `suf=ai` and `suf=ed`. This is how token features written as "
        "dictionaries become the numeric matrix a linear tagger trains on.",
        topic="crf", level=3),
    out('labels = ["O", "B-LOC", "I-LOC", "B-PER", "I-PER"]\n'
        '\n'
        'def allowed(a, b):          # may label b directly follow label a?\n'
        '    return not b.startswith("I-") or a[2:] == b[2:]\n'
        '\n'
        'print(sum(allowed(a, b) for a in labels for b in labels))',
        ["19", "25", "23", "21"], 0,
        "There are 25 ordered pairs. An I- label may follow only a B- or I- of its own type.",
        "I-LOC may follow B-LOC or I-LOC but not O, B-PER or I-PER: 3 forbidden pairs. The same holds for "
        "I-PER: 3 more. 25 - 6 = 19. A CRF can learn very low scores for the 6 pairs, or a decoder can "
        "ban them outright, so the output is always valid BIO.",
        topic="crf", level=3),
    tf("Because a CRF is discriminative, it cannot take the label of the previous token into account when "
       "it scores a label.", False,
       "What does the 'chain' in 'linear-chain CRF' connect?",
       "Discriminative only means it models the tags given the words. A linear-chain CRF has a learned "
       "score for every pair of neighbouring labels, which is exactly how it keeps tag sequences "
       "consistent.",
       topic="crf", level=3),
    mcq("A maximum-entropy Markov model (MEMM) turns scores into probabilities at every step: for each "
        "previous label, the next-label probabilities sum to 1. A CRF normalises once, over whole "
        "sequences. Which weakness of the MEMM does that remove?",
        ["A label with few possible successors hands them all its probability, however badly the next word fits",
         "A label with many possible successors can never be reached, however well the previous words fit it",
         "A sentence longer than the training sentences gets probability zero, whatever its words are",
         "A feature that is true for two labels is counted twice, so that each of its weights comes out twice as big"], 0,
        "If a label has only one possible successor, how much can the next word change that step's "
        "probability?",
        "This is the label bias problem of discriminative models normalised at each step, such as MEMMs. A "
        "label with a single successor must give it probability 1, so the word there is ignored and paths "
        "through such labels tend to be favoured. Normalising over whole sequences lets every step's "
        "evidence count. (An HMM differs: its emission probabilities still penalise a word that fits badly.)",
        topic="crf", level=4),
    mcq("A feature-based NER tagger scores well on edited news. On chat queries such as `cheap flights "
        "from kochi to dubai` it finds almost no places. What is the most likely cause, and a sound fix?",
        ["It leans on the capital-letter feature, absent here; train on lower-cased copies of the data too",
         "It leans on the word-identity feature, absent here; remove the city names from the training data",
         "It was trained on sentences that were too long; cut the training sentences to the size of a query",
         "It was trained with BIO tags, which need capitals; switch the tags to BIOES and train it again"], 0,
        "Which clue is present in every news sentence about a city and missing from this query?",
        "In edited text nearly every name is capitalised, so that feature gets a large weight and the "
        "tagger learns to rely on it. Lower-case input removes the clue. Training on text that looks like "
        "the real input (or on lower-cased copies) forces it to use context such as `from ... to ...`.",
        topic="crf", level=4,
        diagram="""
news:    Flights from Kochi to Dubai resumed .
query:   cheap flights from kochi to dubai
"""),
    # ---------------------------------------------------------------- neural-taggers
    mcq("A neural tagger first turns each token into a vector that depends on the whole sentence. Why does "
        "that help with a word like `book`?",
        ["`book` gets a different vector in `book a cab` and in `read a book`, so it can get different tags",
         "`book` gets one fixed vector for all sentences, so its tag is the same everywhere and never wrong",
         "`book` is replaced by its dictionary definition, so the tagger reads the meaning and not the word",
         "`book` is split into single letters, so the tagger can look its spelling up in a table of tags"], 0,
        "What would the tagger need in order to tell the two uses apart?",
        "A context-aware encoder (a BiLSTM or a transformer) mixes information from the neighbours into "
        "each token's vector. The same spelling therefore arrives at the classifier as two different "
        "inputs, and the classifier can answer verb for one and noun for the other.",
        topic="neural-taggers", level=1),
    out('import numpy as np\n'
        'labels = ["O", "B-LOC", "I-LOC"]\n'
        'scores = np.array([[2.0, 0.1, 0.3],     # one row per token,\n'
        '                   [0.2, 3.1, 0.5],     # one column per label\n'
        '                   [0.1, 0.4, 2.2]])\n'
        'print([labels[i] for i in scores.argmax(axis=1)])',
        ["['O', 'B-LOC', 'I-LOC']", "['B-LOC', 'I-LOC', 'O']", "['O', 'O', 'O']",
         "['I-LOC', 'B-LOC', 'O']"], 0,
        "`argmax(axis=1)` gives, for each row, the column with the largest score.",
        "Row 1 peaks in column 0 (O), row 2 in column 1 (B-LOC), row 3 in column 2 (I-LOC). A neural "
        "tagger outputs such a table, one row per token, and the simplest decoder just takes the top "
        "label of each row.",
        topic="neural-taggers", level=1),
    mcq("A tokenizer splits `Thiruvananthapuram` into four sub-word pieces, but the data has one label for "
        "the word: B-LOC. What is the usual way to line labels up with pieces for training?",
        ["Give B-LOC to the first piece and mark the other three so that the loss ignores them",
         "Give B-LOC to the first piece and label the other three O, as they start no entity",
         "Delete the three extra pieces from the input so that one piece is left for the word",
         "Ask the annotators to label the pieces one by one, so that each piece has a gold label"], 0,
        "The word has one label. How many positions should be graded on it?",
        "The first piece stands for the word and carries its label; the remaining pieces get an ignore "
        "value (-100 in PyTorch) and add nothing to the loss. Labelling them O would teach the model that "
        "the inside of a place name is 'not an entity'.",
        topic="neural-taggers", level=2,
        analogy="A group project gets one grade, entered against the first name on the list; the other names are not graded a second time.",
        diagram="""
word:     Thiruvananthapuram                 label: B-LOC
pieces:   Thi     ##ruv    ##anant   ##hapuram
labels:   B-LOC   ignore   ignore    ignore
(the exact split depends on the tokenizer)
"""),
    out('# pieces: [CLS] Asha Ko ##zhi ##kode today [SEP]\n'
        'word_ids = [None, 0, 1, 1, 1, 2, None]    # which word each piece came from\n'
        'labels = [1, 3, 0]                        # one label id per word\n'
        'aligned, prev = [], None\n'
        'for w in word_ids:\n'
        '    aligned.append(-100 if w is None or w == prev else labels[w])\n'
        '    prev = w\n'
        'print(aligned)',
        ["[-100, 1, 3, -100, -100, 0, -100]", "[-100, 1, 3, 3, 3, 0, -100]", "[1, 3, -100, -100, 0]",
         "[-100, 1, 3, -100, -100, -100, -100]"], 0,
        "A position keeps a real label only if it is the first piece of a word.",
        "Special tokens (`None`) get -100. `Asha` is one piece: label 1. `Kozhikode` is three pieces of "
        "word 1: the first keeps label 3, and the next two repeat the same word id, so they get -100. "
        "`today` keeps 0. Seven positions, three real labels.",
        topic="neural-taggers", level=2),
    fill("A 5-word sentence becomes 9 sub-word pieces, plus the special tokens [CLS] and [SEP]: 11 "
         "positions in all. With first-piece labelling, ____ positions contribute to the training loss "
         "(answer in digits).",
         "5",
         "How many first pieces are there?",
         "Each word has exactly one first piece, so 5 positions carry a label. The other 4 pieces and "
         "the 2 special tokens are ignored by the loss.",
         topic="neural-taggers", level=2),
    tf("A transformer tagger that takes the highest-scoring label at each token separately can output "
       "I-LOC straight after O.", True,
       "What does a per-token choice know about the label chosen for the previous token?",
       "Each position is decided alone, so nothing forbids an invalid pair. Good encoders rarely do it, "
       "but it happens. The remedies are a CRF layer, a decoder that bans illegal steps, or a repair "
       "rule when reading the spans.",
       topic="neural-taggers", level=2),
    out('word_ids = [None, 0, 0, 1, 2, 2, 2, None]\n'
        'pred = ["O", "B-PER", "O", "O", "B-LOC", "I-LOC", "O", "O"]   # one per piece\n'
        'word_pred, seen = [], set()\n'
        'for w, p in zip(word_ids, pred):\n'
        '    if w is not None and w not in seen:\n'
        '        word_pred.append(p)\n'
        '        seen.add(w)\n'
        'print(word_pred)',
        ["['B-PER', 'O', 'B-LOC']", "['B-PER', 'O', 'O', 'B-LOC', 'I-LOC', 'O']",
         "['O', 'B-PER', 'O']", "['B-PER', 'O', 'B-LOC', 'I-LOC']"], 0,
        "Only the first piece of each word is read; the rest are skipped.",
        "Word 0 starts at piece 1 (B-PER), word 1 at piece 3 (O), word 2 at piece 4 (B-LOC). Predictions "
        "at later pieces of a word, and at the special tokens, are never used: the model was not trained "
        "on them, so they can be anything.",
        topic="neural-taggers", level=3),
    mcq("In a BiLSTM-CRF tagger, the BiLSTM gives every token a score for each label. What does the CRF "
        "layer on top contribute?",
        ["A learned score for each label-to-label step, and Viterbi decoding of the best whole sequence",
         "A second reading of the sentence from right to left, so that later words inform earlier ones",
         "A larger vocabulary of sub-word pieces, so that rare words no longer map to an unknown token",
         "A probability threshold for each label, so that low-scoring tokens are set to O after decoding"], 0,
        "The encoder already looks at the words in both directions. What does it not look at?",
        "The encoder's per-token scores play the role of emissions. The CRF layer adds a transition score "
        "for every label pair and trains both together, so that the best sequence found by Viterbi "
        "matches the gold tags and steps such as O -> I-LOC are scored down.",
        topic="neural-taggers", level=3,
        diagram="""
words -> BiLSTM -> one score per label, per token
                          |
                      CRF layer: adds ?
                          |
                      tag sequence
"""),
    out('import numpy as np\n'
        'from itertools import product\n'
        'labels = ["O", "B-LOC", "I-LOC"]\n'
        'emis = np.array([[1.0, 0.8, 0.0], [0.2, 0.0, 1.0]])   # 2 tokens x 3 labels\n'
        'trans = np.zeros((3, 3)); trans[0, 2] = -5.0          # O -> I-LOC is penalised\n'
        'def score(seq):\n'
        '    return emis[0, seq[0]] + trans[seq[0], seq[1]] + emis[1, seq[1]]\n'
        'best = max(product(range(3), repeat=2), key=score)\n'
        'print([labels[i] for i in emis.argmax(axis=1)], [labels[i] for i in best])',
        ["['O', 'I-LOC'] ['B-LOC', 'I-LOC']", "['O', 'I-LOC'] ['O', 'I-LOC']", "['O', 'I-LOC'] ['O', 'O']",
         "['B-LOC', 'I-LOC'] ['B-LOC', 'I-LOC']"], 0,
        "First list: the top label per token. Second: the pair with the best total once the transition "
        "score is added.",
        "Per token, O (1.0) and I-LOC (1.0) win, which is invalid BIO. With the transition score, O then "
        "I-LOC totals 1.0 - 5.0 + 1.0 = -3.0, while B-LOC then I-LOC totals 0.8 + 0 + 1.0 = 1.8, the "
        "best of all nine pairs. The transition score repaired the first label.",
        topic="neural-taggers", level=3),
    mcq("A team scores a transformer NER model on sub-word pieces: every piece carries its word's entity "
        "label and is compared with the prediction at that piece. Why is this number not comparable with "
        "the entity F1 that other systems report?",
        ["Names split into many pieces count many times, and the split depends on the tokenizer; score "
         "word-level spans",
         "Pieces carry no label in the gold data, so every piece of a name counts as an error; score "
         "single characters",
         "Special tokens such as [CLS] are counted as entities, so the recall comes out too low; score "
         "those as well",
         "Piece-level scores are lower than word-level scores by a fixed amount; add that amount to "
         "the piece-level F1"], 0,
        "Would two models with different tokenizers be graded on the same set of items?",
        "A long rare name becomes five items and a short common one a single item, so the weighting is "
        "set by the tokenizer, and another model with another tokenizer is graded on different items. "
        "Map predictions back to words, decode spans, and report exact-match entity F1.",
        topic="neural-taggers", level=4),
    # ---------------------------------------------------------------- evaluation
    out('gold = ["O", "B-LOC", "O", "O", "B-PER"]\n'
        'pred = ["O", "B-LOC", "O", "O", "O"]\n'
        'right = sum(g == p for g, p in zip(gold, pred))\n'
        'print(right, right / len(gold))',
        ["4 0.8", "5 1.0", "4 0.2", "1 0.8"], 0,
        "Compare the two lists position by position.",
        "Four of the five positions match, so token accuracy is 4 / 5 = 0.8. Notice what the number "
        "hides: the tagger found one of the two entities, and three of its four correct answers are the "
        "easy O tokens.",
        topic="evaluation", level=1),
    mcq("NER is usually scored on whole entities with exact match. The gold (human-annotated) entity is "
        "`Navi Mumbai` with type LOC. Which prediction counts as correct?",
        ["`Navi Mumbai` as LOC: same first token, same last token, same type",
         "`Mumbai` as LOC: the type is right and the main word is included",
         "`Navi Mumbai` as ORG: both tokens of the entity have been found",
         "`in Navi Mumbai` as LOC: every token of the gold entity is covered"], 0,
        "Exact means exact on three things.",
        "An entity is right only if its start, its end and its type all equal the gold entity's. Too "
        "short, too long or wrongly typed predictions all count as wrong, because a downstream system "
        "would receive the wrong name or the wrong kind of thing.",
        topic="evaluation", level=1,
        analogy="A courier address: the right city with the wrong house number still does not deliver "
                "the parcel."),
    tf("Each token that is correctly tagged O raises a tagger's entity-level precision and recall.", False,
       "Which counts go into entity-level precision and recall?",
       "Entity-level scores count entities only: predicted ones, gold ones and the exact matches between "
       "them. Correct O tokens appear nowhere in those counts, which is why the scores are not inflated "
       "by the easy majority of tokens.",
       topic="evaluation", level=2),
    out('gold = [(0, 2, "PER"), (4, 5, "LOC"), (7, 9, "ORG")]\n'
        'pred = [(0, 2, "PER"), (4, 5, "ORG"), (7, 8, "ORG"), (10, 11, "LOC")]\n'
        'tp = sum(span in gold for span in pred)\n'
        'fp, fn = len(pred) - tp, len(gold) - tp\n'
        'f1 = 2 * tp / (2 * tp + fp + fn)\n'
        'print(tp, fp, fn, round(tp / (tp + fp), 2), round(tp / (tp + fn), 2), round(f1, 2))',
        ["1 3 2 0.25 0.33 0.29", "2 2 1 0.5 0.67 0.57", "3 1 0 0.75 1.0 0.86", "1 3 2 0.33 0.25 0.29"], 0,
        "A predicted span is a hit only if the identical (start, end, type) is in the gold list.",
        "Only the PER matches exactly. The second prediction has the wrong type, the third the wrong end, "
        "and the fourth has no gold partner: 3 false positives. Two gold entities were not matched: 2 "
        "false negatives. Precision 1/4, recall 1/3, F1 = 2 / 7 = 0.29.",
        topic="evaluation", level=2),
    out('gold = ["O"] * 95 + ["B-LOC", "I-LOC", "B-PER", "B-ORG", "I-ORG"]\n'
        'pred = ["O"] * 100                 # a "tagger" that never finds anything\n'
        'accuracy = sum(g == p for g, p in zip(gold, pred)) / len(gold)\n'
        'gold_entities = sum(t.startswith("B-") for t in gold)\n'
        'found = sum(t.startswith("B-") for t in pred)\n'
        'print(accuracy, gold_entities, found)',
        ["0.95 3 0", "0.95 5 0", "0.0 3 0", "0.95 3 3"], 0,
        "How many of the 100 positions agree, and how many entities does each list contain?",
        "95 of 100 tokens are O in both lists, so token accuracy is 0.95. Yet the text has 3 entities and "
        "this output finds none: recall 0. When most tokens are O, token accuracy mostly measures how "
        "common O is.",
        topic="evaluation", level=2),
    fill("A text has 8 gold entities. A tagger predicts 10 entities, and 6 of them match a gold entity "
         "exactly. Its entity-level precision is ____% (type only the digits that go before the % sign).",
         "60",
         "Precision asks: of what the tagger predicted, how much was right?",
         "Precision = correct predictions / all predictions = 6 / 10 = 60%. Dividing by the 8 gold "
         "entities instead gives recall, 75%.",
         topic="evaluation", level=2),
    mcq("The gold entity is `Anil Kumar Gupta` (PER). A tagger predicts only `Anil Kumar` (PER). Under exact "
        "match, how is this one slip counted?",
        ["As one false positive (`Anil Kumar`) and one false negative (`Anil Kumar Gupta`)",
         "As one true positive, because the whole predicted span lies inside the gold span",
         "As two thirds of a true positive, because two of the three gold tokens were found",
         "As one false negative only, because a span that is too short is not a prediction"], 0,
        "Is the predicted span in the gold set? Is the gold span in the predicted set?",
        "`Anil Kumar` is a predicted entity with no identical gold entity: a false positive. `Anil Kumar "
        "Gupta` is a gold entity with no identical prediction: a false negative. A boundary error therefore "
        "lowers precision and recall together; predicting nothing would have cost only recall.",
        topic="evaluation", level=3,
        diagram="""
            Anil    Kumar   Gupta   resigned
gold:       B-PER   I-PER   I-PER   O
predicted:  B-PER   I-PER   O       O
"""),
    out('print(round(0.97 ** 20, 2))',
        ["0.54", "0.97", "0.4", "0.03"], 0,
        "All 20 tokens must be right at once, so the chances multiply.",
        "0.97 multiplied by itself 20 times is about 0.54: only a little over half of the sentences are "
        "tagged without any error. A per-token score that sounds nearly perfect is much weaker per "
        "sentence, and any step that needs the whole sentence right feels that.",
        topic="evaluation", level=3,
        question="A POS tagger gets each token right with probability 0.97; assume its errors are "
                 "independent. This prints the chance that a 20-token sentence is tagged with no error "
                 "at all. What does it print?"),
    out('def spans(tags):\n'
        '    found, s = set(), None\n'
        '    for i, t in enumerate(tags + ["O"]):\n'
        '        if s is not None and not t.startswith("I-"):\n'
        '            found.add((s, i, tags[s][2:])); s = None\n'
        '        if t.startswith("B-"):\n'
        '            s = i\n'
        '    return found\n'
        'gold = ["B-PER", "I-PER", "O", "B-LOC", "I-LOC", "O"]\n'
        'pred = ["B-PER", "I-PER", "O", "O", "B-LOC", "O"]\n'
        'acc = sum(g == p for g, p in zip(gold, pred)) / len(gold)\n'
        'print(round(acc, 2), len(spans(gold) & spans(pred)), len(spans(gold)), len(spans(pred)))',
        ["0.67 1 2 2", "0.67 2 2 2", "0.83 1 2 2", "0.67 1 2 1"], 0,
        "First the share of matching tags, then exact matches, gold entities and predicted entities.",
        "Four of six tags agree (0.67). Both lists hold two entities, but only the PER span is identical: "
        "the predicted LOC starts one token late. So precision = recall = F1 = 0.5, well below the token "
        "accuracy, because one wrong boundary spoils a whole entity.",
        topic="evaluation", level=3,
        analogy="A phone number with one wrong digit: nine of the ten digits are right, yet the call reaches the wrong person."),
    mcq("An NER model has an entity F1 of 90 on its test set. Split by entity, recall is 96% for names "
        "that also occur in the training data and 62% for names that do not. Seven in ten test entities "
        "are of the first kind. What should the team conclude?",
        ["The headline F1 flatters the model on new names; report both groups and expect less on fresh text",
         "The model is overfitted beyond repair; discard it, since both groups ought to score the same",
         "The test set is too hard; drop the names unseen in training so that F1 reflects the model's skill",
         "The two recalls average out to the truth; report 79% as the recall to expect on all future text"], 0,
        "Which group looks more like the names that will arrive next year?",
        "Much of the score comes from names the model already saw in training. Text from a new period or domain "
        "usually has a larger share of unseen names, so recall there is likely to drop towards 62%. "
        "Reporting seen and unseen entities separately shows how well the model really generalises.",
        topic="evaluation", level=4),
]
