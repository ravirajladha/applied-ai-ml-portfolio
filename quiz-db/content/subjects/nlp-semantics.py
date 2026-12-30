from helpers import mcq, tf, out, fill, lesson

SUBJECT = "nlp-semantics"

TOPICS = [
    ("word-senses", "Word senses and polysemy"),
    ("lexical-relations", "Lexical relations and sense inventories"),
    ("wsd", "Word sense disambiguation"),
    ("semantic-roles", "Semantic roles: who did what to whom"),
    ("compositionality", "Compositionality and where it breaks"),
    ("entailment", "Textual entailment and contradiction"),
    ("coreference", "Coreference and anaphora"),
    ("discourse", "Discourse and coherence"),
    ("similarity-relatedness", "Similarity vs relatedness"),
    ("contextual-meaning", "What contextual models changed"),
]

LESSONS = {
    "word-senses": lesson(
        "Many everyday words have several meanings, and a program that treats a word as one fixed thing "
        "mixes them up. Knowing what a sense is shows you why search, translation and embeddings all need "
        "context.",
        ["A sense is one distinct meaning of a word. 'Match' has a game sense and a fire-stick sense, and "
         "only the rest of the sentence tells you which is meant.",
         "Polysemy is one word with related senses, such as the 'leg' of a person and the 'leg' of a table. "
         "Homonymy is one spelling with unrelated meanings, such as 'match'.",
         "Common words tend to have more senses than rare ones, so ambiguity is normal in everyday text, not an "
         "exception.",
         "A static embedding stores one vector per word, so all the senses share it and the commonest sense "
         "dominates.",
         "How finely to split senses is a design choice: split where your task must behave differently, and "
         "no further."],
        example="""
match
  sense 1: a game        "India won the match"
  sense 2: a fire stick  "she struck a match"
  -> unrelated meanings: homonymy

leg
  sense 1: body part     "he hurt his leg"
  sense 2: a support     "the leg of the table"
  -> related meanings: polysemy
""",
        lang="text",
        trap="Treating a dictionary's sense list as the truth. Dictionaries often split senses more finely than "
             "people can label consistently, and too many senses means noisy labels and scores that say "
             "little."),
    "lexical-relations": lesson(
        "Words are tied to each other by a few standard relations. A sense inventory such as WordNet stores "
        "those ties, which lets a program generalise ('a pug is a dog') and estimate how close two meanings "
        "are.",
        ["Synonyms mean nearly the same (sofa, couch). Antonyms are opposites (tall, short).",
         "A hypernym is the more general term and a hyponym the more specific one: 'tree' is a hypernym of "
         "'neem'. The test is the sentence 'every neem is a tree'.",
         "Part-whole is a separate relation: a branch is part of a tree, not a kind of tree.",
         "WordNet groups words into synsets, one per meaning, and links synsets by these relations. A word "
         "with three senses sits in three synsets.",
         "Path-based similarity counts the links between two meanings in the hypernym tree: the fewer the "
         "links, the closer the meanings."],
        example="""
parent = {"neem": "tree", "banyan": "tree",
          "tree": "plant", "rose": "shrub",
          "shrub": "plant"}
def ups(w):
    while w in parent:
        w = parent[w]
        yield w
print(list(ups("neem")))        # ['tree', 'plant']
print("plant" in ups("rose"))   # True
""",
        trap="Reading 'close in the tree' as 'means the same'. Neem and banyan are neighbours in the "
             "hierarchy and still cannot be swapped: a search for neem oil should not return banyan oil."),
    "wsd": lesson(
        "Word sense disambiguation chooses, for one word in one sentence, which listed sense is meant. Two "
        "simple methods explain most of the subject: a baseline that ignores context, and one that counts "
        "shared words.",
        ["The input is a word in its sentence plus the word's candidate senses. The output is one sense, and "
         "the evidence is the surrounding words.",
         "The most-frequent-sense baseline always returns the sense that is commonest in labelled text. "
         "Senses are used so unevenly that this is often right.",
         "The Lesk idea: compare each sense's dictionary definition (its gloss) with the sentence, and pick "
         "the sense whose gloss shares the most words with it.",
         "Filler words such as 'the' and 'of' match almost any gloss, so they are removed before counting.",
         "Judge a system against the baseline, and look at the occurrences where the common sense is wrong: "
         "that is where context is really being used."],
        example="""
"the spring in the old mattress is broken"

sense  gloss words                        shared
season season, after, winter, flowers       0
coil   metal, coil, mattress, bounces       1

choose: coil  (it shares "mattress")
""",
        lang="text",
        trap="Calling 75% accuracy good without checking the baseline. If always guessing the commonest sense "
             "scores 72% on the same data, the system has learned very little from context."),
    "semantic-roles": lesson(
        "Semantic roles say who did what to whom in an event. They stay the same when the grammar changes, "
        "which is why question answering and information extraction rely on roles and not on word order.",
        ["A predicate, usually the verb, names the event. Its arguments are the participants, and each "
         "argument has a role.",
         "Common roles are agent (the doer), patient (the thing affected), instrument (the tool used) and "
         "location (the place).",
         "Roles are not grammar positions. In a passive sentence the subject is usually the patient, and the agent "
         "sits in the 'by' phrase or is left out.",
         "Different sentences can describe one event: 'X lent Y a book' and 'Y borrowed a book from X' have "
         "the same lender, borrower and thing lent."],
        example="""
"Kiran painted the wall with a roller."
"The wall was painted by Kiran with a roller."

predicate  : paint
agent      : Kiran        (who did it)
patient    : the wall     (what it was done to)
instrument : a roller     (what was used)

Both sentences give the same table.
""",
        lang="text",
        trap="Assuming the subject is the doer. In 'The wall was painted yesterday' the subject is the thing "
             "affected, and the doer is not mentioned at all."),
    "compositionality": lesson(
        "The meaning of a sentence comes from its words and from how they are combined. Models that keep "
        "only the words fail in predictable places: word order, negation, quantifiers and idioms.",
        ["Compositionality: the meaning of the whole is built from the meanings of the parts and the way "
         "they are put together.",
         "A bag-of-words model keeps which words occur and throws away their order, so 'the cat chased the "
         "dog' and 'the dog chased the cat' look identical to it.",
         "A negation acts on a stretch of the sentence called its scope, and that one small word can reverse "
         "the message.",
         "Quantifiers such as 'every' and 'a' can combine in more than one way, so one string of words can "
         "have two readings.",
         "Idioms break the rule: 'spill the beans' means to reveal a secret, which nothing about beans "
         "predicts."],
        example="""
words     : every guest signed a card
reading 1 : one card, signed by all the guests
reading 2 : each guest signed a card of their own

words     : spill the beans
literal   : drop beans on the floor
idiom     : reveal a secret
""",
        lang="text",
        trap="Thinking 'not' just adds one more word. To a bag of words, 'the room was clean' and 'the room "
             "was not clean' are nearly the same input, although they say opposite things."),
    "entailment": lesson(
        "Textual entailment asks whether one sentence follows from another. It is the test behind checking a "
        "generated answer against its source, and a standard probe of whether a model handles meaning.",
        ["The input is a premise and a hypothesis. Entailment: a reader of the premise would normally "
         "conclude the hypothesis is true. Contradiction: they would conclude it is false.",
         "Neutral: the hypothesis may or may not be true, because the premise does not settle it.",
         "Entailment runs one way. 'She bought a sari' entails 'she bought clothing', and the reverse does "
         "not hold.",
         "A dataset can leak the label through the wording of the hypothesis alone, so a model can score "
         "well without comparing the two sentences.",
         "Report a hypothesis-only baseline, and test on pairs built so that the shortcut gives the wrong "
         "answer."],
        example="""
premise: Two children are flying kites in a park.

hypothesis                      label
There are children in a park.   entailment
The children are asleep.        contradiction
The children are brothers.      neutral
""",
        lang="text",
        trap="Taking 'not mentioned' for 'contradicted'. If the premise says nothing either way, the label is "
             "neutral. A contradiction needs two sentences that cannot both be true."),
    "coreference": lesson(
        "Texts keep referring to the same people and things with different words: a name, a description, a "
        "pronoun. Coreference resolution works out which expressions belong together, so that facts end up "
        "attached to the right entity.",
        ["A mention is any expression that refers to something: 'Kavya', 'the manager', 'she'. An entity is "
         "the person or thing referred to.",
         "Mentions of the same entity form a cluster. The output of coreference resolution is the set of "
         "clusters.",
         "A pronoun that depends on an earlier expression is called an anaphor, and that expression is its "
         "antecedent.",
         "Agreement in number and gender, and nearness, are cheap cues. They narrow the candidates without "
         "always deciding.",
         "Some cases need knowledge of the world. In 'The van could not pass under the bridge because it was "
         "too low', only knowing about vans and bridges says that 'it' is the bridge."],
        example="""
Kavya met the manager. She showed him the plan,
and he approved it.

cluster 1: Kavya, She
cluster 2: the manager, him, he
cluster 3: the plan, it
""",
        lang="text",
        trap="Linking a pronoun to the nearest noun. In 'The players thanked the coach because they had won', "
             "the nearest noun is 'the coach', but 'they' is plural and refers to the players."),
    "discourse": lesson(
        "A text is more than a pile of correct sentences. Its sentences are tied together by relations such "
        "as cause, contrast and sequence, and readers use those ties, and the order of the sentences, to "
        "work out what is meant.",
        ["Coherence is what makes sentences read as one text: each connects to its neighbours through a "
         "relation or a shared topic.",
         "Connectives mark the relation: 'because' and 'so' mark cause, 'but' and 'however' mark contrast, "
         "'then' marks sequence.",
         "'A because B' puts the cause second, and 'A, so B' puts the cause first. The connective tells you "
         "which half is the cause; the position does not.",
         "Often there is no connective and the reader infers the relation, as in 'The power went out. The "
         "fans stopped.'",
         "Sentences lean on what came before, so cutting a text into pieces can leave a 'however' or a "
         "'this' with nothing to point to."],
        example="""
She studied all night, so she passed.
    cause, then result
She passed because she studied all night.
    result, then cause
She studied all night, but she failed.
    contrast
She studied. Then she slept.
    sequence
""",
        lang="text",
        trap="Cutting or shuffling sentences as if each stood alone. 'He apologised. She forgave him.' tells "
             "a different story when reversed, and a lone 'However, it failed' says nothing useful."),
    "similarity-relatedness": lesson(
        "Two words can be close in two different ways: they can be alike, or they can simply go together. "
        "Embedding scores blend the two, so you need to know which one your application needs.",
        ["Similar words name the same kind of thing and can often replace each other: 'bus' and 'train'.",
         "Related words belong to the same situation without being alike: 'train' and 'ticket'.",
         "Embeddings trained on which words occur near which reward shared contexts, so a high cosine can "
         "mean similar, related, or both.",
         "Opposites such as 'buy' and 'sell' occur in the same contexts, so they tend to get a high cosine "
         "although their meanings are opposed.",
         "Use similarity for replacing and deduplicating, and relatedness for recommending and for finding "
         "text on the same topic."],
        example="""
pair              same kind?   go together?
bus   - train     yes          yes
train - ticket    no           yes
buy   - sell      opposites    yes

A typical embedding gives all three pairs
a fairly high cosine.
""",
        lang="text",
        trap="Reading a high cosine as 'means the same'. The nearest neighbours of a word often include "
             "its opposites and things that merely go with it, so they are not a list of synonyms."),
    "contextual-meaning": lesson(
        "Contextual models compute a fresh vector for every occurrence of a word, using the whole sentence. "
        "That removed the one-vector-per-word problem, but it did not make every part of meaning easy.",
        ["A static embedding looks a word up. A contextual model computes the vector from the sentence, so "
         "one word gets different vectors in different sentences.",
         "Occurrences used in the same sense tend to land near each other, so senses show up as regions "
         "without any list of senses being stored.",
         "To label a new occurrence, compare its vector with a few labelled occurrences of each sense and "
         "take the nearest.",
         "Some things tend to stay hard: a negation moves the vector only a little, the size of a number is "
         "captured loosely, and rare senses have little data behind them.",
         "Test such weak spots with minimal pairs: two inputs that differ in exactly one thing."],
        example="""
import numpy as np
river = np.array([[0.9, 0.2], [0.7, 0.1]])   # labelled
money = np.array([[0.1, 0.8], [0.3, 0.9]])   # uses
new = np.array([0.6, 0.3])
d_river = np.linalg.norm(river - new, axis=1).min()
d_money = np.linalg.norm(money - new, axis=1).min()
print(round(float(d_river), 2))    # 0.22
print(round(float(d_money), 2))    # 0.67
print("river" if d_river < d_money else "money")
# river
""",
        trap="Assuming a close vector means the same claim. 'The payment went through' and 'The payment did "
             "not go through' tend to get very similar vectors, so check agreement separately from topic."),
}

QUESTIONS = [
    # ---------------- word-senses ----------------
    mcq("A word sense is one of the separate meanings a word can have. Compare 'She sat on the bank of the "
        "Ganga' with 'She opened an account at the bank'. What is true of the word 'bank'?",
        ["It is one spelling used in two senses: the side of a river, and a place that keeps money",
         "It has one sense in both sentences, because a word spelled the same way means the same thing",
         "It is a different word in each sentence for a computer, because the neighbours are different",
         "It has no meaning of its own in either sentence, because only whole sentences carry meaning"], 0,
        "Picture what each sentence describes.",
        "The spelling is the same, but the first 'bank' is land beside water and the second is a financial "
        "institution. Each of these meanings is a sense, and a reader picks the sense from the rest of the "
        "sentence.",
        analogy="Like a variable name reused in two functions: the name is the same, but what it stands for "
                "depends on where it is used.",
        topic="word-senses", level=1),
    mcq("Polysemy means one word has several RELATED senses. Which example shows polysemy?",
        ["'head' of a person and 'head' of a department: both are the top or leading part",
         "'big' and 'large': two different words that carry nearly the same meaning in most uses",
         "'right' and 'write': two different spellings that happen to sound the same",
         "'hot' and 'cold': two different words at opposite ends of the same scale"], 0,
        "Look for ONE word whose meanings share an idea.",
        "'head' is one word whose senses are linked by a shared idea (the top, the part that leads). The "
        "other options compare two different words: synonyms, same-sounding words and opposites.",
        topic="word-senses", level=1),
    mcq("Homonymy is when one spelling carries meanings that have nothing to do with each other. A dictionary "
        "app merges related senses into one entry and keeps unrelated meanings apart. Which pair should stay "
        "as two separate entries?",
        ["'bark' of a tree and 'bark' of a dog",
         "'mouth' of a child and 'mouth' of a river",
         "'foot' of a person and 'foot' of a hill",
         "'paper' to write on and 'paper' with the news"], 0,
        "In three of the pairs you can explain one meaning as an extension of the other.",
        "A river's mouth is its opening, a hill's foot is its lowest part and a newspaper is printed on "
        "paper: those senses are related (polysemy). The covering of a tree and the sound of a dog share "
        "only the spelling, which is homonymy.",
        topic="word-senses", level=2),
    mcq("A static embedding table stores exactly one vector for 'bank'. In its training text, 'bank' is about "
        "money 9 times out of 10. What does that one vector tend to look like?",
        ["A blend of both senses that sits close to the money sense, so the river sense is served poorly",
         "A vector exactly halfway between the two senses, because each sense is counted once in the table",
         "The vector of whichever sense came first in the training text, because later uses are ignored",
         "Two vectors stored end to end, one per sense, from which the model selects when it reads text"], 0,
        "Every occurrence pulls on the same single vector. Which sense pulls more often?",
        "All occurrences update one vector, so it ends up as a frequency-weighted mixture. The common sense "
        "dominates and the rare sense is under-represented, which is why one vector per word is not enough "
        "for words with several senses.",
        topic="word-senses", level=2),
    tf("The part of speech can rule out senses: in 'Please book two tickets', 'book' is a verb, so the sense "
       "'a set of printed pages' is not possible there.",
       True,
       "Is 'a set of printed pages' a thing or an action?",
       "'A set of printed pages' is a noun sense. In 'Please book two tickets' the word is a verb (to "
       "reserve), so noun senses drop out. Tagging the part of speech first is a cheap way to shrink the "
       "list of candidate senses.",
       topic="word-senses", level=2),
    fill("A system lists 2 senses for 'bat' and 2 senses for 'bank'. Before any context is used, how many sense "
         "combinations are possible for 'The bat is near the bank'? Type a number: ____",
         "4",
         "Each choice for one word can go with each choice for the other.",
         "2 senses x 2 senses = 4 combinations (animal + money, animal + river side, cricket bat + money, "
         "cricket bat + river side). Ambiguity multiplies across the words of a sentence, which is why "
         "context has to prune it.",
         diagram="""
bat  : flying animal | cricket bat
bank : money place   | river side
""",
         topic="word-senses", level=2),
    out("import numpy as np\n"
        "money, river = np.array([1., 0.]), np.array([0., 1.])\n"
        "bank = 0.9 * money + 0.1 * river     # one static vector\n"
        "def cos(a, b):\n"
        "    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))\n"
        "print(round(float(cos(bank, money)), 2),\n"
        "      round(float(cos(bank, river)), 2))",
        ["0.99 0.11", "0.9 0.1", "0.5 0.5", "1.0 0.0"], 0,
        "Cosine divides the dot product by both lengths. Is the length of [0.9, 0.1] exactly 1?",
        "bank = [0.9, 0.1] with length sqrt(0.82) = 0.906. Cosine with money is 0.9 / 0.906 = 0.99 and with "
        "river 0.1 / 0.906 = 0.11. A single vector built mostly from one sense is nearly blind to the other.",
        question="A static vector for 'bank' modelled as a 90/10 mix of two sense directions. What does this "
                 "print?",
        topic="word-senses", level=3),
    mcq("A sense inventory lists 30 fine-grained senses for the verb 'run'. Two trained people label the same "
        "100 sentences and agree on only 70. What does that mean for a system scored against such labels?",
        ["The labels themselves are uncertain, so a coarser set of senses may give a more useful score",
         "The system should aim for 100%, because human disagreement is noise that a model can remove",
         "The verb needs 30 separate vectors, one per listed sense, before any system can score well",
         "Agreement between people is irrelevant, because accuracy uses one person's labels as the truth"], 0,
        "If two careful people cannot agree on the label, what would a 'correct' prediction even be?",
        "When annotators agree on 70 of 100 items, many of the labels are open to argument, so the last points "
        "of a score may reflect one person's habits and not better understanding. Merging senses that people cannot tell apart "
        "gives cleaner labels and a more meaningful score.",
        topic="word-senses", level=3),
    mcq("A team building an English-to-Hindi translator asks how many senses of each English word the system "
        "must tell apart. Which rule is the most practical?",
        ["Split two senses only when they need different outputs, such as two different Hindi words",
         "Split every sense the largest dictionary lists, because finer senses always raise accuracy",
         "Split no senses, because the English spelling already decides which Hindi word must be used",
         "Split senses only across parts of speech, because two noun senses never translate differently"], 0,
        "What does the downstream task actually need to do differently?",
        "Sense distinctions cost labels and errors, so keep only those that change the system's behaviour. "
        "'bank' needs a split (the money sense and the river-side sense are different Hindi words), while "
        "two dictionary senses that translate the same way can be merged. Two noun senses can certainly "
        "translate differently, as 'bank' shows.",
        topic="word-senses", level=4),
    # ---------------- lexical-relations ----------------
    mcq("A hypernym is the more general word and a hyponym is the more specific one. Which statement about "
        "'fruit' and 'mango' is right?",
        ["Every mango is a fruit, so 'fruit' is the hypernym and 'mango' is the hyponym",
         "Every fruit is a mango, so 'mango' is the hypernym and 'fruit' is the hyponym",
         "A mango is one part of a fruit, so the two words are in a part-whole relation",
         "A mango and a fruit are the same thing, so the two words are plain synonyms"], 0,
        "Try the sentence 'Every X is a Y' both ways round.",
        "'Every mango is a fruit' is true and 'every fruit is a mango' is false, so 'fruit' is the general "
        "term. The is-a test is how hypernym links are checked.",
        analogy="Like class inheritance: if Mango extends Fruit, every Mango object is a Fruit, but a Fruit object need not be a Mango.",
        topic="lexical-relations", level=1),
    fill("In this is-a tree, every word below 'vehicle' is one of its hyponyms (a more specific kind), whether "
         "directly or further down. How many hyponyms does 'vehicle' have? Type a number: ____",
         "4",
         "Look further down than the direct children.",
         "two-wheeler, car, scooter and bicycle are all kinds of vehicle, so there are 4. The is-a relation "
         "carries down the tree: a scooter is a two-wheeler, and a two-wheeler is a vehicle, so a scooter is "
         "a vehicle.",
         code="""
            vehicle
           /       \\
    two-wheeler     car
     /       \\
 scooter   bicycle
""",
         lang="text",
         topic="lexical-relations", level=1),
    mcq("Synonyms are words with nearly the same meaning. Which quick test best supports calling 'begin' and "
        "'start' synonyms?",
        ["Swap one for the other in several sentences and see that the meaning stays the same",
         "Count how often the two words turn up close to each other inside the same sentence",
         "Check that one of the words names a more specific kind of what the other one names",
         "Check that the two words can never both be true of the same thing at the same time"], 0,
        "'The show will begin at six.' Now change one word.",
        "Synonyms can stand in for each other: 'The show will begin/start at six' means the same. Appearing "
        "together shows only that words are associated, the 'kind of' test finds hypernyms, and 'never both "
        "true' describes opposites.",
        topic="lexical-relations", level=1),
    tf("Because a wheel is part of a car, an is-a (hypernym) tree places 'wheel' below 'car'.",
       False,
       "Read the link aloud as 'a wheel is a kind of ...'.",
       "An is-a tree holds kinds: below 'car' come 'hatchback' and 'taxi'. A wheel is not a kind of car, so "
       "the link between them is a different relation, part-whole, and inventories store it separately. "
       "Mixing the two would let a system conclude that a wheel can be driven to work.",
       topic="lexical-relations", level=2),
    out("parent = {\"dog\": \"mammal\", \"cat\": \"mammal\", \"mammal\": \"animal\",\n"
        "          \"sparrow\": \"bird\", \"bird\": \"animal\"}\n"
        "def chain(w):\n"
        "    path = [w]\n"
        "    while w in parent:\n"
        "        w = parent[w]\n"
        "        path.append(w)\n"
        "    return path\n"
        "a, b = chain(\"dog\"), chain(\"sparrow\")\n"
        "shared = next(x for x in a if x in b)\n"
        "print(shared, a.index(shared) + b.index(shared))",
        ["animal 4", "mammal 2", "animal 2", "animal 3"], 0,
        "Walk up from each word until the two chains meet, then add the steps on both sides.",
        "chain('dog') is dog, mammal, animal and chain('sparrow') is sparrow, bird, animal. The first shared "
        "ancestor is 'animal', 2 steps up from each, so the path between the words has 4 edges. 'dog' to "
        "'cat' would meet at 'mammal' with only 2 edges, which is why they count as closer.",
        question="Finding the lowest shared ancestor of two words in a hypernym dictionary, and the number of "
                 "edges between them. What does this print?",
        topic="lexical-relations", level=2),
    mcq("A WordNet-style sense inventory groups words into synsets: sets of words that share one meaning, "
        "such as {car, automobile}. Why does the word 'bank' appear in more than one synset?",
        ["Each synset stands for one meaning, and 'bank' has several meanings",
         "Each synset stands for one spelling, and 'bank' is spelled several ways",
         "Each synset stands for one sentence, and 'bank' occurs in many sentences",
         "Each synset stands for one language, and 'bank' exists in many languages"], 0,
        "The unit of the inventory is not the word.",
        "The nodes of such an inventory are meanings, not spellings. A word with several senses is listed "
        "once per sense, each time next to the other words that share that sense, and the hypernym links "
        "connect synsets rather than raw words.",
        diagram="""
synset 1: { bank, riverbank }        land beside a river
synset 2: { bank, banking company }  keeps money
              ^
        same spelling, two nodes
""",
        analogy="Like a table keyed by meaning id, not by word: the same word can appear in several rows.",
        topic="lexical-relations", level=2),
    mcq("Path-based similarity scores two words by the number of edges between them in a hypernym tree: fewer "
        "edges means more similar. What is a known weakness of simply counting edges?",
        ["One edge near the top spans a far bigger jump in meaning than one edge near the leaves",
         "Two words in the same tree may have no path at all, so most of the scores are undefined",
         "The count differs from run to run, because a tree has no single shortest path between nodes",
         "A word can be compared only with its own parent, so two sibling words cannot be scored"], 0,
        "Compare the step 'thing -> living thing' with the step 'dog -> labrador'.",
        "Edges are not equal in size. A step between two very general nodes covers a huge change of meaning, "
        "while a step between a breed and 'dog' covers little, yet both count as 1. Refinements weight edges "
        "by depth or by how much information the shared ancestor carries.",
        diagram="""
      entity
        |        <- 1 edge: a huge jump in meaning
   living thing
        :
       dog
        |        <- 1 edge: a small step
    labrador
""",
        topic="lexical-relations", level=3),
    out("children = {\"fruit\": [\"citrus\", \"mango\"],\n"
        "            \"citrus\": [\"orange\", \"lemon\"],\n"
        "            \"mango\": [\"alphonso\"]}\n"
        "def below(w):\n"
        "    found = []\n"
        "    for c in children.get(w, []):\n"
        "        found += [c] + below(c)\n"
        "    return found\n"
        "print(len(below(\"fruit\")), sorted(below(\"citrus\")))",
        ["5 ['lemon', 'orange']", "2 ['lemon', 'orange']", "5 ['orange', 'lemon']", "6 ['lemon', 'orange']"], 0,
        "below() collects children, then their children, and so on. The starting word is not included.",
        "Under 'fruit' are citrus, orange, lemon, mango and alphonso: 5 words. Under 'citrus' are orange and "
        "lemon, printed in sorted order. A search for 'citrus' can safely add these, because every orange "
        "and every lemon is a citrus fruit.",
        question="Collecting every more specific word under a node, as a search engine does to expand a "
                 "query. What does this print?",
        topic="lexical-relations", level=3),
    mcq("A tutorial search engine adds synonyms from a WordNet-style inventory to every query. After the "
        "change, the query 'python loops' also returns pages about snakes. What is the root cause?",
        ["The expansion took words from every sense of 'python' without first choosing the sense meant",
         "The inventory is too small, and adding more synsets for 'python' would push the snake pages out",
         "Synonym expansion lowers recall by design, so fewer programming pages are found than before",
         "The hypernym tree was walked upwards instead of downwards, which reverses what a query means"], 0,
        "Which entry of the inventory did the synonyms come from?",
        "An inventory lists synonyms per sense. Pulling in the words of all senses adds snake vocabulary to a "
        "programming query, which hurts precision. The sense has to be chosen first (from the other query "
        "words, here 'loops'), or the expansion restricted to the domain's sense. Expansion raises recall, "
        "it does not lower it.",
        topic="lexical-relations", level=4),
    # ---------------- wsd ----------------
    mcq("Word sense disambiguation (WSD) picks the sense a word has in one particular sentence. For 'Rohit "
        "lifted his bat and walked to the crease', what should a WSD system output for 'bat'?",
        ["The sense 'wooden club used in cricket', chosen from the listed senses of 'bat'",
         "The sense 'small flying mammal', since that sense is listed first in the inventory",
         "The whole list of senses of 'bat', since each one of them is possible in English",
         "The label 'noun', since that is all the sentence can tell us about the word 'bat'"], 0,
        "The task is a choice among listed senses, made for this one sentence.",
        "WSD is a classification problem: the candidates are the senses listed for the word, and the "
        "evidence is the context ('lifted', 'crease'). A part-of-speech tag narrows the candidates but does "
        "not choose between two noun senses.",
        topic="wsd", level=1),
    fill("The overlap idea behind the Lesk algorithm: choose the sense whose dictionary definition shares the "
         "most words with the sentence. How many words does sense A's definition share with the context "
         "below? Type a number: ____",
         "2",
         "Go through the context words one at a time and look for each in the row of sense A.",
         "'cave' and 'night' appear in both the context and sense A, so the overlap is 2. Sense B shares no "
         "word, so the overlap method picks sense A, the animal.",
         code="""
context words : flew, dark, cave, night
sense A words : animal, wings, cave, night, insects
sense B words : wooden, cricket, ball, hit
""",
         lang="text",
         topic="wsd", level=1),
    tf("The most-frequent-sense baseline never looks at the sentence: it gives every occurrence of a word the "
       "sense that was commonest for that word in labelled text.",
       True,
       "What information does the baseline need at prediction time?",
       "The baseline is a lookup table from word to its commonest sense. It is right whenever the common "
       "sense is the one meant and wrong on every other occurrence, whatever the context says.",
       analogy="Like a weather forecast for Chennai that says 'hot' every day: no thought goes into it, and it "
               "is still right most of the time.",
       topic="wsd", level=1),
    fill("In a labelled sample, 'bank' occurs 10 times: 6 in the money sense, 3 in the river sense and 1 as 'a "
         "row of switches'. The most-frequent-sense baseline answers 'money' every time. What is its accuracy "
         "on these 10 occurrences, in percent? Type only the number, without the % sign: ____",
         "60",
         "On how many of the 10 is 'money' the right answer?",
         "It is right on the 6 money occurrences and wrong on the other 4: 6 / 10 = 60%. The more uneven the "
         "senses of a word, the higher this baseline climbs.",
         topic="wsd", level=2),
    out("glosses = {\n"
        "    \"money\": \"a place where people keep money and take a loan\",\n"
        "    \"river\": \"the sloping land beside a river or a lake\"}\n"
        "context = set(\"he sat on the bank of the river to fish\".split())\n"
        "score = {s: len(context & set(g.split()))\n"
        "         for s, g in glosses.items()}\n"
        "print(sorted(score.items()), max(score, key=score.get))",
        ["[('money', 0), ('river', 2)] river", "[('money', 1), ('river', 2)] river",
         "[('money', 0), ('river', 1)] river", "[('money', 2), ('river', 0)] money"], 0,
        "For each gloss, list the words that also occur in the sentence. Small words count too.",
        "No word of the money gloss occurs in the sentence, so it scores 0. The river gloss shares 'the' and "
        "'river', so it scores 2 and wins. One of those two matches is the filler word 'the', a sign of how "
        "fragile raw overlap counts are.",
        question="A Lesk-style disambiguation of 'bank': count the words each sense's gloss (definition) "
                 "shares with the sentence. What does this print?",
        topic="wsd", level=2),
    mcq("Why is 'always choose the most frequent sense' a hard baseline for a WSD system to beat?",
        ["Sense use is very uneven: for most words, one sense covers the bulk of the occurrences",
         "Sense use is even: each sense of a word turns up about equally often in ordinary text",
         "The baseline reads the whole sentence, so it works from the same clues as a full system",
         "The baseline is fitted on the test sentences, so it has already seen the right answers"], 0,
        "Think of how often 'bank' means the river side in the text you read.",
        "Senses follow a skewed distribution: one dominant sense and a tail of rare ones. Always guessing the "
        "dominant sense is therefore right most of the time, and a system has to get the rare senses right, "
        "without losing the common ones, to do better.",
        diagram="""
uses of one ambiguous word in ordinary text (typical shape)

sense 1  ####################
sense 2  ####
sense 3  #
""",
        topic="wsd", level=2),
    out("glosses = {\n"
        "    \"money\": \"the office of a company that looks after \"\n"
        "             \"the money of the public\",\n"
        "    \"river\": \"sloping ground beside a river\"}\n"
        "context = \"she walked to the bank of the river\".split()\n"
        "stop = {\"the\", \"of\", \"a\", \"to\"}\n"
        "def lesk(words):\n"
        "    score = {s: len(set(words) & set(g.split()))\n"
        "             for s, g in glosses.items()}\n"
        "    return max(score, key=score.get)\n"
        "print(lesk(context),\n"
        "      lesk([w for w in context if w not in stop]))",
        ["money river", "river river", "river money", "money money"], 0,
        "First count the overlaps with every word, then again after dropping the four filler words.",
        "With every word counted, the money gloss shares 'the' and 'of' (2) and beats the river gloss, which "
        "shares only 'river' (1). After removing the filler words the money gloss shares nothing and 'river' "
        "wins. Filler words match long glosses by accident, so they are removed before counting.",
        question="The same overlap method run twice: on all context words, then without filler words. What "
                 "does this print?",
        topic="wsd", level=3),
    mcq("A WSD system backs off to the most frequent sense, counted on general text in which 'mouse' was "
        "mostly the animal. Deployed on IT helpdesk tickets, it labels almost every 'mouse' as the animal. "
        "What is the right fix?",
        ["Re-count sense frequencies on labelled helpdesk text, since the commonest sense depends on the domain",
         "Delete the animal sense from the inventory for everyone, since that sense is the cause of the errors",
         "Lower-case every ticket before tagging, since capital letters are what hide the device sense of the word",
         "Collect more general text, since a larger general sample will make the device sense the commonest one"], 0,
        "'Most frequent' was measured somewhere. Is that where the system now runs?",
        "A sense frequency is a property of a body of text, not of the word. In helpdesk tickets the device "
        "sense dominates, so the prior has to be estimated there. More general text only confirms the "
        "general-text answer.",
        topic="wsd", level=3),
    mcq("A WSD system scores 82% over all the words of a test set, and the most-frequent-sense baseline "
        "scores 78%. The team wants to know whether the system really uses context. Which extra number is "
        "the most informative?",
        ["Accuracy on the occurrences whose correct sense is not the commonest sense of that word",
         "Accuracy on the words that have a single sense, since those give the cleanest measurement",
         "Accuracy on the training sentences, since a high score there proves that context is used",
         "The number of senses in the inventory, since more senses make the 82% more impressive"], 0,
        "On which occurrences does the baseline score exactly zero?",
        "The overall score is dominated by cases where the common sense is right, which a context-blind "
        "lookup also gets. On occurrences with a less common sense the baseline scores 0 by construction, so "
        "a good score there has to come from something the lookup lacks: the context.",
        diagram="""
                               baseline   system
all occurrences                   78%       82%
commonest sense is correct       100%        ?
another sense is correct           0%        ?
""",
        topic="wsd", level=4),
    mcq("An overlap-based system scores every sense of a word, then picks one with max(score, key=score.get). "
        "The dict 'score' is filled in the order the senses appear in the inventory file. A colleague sorts "
        "that file alphabetically. No definition changed, yet some sentences now get a different sense. What "
        "is the cause, and a sound fix?",
        ["Some senses tie and max() keeps the first one it meets; break ties on purpose, such as by sense frequency",
         "Sorting changed the overlap counts of some senses; recompute the counts from the unsorted definitions",
         "A dict returns its keys in a random order on every run; set a random seed before the dict is filled",
         "Senses near the top of the file earn higher scores; divide each score by the position of the sense"], 0,
        "The scores are the same as before. When can the same scores lead to a different winner?",
        "A short sentence often shares the same small number of words with two definitions. On a tie, max() "
        "returns the first key it meets, and a Python dict keeps insertion order, so the file order was "
        "silently deciding. Choose the tie-break yourself, for example by falling back to the most frequent "
        "sense.",
        diagram="""
scores in both runs : money 1, river 1   (a tie)

file order money, river  ->  max() gives money
file order river, money  ->  max() gives river
""",
        topic="wsd", level=4),
    # ---------------- semantic-roles ----------------
    mcq("Semantic roles name the part each participant plays in an event: the agent does the action, the "
        "patient is what the action is done to, and the instrument is the tool used. Which labelling fits "
        "'Ravi cut the mango with a knife'?",
        ["Ravi = agent, mango = patient, knife = instrument",
         "Ravi = patient, mango = agent, knife = instrument",
         "Ravi = agent, mango = instrument, knife = patient",
         "Ravi = instrument, mango = patient, knife = agent"], 0,
        "Ask three questions: who did it, what was it done to, and what was it done with?",
        "Ravi does the cutting (agent), the mango is what gets cut (patient) and the knife is the tool "
        "(instrument). Role labels answer 'who did what to whom, with what', which is what a question-"
        "answering or extraction system needs from a sentence.",
        diagram="""
Ravi      cut     the mango     with a knife
agent     event   patient       instrument
(doer)            (affected)    (tool)
""",
        topic="semantic-roles", level=1),
    fill("The instrument is the tool an action is done with. In 'Farida opened the parcel with scissors', "
         "type the one word that is the instrument: ____",
         "scissors",
         "Which word names the thing Farida used?",
         "Farida is the agent, the parcel is what gets opened, and the scissors are the tool, so 'scissors' "
         "is the instrument. In English, 'with' often introduces an instrument.",
         topic="semantic-roles", level=1),
    fill("The agent is the one who does the action. In the passive sentence 'The letter was written by "
         "Meera', type the one word that is the agent: ____",
         "Meera",
         "The subject of this sentence is 'the letter'. Did the letter do the writing?",
         "Meera did the writing, so Meera is the agent, although the grammatical subject is 'the letter'. In "
         "'Meera wrote the letter' the roles are exactly the same: only the grammar has changed.",
         analogy="Like keyword arguments: write(author='Meera', thing='letter') means the same in whichever "
                 "order the arguments are written.",
         topic="semantic-roles", level=2),
    mcq("Asha turned a key in a lock, and a witness reports: 'The key opened the door.' The grammatical subject of "
        "the report is 'the key'. Which semantic role (part in the event) does 'the key' play?",
        ["Instrument: it is the tool Asha used, and the report leaves the doer out",
         "Agent: the subject of a sentence is by definition the doer of the action",
         "Patient: it is the thing the opening happens to and that ends up changed",
         "Location: it tells us the place at which the opening of the door happened"], 0,
        "What did Asha do, and what did she do it with?",
        "In 'Asha opened the door with the key' the key is plainly the tool. Dropping the doer and moving "
        "'the key' into subject position changes the grammar, not the event. Subject and object are "
        "positions in the sentence; agent, patient and instrument are parts in the event.",
        diagram="""
sentence                             subject
Asha opened the door with the key    Asha
The key opened the door              the key
""",
        topic="semantic-roles", level=2),
    out("# (grammatical subject, true agent) of four sentences\n"
        "rows = [(\"Asha\", \"Asha\"),   # Asha baked a cake.\n"
        "        (\"cake\", \"Asha\"),   # The cake was baked by Asha.\n"
        "        (\"Ravi\", \"Ravi\"),   # Ravi repaired the fan.\n"
        "        (\"fan\", \"Ravi\")]    # The fan was repaired by Ravi.\n"
        "hits = sum(subject == agent for subject, agent in rows)\n"
        "print(f\"{hits}/{len(rows)}\", hits / len(rows))",
        ["2/4 0.5", "4/4 1.0", "3/4 0.75", "1/4 0.25"], 0,
        "In which of the four sentences is the subject the one doing the action?",
        "The rule 'the subject is the agent' is right for the two active sentences and wrong for the two "
        "passive ones, so it scores 2 of 4, which is 0.5. Any text with many passives breaks a system that "
        "reads roles straight off grammatical positions.",
        question="Scoring the shortcut 'the subject is the agent' on two active and two passive sentences. "
                 "What does this print?",
        topic="semantic-roles", level=2),
    mcq("Which pair of sentences describes the same event, with the same people in the same roles?",
        ["'Anil sold a scooter to Bina.' and 'Bina bought a scooter from Anil.'",
         "'Anil sold a scooter to Bina.' and 'Bina sold a scooter to Anil.'",
         "'Anil sold a scooter to Bina.' and 'Anil bought a scooter from Bina.'",
         "'Anil bought a scooter from Bina.' and 'Bina bought a scooter from Anil.'"], 0,
        "For each sentence, write down who ends up with the scooter and who ends up with the money.",
        "In the first pair Anil is the seller and Bina the buyer both times; only the verb and the word order "
        "differ. In every other pair the seller and buyer swap between the two sentences. A role-based "
        "representation gives the first pair the same structure, which word matching cannot do.",
        diagram="""
event: sale
  seller = Anil    goods = scooter    buyer = Bina

"Anil sold ... to Bina"   "Bina bought ... from Anil"
""",
        topic="semantic-roles", level=2),
    mcq("An extraction system fills the slots {buyer, company bought} from news using the rule 'the first "
        "company named is the buyer'. It reads 'Zeta Foods was acquired by Nandi Dairy' and outputs buyer = "
        "Zeta Foods. What is the sound fix?",
        ["Fill the slots from semantic roles, so that the by-phrase of a passive verb names the buyer",
         "Fill the slots from reversed word order, so that the last company named is always the buyer",
         "Fill the slots from company size, so that the larger of the two companies is always the buyer",
         "Fill the slots from a bag of words, so that the order of the two names stops playing any part"], 0,
        "The rule would work on 'Nandi Dairy acquired Zeta Foods'. What differs between the two sentences?",
        "Active and passive sentences put the same participants in different positions. Reversing the order "
        "just breaks the active sentences instead. Labelling who does the acquiring and who is acquired "
        "gives the right slots for both forms; a bag of words cannot tell the two companies apart at all.",
        topic="semantic-roles", level=3),
    tf("In 'Meena broke the glass' and 'The glass broke', 'the glass' plays the same semantic role (the thing "
       "affected), although it is the object of the first sentence and the subject of the second.",
       True,
       "What happens to the glass in each sentence?",
       "In both sentences the glass is what ends up broken. The second sentence simply does not mention who "
       "caused it. The same role turning up in two grammatical positions is the reason roles are labelled "
       "separately from subject and object.",
       topic="semantic-roles", level=3),
    mcq("A system decides who does the apologising in sentences shaped like 'X ... Y to apologise' by taking the "
        "nearest person before 'to apologise', which is Y. On which sentence is that shortcut wrong?",
        ["Sita visited Gita to apologise.",
         "Sita persuaded Gita to apologise.",
         "Sita ordered Gita to apologise.",
         "Sita advised Gita to apologise."], 0,
        "For each sentence, ask who is supposed to say sorry.",
        "After 'persuaded', 'ordered' and 'advised', Gita is the one who is to apologise. After 'visited', 'to "
        "apologise' gives the purpose of the visit, so the visitor, Sita, is the one apologising. The four "
        "sentences look the same on the surface (name, verb, name, 'to apologise'): who fills the hidden "
        "agent role depends on the verb, so a system needs knowledge about verbs, not just positions.",
        topic="semantic-roles", level=4),
    # ---------------- compositionality ----------------
    mcq("Compositionality is the idea that the meaning of a sentence is built from the meanings of its words "
        "and from the way they are put together. 'Ravi paid Asha' and 'Asha paid Ravi' use the same three "
        "words. What does this pair show?",
        ["The way words are combined carries meaning: who paid whom changes with the order",
         "The two sentences mean the same, since a sentence is the sum of its word meanings",
         "The word 'paid' has two senses, one for each sentence, that must be told apart",
         "The two names carry no meaning, so the verb alone decides what a sentence says"], 0,
        "Who has less money at the end of each sentence?",
        "Same words, different arrangement, different meaning. The words fix the ingredients and the "
        "structure says how they combine: here, which name is the payer and which the receiver.",
        analogy="Like 7 - 2 and 2 - 7: the same symbols, but the arrangement decides the value.",
        topic="compositionality", level=1),
    tf("In 'The test was a piece of cake' (meaning the test was very easy), the meaning of the phrase 'a piece "
       "of cake' cannot be worked out from the meanings of 'piece' and 'cake'.",
       True,
       "Was anything eaten?",
       "This is an idiom: a fixed phrase whose meaning belongs to the phrase as a whole. Nothing about "
       "'piece' or 'cake' says 'easy'. Idioms are the standard example of language that is not "
       "compositional, and a system has to treat such a phrase as one unit.",
       topic="compositionality", level=1),
    out("a = \"Ravi paid Asha\"\n"
        "b = \"Asha paid Ravi\"\n"
        "print(sorted(a.split()) == sorted(b.split()), a == b)",
        ["True False", "False False", "True True", "False True"], 0,
        "sorted() puts the words of each sentence in alphabetical order before comparing.",
        "Sorting throws away the order, and both sentences then become ['Asha', 'Ravi', 'paid'], so the "
        "first comparison is True. The strings themselves differ, so the second is False. Any model that "
        "sees only which words are present cannot tell these two sentences apart.",
        question="Comparing two sentences as unordered collections of words, then as strings. What does this "
                 "print?",
        topic="compositionality", level=1),
    out("from sklearn.feature_extraction.text import CountVectorizer\n"
        "from sklearn.metrics.pairwise import cosine_similarity\n"
        "X = CountVectorizer().fit_transform(\n"
        "    [\"the food was good\", \"the food was not good\"])\n"
        "print(X.shape, round(float(cosine_similarity(X)[0, 1]), 2))",
        ["(2, 5) 0.89", "(2, 5) 0.8", "(2, 5) -1.0", "(2, 4) 1.0"], 0,
        "Each sentence becomes a row of word counts. How many columns differ between the two rows?",
        "The vocabulary is food, good, not, the, was: 5 columns. The dot product is 4 and the lengths are 2 "
        "and sqrt(5), so the cosine is 4 / 4.47 = 0.89. Two sentences with opposite meanings look almost "
        "the same, because 'not' is just one more word in the bag instead of something that flips 'good'.",
        question="Bag-of-words similarity between a sentence and its negation. What does this print?",
        topic="compositionality", level=2),
    mcq("What does the sentence 'Not every student passed the test' tell you?",
        ["At least one student did not pass; the rest is left open",
         "No student passed; the word 'not' applies to each student",
         "Exactly one student failed; all the other students passed",
         "Most students failed; only a small number of them passed"], 0,
        "'Not' is applied to the whole claim 'every student passed'.",
        "The negation covers 'every student passed', and that claim is false as soon as one student does not pass. "
        "Reading 'not' as attached to each student turns the sentence into 'no student passed', which is a "
        "much stronger and different claim. What a negation covers is called its scope.",
        topic="compositionality", level=2),
    fill("'Every student read a book' has two readings. (A) There is one particular book that all of them "
         "read. (B) Each student read some book, possibly a different one for each. With 4 students who read "
         "exactly one book each, what is the largest number of different books reading B allows? Type a "
         "number: ____",
         "4",
         "Under reading B nothing forces two students to share a book.",
         "Reading B lets each of the 4 students have their own book, so up to 4 different books. Reading A "
         "allows only 1. The words are identical: the two readings differ in whether 'a book' is chosen "
         "once for everybody or once per student.",
         diagram="""
reading A              reading B
s1 --\\                 s1 --- book 1
s2 ---+-- one book     s2 --- book 2
s3 ---+                s3 --- book 3
s4 --/                 s4 --- book 4
""",
         topic="compositionality", level=2),
    out("lex = {\"good\": 1, \"bad\": -1, \"tasty\": 1}\n"
        "def bag(s):\n"
        "    return sum(lex.get(w, 0) for w in s.split())\n"
        "def scoped(s):\n"
        "    total, sign = 0, 1\n"
        "    for w in s.split():\n"
        "        total += sign * lex.get(w, 0)\n"
        "        sign = -1 if w == \"not\" else 1\n"
        "    return total\n"
        "s = \"not bad and quite tasty\"\n"
        "print(bag(s), scoped(s))",
        ["0 2", "0 0", "2 2", "2 0"], 0,
        "In scoped(), 'not' changes the sign of the next word only.",
        "bag() adds bad (-1) and tasty (+1) and ignores 'not': 0. scoped() flips the word right after 'not', "
        "so bad counts +1, then the sign returns to +1 for the rest and tasty adds 1: 2. The plain sum "
        "reads clear praise as neutral; giving 'not' a scope, even a crude one-word scope, repairs it.",
        question="Two ways to score a phrase from a word list: add the word scores, or let 'not' act on the "
                 "next word. What does this print?",
        topic="compositionality", level=3),
    tf("Each word has one fixed vector. Adding up the vectors of the words in a sentence gives a representation "
       "that can tell 'Asha paid Ravi' apart from 'Ravi paid Asha'.",
       False,
       "Does a + b + c differ from c + b + a?",
       "Addition does not depend on order, so both sentences get exactly the same sum. A sum or an average of "
       "fixed word vectors is a bag-of-words model in vector form: it keeps what the words are and loses how "
       "they are combined.",
       topic="compositionality", level=3),
    mcq("You want to know whether a model builds meaning from parts or has memorised whole phrases. Its "
        "training data describes coloured shapes; every colour and every shape occurs, but 'blue' never "
        "occurs with 'circle'. Which test set is the most informative?",
        ["Phrases like 'blue circle', whose words were each seen in training but never together",
         "Phrases like 'red square', drawn at random from the same pool as the training data",
         "Phrases like 'green star', whose words were never seen at any point during training",
         "The training phrases themselves, since a perfect score there proves a rule was learned"], 0,
        "Composition means handling a NEW combination of KNOWN parts.",
        "A random split mostly repeats combinations the model has seen, so memorising is enough to pass. "
        "Words never seen at all cannot be handled by any learner, so failure there says nothing. Known "
        "parts in an unseen combination isolate the ability to compose.",
        diagram="""
           square    circle    triangle
red        train     train     train
blue       train     TEST      train
green      train     train     train
""",
        topic="compositionality", level=4),
    # ---------------- entailment ----------------
    mcq("A premise ENTAILS a hypothesis if a person who reads the premise would normally conclude that the "
        "hypothesis is true. What is the relation between this premise and this hypothesis?",
        ["Entailment: mangoes are fruit, so the hypothesis is true whenever the premise is",
         "Contradiction: 'three mangoes' and 'some fruit' are different amounts of food",
         "Neutral: the premise does not tell us whether Asha bought any fruit that day",
         "Neutral: the hypothesis leaves out the market, so it cannot be judged at all"], 0,
        "Suppose the premise is true. Could the hypothesis still be false?",
        "Anyone who bought three mangoes bought some fruit, so the hypothesis follows. A hypothesis may say "
        "less than the premise (it drops the number and the market): entailment needs the hypothesis to be "
        "guaranteed, not to repeat everything.",
        code="""
premise    : Asha bought three mangoes at the market.
hypothesis : Asha bought some fruit.
""",
        lang="text",
        topic="entailment", level=1),
    tf("Premise: 'A man is playing a guitar on a stage.' Hypothesis: 'The man is a famous musician.' The "
       "premise neither guarantees the hypothesis nor rules it out, so the pair is labelled neutral.",
       True,
       "Could the man be famous? Could he be unknown?",
       "A person on a stage with a guitar may be a star or a beginner at a college function. The premise "
       "leaves both open, and that is what neutral means: the hypothesis may or may not be true.",
       topic="entailment", level=1),
    mcq("A hypothesis CONTRADICTS a premise if a person who reads the premise would normally conclude that "
        "the hypothesis is false. Which hypothesis contradicts the premise 'The shop is closed on Sundays'?",
        ["The shop is open on Sundays.",
         "The shop is closed on Mondays.",
         "The shop is not open on Sundays.",
         "The shop sells rice and pulses."], 0,
        "Look for the sentence that cannot be true together with the premise.",
        "A shop cannot be both closed and open on Sundays, so 'open on Sundays' is a contradiction. 'Not open "
        "on Sundays' says the same as the premise (entailment). Mondays and what the shop sells are not "
        "settled by the premise (neutral).",
        topic="entailment", level=1),
    mcq("Premise: 'Kabir planted a tree.' Hypothesis: 'Kabir planted a mango tree.' Which of the three labels (entailment, "
        "contradiction, neutral) fits, and why?",
        ["Neutral: the tree may or may not be a mango tree, so the premise leaves it open",
         "Entailment: a mango tree is a tree, so the hypothesis follows from the premise",
         "Contradiction: 'a tree' and 'a mango tree' cannot describe one and the same plant",
         "Entailment: the label stays the same when the premise and hypothesis swap places"], 0,
        "Suppose the premise is true. What might he have planted?",
        "'He planted a mango tree' entails 'he planted a tree', but not the other way round: it could be a neem. "
        "Entailment runs one way, from the more specific statement to the more general one, so swapping "
        "premise and hypothesis can change the label.",
        analogy="Like squares and rectangles: every square is a rectangle, but being told 'it is a rectangle' does not tell you it is a square.",
        topic="entailment", level=2),
    out("parent = {\"mango\": \"fruit\", \"banana\": \"fruit\", \"fruit\": \"food\"}\n"
        "def up(w):\n"
        "    found = []\n"
        "    while w in parent:\n"
        "        w = parent[w]\n"
        "        found.append(w)\n"
        "    return found\n"
        "def label(p, h):      # 'It is a p.'  then  'It is a h.'\n"
        "    if h == p or h in up(p): return \"entail\"\n"
        "    return \"neutral\" if p in up(h) else \"contradict\"\n"
        "print(label(\"mango\", \"food\"), label(\"fruit\", \"mango\"),\n"
        "      label(\"mango\", \"banana\"))",
        ["entail neutral contradict", "entail entail contradict",
         "neutral entail contradict", "entail neutral neutral"], 0,
        "up(w) lists everything above w in the tree. Check each pair against the two tests in order.",
        "'food' is above 'mango', so a mango is a food: entail. 'mango' is below 'fruit', so a fruit may or "
        "may not be a mango: neutral. 'mango' and 'banana' are neither above nor below each other, and one "
        "thing cannot be both: contradict.",
        question="A toy entailment rule for sentences of the form 'It is a ...', driven by a small hypernym "
                 "tree. What does this print?",
        topic="entailment", level=2),
    fill("An entailment test set has the three labels entailment, contradiction and neutral in equal numbers. "
         "A model that answers 'neutral' for every pair gets what accuracy, to the nearest whole percent? "
         "Type only the number, without the % sign: ____",
         "33",
         "What share of the pairs really are neutral?",
         "One third of the pairs are neutral, so a constant answer is right on 33% of them. This is the floor "
         "to compare against: an accuracy of 40% on a balanced three-way task is barely above doing "
         "nothing.",
         topic="entailment", level=2),
    mcq("A team uses an entailment model to check a chatbot's answer against the document the chatbot was "
        "given. How should the two texts be fed in, and which result is the warning sign?",
        ["Document as premise, answer as hypothesis; warn when the label is not entailment",
         "Answer as premise, document as hypothesis; warn when the label is not entailment",
         "Document as premise, answer as hypothesis; warn only when the label is neutral",
         "Answer as premise, document as hypothesis; warn only when the label is entailment"], 0,
        "Which text is the trusted one that the other must follow from?",
        "The answer should follow from the document, so the document is the premise and the answer is the "
        "hypothesis. Both 'contradiction' (the answer conflicts with the source) and 'neutral' (the answer "
        "adds something the source does not say) mean the answer is unsupported.",
        diagram="""
document  --> premise     \\
                           >-- entailment model --> label
answer    --> hypothesis  /

entailment     : supported
anything else  : flag it
""",
        topic="entailment", level=2),
    mcq("An entailment dataset was built by showing workers a premise and asking them to write one hypothesis "
        "for each label. A classifier that is shown ONLY the hypothesis, never the premise, scores 65% where "
        "chance is 33%. What is the most reasonable conclusion?",
        ["The hypotheses carry label clues from the way they were written, so high scores may be shortcuts",
         "The classifier has learned to rebuild the missing premise from the hypothesis that it is given",
         "The premises are redundant, so later versions of the dataset should leave them out altogether",
         "The result has to be a bug, since no model can beat chance without reading both of the sentences"], 0,
        "Entailment is a relation between two sentences. What can one sentence alone reveal?",
        "Without the premise the relation cannot be judged, so anything above chance comes from habits of the "
        "writers: for example, writing a contradiction by adding 'not' or 'nobody'. These annotation "
        "artefacts let a model score well without comparing the sentences, so a hypothesis-only baseline "
        "should be reported next to the real result.",
        diagram="""
full model      : premise + hypothesis -> label
hypothesis-only :           hypothesis -> label   65%
blind guess     :                         label   33%
""",
        analogy="Like passing a multiple-choice quiz by always picking the longest option: the score is real, the knowledge is not.",
        topic="entailment", level=3),
    out("data = [(\"the man is not asleep\", \"contradict\"),\n"
        "        (\"nobody is in the room\", \"contradict\"),\n"
        "        (\"a person is outdoors\", \"entail\"),\n"
        "        (\"the dog is not small\", \"neutral\"),\n"
        "        (\"the woman is tall\", \"neutral\"),\n"
        "        (\"an animal is moving\", \"entail\")]\n"
        "def guess(h):\n"
        "    w = h.split()\n"
        "    negative = \"not\" in w or \"nobody\" in w\n"
        "    return \"contradict\" if negative else \"entail\"\n"
        "right = sum(guess(h) == y for h, y in data)\n"
        "print(right, round(right / len(data), 2))",
        ["4 0.67", "5 0.83", "3 0.5", "2 0.33"], 0,
        "The premises are not in the data at all. Apply the rule to each hypothesis and compare with its label.",
        "The rule says 'contradict' for the three hypotheses with 'not' or 'nobody' (right on two of them) "
        "and 'entail' for the other three (right on two of them): 4 of 6, or 0.67. A rule that never reads a "
        "premise scores twice the 0.33 of answering one label every time (each label occurs twice here), which is the pattern that reveals artefacts in a "
        "dataset.",
        question="A hypothesis-only rule scored on six labelled hypotheses. What does this print?",
        topic="entailment", level=3),
    tf("If a model scores 90% on an entailment test set, that alone shows it compares the meaning of the "
       "premise with the meaning of the hypothesis.",
       False,
       "What else could produce a high score on one particular test set?",
       "A high score shows that the model found something that predicts the labels in that dataset. It may "
       "be surface patterns, such as negation words in the hypothesis or heavy word overlap, which are "
       "missing or misleading elsewhere. Checking a hypothesis-only baseline and pairs built to break the "
       "shortcuts tells the two apart.",
       topic="entailment", level=3),
    mcq("An entailment model labels premise 'The lawyer was thanked by the doctor', hypothesis 'The lawyer "
        "thanked the doctor' as entailment, and repeats the error on many pairs where the hypothesis reuses "
        "the premise's words. Its accuracy on the standard test set is high. Which evaluation exposes the "
        "problem best?",
        ["A set of high-overlap pairs, built so that half are entailed and half are not",
         "A larger random sample of pairs from the same source as the standard test set",
         "A set of pairs that have no words in common between premise and hypothesis",
         "The standard test set again, scored with F1 per label in place of accuracy"], 0,
        "You need data on which the suspected shortcut gives the wrong answer half the time.",
        "The model seems to treat 'same words' as 'entailed'. In ordinary data, high overlap often does go "
        "with entailment, so a bigger sample or another metric hides the flaw just as well. A set where "
        "overlap is constant and the label varies makes the shortcut worth exactly chance, so any model "
        "leaning on it is exposed.",
        diagram="""
premise    : The lawyer was thanked by the doctor.
hypothesis : The lawyer thanked the doctor.

same words, different thanker  ->  not entailed
model says                     ->  entailment
""",
        topic="entailment", level=4),
    mcq("Which of these steps is a valid entailment, meaning the second sentence must be true whenever the "
        "first one is?",
        ["'No student passed.' so 'No tall student passed.'",
         "'Some student passed.' so 'Some tall student passed.'",
         "'No tall student passed.' so 'No student passed.'",
         "'Every tall student passed.' so 'Every student passed.'"], 0,
        "For each step, try to imagine a class in which the first sentence is true and the second is false.",
        "If nobody passed, then nobody tall passed. The other steps fail: the student who passed may be "
        "short, a short student may have passed, and a short student may have failed. Under 'no', narrowing "
        "the group keeps the truth; under 'some', it does not. A system that learns 'adding a word to the "
        "hypothesis breaks entailment' gets the correct step wrong.",
        topic="entailment", level=4),
    # ---------------- coreference ----------------
    fill("A pronoun takes its meaning from another expression in the text. 'Priya dropped her phone. It "
         "stopped working.' Type the one word naming the thing that 'It' refers to: ____",
         "phone",
         "What stopped working?",
         "'It' points back to 'her phone'. The earlier expression a pronoun points back to is called its "
         "antecedent, and finding it is the simplest case of coreference resolution.",
         topic="coreference", level=1),
    mcq("Coreference resolution groups the expressions in a text (called mentions) that refer to the same "
        "person or thing. Which grouping is right for 'Anita has a bicycle. She rides it to college.'?",
        ["{Anita, She} and {a bicycle, it}",
         "{Anita, it} and {a bicycle, She}",
         "{Anita, a bicycle} and {She, it}",
         "{Anita, She, a bicycle, it} as one group"], 0,
        "Who rides, and what is ridden?",
        "'She' is Anita and 'it' is the bicycle, so there are two groups, one per real-world thing. Each "
        "group is called a cluster, and the thing it stands for is an entity.",
        diagram="""
Anita has a bicycle.   She rides it to college.
[ m1 ]    [   m2    ]  [m3]      [m4]

four mentions, two things: {m1, m3} and {m2, m4}
""",
        analogy="Like several variables that hold a reference to the same object: different names, one thing.",
        topic="coreference", level=1),
    out("mention_entity = {\"Anita\": \"e1\", \"her brother\": \"e2\",\n"
        "                  \"She\": \"e1\", \"him\": \"e2\",\n"
        "                  \"a kite\": \"e3\", \"it\": \"e3\"}\n"
        "clusters = {}\n"
        "for mention, entity in mention_entity.items():\n"
        "    clusters.setdefault(entity, []).append(mention)\n"
        "print(len(clusters), sorted(clusters[\"e2\"]))",
        ["3 ['her brother', 'him']", "6 ['her brother', 'him']",
         "3 ['him', 'her brother']", "2 ['her brother', 'him']"], 0,
        "The loop makes one list per entity id. How many different ids are there?",
        "Six mentions map to three entity ids, so there are 3 clusters. Entity e2 collects 'her brother' and "
        "'him', printed in sorted order. Mentions are pieces of text; entities are the things talked about, "
        "and there are usually far fewer of them.",
        question="Turning a mention-to-entity table into coreference clusters. What does this print?",
        topic="coreference", level=2),
    mcq("'Meera phoned her brothers because they were late.' Which cue lets a system link 'they' to 'her "
        "brothers' and not to 'Meera'?",
        ["Number agreement: 'they' is plural, and 'her brothers' is the only plural mention",
         "Sentence position: a pronoun links to whichever mention comes first in the sentence",
         "Word frequency: 'brothers' is a more common English word than the name 'Meera' is",
         "Capital letters: a pronoun cannot refer to a mention that begins with a capital"], 0,
        "What do 'they' and 'her brothers' have in common that 'Meera' lacks?",
        "A pronoun normally matches its antecedent in number, and in gender where the language marks it. "
        "'Meera' is one person and 'her brothers' is a group, so the plural 'they' points to the group. "
        "Agreement is a cheap filter, not proof: English also uses 'they' for one person whose gender is "
        "unknown or who prefers it.",
        topic="coreference", level=2),
    fill("'The trophy does not fit in the suitcase because it is too big.' Type the one word naming the thing "
         "that 'it' refers to: ____",
         "trophy",
         "Which object being too big would stop the fitting?",
         "Something fails to fit inside a container when the thing is too big, so 'it' is the trophy. If the "
         "sentence ended 'because it is too small', 'it' would be the suitcase.",
         topic="coreference", level=2),
    mcq("Compare 'The trophy does not fit in the suitcase because it is too big' with the same sentence ending "
        "in 'too small'. What makes this pair a harder test than an ordinary pronoun?",
        ["Grammar allows both nouns and one changed word flips the answer, so knowledge of how fitting works is needed",
         "The pronoun 'it' is rare in training text, so a system has seen too few examples to learn how the word behaves",
         "The two nouns differ in number, so the agreement check gives a different answer for each of the two endings",
         "The sentence is too long for a system to keep both nouns in memory until it reaches the pronoun at the end"], 0,
        "Check the usual cues: number, gender, distance. Do any of them separate 'trophy' from 'suitcase'?",
        "Both nouns are singular things, so agreement cannot choose, and distance gives the same answer for "
        "both endings although the right answers differ ('big' -> trophy, 'small' -> suitcase). Only "
        "knowing that large things do not fit into small containers settles it.",
        diagram="""
The trophy does not fit in the suitcase because it is ...

  ... too big.     it = trophy
  ... too small.   it = suitcase
""",
        topic="coreference", level=3),
    out("# (candidate antecedents in text order, correct one)\n"
        "cases = [([\"trophy\", \"suitcase\"], \"trophy\"),  # it is too big\n"
        "         ([\"Asha\"], \"Asha\"),                  # she smiled\n"
        "         ([\"players\", \"umpire\"], \"players\"),  # they cheered\n"
        "         ([\"laptop\", \"bag\"], \"bag\")]          # its zip broke\n"
        "right = sum(c[-1] == gold for c, gold in cases)\n"
        "print(f\"{right}/{len(cases)}\")",
        ["2/4", "3/4", "1/4", "4/4"], 0,
        "c[-1] is the last candidate in the list, the one closest to the pronoun.",
        "The rule picks suitcase (wrong), Asha (right), umpire (wrong) and bag (right): 2/4. Taking the "
        "nearest earlier mention is a common first attempt, and it fails whenever meaning or agreement "
        "points to a candidate further back.",
        question="Scoring the rule 'a pronoun refers to the nearest earlier mention' on four cases. What does "
                 "this print?",
        topic="coreference", level=3),
    tf("A pronoun can only refer to something already mentioned, so English grammar does not allow 'he' to mean "
       "Ravi in 'When he arrived, Ravi ordered tea'.",
       False,
       "Could a speaker say this sentence about Ravi's own arrival?",
       "'He' can be Ravi, and with no other man in the text that is the natural reading. (An earlier sentence "
       "could supply someone else, but the grammar allows Ravi.) A pronoun can come before the "
       "expression it depends on, so a resolver that searches only backwards misses such links.",
       topic="coreference", level=3),
    mcq("A coreference system scores pairs of mentions, then merges everything connected by a link. An "
        "article has a 5-mention cluster for 'Mr Shah' the father and a 4-mention cluster for his son. The "
        "system adds ONE wrong link, between a mention of the father and a mention of the son. What happens?",
        ["All 9 mentions become one entity, since merging by links spreads one error over both clusters",
         "Only the 2 linked mentions are wrong, since each link affects just the one pair that it connects",
         "The 2 clusters stay as they were, since a single link is outvoted by the 7 other mentions",
         "The smaller cluster is dropped, since a mention can belong to only one entity at a time"], 0,
        "If A is linked to B, and B to C, what does the system conclude about A and C?",
        "'Refers to the same thing' is carried along chains of links, so one false link joins two whole "
        "clusters and every fact about the son is now attached to the father. This is why one false merge "
        "can do more damage than one missed link.",
        diagram="""
father: m1 - m2 - m3 - m4 - m5
                        |          <- one wrong link
son   :            m6 - m7 - m8 - m9

after merging: one cluster with 9 mentions
""",
        analogy="Like union-find: one union() call joins two whole sets, not just the two elements you passed in.",
        topic="coreference", level=4),
    mcq("'The doctor asked the nurse to help her with the procedure.' Of the two people mentioned, 'her' can "
        "only be the doctor (the nurse helping the nurse would be 'herself'). Studies of coreference "
        "systems have found some that link 'her' to 'the nurse' in sentences like this. What is the most "
        "likely cause, and a sound check for it?",
        ["Learned links between jobs and gender; test on sentence pairs that differ only in the pronoun",
         "A pronoun too far from its antecedent; test on sentences in which the pronoun comes much earlier",
         "Too few pronouns in the training text; test on a larger random sample of that same text",
         "A wrong part-of-speech tag for 'her'; test the tagger on sentences that have no pronouns"], 0,
        "Would the system make the same choice if the sentence said 'him'?",
        "Text used for training mentions some jobs mostly with 'she' and others mostly with 'he', and a "
        "system can learn that association in place of the sentence's structure. Swapping only the pronoun "
        "keeps everything else fixed: if a system is right with 'him' and wrong with 'her', it is "
        "leaning on the stereotype.",
        topic="coreference", level=4),
    # ---------------- discourse ----------------
    mcq("Connectives are words such as 'so', 'because' and 'but' that say how two parts of a text relate. In "
        "'It rained heavily, so the match was cancelled', what does 'so' tell the reader?",
        ["The rain is the cause and the cancelled match is the result",
         "The cancelled match is the cause and the rain is the result",
         "The rain and the cancelled match are in contrast with each other",
         "The rain started only after the match had been cancelled"], 0,
        "Which event explains the other?",
        "'X, so Y' presents X as the reason and Y as what followed from it. The connective makes the relation "
        "explicit: without it the reader would have to work the link out.",
        topic="discourse", level=1),
    fill("'The food was cold, but the staff were kind.' Type the one word in this sentence that signals a "
         "contrast between its two halves: ____",
         "but",
         "Look at the word that joins the two halves.",
         "'but' tells the reader that the second half goes against what the first half leads them to expect: "
         "a complaint, then praise. A system that reads only 'cold' and 'kind' sees the two opinions and "
         "misses how the writer set one against the other.",
         topic="discourse", level=1),
    tf("'He took the medicine. He felt better.' and 'He felt better. He took the medicine.' contain the same "
       "two sentences, yet readers normally infer a different story from each order.",
       True,
       "In each version, what do you assume happened first, and why?",
       "Readers assume that events are told in the order they happened and look for a link between "
       "neighbours. The first order suggests the medicine worked; the second suggests he felt better "
       "before taking it. Sentence order carries meaning that no single sentence contains.",
       topic="discourse", level=1),
    mcq("Every sentence here is grammatical: 'I bought milk. The moon is far away. Cricket is popular.' Why "
        "does it still fail as a text?",
        ["It is not coherent: nothing links one sentence to the next by cause, time or topic",
         "It is not grammatical: three short sentences in a row break a rule of English",
         "It is not compositional: the words inside each sentence fail to combine into a meaning",
         "It is ambiguous: each of the three sentences has more than one possible sense"], 0,
        "Each sentence is fine alone. Look at what happens between them.",
        "A text is more than a list of good sentences. Coherence means each sentence connects to its "
        "neighbours: it continues a topic, gives a reason, a contrast or the next event. Here no such "
        "relation can be found.",
        analogy="Like a codebase where every function compiles but none calls another: correct parts, no "
                "program.",
        topic="discourse", level=2),
    out("relation = {\"because\": \"cause\", \"so\": \"cause\",\n"
        "            \"but\": \"contrast\", \"however\": \"contrast\",\n"
        "            \"then\": \"sequence\"}\n"
        "text = \"the train was late but i reached on time because i ran\"\n"
        "print([relation[w] for w in text.split() if w in relation])",
        ["['contrast', 'cause']", "['cause', 'contrast']",
         "['contrast', 'cause', 'cause']", "['contrast']"], 0,
        "Scan the sentence left to right and stop at each word that is a key of the dictionary.",
        "'but' maps to contrast and 'because' maps to cause, in the order they occur. One sentence can hold "
        "several relations: reaching on time contrasts with the late train, and running is the reason for "
        "reaching on time.",
        question="Reading the relations signalled by connectives in a sentence. What does this print?",
        topic="discourse", level=2),
    mcq("'Ravi missed the bus. He was late for work.' There is no connective, yet readers understand that "
        "missing the bus caused the lateness. What follows for a system that finds causes by searching for "
        "words like 'because' and 'so'?",
        ["It misses relations like this one, which readers infer from the content alone",
         "It finds this relation anyway, since a full stop acts as a hidden 'because'",
         "It is right to skip this pair, since no relation holds without a connective",
         "It reports too many causes, since any two neighbouring sentences imply one"], 0,
        "Where did you, the reader, get the causal link from?",
        "Many relations between sentences are left implicit: the reader supplies them from knowledge of how "
        "buses and work days go. A keyword search finds only the relations that are marked with a "
        "connective, so its recall is limited by design.",
        topic="discourse", level=2),
    out("def cause_effect(s):\n"
        "    if \" because \" in s:\n"
        "        effect, cause = s.split(\" because \")\n"
        "    else:\n"
        "        cause, effect = s.split(\" so \")\n"
        "    return cause, effect\n"
        "a = cause_effect(\"the road flooded because the drain was blocked\")\n"
        "b = cause_effect(\"the drain was blocked so the road flooded\")\n"
        "print(a == b, a[0])",
        ["True the drain was blocked", "False the road flooded",
         "True the road flooded", "False the drain was blocked"], 0,
        "In 'X because Y', which half is the cause? Ask the same for 'X so Y'.",
        "'A because B' puts the effect first and the cause second, while 'B so A' puts the cause first. The "
        "function swaps the halves for 'because', so both sentences give (cause, effect) = ('the drain was "
        "blocked', 'the road flooded'). A rule such as 'the first clause is the cause' would get one of them "
        "backwards.",
        question="Extracting (cause, effect) from two sentences that describe the same events with different "
                 "connectives. What does this print?",
        topic="discourse", level=3),
    mcq("A summariser builds a summary by copying sentences 1, 4 and 9 of an article. Sentence 4 is 'However, "
        "he refused the offer.' Readers find the summary confusing. Which discourse problem is the cause?",
        ["'However' and 'he' lean on sentences that were left out, so the contrast and the person are unknown",
         "Copied sentences stop being grammatical once they are moved, so sentence 4 no longer reads as English",
         "Sentence 4 is too short to carry information, so the summariser should copy only long sentences",
         "The word 'refused' has two senses, so readers cannot tell which of them the writer meant here"], 0,
        "What does a reader need in order to understand 'However' and 'he'?",
        "'However' marks a contrast with something said just before, and 'he' needs an antecedent. Their "
        "anchors were in the sentences just before, which the summary dropped. Sentences in a text depend on their "
        "neighbours, so lifting them out can break connectives and pronouns even when each sentence is "
        "grammatical.",
        diagram="""
article : s1  s2  s3  s4  s5  s6  s7  s8  s9
summary : s1          s4                  s9
                      |
        "However, he ..." points back to dropped text
""",
        topic="discourse", level=3),
    mcq("A question-answering system over medicine leaflets splits each leaflet into small chunks and "
        "retrieves single chunks. One retrieved chunk reads 'However, this should not be given to children "
        "under five.' The system then attaches the warning to the wrong medicine. What is the underlying "
        "problem, and the better fix?",
        ["The chunk depends on earlier text ('this', 'however'); store each chunk with its heading or with references resolved",
         "The chunk is too short for the embedding model; pad every chunk with spaces up to the model's full input length",
         "The chunk holds a negation that retrieval cannot read; remove all sentences with 'not' before building the search index",
         "The chunk scored too high in retrieval; lower the similarity threshold so that fewer chunks are ever returned"], 0,
        "Read the chunk as if it were the only text you had. What can you not tell?",
        "'this' points to a medicine named earlier and 'However' contrasts with an earlier statement. Cut "
        "away from that context, the chunk no longer says which medicine it is about. Keeping the section "
        "title with the chunk, or replacing 'this' with the name it refers to before indexing, makes each "
        "chunk readable alone.",
        diagram="""
leaflet section "Syrup A"
  chunk 1: Syrup A eases a dry cough ...
  chunk 2: However, this should not be given ...
              ^
     retrieved alone: which medicine is "this"?
""",
        analogy="Like a log line that says 'retrying it': useless without the lines that came before.",
        topic="discourse", level=4),
    # ---------------- similarity-relatedness ----------------
    mcq("Two words are SIMILAR if they name nearly the same kind of thing (coffee and tea are both hot "
        "drinks). Two words are merely RELATED if they go together without being alike (coffee and cup). "
        "Which pair is related but not similar?",
        ["doctor and hospital",
         "doctor and surgeon",
         "scooter and bicycle",
         "mango and banana"], 0,
        "For each pair ask: are these two the same kind of thing?",
        "A doctor is a person and a hospital is a building: they belong together but are different kinds of "
        "thing. Doctor and surgeon are both medical professionals, a scooter and a bicycle are both "
        "two-wheelers, a mango and a banana are both fruits, so those pairs are similar.",
        topic="similarity-relatedness", level=1),
    mcq("A grocery app must suggest a replacement when 'tea' is out of stock. Which relation between words "
        "should the suggestion be based on?",
        ["Similarity: offer another item of the same kind, such as coffee",
         "Relatedness: offer an item often bought with tea, such as a cup",
         "Part-whole: offer something that tea is made from, such as leaves",
         "Popularity: offer whichever item sells the most, such as rice"], 0,
        "A replacement has to do the same job as the missing item.",
        "A replacement must be the same kind of thing, which is similarity. A cup is strongly related to tea "
        "but cannot be drunk. Relatedness is the right basis for a different feature: 'people also bought'.",
        analogy="Similar items share a shelf in the supermarket; related items share a recipe.",
        topic="similarity-relatedness", level=1),
    mcq("Word embeddings learned from which words occur near which tend to place 'coffee' close to 'tea', "
        "'cup' and 'cafe' alike. What does a high cosine between two such vectors tell you?",
        ["The words are used in overlapping contexts, which mixes similarity with relatedness",
         "The words are synonyms, since only words with the same meaning share their contexts",
         "The words are spelled alike, since such vectors are built from a word's characters",
         "The words are equally frequent, since cosine compares how often two words occur"], 0,
        "What did training look at: meanings, or neighbours?",
        "Training rewards vectors that predict a word's neighbours, so anything that shares contexts ends up "
        "close: near-synonyms, items of the same kind, and things that simply go together. A high cosine "
        "means 'associated', and an application that needs strict similarity has to filter further.",
        diagram="""
            nearest neighbours of "coffee"
  tea        same kind of thing        (similar)
  espresso   a kind of coffee          (similar)
  cup        used with it              (related)
  cafe       where it is served        (related)
""",
        topic="similarity-relatedness", level=2),
    out("import numpy as np\n"
        "v = {\"coffee\": np.array([4., 3., 0.]),   # toy vectors, set by hand\n"
        "     \"tea\": np.array([3., 4., 0.]),\n"
        "     \"cup\": np.array([0., 3., 4.])}\n"
        "def cos(a, b):\n"
        "    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))\n"
        "print(round(float(cos(v[\"coffee\"], v[\"tea\"])), 2),\n"
        "      round(float(cos(v[\"coffee\"], v[\"cup\"])), 2))",
        ["0.96 0.36", "24.0 9.0", "0.96 0.0", "1.0 0.36"], 0,
        "All three vectors have length 5. Work out each dot product, then divide.",
        "coffee . tea = 12 + 12 = 24 and coffee . cup = 9. Each length is 5, so the cosines are 24 / 25 = "
        "0.96 and 9 / 25 = 0.36. In these toy vectors 'cup' still scores above zero with 'coffee': related "
        "words share part of their contexts, so their similarity is lower but not absent.",
        question="Cosine similarity of 'coffee' with a similar word and with a related word, using small "
                 "hand-set vectors. What does this print?",
        topic="similarity-relatedness", level=2),
    mcq("A writing assistant suggests replacement words by taking the nearest neighbours of a word's "
        "embedding. For 'increase' it suggests 'decrease'. Why does this happen, and what is a sound fix?",
        ["Opposites occur in the same contexts, so their vectors are close; filter suggestions with a list of known opposites",
         "Opposites have vectors that point in opposite directions; pick the neighbours with the most negative cosine instead",
         "Opposites are rare words with poorly trained vectors; raise the minimum word frequency used to build the vocabulary",
         "Opposites share most of their letters, so their vectors are close; compare only words that start with other letters"], 0,
        "'Prices will ____ next month.' Which words fit the blank?",
        "'increase' and 'decrease' fill the same slots in sentences, so context-based vectors put them close "
        "together: opposites differ in one feature and agree in the rest. Nearest neighbours are therefore "
        "unsafe as synonyms. A lexical resource that lists opposites, or an entailment check on the "
        "rewritten sentence, removes them.",
        topic="similarity-relatedness", level=3),
    out("human = {\"coffee-tea\": 9, \"coffee-cup\": 4, \"hot-cold\": 2}\n"
        "model = {\"coffee-tea\": 0.8, \"coffee-cup\": 0.7, \"hot-cold\": 0.9}\n"
        "pairs = sorted(human)\n"
        "agree = sum((human[a] > human[b]) == (model[a] > model[b])\n"
        "            for i, a in enumerate(pairs) for b in pairs[i + 1:])\n"
        "total = len(pairs) * (len(pairs) - 1) // 2\n"
        "print(agree, \"of\", total)",
        ["1 of 3", "2 of 3", "3 of 3", "0 of 3"], 0,
        "Take the word pairs two at a time and ask: do the human and the model put them in the same order?",
        "People rank coffee-tea > coffee-cup > hot-cold for similarity. The model ranks hot-cold > coffee-tea "
        "> coffee-cup. They agree only on coffee-tea being above coffee-cup: 1 of 3 comparisons. The model "
        "is marked down because it scores the opposites as the most similar pair of all.",
        question="Comparing a model's cosine scores with human similarity ratings (0 to 10) by counting the "
                 "pairs of rows they order the same way. What does this print?",
        topic="similarity-relatedness", level=3),
    tf("A cosine similarity of 0.8 between the embeddings of 'coffee' and 'cup' shows that either word can "
       "replace the other in a sentence.",
       False,
       "Try it: 'She drank a hot cup of cup.'",
       "A high cosine shows that two words keep the same company, which is true of words that merely go "
       "together. Replaceability needs similarity in the strict sense, and has to be checked in another "
       "way, such as a substitution test or a resource that lists synonyms.",
       topic="similarity-relatedness", level=3),
    mcq("A shopping site uses one embedding model for two features: (a) 'bought together' suggestions and (b) "
        "merging duplicate listings. Feature (b) merges 'phone case' with 'phone charger'. What is the best "
        "diagnosis?",
        ["The vectors capture relatedness, which suits (a); merging needs strict similarity, so (b) must be tuned and tested on true duplicate pairs",
         "The vectors are too short, which hurts both features; doubling the number of dimensions will pull cases and chargers apart in feature (b)",
         "The vectors capture spelling, which suits neither feature; both of them should switch to exact string matching on the product titles",
         "The vectors are right for both features; the merge is correct, since a case and a charger are near-duplicates for most of the buyers"], 0,
        "Which of the two features is happy when 'case' and 'charger' come out close?",
        "Accessories for the same phone share contexts and buyers, so an association-style embedding puts "
        "them close: ideal for suggestions, wrong for deciding that two listings are the same product. The "
        "two features need different notions of closeness, so the duplicate detector needs its own "
        "threshold or model, evaluated on labelled duplicate and non-duplicate pairs.",
        topic="similarity-relatedness", level=4),
    # ---------------- contextual-meaning ----------------
    fill("A static embedding table holds 1 vector for the word 'bank'. A contextual model instead computes a "
         "vector for each occurrence of a word, from the sentence around it. An article contains 'bank' 5 "
         "times. How many vectors for 'bank' does the contextual model produce for this article? Type a "
         "number: ____",
         "5",
         "One vector per ... what?",
         "A contextual model produces one vector per occurrence, so 5 occurrences give 5 vectors, each shaped "
         "by its own sentence. The static table would hand back the same single vector all 5 times.",
         diagram="""
static     : bank -> [one vector]            (looked up)

contextual : "... river bank ..."  -> vector 1
             "... bank loan ..."   -> vector 2
             "... bank account ..."-> vector 3   (computed)
""",
         topic="contextual-meaning", level=1),
    tf("With a contextual model, the vectors of 'bat' in sentences about cricket tend to lie closer to one "
       "another than to the vectors of 'bat' in sentences about the animal.",
       True,
       "The vector of an occurrence is computed from its sentence. What do cricket sentences share?",
       "Each occurrence's vector absorbs its context, and occurrences used in the same sense have similar "
       "contexts, so they tend to group together. Senses are not listed anywhere in the model: they show "
       "up as regions in the space of occurrence vectors.",
       topic="contextual-meaning", level=1),
    out("import numpy as np\n"
        "labelled = {\"s1 river\": np.array([0.9, 0.1]),\n"
        "            \"s2 loan\": np.array([0.2, 0.8]),\n"
        "            \"s3 river\": np.array([0.8, 0.3])}\n"
        "new = np.array([0.1, 0.9])    # 'bank' in a new sentence\n"
        "def cos(a, b):\n"
        "    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))\n"
        "best = max(labelled, key=lambda k: cos(new, labelled[k]))\n"
        "print(best, round(float(cos(new, labelled[best])), 2))",
        ["s2 loan 0.99", "s2 loan 0.74", "s3 river 0.45", "s1 river 0.22"], 0,
        "Which labelled vector points in nearly the same direction as [0.1, 0.9]?",
        "The new vector is large in its second coordinate, like 's2 loan' ([0.2, 0.8]) and unlike the two "
        "river vectors. Their cosine is 0.74 / (0.906 x 0.825) = 0.99. Labelling a new occurrence with the "
        "sense of its nearest labelled occurrence is a simple and effective way to disambiguate with "
        "contextual vectors.",
        question="Choosing a sense for a new occurrence of 'bank' by finding the nearest labelled occurrence "
                 "(toy 2-number vectors). What does this print?",
        topic="contextual-meaning", level=2),
    tf("A contextual model keeps a numbered list of senses for every word and, for each sentence, looks up "
       "which sense on the list applies.",
       False,
       "Is the output for an occurrence a label or a vector?",
       "No list of senses is stored. The model computes a vector for each occurrence from its context, and "
       "meaning varies smoothly across those vectors. To get a dictionary-style sense label you still need "
       "something extra, such as labelled examples or sense definitions to compare with.",
       topic="contextual-meaning", level=2),
    mcq("A team labels occurrences of 'bank' by comparing contextual vectors with labelled examples. Accuracy "
        "is high for the money sense and the river-side sense, and poor for the rare sense in 'a bank of "
        "switches'. What is the most likely reason?",
        ["Rare senses have few examples in the training text and in the labelled set, so they are represented less reliably",
         "Rare senses share one vector with the common sense, since a contextual model stores a single vector for each word",
         "Rare senses occur only in long sentences, which a contextual model cannot read beyond the first few of the words",
         "Rare senses are absent from the tokenizer's vocabulary, so the word is replaced by an unknown token in such uses"], 0,
        "How much evidence did the model, and the labelled set, ever see for that sense?",
        "What a model learns about a usage grows with how often it has seen it. Uncommon senses tend to get "
        "vectors that sit near the dominant sense, and they have few labelled neighbours to match. The "
        "uneven spread of senses that makes the most-frequent-sense baseline strong also tends to make rare "
        "senses a weak spot of contextual models.",
        analogy="Like a class with ten training images among thousands: the model has very little to go on.",
        topic="contextual-meaning", level=3),
    mcq("A support system retrieves the stored sentence whose embedding is closest to a user's claim. For 'The "
        "charger is covered by warranty' it returns 'The charger is not covered by warranty' with a very "
        "high similarity. What does this illustrate?",
        ["Sentence vectors tend to reflect shared topic and wording more than a negation, so close does not mean agreeing",
         "Sentence vectors give a negated sentence a cosine of exactly -1, so this system must have a sign error in its code",
         "Sentence vectors ignore all words except nouns, so only 'charger' and 'warranty' were being compared",
         "Sentence vectors cannot be compared across different lengths, so the extra word 'not' broke the score"], 0,
        "How many words do the two sentences share, and how many differ?",
        "The two sentences are about the same thing in nearly the same words, and embeddings tend to reward "
        "that far more than they penalise one small word that reverses the claim. Similarity search finds "
        "text on the same subject; whether that text agrees with the query needs a second check, such as an "
        "entailment model or a reranker that reads both sentences together.",
        topic="contextual-meaning", level=3),
    out("a = \"the fee is 500 rupees\".split()\n"
        "b = \"the fee is 5000 rupees\".split()\n"
        "shared = set(a) & set(b)\n"
        "either = set(a) | set(b)\n"
        "print(len(shared), len(either),\n"
        "      round(len(shared) / len(either), 2))",
        ["4 6 0.67", "4 5 0.8", "5 5 1.0", "3 6 0.5"], 0,
        "'500' and '5000' are different words. Count the words in both sentences, then the words in either.",
        "Four words are shared (the, fee, is, rupees) and six distinct words occur overall, so the overlap is "
        "4 / 6 = 0.67. The sentences look alike although one fee is ten times the other: to a text model a "
        "number is one or more tokens like any other, and how big it is tends to be captured less reliably than what the "
        "sentence is about. Amounts deserve an explicit check.",
        question="Word overlap between two sentences whose amounts differ tenfold. What does this print?",
        topic="contextual-meaning", level=3),
    mcq("You collect the contextual vectors of 500 occurrences of 'bank' and cluster them into 2 groups, "
        "hoping for 'money' and 'river side'. Instead, one cluster holds 'bank' at the start of a sentence "
        "and the other holds all the rest. What is the right lesson?",
        ["The vectors encode position and grammar as well as sense, and clustering follows whichever variation is largest",
         "The vectors hold no information about sense, so a contextual model cannot separate the senses of any word",
         "The vectors are static after all, since two clusters means the model stores exactly two vectors for the word 'bank'",
         "The vectors need more clusters, since asking for 500 groups is certain to recover the two senses cleanly"], 0,
        "A clustering algorithm does not know which difference you care about.",
        "A contextual vector carries everything the model found useful: position, grammatical function, "
        "topic and sense together. Unsupervised clustering splits along the strongest of these, which need "
        "not be sense. Check clusters against a small labelled sample, and use labelled examples per sense "
        "when it is the sense distinction you need.",
        diagram="""
hoped for :  { money uses }      { river-side uses }

got       :  { sentence-initial uses }  { all the rest }
""",
        topic="contextual-meaning", level=4),
    mcq("A team says its sentence encoder 'handles negation' because it scores well on a large general "
        "benchmark. Which evaluation tests that claim most directly?",
        ["Pairs of sentences that differ only by a negation, checking that the outputs change as they should",
         "The same general benchmark run three more times, checking that the average score stays about the same",
         "A benchmark made of much longer documents, checking that the score does not fall as inputs grow",
         "Sentences with each negation word removed, checking that the score on them is at least as high"], 0,
        "How many items in a general benchmark actually turn on a negation?",
        "In a general benchmark few items depend on a negation, so a model can ignore 'not' and still score "
        "well. Minimal pairs hold everything fixed except the negation, so the score on them measures "
        "exactly that ability. The same design works for numbers and for rare senses.",
        analogy="Like a unit test that changes one input and asserts that the output changes: an aggregate "
                "pass rate cannot show that one particular branch works.",
        topic="contextual-meaning", level=4),
]
