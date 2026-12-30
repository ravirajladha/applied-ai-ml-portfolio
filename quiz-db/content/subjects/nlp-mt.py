from helpers import mcq, tf, out, fill, lesson

SUBJECT = "nlp-mt"

TOPICS = [
    ("why-hard", "Why translation is hard"),
    ("parallel-alignment", "Parallel data and word alignment"),
    ("statistical-mt", "Statistical MT: faithfulness times fluency"),
    ("encoder-decoder", "The encoder-decoder and its bottleneck"),
    ("soft-alignment", "Attention as soft alignment"),
    ("decoding", "Decoding: greedy, beam search and length"),
    ("rare-words", "Sub-words, names and rare words"),
    ("evaluation", "Evaluating translation: BLEU, chrF and people"),
    ("low-resource", "Low-resource and Indian-language translation"),
    ("failure-modes", "Failure modes and how to catch them"),
]

LESSONS = {
    "why-hard": lesson(
        "Translation looks like swapping words, but languages differ in word order, in how much one word "
        "carries, and in what they leave unsaid. Knowing where they differ tells you what a translation "
        "system has to learn.",
        ["Word order differs: English puts the verb before the object (subject-verb-object), Hindi puts "
         "it last (subject-object-verb), so words must be moved as well as replaced.",
         "One word can need several words in the other language, and a word can have no counterpart at "
         "all: Hindi has no word for 'the'.",
         "Many words are ambiguous: one source word can need different target words, and only the "
         "context says which.",
         "Morphology is the way a word changes its form. A Hindi verb often changes with the gender "
         "of its subject, so the right ending depends on another word in the sentence.",
         "Idioms mean something other than their words, and most sentences have several correct "
         "translations, so there is no single right answer to copy."],
        example="""
English:  Sita    reads   a   book
          subject verb        object

Hindi:    Sita    kitab   padhti  hai
gloss:    Sita    book    reads   is
          subject object  verb

'a' is left out here; 'reads' became two words.
""",
        lang="text",
        trap="Translating word by word in the source order. Every word can be right and the sentence still "
             "wrong: order, endings and idioms belong to the whole sentence, not to single words."),
    "parallel-alignment": lesson(
        "A translation system learns from examples: the same sentence written in two languages. Word "
        "alignment says which words in such a pair translate each other, and it is how a system finds "
        "word meanings without a dictionary.",
        ["A parallel corpus is a collection of sentence pairs: each source sentence is stored with its "
         "translation.",
         "A word alignment is a set of links between the words of a pair. One word may link to several "
         "words, and links cross when the word order differs.",
         "A word with no counterpart on the other side is left unlinked. This is called a null alignment.",
         "The links are rarely marked by hand. They are estimated from co-occurrence: words that keep turning up in "
         "each other's sentence pairs are probably translations.",
         "More parallel data helps because a rare word must be seen in several different pairs before "
         "its translation stands out from coincidence."],
        example="""
          yeh   mera  ghar  hai
This       x
is                           x
my               x
house                  x

yeh mera ghar hai = this my house is
'is' moves last: its link crosses those of my and house.
""",
        lang="text",
        trap="Expecting one link per word. Real pairs have one-to-many links, unlinked words and crossing "
             "links, and a pair that is not a true translation teaches wrong links."),
    "statistical-mt": lesson(
        "Before neural networks, many translation systems were built from counts and split the job in "
        "two: stay faithful to the source, and sound fluent in the target. That split still explains how "
        "translations go wrong today.",
        ["The noisy-channel idea scores a candidate translation as translation model x language model "
         "and picks the candidate with the highest product.",
         "The translation model measures faithfulness: how well the candidate's words match the source "
         "words. It is learned from parallel data.",
         "The language model measures fluency: how likely the candidate is as a sentence of the target "
         "language. It needs only target-language text, which is plentiful.",
         "Phrase-based systems translate short runs of words as units, not single words, which captures "
         "idioms and local word order.",
         "Neither score is enough alone: faithfulness without fluency gives word salad, and fluency "
         "without faithfulness gives a nice sentence that says something else."],
        example="""
# Hindi: paani thanda hai   (water cold is)
# candidate: (faithfulness, fluency)
cands = {"water cold is": (0.5, 0.01),
         "the water is cold": (0.4, 0.3)}
for text, (tm, lm) in cands.items():
    print(text, "->", round(tm * lm, 3))
# water cold is -> 0.005
# the water is cold -> 0.12
""",
        trap="Thinking the language model checks the meaning. It never sees the source, so on its own it "
             "prefers any fluent sentence, including one that says the wrong thing."),
    "encoder-decoder": lesson(
        "A neural translation model is two networks joined together: an encoder that reads the source "
        "sentence and a decoder that writes the target one token at a time. The same shape is used for "
        "summarising and speech recognition.",
        ["The encoder turns the source sentence into vectors (lists of numbers). The decoder predicts "
         "the next target token from them and from the tokens written so far.",
         "The decoder stops when it produces a special end token, so the output can be shorter or "
         "longer than the input.",
         "In training, the decoder is given the reference translation's earlier tokens as its history "
         "(teacher forcing) and is scored on predicting each next token.",
         "The first designs passed one fixed-size vector from encoder to decoder. A long sentence does "
         "not fit, and its details get lost: this is the bottleneck.",
         "Attention removed the bottleneck by letting the decoder look at every source position at "
         "every step."],
        example="""
source: yeh mera ghar hai   (this my house is)
              |
         [ ENCODER ] --> one vector --+
                                      v
<s> ----------------------> [ DECODER ] -> This
<s> This -----------------> [ DECODER ] -> is
<s> This is --------------> [ DECODER ] -> my
<s> This is my -----------> [ DECODER ] -> house
<s> This is my house -----> [ DECODER ] -> </s>
""",
        lang="text",
        trap="Testing a single-vector model on short sentences only. It can translate 8-word sentences "
             "well and still garble the end of a 40-word one, so look at quality by sentence length."),
    "soft-alignment": lesson(
        "Attention lets the decoder look back at the source words while it writes each target word. The "
        "weights it uses form a table that can be read much like a word alignment, which makes it a "
        "handy window into a translation.",
        ["At each output step the decoder gives every source position a weight. The weights of one "
         "step are never negative and add up to 1.",
         "A large weight suggests 'this source word matters for the word being written now', so the "
         "table of weights acts as a soft alignment.",
         "Soft means the weight can be shared: an output word that translates two source words spreads "
         "its weight over both.",
         "The table has one row per output token and one column per source token. Peaks that leave the "
         "diagonal show that words were reordered.",
         "The model learns these weights from sentence pairs alone; nobody supplies alignments."],
        example="""
Hindi: bacche   cricket khelte hain
gloss: children cricket play   are

           bacche cricket khelte hain
Children    0.8    0.1     0.1   0.0
play        0.0    0.1     0.5   0.4
cricket     0.1    0.7     0.2   0.0

'play' looks at 'khelte' and 'hain'; each row sums to 1.
""",
        lang="text",
        trap="Treating attention as a guaranteed alignment. It is a by-product of training: a peak usually "
             "marks the translated word, but weight also lands on neighbours or punctuation. Use it as a "
             "clue, not as proof."),
    "decoding": lesson(
        "The model gives probabilities for the next word; decoding is the search for a whole output "
        "sentence with a high probability. How you search changes the translation you get, and its "
        "length.",
        ["A translation's probability is the product of its step probabilities, or equally the sum of "
         "their logs.",
         "Greedy search takes the most probable word at each step and never goes back, so one tempting "
         "early word can lock in a poor sentence.",
         "Beam search keeps the best few partial translations (the beam width) alive at each step. It "
         "costs more and usually finds a higher-scoring output, though not always the best one.",
         "Every extra word multiplies in another number below 1, so raw scores favour short outputs.",
         "Length normalisation divides the log score by the output length (often raised to a power), "
         "so hypotheses of different lengths are compared fairly."],
        example="""
import math
short = [0.4]              # a one-word output
full = [0.7, 0.5, 0.9]     # a three-word output
for name, p in (("short", short), ("full", full)):
    total = sum(math.log(x) for x in p)
    print(name, round(total, 2), round(total / len(p), 2))
# short -0.92 -0.92
# full -1.16 -0.39
# raw log score prefers short; per word, full wins
""",
        trap="Comparing hypotheses of different lengths by raw probability. The shorter one often "
             "wins unfairly, so beam search without length normalisation tends to return clipped translations."),
    "rare-words": lesson(
        "Names, numbers, compounds and inflected forms are rare, yet they carry much of what a sentence "
        "says. How a system handles words it has barely seen decides whether a translation is usable.",
        ["With a fixed word vocabulary, any word outside it becomes one unknown token, and the decoder "
         "cannot tell which word it was.",
         "Sub-word units split a rare word into smaller known pieces, so an unseen word can still be "
         "read and written piece by piece.",
         "Names and numbers are mostly copied or transliterated (rewritten by sound in the other "
         "script), not translated by meaning.",
         "Languages with rich morphology have many forms of each word. Shared pieces (a stem plus an "
         "ending) let a model reuse what it learned from the other forms.",
         "Text that must survive exactly, such as amounts and codes, can be swapped for placeholders "
         "before translation and restored afterwards."],
        example="""
vocab = {"flight", "to", "is", "late"}
src = "flight to Coimbatore is late".split()
print([w if w in vocab else "<unk>" for w in src])
# ['flight', 'to', '<unk>', 'is', 'late']
pieces = ["Co", "imb", "atore"]    # a sub-word split
print("".join(pieces))             # Coimbatore
""",
        trap="Translating a name by its meaning. 'Asha' as a person must stay Asha and not become 'hope'. "
             "Compare the names, numbers and codes in the output with the source."),
    "evaluation": lesson(
        "You cannot improve a translation system without a way to score it. BLEU is the classic "
        "automatic score; computing it by hand shows both why it is useful and what it cannot see.",
        ["An n-gram is a run of n words. BLEU counts how many of the output's n-grams also occur in a "
         "human reference translation, which is a precision.",
         "Counts are clipped: a word is credited at most as many times as it occurs in the reference, "
         "so repeating a matching word does not help.",
         "Precision alone rewards very short outputs, so BLEU multiplies by a brevity penalty: "
         "exp(1 - r/c) when the output length c is below the reference length r, otherwise 1.",
         "BLEU matches surface words. A correct synonym or another valid word order scores low, and "
         "one reference is only one of many good translations.",
         "chrF scores character n-grams, so a right stem with a wrong ending gets partial credit. "
         "People still judge adequacy (meaning kept) and fluency (reads well)."],
        example="""
from collections import Counter
import math
cand = "rain rain tomorrow".split()
ref = "heavy rain is likely tomorrow".split()
c, r = Counter(cand), Counter(ref)
hit = sum(min(c[w], r[w]) for w in c)
print(hit, len(cand))                      # 2 3
bp = math.exp(1 - len(ref) / len(cand))
print(round(bp, 3))                        # 0.513
""",
        trap="Reading BLEU as 'percent correct'. It measures overlap with one reference, means something "
             "only over a whole test set, and cannot be compared across test sets or tokenisations."),
    "low-resource": lesson(
        "Most language pairs have little translated text to learn from. Many Indian languages are in "
        "this position, so the practical question is how to borrow strength from other data.",
        ["Low-resource describes the data, not the speakers: a language with crores of speakers can "
         "still have few translated sentence pairs.",
         "Transfer: train together with a related, better-resourced language. Shared words, grammar and "
         "sub-word pieces let the small pair reuse what the large one taught.",
         "Back-translation turns target-language text into training pairs: a reverse model translates "
         "it into the source language, giving a machine-made source with a human-written target.",
         "A multilingual model serves many languages with one set of weights, is usually told the "
         "wanted output language by a tag, and shares knowledge across languages.",
         "Scripts matter: related languages written in different scripts have almost no tokens in "
         "common until text is mapped to a common script (transliteration)."],
        example="""
Goal: an English -> Hindi model, few sentence pairs

Hindi-only text:   yeh rasta band hai   (human-written)
        |          this road closed is
  reverse model (Hindi -> English), imperfect
        v
machine English:   this road closed is

New training pair:
  source  this road closed is    (machine-made, noisy)
  target  yeh rasta band hai     (clean)
""",
        lang="text",
        trap="Back-translating the wrong side. The human-written text must be the target, so that the "
             "model learns to produce clean output; noise on the source side is tolerated far better."),
    "failure-modes": lesson(
        "A translation system fails in ways a reader cannot see without knowing the source language. "
        "Naming the common failures tells you what to check before anyone relies on the output.",
        ["Fluent is not faithful: neural output usually reads well even when a negation, a number or a "
         "name is wrong.",
         "Content can be dropped (under-translation) or repeated (over-translation). Comparing lengths "
         "and looking for repeated phrases catches many cases.",
         "A hallucination is fluent output with little relation to the source. It is most common on "
         "noisy, very short or out-of-domain input.",
         "Some choices are not in the source at all: English 'you' must become informal 'tum' or polite "
         "'aap' in Hindi, and the model fills the gap with what was frequent in training.",
         "Domain shift: a model trained on news does worse on medical or legal text, where familiar "
         "words carry special meanings."],
        example="""
source : mujhe paani chahiye   (to-me water wanted)
correct: I want water

fluent but wrong : I want tea
dropped content  : I want
repeated content : I want water water water
hallucination    : Thank you for watching

Every output is English; only the source shows the error.
""",
        lang="text",
        trap="Trusting fluency. A smooth sentence feels correct, so errors in neural output slip past "
             "readers. Check numbers, names and negations against the source, and have a speaker review "
             "high-stakes text."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ why-hard
    mcq("English orders a sentence as subject-verb-object (SVO); Hindi as subject-object-verb (SOV). 'I "
        "drink tea' is 'main chai peeta hoon' (word for word: I tea drink am). Besides replacing each word, what must a translation "
        "system do to get the Hindi sentence?",
        ["Move the verb to the end of the sentence",
         "Move the subject to the end of the sentence",
         "Drop the object, since Hindi leaves it out",
         "Put the helping word 'hoon' in first place"], 0,
        "Compare where 'drink' sits in the two sentences.",
        "English says I-drink-tea, Hindi says I-tea-drink: the verb goes last. Translation is therefore "
        "replacing words and reordering them, and the amount of reordering depends on the language pair. "
        "(The speaker here is a man; a woman says 'peeti hoon'.)",
        diagram="""
English:  I     drink   tea
          S     V       O

Hindi:    main  chai    peeta hoon
gloss:    I     tea     drink am
          S     O       V
""",
        topic="why-hard", level=1),
    tf("One sentence can have several different translations that are all correct.", True,
       "Think of two good human translators working on the same sentence.",
       "'mera naam Ravi hai' (my name Ravi is) can be 'My name is Ravi' or 'I am called Ravi'. Both keep "
       "the meaning. Translation has no single right answer, which matters later for how systems are "
       "trained and scored.",
       topic="why-hard", level=1),
    out('en = "I drink tea".split()\nhi = "main chai peeta hoon".split()\nprint(len(en), len(hi))',
        ["3 4", "3 3", "4 4", "4 3"], 0,
        "split() cuts at spaces. Count the words on each side.",
        "The English sentence has 3 words and the Hindi one has 4, because 'drink' became the two words "
        "'peeta hoon'. A translation need not have the same number of words as its source, so a system "
        "cannot simply produce one output word per input word.",
        question="An English sentence and its Hindi translation (main chai peeta hoon = I tea drink am). "
                 "What does this print?",
        topic="why-hard", level=1),
    out('words = {"I": "main", "drink": "peeta hoon", "tea": "chai"}\n'
        'out = [words[w] for w in "I drink tea".split()]\nprint(" ".join(out))',
        ["main peeta hoon chai", "main chai peeta hoon", "chai peeta hoon main", "main peeta chai hoon"], 0,
        "The loop walks through the English words in English order.",
        "Each word is looked up correctly, but the English order is kept, so the verb lands in the "
        "middle: 'main peeta hoon chai'. The correct Hindi is 'main chai peeta hoon'. A dictionary gives "
        "the words; it does not give the order.",
        question="A word-for-word translator (the correct Hindi is 'main chai peeta hoon' = I tea drink "
                 "am). What does this print?",
        topic="why-hard", level=2),
    tf("If two languages order their words in the same way, replacing each word by a dictionary "
       "translation always gives a correct translation.", False,
       "Is word order the only thing that differs between languages?",
       "Order is only one difficulty. A word with several meanings still needs the right one for this "
       "sentence, word endings have to agree with other words, and an idiom such as 'break the ice' "
       "means something other than its words.",
       analogy="Like assembling furniture with every part in the right place but some parts from another "
               "model: the layout is right, and it still does not hold together.",
       topic="why-hard", level=2),
    mcq("Hindi 'kal' means both 'yesterday' and 'tomorrow'. 'main kal aaya' = I kal came. 'main kal "
        "aaunga' = I kal will-come. How can a system choose the right English word for 'kal'?",
        ["From the tense of the verb in the same sentence",
         "From how often each meaning occurs in everyday use",
         "By always taking the first dictionary entry",
         "From the number of words in the sentence"], 0,
        "Which other word in each sentence tells you about time?",
        "'came' is past, so 'kal' is yesterday; 'will come' is future, so it is tomorrow. An ambiguous "
        "word is resolved by its context. Picking the more frequent meaning every time would get one of "
        "these two sentences wrong.",
        diagram="""
main  kal  aaya      ->  I  ____  came
main  kal  aaunga    ->  I  ____  will come
""",
        topic="why-hard", level=2),
    fill("A system has chosen the 4 words of a translation, all different, but not yet their order. In how "
         "many different orders can 4 distinct words be arranged? ____", "24",
         "4 choices for the first place, then 3 for the next, and so on.",
         "4 x 3 x 2 x 1 = 24. For 10 words it is over 36 lakh orders. Word order cannot be found by trying "
         "everything, so a system needs a model that says which orders are likely.",
         topic="why-hard", level=2),
    mcq("English 'uncle' can be 'chacha' in Hindi (a father's younger brother) or 'mama' (a mother's "
        "brother). A model has to translate 'My uncle called' with no other text around it. What is the "
        "real difficulty?",
        ["The target needs information that the source sentence does not contain",
         "The source word is too rare to have been seen anywhere in the training data",
         "Hindi word order differs, so 'uncle' has to move to the end",
         "The sentence is too short for an encoder to turn into a vector"], 0,
        "Could a human translator do it from this sentence alone?",
        "Hindi forces a choice that English never made. The sentence alone cannot settle it, so the "
        "model guesses, usually the more frequent word. Only wider context, such as earlier sentences, "
        "can supply the missing fact.",
        topic="why-hard", level=3),
    mcq("'ladka gaya' = boy went. 'ladki gayi' = girl went. English 'went' is the same in both. What does "
        "a system have to get right about the verb when it translates 'The girl standing behind the boy "
        "went home' into Hindi?",
        ["Its ending must agree with 'girl', although 'boy' stands nearer to 'went'",
         "Its ending must agree with 'boy', the last person named before 'went'",
         "Its ending must agree with 'home', the word that comes right after 'went'",
         "Its ending can be either one, since English 'went' never changes its form"], 0,
        "Who went home? Look at what changes between 'gaya' and 'gayi'.",
        "The one who went is the girl, so the verb is 'gayi'. The ending follows the subject, and in the "
        "English another person stands between the subject and the verb. A system that looks only at the "
        "nearest noun would pick 'gaya'. Here morphology (word forms) depends on sentence structure.",
        topic="why-hard", level=3),
    mcq("A live system turns spoken Hindi into English text while the speaker is still talking. Hindi puts "
        "the verb last ('main chai peeta hoon' = I tea drink am), and English needs it second. Which "
        "trade-off does this word order force?",
        ["Wait for the verb and add delay, or guess it early and risk an error",
         "Use a wide beam and add delay, or use greedy search and lose the verb",
         "Translate word by word and stay fast, at no cost, as order is kept",
         "Drop the verb from the output, or move it to the end of the English"], 0,
        "After hearing 'main chai', what can the system safely write in English?",
        "English needs the verb right after 'I', but the speaker says it last. The system can wait "
        "(accurate, slow) or predict the verb before hearing it (fast, sometimes wrong). Languages with "
        "similar order allow almost word-by-word output; verb-final sources do not.",
        diagram="""
heard so far:   main          chai          peeta hoon
                I             tea           drink am
can write:      I             (stuck: verb  I drink tea
                              not heard)
""",
        topic="why-hard", level=4),
    # ------------------------------------------------------------------ parallel-alignment
    tf("A parallel corpus stores each sentence together with its translation in another language.", True,
       "'Parallel' describes two texts that run side by side.",
       "A parallel corpus is a set of sentence pairs, for example an English sentence and its Hindi "
       "translation. It is the main raw material for training a translation system, because it shows "
       "the same meaning in both languages.",
       topic="parallel-alignment", level=1),
    fill("In this word alignment ('main chai peeta hoon' = I tea drink am), an x marks two words that "
         "translate each other. How many Hindi words is 'drink' aligned to? ____", "2",
         "Read along the row of 'drink' and count the marks.",
         "'drink' is linked to both 'peeta' and 'hoon': a one-to-many alignment. One word in a language "
         "often corresponds to two or more in another, so an alignment cannot be a simple one-to-one "
         "pairing.",
         code="""
          main   chai   peeta   hoon
I          x
drink                     x       x
tea               x
""",
         lang="text", topic="parallel-alignment", level=1),
    mcq("Why is a parallel corpus the main training data for a translation system?",
        ["It shows the same meaning in both languages, pair by pair",
         "It lists every grammar rule of the two languages, one at a time",
         "It holds the longest sentences that exist in either language",
         "It contains a single language, which keeps the training simple"], 0,
        "What does a learner need to see in order to connect two languages?",
        "From many pairs that say the same thing in two languages, a system can work out which words and "
        "phrases go together and how the order changes. No grammar rules are written down; they are "
        "picked up from the examples.",
        analogy="Like learning a language from films with subtitles: the same line in two languages, "
                "thousands of times over.",
        topic="parallel-alignment", level=1),
    out('en = "The book is on the table".split()\nhi = "kitab mez par hai".split()\n'
        'links = [(1, 0), (2, 3), (3, 2), (5, 1)]   # (en index, hi index)\n'
        'linked = {i for i, j in links}\n'
        'print([w for i, w in enumerate(en) if i not in linked])',
        ["['The', 'the']", "['The']", "['is', 'on']", "[]"], 0,
        "Which English positions never appear as the first number of a link?",
        "Positions 1, 2, 3 and 5 are linked (book, is, on, table). Positions 0 and 4, the two articles, "
        "have no partner because Hindi has no word for 'the'. An unlinked word is said to have a null "
        "alignment.",
        question="'kitab mez par hai' = book table on is = 'The book is on the table'. Which English words "
                 "are left without a link? What does this print?",
        topic="parallel-alignment", level=2),
    mcq("'Ram ne aam khaya' = Ram [doer marker] mango ate = 'Ram ate a mango'. Here the Hindi word 'ne' "
        "only marks who did the action and has no English word. How does a word alignment record that?",
        ["'ne' is left unlinked, which is called a null alignment",
         "'ne' is linked to every English word in the sentence",
         "'ne' is deleted from the Hindi side before training",
         "'ne' is linked to 'a', as both of them are very short words"], 0,
        "An alignment only links words that translate each other.",
        "Words with no counterpart stay unlinked on their own side: 'ne' in the Hindi, and 'a' in the "
        "English. Forcing a link would teach the system a false translation. A system must learn that "
        "some words appear, and others vanish, when crossing between languages.",
        diagram="""
         Ram   ne   aam   khaya
Ram       x
ate                         x
a
mango                x
""",
        topic="parallel-alignment", level=2),
    out('from collections import Counter\n'
        'pairs = [("tea", "chai"), ("hot tea", "garam chai"),\n'
        '         ("hot milk", "garam doodh")]\n'
        'seen = Counter()\n'
        'for en, hi in pairs:\n'
        '    if "hot" in en.split():\n'
        '        seen.update(hi.split())\n'
        'print(seen.most_common(1))',
        ["[('garam', 2)]", "[('chai', 2)]", "[('garam', 1)]", "[('doodh', 2)]"], 0,
        "Only two of the three pairs have 'hot' on the English side. Which Hindi word is in both?",
        "'hot' occurs in two pairs. 'garam' is in both of their Hindi sides, 'chai' and 'doodh' in one "
        "each, so 'garam' is the best guess. With the single pair ('hot tea', 'garam chai') the two words "
        "would tie: more pairs are what separate a translation from a coincidence.",
        question="Guessing the Hindi word for 'hot' by counting the Hindi words in the pairs whose English "
                 "side contains 'hot'. What does this print?",
        topic="parallel-alignment", level=2),
    tf("In a correct word alignment, every source word is linked to exactly one target word.", False,
       "Think of 'the', and of 'drink' becoming 'peeta hoon'.",
       "Real alignments contain words linked to nothing (null alignments), words linked to several "
       "words (one-to-many) and several words linked to one. A model that assumes one-to-one links "
       "cannot describe ordinary sentence pairs.",
       topic="parallel-alignment", level=2),
    out('# I-main, drink-peeta, drink-hoon, tea-chai as (en, hi) positions\n'
        'links = [(0, 0), (1, 2), (1, 3), (2, 1)]\n'
        'cross = 0\n'
        'for a in range(len(links)):\n'
        '    for b in range(a + 1, len(links)):\n'
        '        (i1, j1), (i2, j2) = links[a], links[b]\n'
        '        if (i1 - i2) * (j1 - j2) < 0:\n'
        '            cross += 1\n'
        'print(cross)',
        ["2", "1", "4", "0"], 0,
        "Two links cross when the word that comes first in English comes second in Hindi. Check 'tea' "
        "against each link of 'drink'.",
        "'tea' is after 'drink' in English but 'chai' is before 'peeta' and before 'hoon' in Hindi, so "
        "the tea link crosses both drink links: 2 crossings. The count of crossings is a simple measure "
        "of how much reordering a language pair needs; a pair with the same word order has few.",
        question="Counting crossing links between 'I drink tea' and 'main chai peeta hoon' (I tea drink "
                 "am). What does this print?",
        topic="parallel-alignment", level=3),
    mcq("A team crawls 50 lakh sentence pairs from the web, trains a model and gets a surprisingly high "
        "score on a public test set. Later they find that some test sentences were on the crawled sites. "
        "What is the right reading, and the right fix?",
        ["The model saw test pairs in training, so the score is inflated; remove and rescore",
         "More data always lifts the score this much, so it is correct; report it as it stands",
         "The test set is too easy for a large model; report the training loss in its place",
         "The crawl was too noisy to help, so the score is luck; train again with a new seed"], 0,
        "What does a test set have to be, for its score to mean anything?",
        "A test score estimates quality on unseen text. If test sentences are in the training data the "
        "model can partly recall their translations, and the score overstates real quality. Remove "
        "exact and near-duplicate overlaps from training (or use a fresh test set), then measure again.",
        analogy="Like a mock test whose questions were in the practice sheet: a high mark shows memory, "
                "not skill.",
        topic="parallel-alignment", level=4),
    # ------------------------------------------------------------------ statistical-mt
    mcq("The noisy-channel approach scores a candidate translation with two models multiplied together. "
        "What does each of them check?",
        ["One checks faithfulness to the source, the other fluency in the target",
         "One checks spelling in the source, the other spelling in the target",
         "One checks the length of the output, the other the length of the input",
         "One checks grammar in the source, the other grammar in the target"], 0,
        "A good translation has to say the same thing, and has to sound right.",
        "The translation model asks 'do these words match the source?' (faithfulness). The language "
        "model asks 'is this a likely sentence of the target language?' (fluency). The candidate with "
        "the highest product of the two is chosen.",
        analogy="Like two reviewers of a translated contract: a bilingual one checks that nothing was "
                "changed, and a native-speaking editor checks that it reads naturally.",
        diagram="""
 source --> candidates --> translation model (faithful?)
                                   x
                           language model    (fluent?)
                                   =
                           score; keep the highest
""",
        topic="statistical-mt", level=1),
    mcq("A language model for English gives a probability to any string of English words: higher for "
        "natural sentences. Which candidate translation of 'main chai peeta hoon' (I tea drink am) does "
        "it score highest?",
        ["I drink tea", "I tea drink", "tea drink I", "drink I tea"], 0,
        "Which one would you expect to find in an English book?",
        "All four contain the right words, so a word-matching model can hardly tell them apart. The "
        "language model has seen plenty of English and knows that 'I drink tea' is a common order. That "
        "is its job in the pair: to choose the fluent arrangement.",
        topic="statistical-mt", level=1),
    out('text = "i drink tea and you drink milk".split()\n'
        'seen = set(zip(text, text[1:]))      # neighbouring word pairs\n'
        'def known(sentence):\n'
        '    w = sentence.split()\n'
        '    return sum(pair in seen for pair in zip(w, w[1:]))\n'
        'print(known("i drink tea"), known("i tea drink"))',
        ["2 0", "3 3", "2 1", "0 2"], 0,
        "Write down the two neighbouring pairs of each candidate. Which of them are in the text?",
        "'i drink' and 'drink tea' both occur in the text; 'i tea' and 'tea drink' do not. Both candidates "
        "use the same three words, but only one is ordered like real English. A language model built from "
        "counts judges fluency in this way, using far more text and probabilities in place of a yes or no.",
        question="A tiny fluency check: how many neighbouring word pairs of each candidate were seen in "
                 "English text? What does this print?",
        topic="statistical-mt", level=2),
    tf("In the noisy-channel approach, the language model scores a candidate translation without looking "
       "at the source sentence.", True,
       "What does a language model need as input?",
       "A language model only judges how natural a target-language sentence is. It would rate 'I drink "
       "coffee' as highly as 'I drink tea'. Keeping the output tied to the source is the translation "
       "model's job, which is why both are needed.",
       topic="statistical-mt", level=2),
    fill("The noisy-channel score is translation-model score x language-model score. Candidate A has a "
         "translation-model score of 0.3 and a language-model score of 0.2. Candidate B has a "
         "translation-model score of 0.6. Which language-model score would make B tie with A? Write a "
         "decimal with one digit after the point: ____", "0.1",
         "Work out A's score first. What must 0.6 be multiplied by to reach it?",
         "A scores 0.3 x 0.2 = 0.06, and 0.6 x 0.1 = 0.06. B matches the source twice as well, so it can "
         "afford to be half as fluent. If B's fluency is any lower than that, A wins: neither score "
         "decides alone.",
         topic="statistical-mt", level=2),
    mcq("Phrase-based systems translate short runs of words as single units. Which case shows best why "
        "that beats translating word by word?",
        ["'mujhe bhookh lagi hai' (to-me hunger felt is) turning into 'I am hungry' at once",
         "'chai' turning into 'tea', the first meaning that a dictionary gives for it",
         "'Ravi' staying 'Ravi', because a name is carried across without being changed",
         "'hai' turning into 'is', the most frequent word pair in the whole parallel corpus"], 0,
        "In which case do the words, taken one at a time, give the wrong sentence?",
        "Word by word, the Hindi gives 'to me hunger felt is'. No single word maps to 'hungry'. Stored "
        "as a phrase pair, the whole expression translates correctly. Phrases capture idioms, fixed "
        "expressions and short-range reordering that single words cannot.",
        diagram="""
word by word:   mujhe   bhookh   lagi   hai
                to-me   hunger   felt   is     (not English)

as one phrase:  [ mujhe bhookh lagi hai ] -> [ I am hungry ]
""",
        topic="statistical-mt", level=2),
    out('# candidate: (translation model score, language model score)\n'
        'cands = {"tea I drink": (0.40, 0.02),\n'
        '         "I drink tea": (0.30, 0.20),\n'
        '         "I like tea": (0.10, 0.30)}\n'
        'by_tm = max(cands, key=lambda c: cands[c][0])\n'
        'by_lm = max(cands, key=lambda c: cands[c][1])\n'
        'both = max(cands, key=lambda c: cands[c][0] * cands[c][1])\n'
        'print(by_tm, "|", by_lm, "|", both)',
        ["tea I drink | I like tea | I drink tea",
         "I drink tea | I drink tea | I drink tea",
         "tea I drink | I drink tea | I like tea",
         "I like tea | tea I drink | I drink tea"], 0,
        "Find the largest first number, the largest second number, then the largest product.",
        "The translation model alone picks 'tea I drink' (right words, bad English). The language model "
        "alone picks 'I like tea' (fine English, wrong meaning). The products are 0.008, 0.06 and 0.03, "
        "so together they pick 'I drink tea'. Each model covers the other's blind spot.",
        question="The source is 'main chai peeta hoon' (I tea drink am). Which candidate wins by the "
                 "translation model alone, by the language model alone, and by both? What does this print?",
        topic="statistical-mt", level=3),
    mcq("Why was it useful to keep the language model as a component separate from the translation "
        "model?",
        ["It can be trained on target-language text alone, which is far more plentiful",
         "It can be trained on source-language text alone, which is far more plentiful",
         "It removes the need for any parallel data once enough text is collected",
         "It makes the search exact, because fluent sentences are quicker to find"], 0,
        "Which is easier to collect: translated sentence pairs, or ordinary text in one language?",
        "Parallel data is scarce and costly; plain text in the target language is everywhere. A separate "
        "language model lets all that text improve fluency. Parallel data is still needed for the "
        "translation model, since fluency alone says nothing about the source.",
        topic="statistical-mt", level=3),
    mcq("A phrase-based system scores candidates as translation model x (language model raised to a "
        "weight w). After w is raised sharply, the outputs read beautifully but often leave out or "
        "change details of the source. Why?",
        ["Fluency now outweighs faithfulness, so smooth sentences beat exact ones",
         "Faithfulness now outweighs fluency, so literal sentences beat smooth ones",
         "The phrase table shrinks as w grows, so fewer source phrases are covered",
         "The weight shortens every output, because long sentences score above 1"], 0,
        "Which of the two models has just been given a louder voice?",
        "A large w makes differences in language-model score dominate the product. A common, smooth "
        "sentence then wins even when the translation model rates it as a weaker match. The weights are "
        "a dial between the two goals and are tuned on held-out pairs, not set by taste.",
        analogy="Like an editor with the final say over the fact-checker: the prose improves, and "
                "errors of fact get through.",
        topic="statistical-mt", level=3),
    # ------------------------------------------------------------------ encoder-decoder
    mcq("A neural translation model is made of an encoder and a decoder. It is given 'main chai peeta "
        "hoon' (I tea drink am) and should produce 'I drink tea'. What are the jobs of the two parts?",
        ["The encoder reads the source; the decoder writes the target word by word",
         "The encoder writes the target; the decoder checks it against the source text",
         "The encoder splits words into letters; the decoder joins them up again",
         "The encoder translates each word; the decoder sorts them by frequency"], 0,
        "'Encode' means to turn into an internal form; 'decode' means to turn back into words.",
        "The encoder turns the source sentence into vectors (lists of numbers) that summarise it. The "
        "decoder then produces the target sentence one token at a time, each time using that summary "
        "and the words it has already written.",
        diagram="""
 main chai peeta hoon
         |
    [ ENCODER ]    reads the whole source
         |
      summary (numbers)
         |
    [ DECODER ]    writes: I -> drink -> tea -> </s>
""",
        analogy="Like an interpreter who listens to the whole sentence first, and only then says it in "
                "the other language.",
        topic="encoder-decoder", level=1),
    out('raw = [["chai", "garam", "hai", "</s>", "hai"],\n'
        '       ["dhanyavaad", "</s>", "hai", "hai", "hai"]]\n'
        'print([row.index("</s>") for row in raw])',
        ["[3, 1]", "[4, 2]", "[5, 5]", "[4, 4]"], 0,
        "index() gives a position counted from 0, which equals the number of words before it.",
        "The first translation has 3 words before its end token (chai garam hai = tea hot is) and the "
        "second has 1 (dhanyavaad = thank you). Outputs decoded together may finish at different "
        "steps, and whatever follows an end token is not part of the translation.",
        question="A decoder writes two translations side by side for 5 steps. Only the words before the "
                 "end token '</s>' are kept. How many does each keep? What does this print?",
        topic="encoder-decoder", level=1),
    mcq("A decoder learns to write a special end token after the last word of a translation. By mistake, "
        "a team deletes that token from every target sentence before training. What will the trained "
        "model most likely do?",
        ["Keep on writing after the translation is already complete",
         "Make each output exactly as long as the input sentence",
         "Leave out the first word of every translation it writes",
         "Write its output in the language of the source sentence"], 0,
        "A translation can be shorter or longer than its source. How does the model signal 'finished'?",
        "The model predicts the end token like any other token, and it can only learn to do so from "
        "targets that contain it. Without it the model has no way to say 'finished', so it goes on with "
        "repeated or invented words until a length limit cuts it off.",
        topic="encoder-decoder", level=2),
    fill("In training, the decoder is shown the reference translation's earlier tokens (teacher forcing) "
         "and is scored on each token it must predict. The reference is 'I drink tea' followed by the end "
         "token. How many predictions are scored for this sentence? ____", "4",
         "Count the three words, and do not forget what comes after them.",
         "The decoder must predict 'I', 'drink', 'tea' and then the end token: 4 predictions, each "
         "compared with the reference. The end token is a real training target, which is how the model "
         "learns when to stop.",
         diagram="""
decoder is shown:   <s>    I       drink    tea
it must predict:    I      drink   tea      </s>
""",
         topic="encoder-decoder", level=2),
    out('import numpy as np\n'
        'def encode(n_words, size=4):\n'
        '    states = np.ones((n_words, size))    # one vector per word\n'
        '    return states.mean(axis=0)           # squeezed into one\n'
        'print(encode(3).shape, encode(30).shape)',
        ["(4,) (4,)", "(3,) (30,)", "(3, 4) (30, 4)", "(4,) (40,)"], 0,
        "mean(axis=0) averages over the words. What is left?",
        "Averaging over the word axis leaves one vector of 4 numbers, whatever the sentence length. A "
        "3-word and a 30-word sentence get the same amount of room. This is the fixed-vector bottleneck: "
        "the longer the sentence, the more detail has to be thrown away.",
        question="An encoder that squeezes a sentence into ONE vector, for a 3-word and a 30-word "
                 "sentence. What does this print?",
        analogy="Like summarising every meeting on one sticky note: fine for a five-minute stand-up, "
                "hopeless for a full-day workshop.",
        topic="encoder-decoder", level=2),
    tf("The decoder of a translation model chooses each output word from the source alone, without using "
       "the words it has already written.", False,
       "Could it know that 'drink' comes next, without knowing that 'I' is already written?",
       "Each step uses the source and the output so far. Without its own history the decoder could "
       "not keep track of what is already said: it would repeat words, skip words and break grammar. "
       "That dependence on earlier output is what makes decoding step-by-step.",
       topic="encoder-decoder", level=2),
    mcq("A model that passes ONE fixed-size vector from encoder to decoder is scored on test sentences "
        "grouped by length, giving this plot. What is the most likely cause, and the standard "
        "remedy?",
        ["One vector cannot hold a long sentence; let the decoder see every source word",
         "The decoder stops too late; lower the maximum output length for long inputs",
         "Long sentences are rare in training; delete them from the test set as outliers",
         "The vocabulary is too small; add every word of the long sentences to it"], 0,
        "What stays the same size while the sentences grow?",
        "The vector has a fixed capacity, so a longer source loses more detail and quality falls with "
        "length. The remedy is attention: keep one vector per source word and let the decoder consult "
        "all of them at every step, so nothing has to pass through a single summary.",
        code="""
quality
  |* * * *
  |        *
  |          *
  |            *
  |              * *
  +---------------------> source length (words)
    5   15   25   35  45
""",
        lang="text", topic="encoder-decoder", level=3),
    mcq("The reference translation in training is 'I drink tea'. At the second step the model puts most "
        "of its probability on 'have', heading for 'I have tea', which is also a fine translation. What "
        "does the training loss do?",
        ["Penalises it, because only the reference's next word counts as correct",
         "Rewards it, because the loss compares meanings and not the exact words",
         "Ignores it, because the loss is computed only at the final end token",
         "Rewards it, because any word found in the vocabulary lowers the loss"], 0,
        "The loss at each step looks at the probability given to one particular token.",
        "Training compares each prediction with the single reference token, here 'drink'. Probability on "
        "any other word, however valid, raises the loss. With one reference per sentence the model is "
        "pushed towards that wording; it learns the alternatives only from seeing them in other pairs.",
        diagram="""
step:             1      2        3
reference:        I      drink    tea
model's choice:   I      have     ?
                         ^ compared with 'drink'
""",
        topic="encoder-decoder", level=3),
    mcq("To fight the bottleneck, a team doubles the size of the single vector that joins encoder and "
        "decoder. Short sentences were already translated well. What should they expect?",
        ["Some gain on mid-length sentences, while long ones still overflow the vector",
         "The end of the bottleneck, since a vector twice as large can hold any sentence",
         "No change at any length, because the size of a vector does not affect capacity",
         "Worse output on short sentences, because their vectors are now left half empty"], 0,
        "The vector is bigger, but is its size still fixed?",
        "A larger vector stores more, so the point where quality starts to fall moves to longer "
        "sentences, at the price of more parameters and compute. It is still a fixed size, so "
        "sufficiently long input overflows it. Attention removes the limit instead of moving it.",
        topic="encoder-decoder", level=4),
    # ------------------------------------------------------------------ soft-alignment
    mcq("With attention, the decoder gives each source word a weight every time it writes an output word. "
        "The table shows these weights for 'main chai peeta hoon' (I tea drink am). Which Hindi word did "
        "the decoder look at most while writing 'tea'?",
        ["chai", "main", "peeta", "hoon"], 0,
        "Find the row of 'tea' and its largest number.",
        "In the row for 'tea' the largest weight, 0.8, is under 'chai'. Reading the largest weight in "
        "each row gives main-I, peeta-drink, chai-tea: the table can often be read as a rough word "
        "alignment.",
        code="""
          main   chai   peeta   hoon
I          0.9    0.0    0.1     0.0
drink      0.0    0.1    0.6     0.3
tea        0.1    0.8    0.1     0.0
""",
        lang="text", topic="soft-alignment", level=1),
    tf("The attention weights of a translation model are copied from word alignments that human annotators "
       "marked in the training data.", False,
       "What does the training data of a translation model consist of?",
       "The training data is sentence pairs with no word links at all. The model learns where to look "
       "as a side effect of learning to predict the next target word. That the weights often resemble "
       "an alignment is something it worked out by itself.",
       topic="soft-alignment", level=1),
    out('src = ["kitab", "mez", "par", "hai"]      # book table on is\n'
        "row = [0.1, 0.7, 0.2, 0.0]    # weights while writing 'table'\n"
        'print(round(sum(row), 1), src[row.index(max(row))])',
        ["1.0 mez", "1.0 kitab", "0.7 mez", "4.0 mez"], 0,
        "First add up the four weights. Then find where the largest one sits.",
        "The weights of one output step add up to 1.0: attention shares out a fixed budget over the "
        "source words. The largest share, 0.7, is on 'mez' (table), so that is the word the decoder "
        "mostly used for 'table'.",
        question="One row of an attention table: the weights over the source words at one output step. "
                 "What does this print?",
        analogy="Like a spotlight operator with one fixed amount of light: it can be spread over several "
                "actors, but mostly it follows the one speaking.",
        topic="soft-alignment", level=1),
    fill("A source sentence has 6 tokens. The decoder writes 4 words and then the end token, and for each "
         "of these outputs it computes one attention weight per source token. How many weights does it "
         "compute in total? ____", "30",
         "Count the decoder's outputs first, and do not stop at the last word.",
         "Writing the end token is a decoding step too, so there are 5 rows of 6 weights: 5 x 6 = 30. The "
         "table grows with both lengths, and each row is the decoder's view of the whole source at one "
         "step.",
         topic="soft-alignment", level=2),
    out('import numpy as np\n'
        '#               mera naam Ravi hai\n'
        'att = np.array([[0.8, 0.1, 0.1, 0.0],     # My\n'
        '                [0.1, 0.8, 0.1, 0.0],     # name\n'
        '                [0.0, 0.1, 0.2, 0.7],     # is\n'
        '                [0.0, 0.1, 0.9, 0.0]])    # Ravi\n'
        'peaks = [int(row.argmax()) for row in att]\n'
        'print(peaks, peaks == sorted(peaks))',
        ["[0, 1, 3, 2] False", "[0, 1, 2, 3] True", "[0, 1, 3, 2] True", "[0, 1, 2, 3] False"], 0,
        "argmax gives the column of the largest weight in each row. Are those columns in rising order?",
        "The peaks are at columns 0, 1, 3, 2: while writing 'is' the decoder looked at the last Hindi "
        "word 'hai', then came back to 'Ravi'. The list is not sorted, so the source was not read "
        "strictly left to right. Reordering shows up as peaks that leave the diagonal.",
        question="'mera naam Ravi hai' = my name Ravi is, translated as 'My name is Ravi'. Did the decoder "
                 "read the source strictly left to right? What does this print?",
        topic="soft-alignment", level=2),
    mcq("An x marks the largest weight in each row of an attention table (rows: output words; columns: "
        "source words). For which language pair would the x marks lie closest to a straight diagonal "
        "line from top left to bottom right?",
        ["Two languages that share the same basic word order",
         "Two languages that are written in the same script",
         "Two languages with about the same number of speakers",
         "Two languages whose words have about the same length"], 0,
        "A diagonal means the first output word looks at the first source word, the second at the second...",
        "If both languages order their words alike, output word k mostly translates source word k and "
        "the peaks run down the diagonal. An SVO-to-SOV pair such as English and Hindi moves the verb, "
        "so its peaks jump away from the diagonal: compare the two tables.",
        diagram="""
 left table        right table
 x . . .           x . . .
 . x . .           . . . x
 . . x .           . x . .
 . . . x           . . x .
""",
        topic="soft-alignment", level=3),
    out('import numpy as np\n'
        'src = ["woh", "aaj", "ghar", "gaya"]      # he today home went\n'
        'att = np.array([[0.9, 0.0, 0.0, 0.1],     # He\n'
        '                [0.1, 0.0, 0.1, 0.8],     # went\n'
        '                [0.0, 0.1, 0.8, 0.1]])    # home\n'
        'cover = att.sum(axis=0)\n'
        'print(src[int(cover.argmin())], round(float(cover.min()), 1))',
        ["aaj 0.1", "woh 1.0", "gaya 1.0", "aaj 0.0"], 0,
        "sum(axis=0) adds each column: the total attention one source word received over all steps.",
        "Column totals are woh 1.0, aaj 0.1, ghar 0.9, gaya 1.0. 'aaj' (today) was hardly looked at, "
        "and indeed 'He went home' has lost 'today'. A source word with almost no total attention is a "
        "warning sign of dropped content; a very large total hints at repetition.",
        question="'woh aaj ghar gaya' = he today home went. The model wrote 'He went home'. Which source "
                 "word received the least attention in total? What does this print?",
        topic="soft-alignment", level=3),
    mcq("An engineer highlights, for each output word, the source word with the largest attention weight "
        "and labels it 'translated from'. The translations are correct, but some highlights land on a "
        "full stop or on the word next to the right one. What is the best explanation?",
        ["Attention is trained only to help prediction, so its peaks need not be alignments",
         "The translations are wrong after all, since a correct output always has clean peaks",
         "The beam width was too small, which blurs the attention weights in every single row",
         "The weights in those rows do not sum to 1, so their largest value has no meaning"], 0,
        "What was the model rewarded for during training: good outputs, or tidy tables?",
        "Nothing in training asks attention to point at 'the' translated word. The model may put weight "
        "on punctuation or a neighbour, since the vector at one position also carries information about "
        "the words around it. Attention is a useful clue to alignment, not a guaranteed explanation of "
        "the choice; a feature that promises exact links needs a tool built and tested for alignment.",
        topic="soft-alignment", level=4),
    mcq("A model splits the place name 'Thiruvananthapuram' into 5 sub-word pieces. While writing that "
        "name, the decoder puts a weight of 0.2 on each piece. A script that reports a source word as "
        "'aligned' only if some token has a weight above 0.5 says the name is unaligned. What is wrong "
        "with the script?",
        ["It should add up the weights of a word's pieces before applying the threshold",
         "It should take the smallest weight among the pieces and not the largest one",
         "It should lower the beam width so that names are split into fewer pieces",
         "It should skip long names, since attention cannot cover five tokens at the same time"], 0,
        "The table's columns are tokens. What is the question being asked about?",
        "Attention is over tokens, and one word can be several tokens. The five pieces together hold "
        "5 x 0.2 = 1.0 of the weight: the name is fully attended. Word-level conclusions need the "
        "weights of a word's pieces to be summed first.",
        topic="soft-alignment", level=4),
    # ------------------------------------------------------------------ decoding
    mcq("Greedy decoding takes the most probable word at every step. In the tree, each number is the "
        "probability of that word given the words before it. Which output does greedy decoding produce?",
        ["I drink tea", "I take tea", "Tea I drink", "I drink"], 0,
        "At each fork, follow the branch with the larger number.",
        "Step 1: 'I' (0.6) beats 'Tea' (0.4). Step 2: 'drink' (0.5) beats 'take' (0.4). Step 3: 'tea'. "
        "Greedy only ever compares the options at the current fork; it does not look at what lies "
        "further down the other branches.",
        code="""
start --+-- I   (0.6) --+-- drink (0.5) --- tea   (0.9)
        |               +-- take  (0.4) --- tea   (0.8)
        |
        +-- Tea (0.4) ----- I     (0.7) --- drink (0.9)
""",
        lang="text", topic="decoding", level=1),
    out('import math\n'
        'steps = [0.5, 0.4, 0.9]      # P(word | source, words so far)\n'
        'print(round(math.prod(steps), 2))',
        ["0.18", "1.8", "0.4", "0.9"], 0,
        "math.prod multiplies the numbers in the list.",
        "The probability of a whole translation is the product of its step probabilities: 0.5 x 0.4 x "
        "0.9 = 0.18. Adding them (1.8) would give a 'probability' above 1. Decoding is the search for "
        "an output whose product is high.",
        question="A three-word translation, with the probability the model gave to each word in turn. "
                 "What does this print?",
        topic="decoding", level=1),
    mcq("Beam search with width 2 keeps the two best partial translations after every step. Step 1 kept "
        "'The' and 'A'. Every extension at step 2 is listed with its total probability. Which "
        "two partial translations are kept after step 2?",
        ["'A cat' and 'The cat'", "'The cat' and 'The dog'", "'A cat' and 'A dog'", "'A cat' and 'The dog'"], 0,
        "Rank all four extensions together by their total probability.",
        "The totals are 0.25, 0.20, 0.27 and 0.03. The top two overall are 'A cat' (0.27) and 'The cat' "
        "(0.25). The beam is filled from all extensions pooled together: not the two children of the "
        "best parent, and not one child per parent as a rule.",
        code="""
 step 1        step 2            total
 The (0.5) --+-- cat (0.5)       0.25
             +-- dog (0.4)       0.20
 A   (0.3) --+-- cat (0.9)       0.27
             +-- dog (0.1)       0.03
 One (0.2)   dropped at step 1
""",
        analogy="Like a hiring panel that keeps a shortlist of two after every round, judged on total "
                "marks so far, wherever the candidates started.",
        lang="text", topic="decoding", level=2),
    fill("Beam search runs with width 3 and a vocabulary of 5 words. It starts from one empty hypothesis "
         "(partial translation). At each step every kept hypothesis is extended with every word, all the "
         "extensions are scored, and the best 3 are kept. No hypothesis ends early. How many extensions "
         "are scored in the first 2 steps together? ____", "20",
         "How many hypotheses are there to extend at step 1, and how many at step 2?",
         "Step 1 extends the single empty hypothesis: 1 x 5 = 5. Step 2 extends the 3 that were kept: "
         "3 x 5 = 15. Together 20. From step 2 on, the work per step is width x vocabulary, and a real "
         "vocabulary has tens of thousands of pieces.",
         topic="decoding", level=2),
    tf("Doubling the beam width roughly doubles the number of candidate extensions that beam search has to "
       "score for an output of the same length.", True,
       "How many partial translations are extended at each step?",
       "Each step extends every hypothesis in the beam, so the number of scored extensions grows in step "
       "with the width. The waiting time may grow by less, because a GPU can process the hypotheses in "
       "parallel. Quality gains usually flatten after a small width, so a huge beam buys little.",
       topic="decoding", level=2),
    out('first = {"the": 0.45, "a": 0.35, "this": 0.20}\n'
        'then = {"the": 0.40, "a": 0.50, "this": 0.95}   # best next word\n'
        'def search(k):\n'
        '    kept = sorted(first, key=first.get, reverse=True)[:k]\n'
        '    return max(kept, key=lambda w: first[w] * then[w])\n'
        'print(search(1), search(2), search(3))',
        ["the the this", "the a this", "the the the", "this this this"], 0,
        "search(k) keeps only the k most probable first words, then compares the two-word products.",
        "Two-word products: the 0.18, a 0.175, this 0.19. With k = 1 (greedy) and k = 2 the first word "
        "'this' is dropped before its strong continuation is seen, so both return 'the'. Only k = 3 "
        "finds the best path. A wider beam searches more, yet no fixed width promises the best output.",
        question="`first` holds the probability of each first word and `then` the probability of the best "
                 "word after it. The search keeps k first words. What does this print?",
        topic="decoding", level=3),
    out('import math\n'
        'hyps = {"tea": [0.5],\n'
        '        "I drink tea": [0.6, 0.7, 0.8],\n'
        '        "I am drinking the tea now": [0.6, 0.5, 0.5, 0.4, 0.6, 0.5]}\n'
        'def logp(h):\n'
        '    return sum(math.log(p) for p in hyps[h])\n'
        'raw = max(hyps, key=logp)\n'
        'norm = max(hyps, key=lambda h: logp(h) / len(hyps[h]))\n'
        'print(raw, "|", norm)',
        ["tea | I drink tea", "tea | tea", "tea | I am drinking the tea now", "I drink tea | I drink tea"], 0,
        "The raw score multiplies in every step. The second score is an average per word.",
        "Raw products: 0.5, 0.336 and 0.018, so the one-word output wins on raw score. Per word, 'I drink "
        "tea' averages the best (its steps are all 0.6 or more), so it wins after dividing by length. "
        "Normalising does not mean 'take the longest': it compares quality per word.",
        question="Three finished hypotheses with their step probabilities, compared by raw log score and "
                 "by log score divided by length. What does this print?",
        topic="decoding", level=3),
    mcq("For one test sentence, beam search returns a poor translation A with a model log score of -4.0. "
        "The human reference, scored by the same model, gets -9.0. Widening the beam returns A again. "
        "What kind of error is this, and what helps?",
        ["A model error: the model itself prefers A, so improve the model and not the search",
         "A search error: the reference was pruned, so keep widening the beam until it is found",
         "A length error: the reference is longer, so take length normalisation out of the score",
         "A data error: the reference must be wrong, as the model scores it lower than A"], 0,
        "If the search were perfect, which of the two would it return?",
        "The search found an output the model likes more than the reference, so even a perfect search "
        "would not return the reference. That is a model error: the scores are wrong, not the search. "
        "A search error is the opposite case, where the returned output scores below a better one.",
        diagram="""
model log score (higher is better)
   -4.0   A, returned by the search   (poor translation)
   -9.0   the human reference         (good translation)
""",
        topic="decoding", level=4),
    mcq("Beam scores are divided by length raised to a power alpha. With alpha = 0 the outputs were "
        "clipped short. After alpha is set to 2, the outputs ramble and repeat phrases. Why, and what "
        "should be done?",
        ["Too large a power rewards extra words; tune alpha on held-out data, rarely above 1",
         "Any power above 0 removes the end token; set alpha back to 0 and widen the beam",
         "A larger alpha narrows the beam to one hypothesis; double the width to make up for it",
         "Alpha alters the model's probabilities; train the model again with the new alpha"], 0,
        "A log score is negative and grows roughly in step with length. Divide that by length squared.",
        "If each word costs about the same, the log score is roughly -c x length. Dividing by length "
        "squared leaves about -c / length, which gets better as the output gets longer. The fix for "
        "short outputs has been overdone. Alpha is a dial between too short and too long.",
        topic="decoding", level=4),
    # ------------------------------------------------------------------ rare-words
    mcq("A translation model with a fixed word list replaces every word outside the list with one "
        "'unknown' token. Which words of a sentence are most likely to end up as unknown, and why does "
        "it matter?",
        ["Names, numbers and technical terms, which carry the key facts of a sentence",
         "Short common words like 'the' and 'is', which hold the whole sentence together",
         "The words at the start of the sentence, which the encoder reads first",
         "Verbs in the present tense, which occur in nearly every sentence"], 0,
        "Which words are rare in general, yet matter most in a message like 'Send Rs 4500 to Kozhikode'?",
        "Common words are always in the vocabulary. The rare ones are names, amounts, codes and "
        "specialist terms, which are exactly what the reader needs. Once such a word is an unknown "
        "token, the decoder has no way to know which word it was.",
        analogy="Like a courier label with the city smudged into a blot: everything else is readable, and "
                "the parcel still cannot be delivered.",
        topic="rare-words", level=1),
    out('table = {"drinks": "peeta hai", "tea": "chai"}\n'
        'src = "Ravi drinks tea".split()\n'
        'print([table.get(w, w) for w in src])',
        ["['Ravi', 'peeta hai', 'chai']", "['<unk>', 'peeta hai', 'chai']", "['peeta hai', 'chai']",
         "KeyError"], 0,
        "table.get(w, w) returns w itself when w is not a key.",
        "'Ravi' is not in the table, so it is passed through unchanged; the other words are looked up. "
        "Copying is the right default for names: a name should arrive in the output, not vanish or turn "
        "into an unknown token. (The word order is not fixed by this toy.)",
        question="A toy translator that copies any word it does not know. What does this print?",
        topic="rare-words", level=1),
    mcq("English is written in the Latin script and Hindi in Devanagari. When an English sentence is "
        "translated into Hindi, what should normally happen to a person's name such as 'Kavya'?",
        ["It is transliterated: written by its sound in the Devanagari script",
         "It is translated: replaced by a Hindi word that has the same meaning",
         "It is removed, since a name has no entry in a bilingual dictionary",
         "It is replaced by the most frequent Hindi name in the training data"], 0,
        "What do you do with your own name on a form in another script?",
        "A name refers to a person, whatever the word may also mean. It keeps its sound and changes its "
        "script: that is transliteration. Translating by meaning is a classic error: a man named Akash "
        "(the word also means 'sky') must not come out as 'Sky'.",
        topic="rare-words", level=1),
    tf("A translation model can be trusted to carry a number such as '4500' into its output unchanged, "
       "because digits are simply copied.", False,
       "To the model, is '4500' anything other than a token, or a few tokens?",
       "A model predicts tokens; it has no rule that copies digits. A number may be split into pieces, "
       "and one piece can be dropped, doubled or swapped, turning 4500 into 45000. Numbers are among "
       "the things worth checking automatically against the source.",
       topic="rare-words", level=2),
    out('train = "the train to delhi is late the bus is on time".split()\n'
        'test = "the train to kozhikode is late".split()\n'
        'vocab = set(train)\n'
        'unk = [w for w in test if w not in vocab]\n'
        'print(unk, round(len(unk) / len(test), 2))',
        ["['kozhikode'] 0.17", "['kozhikode'] 0.09", "[] 0.0", "['kozhikode', 'late'] 0.33"], 0,
        "Which test words never occur in the training text? Divide by the number of test words.",
        "Only 'kozhikode' is missing from the training vocabulary: 1 of 6 test words, 0.17. The share of "
        "unknown words looks small, but the one unknown word is the destination. Counting how many "
        "words are unknown says little; which words they are says a lot.",
        question="A word vocabulary is built from the training text and applied to a new sentence. What "
                 "does this print?",
        topic="rare-words", level=2),
    fill("Hindi verbs change their ending to agree with other words. The table shows three verbs in three "
         "forms each. A vocabulary must cover 10 such verbs in the same 3 forms, which is 30 whole words. "
         "If it stores each stem and each ending once, as separate pieces, how many pieces are enough? ____",
         "13",
         "Every verb brings its own stem. Does it bring its own endings too?",
         "10 stems + 3 shared endings = 13 pieces cover all 30 forms, and a new verb of this kind adds one "
         "piece, not three words. Whole-word vocabularies grow as stems x endings; piece vocabularies grow "
         "as stems + endings. That is why sub-words suit languages with many word forms.",
         code="""
          -ta      -ti      -te
kha-     khata    khati    khate     (eat)
pee-     peeta    peeti    peete     (drink)
ja-      jata     jati     jate      (go)
""",
         lang="text", topic="rare-words", level=2),
    out('src = "Send Rs 4500 to Akash by Friday"\n'
        'keep = ["4500", "Akash"]\n'
        'for n, item in enumerate(keep):\n'
        '    src = src.replace(item, f"<{n}>")\n'
        'out = "<1> ko Friday tak Rs <0> bhejo"    # what the model returns\n'
        'for n, item in enumerate(keep):\n'
        '    out = out.replace(f"<{n}>", item)\n'
        'print(src)\n'
        'print(out)',
        ["Send Rs <0> to <1> by Friday\nAkash ko Friday tak Rs 4500 bhejo",
         "Send Rs <0> to <1> by Friday\n4500 ko Friday tak Rs Akash bhejo",
         "Send Rs <1> to <0> by Friday\nAkash ko Friday tak Rs 4500 bhejo",
         "Send Rs <0> to <1> by Friday\n<1> ko Friday tak Rs <0> bhejo"], 0,
        "enumerate numbers the items from 0. Follow each placeholder there and back.",
        "'4500' becomes <0> and 'Akash' becomes <1> before translation. The model only has to move the "
        "placeholders, and afterwards each is swapped back for the exact original text. The amount and "
        "the name come back exactly, provided the model returned both placeholders, so check that too.",
        question="Protecting a number and a name with placeholders ('Akash ko Friday tak Rs 4500 bhejo' = "
                 "Akash to Friday by Rs 4500 send). What does this print?",
        topic="rare-words", level=3),
    mcq("With only 50,000 sentence pairs, a team chooses a sub-word vocabulary of 64,000 pieces and gets "
        "poor translations of rare words. Why can a much smaller vocabulary do better here?",
        ["Many pieces are seen too rarely to be learned; shorter pieces are each seen more often",
         "A large vocabulary makes sentences longer, so the encoder forgets the start of the input",
         "A small vocabulary holds more whole words, so fewer words have to be split into pieces",
         "Vocabulary size has no effect on quality; only the number of sentence pairs matters"], 0,
        "Each piece needs its own learned vector. How many examples does each get?",
        "A large vocabulary on little data behaves almost like a word vocabulary: many pieces occur "
        "only a few times, too few to learn from. A smaller vocabulary splits words into shorter "
        "pieces that recur often. The price is longer sequences, so the size is a trade-off to tune.",
        topic="rare-words", level=4),
    # ------------------------------------------------------------------ evaluation
    mcq("Human judges often rate a translation on adequacy (is the meaning kept?) and fluency (does it "
        "read well?). The source is 'main chai peeta hoon' (I tea drink am) and the output is 'I drink "
        "coffee.' How should it be rated?",
        ["High fluency, low adequacy: it reads well but changes the meaning",
         "Low fluency, high adequacy: it reads badly but keeps the meaning",
         "High fluency, high adequacy: it reads well and keeps the meaning",
         "Low fluency, low adequacy: it reads badly and changes the meaning"], 0,
        "Judge the English on its own first, then compare it with the source.",
        "'I drink coffee' is perfect English, so fluency is high. But the source says tea, so the "
        "meaning is not preserved and adequacy is low. The two are scored separately because a "
        "translation can succeed on one and fail on the other.",
        topic="evaluation", level=1),
    fill("BLEU multiplies its score by a brevity penalty, which is below 1 only when the output is shorter "
         "than the reference translation. The reference has 6 words and the output has 8. What is the "
         "brevity penalty? Answer with a whole number: ____", "1",
         "Is this output shorter than the reference?",
         "The output (8 words) is not shorter than the reference (6 words), so nothing is taken off: "
         "the penalty is 1. Outputs that are too long are already punished by precision, since their "
         "extra words do not match.",
         topic="evaluation", level=1),
    mcq("Unigram precision is the share of the output's words that also occur in the reference "
        "translation. Output: 'I drink hot tea'. Reference: 'I drink tea'. What is the unigram precision?",
        ["3/4", "3/3", "4/3", "1/4"], 0,
        "Precision divides by the number of words in the output.",
        "Three of the four output words (I, drink, tea) are in the reference, so precision is 3/4. "
        "Dividing by the reference length (3/3) would be recall. BLEU is built on precision: it asks "
        "how much of what the system wrote is supported by the reference.",
        diagram="""
output:     I   drink   hot   tea
in ref?    yes   yes    no    yes     -> 3 of 4
reference:  I   drink   tea
""",
        topic="evaluation", level=1),
    out('from collections import Counter\n'
        'cand = "the the the cat".split()\n'
        'ref = "the cat is on the mat".split()\n'
        'c, r = Counter(cand), Counter(ref)\n'
        'plain = sum(c[w] for w in c if w in r)\n'
        'clipped = sum(min(c[w], r[w]) for w in c)\n'
        'print(plain / len(cand), clipped / len(cand))',
        ["1.0 0.75", "0.75 0.75", "1.0 0.5", "0.75 1.0"], 0,
        "'the' occurs 3 times in the output and 2 times in the reference. min() keeps the smaller count.",
        "Without clipping, all 4 output words are 'in the reference': 1.0. With clipping, 'the' is "
        "credited at most 2 times (its count in the reference) and 'cat' once: 3/4 = 0.75. Clipping "
        "stops a system from scoring by repeating a word that happens to match.",
        question="Unigram precision of an output against a reference, without and with clipping. What "
                 "does this print?",
        analogy="Like a cashback offer limited to two uses: a third identical purchase earns nothing.",
        topic="evaluation", level=2),
    fill("An n-gram is a run of n words in a row. BLEU counts n-grams up to length 4. How many 4-grams does "
         "a 9-word output contain? ____", "6",
         "A 4-gram can start at word 1, word 2, ... Where is the last possible start?",
         "A 4-gram can start at words 1 to 6, so there are 9 - 4 + 1 = 6. Short outputs have very few long "
         "n-grams (a 3-word output has no 4-gram at all), which is one reason BLEU is unstable on single "
         "sentences.",
         topic="evaluation", level=2),
    out('import math\n'
        'c, r = 4, 5       # candidate length, reference length\n'
        'bp = 1.0 if c >= r else math.exp(1 - r / c)\n'
        'print(round(bp, 3))',
        ["0.779", "0.8", "1.0", "1.221"], 0,
        "The candidate is shorter, so the second branch runs: e to the power (1 - 5/4).",
        "1 - 5/4 = -0.25 and e^-0.25 = 0.779. The penalty is not the plain ratio 4/5 = 0.8; it falls "
        "faster as the output gets shorter. Swapping r and c gives 1.221, which cannot be right: the "
        "penalty never exceeds 1.",
        question="The brevity penalty of BLEU for a 4-word output and a 5-word reference. What does this "
                 "print?",
        topic="evaluation", level=2),
    out('from collections import Counter\n'
        'def grams(text, n):\n'
        '    w = text.split()\n'
        '    return Counter(tuple(w[i:i + n]) for i in range(len(w) - n + 1))\n'
        'cand, ref = "he is going home now", "he is going to his home now"\n'
        'res = []\n'
        'for n in (1, 2):\n'
        '    c, r = grams(cand, n), grams(ref, n)\n'
        '    hit = sum(min(c[g], r[g]) for g in c)\n'
        '    res.append(hit / sum(c.values()))\n'
        'print(res)',
        ["[1.0, 0.75]", "[1.0, 1.0]", "[0.71, 0.5]", "[1.0, 0.5]"], 0,
        "List the output's four word pairs. Which of them also occur, side by side, in the reference?",
        "All 5 output words are in the reference: 1.0. Of its 4 bigrams (he is, is going, going home, "
        "home now), 'going home' is not in the reference, where 'to his' sits in between: 3/4 = 0.75. "
        "Longer n-grams are how BLEU notices word order and missing words.",
        question="Clipped unigram precision and bigram precision of an output against a reference. What "
                 "does this print?",
        topic="evaluation", level=2),
    tf("A BLEU score is more trustworthy when computed over a whole test set than on a single sentence.",
       True,
       "How many 4-grams does one short sentence have to match?",
       "One sentence has few n-grams, so one synonym or one reordering swings its score wildly, and a "
       "sentence with no matching 4-gram scores zero unless the counts are smoothed. Over hundreds of sentences these accidents "
       "average out. BLEU was designed as a test-set measure.",
       topic="evaluation", level=2),
    out('import math\n'
        'p1, p2 = 0.8, 0.5      # clipped unigram and bigram precision\n'
        'c, r = 5, 6            # candidate and reference length\n'
        'bp = min(1.0, math.exp(1 - r / c))\n'
        'bleu = bp * math.sqrt(p1 * p2)\n'
        'print(round(bp, 3), round(bleu, 3))',
        ["0.819 0.518", "1.0 0.632", "0.819 0.532", "0.819 0.327"], 0,
        "The precisions are combined with a geometric mean (square root of the product), then multiplied "
        "by the brevity penalty.",
        "bp = e^(1 - 6/5) = 0.819. The geometric mean of 0.8 and 0.5 is sqrt(0.4) = 0.632, and 0.819 x "
        "0.632 = 0.518. Leaving out the penalty gives 0.632; using the ordinary average gives 0.532. "
        "The geometric mean is harsh on one weak precision, by design.",
        question="A two-gram version of BLEU: brevity penalty times the geometric mean of the unigram and "
                 "bigram precisions. What does this print?",
        topic="evaluation", level=3),
    out('from collections import Counter\n'
        'def grams(s):\n'
        '    return Counter(s[i:i + 2] for i in range(len(s) - 1))\n'
        'cand, ref = "khati", "khata"\n'
        'c, r = grams(cand), grams(ref)\n'
        'char = sum(min(c[g], r[g]) for g in c) / sum(c.values())\n'
        'print(int(cand == ref), char)',
        ["0 0.75", "1 0.75", "0 0.0", "0 0.8"], 0,
        "As whole words the two differ. Now split each into pairs of letters: kh, ha, ...",
        "As words, 'khati' and 'khata' do not match: 0. Their letter pairs are kh-ha-at-ti and "
        "kh-ha-at-ta, sharing 3 of 4: 0.75. This is the idea of chrF, which scores character n-grams: "
        "the right verb with the wrong ending earns partial credit, where word-level BLEU gives none.",
        question="The output has 'khati' (eats, feminine) where the reference has 'khata' (eats, "
                 "masculine). Word match, then character-bigram overlap. What does this print?",
        topic="evaluation", level=3),
    tf("Clipping in BLEU puts a limit on how many words the output may contain.", False,
       "What exactly is capped: the output, or the credit?",
       "Clipping caps the credit for each n-gram at its count in the reference. The output can be any "
       "length. Length is handled separately: extra words lower precision, and missing words trigger "
       "the brevity penalty.",
       topic="evaluation", level=3),
    mcq("A test set gives one human reference per sentence. How does adding a second and a third "
        "reference, written by other translators, make BLEU fairer?",
        ["A valid wording is more likely to be matched by one of the references",
         "The output now has to match all three references word for word",
         "The brevity penalty is applied three times where it was applied only once",
         "Only the longest of the three references is used for the counts"], 0,
        "A good sentence has several good translations. What does a single reference show?",
        "One reference is one translator's wording. A correct output that picks a synonym or another "
        "word order is unfairly marked down. With several references, an n-gram counts if any of them "
        "contains it, so more of the legitimate variety is recognised.",
        diagram="""
output:        The film was great
reference 1:   The movie was excellent    (2 words match)
reference 2:   The film was great         (all words match)
""",
        topic="evaluation", level=3),
    out('# (clipped matches, candidate words) for two sentences\n'
        'sents = [(1, 2), (9, 10)]\n'
        'avg = sum(m / n for m, n in sents) / len(sents)\n'
        'pooled = sum(m for m, n in sents) / sum(n for m, n in sents)\n'
        'print(round(avg, 3), round(pooled, 3))',
        ["0.7 0.833", "0.833 0.833", "0.7 0.7", "0.833 0.7"], 0,
        "The first averages the two ratios 1/2 and 9/10. The second adds the counts before dividing.",
        "Averaging per sentence gives (0.5 + 0.9) / 2 = 0.7. Pooling the counts gives 10 / 12 = 0.833, "
        "because the 10-word sentence weighs five times the 2-word one. BLEU pools counts over the test "
        "set, so an average of sentence scores is a different number and must not be reported as BLEU.",
        question="Unigram precision over two sentences: the average of per-sentence precisions against "
                 "the pooled (corpus-level) precision. What does this print?",
        topic="evaluation", level=4),
    mcq("A published system reports BLEU 31 for Hindi-English. Your system scores 29 on your own test set "
        "with your own tokenisation. A manager concludes that the published system is better. What is "
        "the sound response?",
        ["The scores are not comparable: BLEU depends on test set, references and tokenisation",
         "The published system is better: a gap of 2 BLEU is decisive whatever test sets are used",
         "Your system is better: with the brevity penalty applied, a lower BLEU is the stronger one",
         "Neither can be judged: BLEU is defined for European languages and fails on Hindi text"], 0,
        "What would have to be identical for two BLEU numbers to be set side by side?",
        "BLEU is an overlap count against particular references. Harder sentences, a different "
        "reference style or a tokenizer that splits words differently can each move it by several points. "
        "Compare systems on the same test set with the same scoring setup, and check with human judges.",
        analogy="Like comparing run rates from two different pitches: the numbers share a name, not a "
                "meaning.",
        topic="evaluation", level=4),
    # ------------------------------------------------------------------ low-resource
    mcq("What makes a language pair 'low-resource' for machine translation?",
        ["Few translated sentence pairs exist for it, whatever the number of speakers",
         "Few people speak either language, whatever the amount of text that exists in it",
         "Its sentences are short, so each pair gives a model very little to learn",
         "Its script has few letters, so a tokenizer finds very little to split"], 0,
        "What does a translation system learn from?",
        "The resource is parallel data. A language spoken by crores of people can still have very few "
        "sentence pairs with English, and far fewer with another Indian language. Most of the world's "
        "language pairs are low-resource in this sense.",
        topic="low-resource", level=1),
    mcq("Back-translation makes extra training pairs for an English-to-Hindi model. A reverse model "
        "writes the English side of each new pair by machine. What raw material does this need?",
        ["Plain Hindi text, with no translations attached",
         "Plain English text, with no translations attached",
         "More English-Hindi pairs made by human translators",
         "A bilingual dictionary of single words and phrases"], 0,
        "The English side is written by a machine. What does that machine have to read?",
        "It starts from ordinary Hindi text, such as news or books. A Hindi-to-English model translates "
        "it, and each machine-made English sentence is paired with the original Hindi. Monolingual text "
        "is plentiful, so this multiplies the training data without new human translation.",
        diagram="""
 Hindi-only text --[ Hindi->English ]--> machine English
       |                                        |
       +----------- one training pair ----------+
        source = machine English, target = human Hindi
""",
        analogy="Like a student who writes practice questions for answers already in hand: the answers "
                "are trustworthy even if the questions are a little clumsy.",
        topic="low-resource", level=1),
    fill("A team wants direct translation between every pair of 4 languages, in both directions (A to B "
         "and B to A count separately). With one model per direction, how many models are needed? ____",
         "12",
         "Each of the 4 languages can be translated into each of the other 3.",
         "4 x 3 = 12 directions, and 10 languages would need 90. A single multilingual model can serve "
         "all the directions with one set of weights, which is easier to run and lets the languages "
         "share what they have in common.",
         topic="low-resource", level=2),
    out('hi_text = ["chai garam hai"]            # Hindi-only text\n'
        'hi2en = {"chai": "tea", "garam": "hot", "hai": "is"}\n'
        'pairs = [(" ".join(hi2en[w] for w in s.split()), s)\n'
        '         for s in hi_text]\n'
        'print(pairs[0])',
        ["('tea hot is', 'chai garam hai')", "('chai garam hai', 'tea hot is')",
         "('the tea is hot', 'chai garam hai')", "('tea hot is', 'tea hot is')"], 0,
        "Each pair is (machine output, original sentence). The weak model swaps words and keeps the order.",
        "The reverse model gives the clumsy English 'tea hot is', paired with the real Hindi sentence. "
        "The noisy side is the source and the human-written side is the target, so the model being "
        "trained still learns to write proper Hindi.",
        question="Back-translation for an English-to-Hindi model, using a weak word-by-word reverse model "
                 "('chai garam hai' = tea hot is = 'The tea is hot'). What does this print as (source, "
                 "target)?",
        topic="low-resource", level=2),
    fill("With no direct Odia-Tamil data, a system translates Odia to English and then English to Tamil "
         "(English is the 'pivot'). The first step gets 90% of sentences right and the second 80%. The "
         "errors of the two steps are independent, and a mistake in the first is never repaired by the "
         "second. Out of 100 sentences, how many do you expect to come out wrong? ____", "28",
         "First find how many sentences survive both steps.",
         "0.9 x 0.8 = 0.72, so about 72 come out right and 28 wrong. Adding 10 and 20 gives 30, which counts "
         "sentences that fail in both steps twice. A pivot also loses what it does not express, such as "
         "the formality of 'you' in English. It is a practical fallback when direct data is missing.",
         diagram="""
 Odia --(90% right)--> English --(80% right)--> Tamil
""",
         topic="low-resource", level=2),
    out('hi = {"deva:paani", "deva:ghar", "deva:kitab", "deva:mez"}\n'
        'ur = {"arab:paani", "arab:ghar", "arab:kitab", "arab:chai"}\n'
        'def latin(words):\n'
        '    return {w.split(":")[1] for w in words}\n'
        'print(len(hi & ur), len(latin(hi) & latin(ur)))',
        ["0 3", "3 3", "0 4", "4 3"], 0,
        "`&` keeps the items found in both sets. Compare the strings with the script prefix, then without.",
        "With the script prefix no string is in both sets: 0. Once both are mapped to one script, paani "
        "(water), ghar (house) and kitab (book) coincide: 3. (Mez, table, and chai, tea, are used in both "
        "languages too; these samples are just small.) Words become shared tokens only when they are "
        "written alike, which is why mapping to a common script can help.",
        question="Hindi and Urdu share most everyday words but are written in different scripts (marked "
                 "here by a prefix). Two small word samples are compared before and after mapping both to "
                 "one script. What does this print?",
        topic="low-resource", level=3),
    mcq("A very large Hindi-English parallel corpus exists, but only 20,000 Marathi-English pairs. Marathi "
        "is related to Hindi and uses the same script. Why does training one model on both sets help "
        "Marathi?",
        ["Shared words and sub-word pieces let Marathi reuse what Hindi has taught",
         "The Hindi pairs are relabelled as Marathi, which makes the Marathi set larger",
         "A larger corpus makes the model faster, and speed is what Marathi was missing",
         "Marathi sentences are skipped in training, so they can no longer cause errors"], 0,
        "What do two related languages in the same script have in common, token by token?",
        "Related languages share vocabulary, grammar patterns and, in one script, many identical "
        "sub-word pieces. A shared model learns these once, mostly from the large Hindi data, and the "
        "few Marathi pairs then mainly have to teach the differences. This is transfer learning.",
        analogy="Like a Hindi speaker usually learning Marathi faster than an unrelated language: "
                "much of the work is already done.",
        diagram="""
 Hindi-English    (very large) ----+
                                   +--> one shared model
 Marathi-English  (20,000 pairs) --+
""",
        topic="low-resource", level=3),
    tf("A multilingual model trained on Hindi-English and English-Tamil pairs can sometimes translate "
       "Hindi directly into Tamil, a direction it never saw in training.", True,
       "The same weights, and the same target-language tag, are used for every direction.",
       "Because all languages share one model, it can combine 'read Hindi' and 'write Tamil' without "
       "having seen them together. This is called zero-shot translation. Quality is usually below that "
       "of directions with plenty of real data, so it must be measured, not assumed.",
       topic="low-resource", level=3),
    mcq("A team adds back-translated pairs (machine English, human Hindi), 20 times as many as their real "
        "pairs. The new model does better on machine-made English input but worse than before on English "
        "written by people. What is the likely cause, and a sound remedy?",
        ["Machine-style sources swamp the training data; rebalance the mix or tag the synthetic pairs",
         "Human-written Hindi targets are too clean to learn from; swap them for machine-made Hindi text",
         "Back-translation only helps the reverse direction; move the data to the Hindi-to-English model",
         "Twenty times more data always overfits a model; cut the real pairs down to the same number"], 0,
        "Which side of the synthetic pairs differs from what the model will meet in use?",
        "The synthetic sources carry the reverse model's errors and style. When they vastly outnumber "
        "real pairs, the model can tune itself to that kind of input. Usual remedies: limit the ratio, "
        "repeat the real pairs, or mark synthetic sources with a tag so the model can tell them apart.",
        topic="low-resource", level=4),
    mcq("A Hindi-English model trained on Hindi in Devanagari is put into a chat app. Users type Hindi in "
        "Latin letters ('aap kaise hain' = you how are = 'How are you?') and the English output is "
        "garbage. What is the most direct cause, and the fix?",
        ["The input is in a script the model never saw Hindi in; transliterate it first",
         "The users' sentences are too short for the encoder; pad every input up to ten tokens",
         "The beam is too narrow for informal text; widen it until the output reads as English",
         "The model has too little English; add more English-only text and train it again"], 0,
        "Compare the tokens the model was trained on with the tokens it now receives.",
        "To the model, romanised Hindi is a string of unfamiliar Latin pieces, unrelated to the "
        "Devanagari tokens it learned. Converting the input to the training script (or training on "
        "romanised text as well) restores the match. Script mismatch is common in Indian-language "
        "products, where many users type in Latin letters.",
        diagram="""
 trained on :  Hindi written in Devanagari
 users type :  aap kaise hain      (Latin letters)
               -> none of these tokens were seen as Hindi
""",
        topic="low-resource", level=4),
    # ------------------------------------------------------------------ failure-modes
    tf("If a machine translation reads fluently, it is safe to assume that it is faithful to the source.",
       False,
       "Fluency can be judged from the output alone. What does faithfulness need?",
       "Neural models are very good at producing natural sentences, including when the content is "
       "wrong. A dropped 'not', a changed amount or a swapped name leaves the sentence perfectly "
       "smooth. Faithfulness can only be judged against the source.",
       analogy="Like a stranger who gives directions with total confidence: the manner tells you "
               "nothing about whether the route is right.",
       topic="failure-modes", level=1),
    mcq("In machine translation, what is a hallucination?",
        ["Fluent output that has little or nothing to do with the source",
         "Output in which the words are right but their order is wrong",
         "Output that copies the source sentence without translating any of it",
         "Output that stops early because the end token came too soon"], 0,
        "The word is borrowed from seeing things that are not there.",
        "A hallucinated translation reads like a normal sentence but its content is not in the source. "
        "It is dangerous because nothing in the output looks wrong: a reader who does not know the "
        "source language has no reason to doubt it.",
        topic="failure-modes", level=1),
    mcq("English 'you' can be 'tum' (informal) or 'aap' (polite) in Hindi, so 'How are you?', said to a "
        "man, can be 'tum kaise ho' or 'aap kaise hain'. Why is this a risk for a translation system?",
        ["The source does not say which is meant, so the model has to guess",
         "Hindi has no word for 'you', so the model has to leave it out",
         "Both Hindi sentences are wrong, so the model has to rephrase",
         "The polite form is longer, so beam search is never able to pick it"], 0,
        "Is the choice between 'tum' and 'aap' written anywhere in the English?",
        "Hindi must choose a level of politeness that English does not mark. The model tends to pick "
        "what was more common in its training data, which can be the informal form in a message to a "
        "customer or an elder. The error is social, not grammatical, so automatic scores rarely see it.",
        diagram="""
                 +--> tum kaise ho      (informal)
 How are you? ---+
                 +--> aap kaise hain    (polite)
""",
        topic="failure-modes", level=1),
    out('pairs = [("where is the railway station", "station kahan hai"),\n'
        '         ("please send the report by Monday evening", "report"),\n'
        '         ("thank you", "dhanyavaad " * 5)]\n'
        'flag = []\n'
        'for n, (src, out) in enumerate(pairs):\n'
        '    ratio = len(out.split()) / len(src.split())\n'
        '    if ratio < 0.5 or ratio > 2:\n'
        '        flag.append(n)\n'
        'print(flag)',
        ["[1, 2]", "[1]", "[0, 1, 2]", "[2]"], 0,
        "Work out output words divided by source words for each pair, then compare with 0.5 and 2.",
        "Pair 0 has ratio 0.6, which is normal ('station kahan hai' = station where is). Pair 1 has 1 "
        "word for 7: content was dropped. Pair 2 has 5 words for 2: the same word is repeated. A length "
        "ratio far from normal is a cheap alarm for both failures; it needs no reference translation.",
        question="A cheap check on translations: flag any output that is far shorter or far longer than "
                 "its source. What does this print?",
        topic="failure-modes", level=2),
    mcq("A model trained mostly on army and police reports is used on hospital leaflets. 'The patient "
        "was discharged' comes out with a Hindi word that means a gun was fired. What is this failure, and why did it happen?",
        ["Domain shift: the medical sense of the word was rare in the training data",
         "Hallucination: the output has no connection of any kind with the source text",
         "Under-translation: a part of the source sentence has been left out",
         "Over-translation: a part of the source sentence was written twice"], 0,
        "What would 'discharged' usually be about in an army or police report?",
        "Words take special senses in special fields. A model picks the sense it saw most, and in those "
        "reports that was the wrong one for a hospital. A system should be tested, and if possible "
        "trained further, on text from the domain it will actually serve.",
        topic="failure-modes", level=2),
    mcq("On which kind of input is a neural translation model most likely to hallucinate?",
        ["Input unlike its training data, such as badly garbled text",
         "Input it has seen many times, such as the most common greetings",
         "Input whose length is close to that of an average sentence",
         "Input whose words are all listed in a bilingual dictionary"], 0,
        "When does a model have the least to go on?",
        "When the source is noisy, very short, in the wrong language or far from the training domain, "
        "the encoder gives the decoder little usable signal. The decoder is still a strong language "
        "model, so it writes something fluent anyway. Such input deserves extra checks.",
        topic="failure-modes", level=2),
    tf("A translation model sometimes returns the source sentence itself, untranslated. Comparing the "
       "output with the source catches this failure without any reference translation.", True,
       "What do you need in hand to notice that nothing was translated?",
       "Copying the source is a known failure, seen most on short, noisy or unfamiliar input. The output "
       "is 'fluent' in the wrong language. A check for identical or near-identical text, or for the "
       "wrong script, needs only the source and the output, so it can run on live traffic.",
       topic="failure-modes", level=2),
    out('import re\n'
        'src = "Pay Rs 1500 before 12 March"\n'
        'out = "12 March se pehle Rs 15000 do"\n'
        'a, b = re.findall(r"\\d+", src), re.findall(r"\\d+", out)\n'
        'print(sorted(a) == sorted(b), [n for n in a if n not in b])',
        ["False ['1500']", "True []", "False ['1500', '12']", "False ['15000']"], 0,
        "findall collects each run of digits as a string. Compare the two lists.",
        "The source has '1500' and '12'; the output has '12' and '15000'. The lists differ, and '1500' "
        "is the source number missing from the output. The sentence is fluent Hindi ('12 March se pehle "
        "Rs 15000 do' = 12 March before Rs 15000 give) with a tenfold error that this check catches.",
        question="Checking that the numbers of the source survive in the translation. What does this "
                 "print?",
        topic="failure-modes", level=3),
    out('ref = "the medicine is not safe".split()\n'
        'outputs = ["the medicine is very safe", "the drug is not safe"]\n'
        'for text in outputs:\n'
        '    words = text.split()\n'
        '    print(sum(w in ref for w in words) / len(words))',
        ["0.8\n0.8", "0.0\n1.0", "0.8\n1.0", "0.6\n0.8"], 0,
        "For each output, count the words that also occur in the reference and divide by 5.",
        "Each output has one word that is not in the reference ('very', 'drug'), so both score 4/5 = 0.8. "
        "Yet the first reverses the meaning and the second keeps it. Overlap counts words and does not "
        "weigh them, so critical words such as negations need their own checks.",
        question="Unigram precision (share of the output's words found in the reference) for two outputs. "
                 "What does this print?",
        topic="failure-modes", level=3),
    mcq("A Hindi-to-English system turns 'woh doctor hai' into 'He is a doctor' and 'woh nurse hai' into "
        "'She is a nurse' ('woh' = he or she). Where does the pattern come from, and what is a sound "
        "response in the product?",
        ["From frequencies in the training text; show both forms when the source is neutral",
         "From Hindi grammar, which marks gender on 'woh'; no change to the product is needed",
         "From the beam search, which favours 'He'; greedy decoding removes the pattern",
         "From the tokenizer, which splits 'nurse' badly; a larger vocabulary removes the pattern"], 0,
        "The source gives no gender. What else could the model base its choice on?",
        "The model fills the gap with the association most common in its data: doctors with 'he', "
        "nurses with 'she'. The source supports neither. Sound responses are to offer both "
        "translations, to use the surrounding text when it settles the question, and to test such "
        "neutral sentences as a standing check.",
        diagram="""
 woh doctor hai   ->   He is a doctor
 woh nurse hai    ->   She is a nurse
 (woh = he or she; the source gives no gender)
""",
        topic="failure-modes", level=4),
    mcq("A company machine-translates one lakh support messages a day into Hindi. No reference "
        "translations exist for this live traffic. Which plan is the best way to catch bad translations?",
        ["Automatic checks on length, numbers and names, plus regular sample review by speakers",
         "A daily BLEU score on the live traffic, computed with the source messages as references",
         "Translating back to English and passing every message whose wording comes back the same",
         "Watching the model's own probability for each output and trusting any that is above 0.5"], 0,
        "Which options need something that does not exist here, or trust the model to judge itself?",
        "BLEU needs references, and a source in another language is not one. A round trip can undo the "
        "same error twice and hide it, and a model is often confident when it is wrong. Cheap source "
        "versus output checks catch gross failures at scale; human review of samples catches the rest.",
        analogy="Like running a large codebase: linters on every commit, and human review on a sample "
                "that matters.",
        topic="failure-modes", level=4),
    # QUESTIONS-END
]
