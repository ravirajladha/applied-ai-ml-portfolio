from helpers import mcq, tf, out, fill, lesson

SUBJECT = "nlp-ngrams"

TOPICS = [
    ("lm-basics", "What a language model is and what it is for"),
    ("chain-markov", "The chain rule and the Markov assumption"),
    ("counting-mle", "Counting n-grams and maximum-likelihood estimates"),
    ("sentence-prob", "Sentence probability and log-probabilities"),
    ("smoothing", "Zeros, add-one and add-k smoothing"),
    ("backoff-interp", "Backoff, interpolation and Kneser-Ney"),
    ("perplexity", "Perplexity and cross-entropy"),
    ("unk-vocab", "Unknown words and the vocabulary"),
    ("generation", "Generating text from counts"),
    ("to-neural", "From n-grams to neural language models"),
]

LESSONS = {
    "lm-basics": lesson(
        "A language model answers one question: how likely is this piece of text? That single skill lets a "
        "phone keyboard suggest the next word and a speech recogniser choose between two sentences that "
        "sound alike.",
        ["A language model gives a probability to a whole sentence or, which comes to the same thing, to each "
         "possible next word given the words so far.",
         "The next-word probabilities over the whole vocabulary, including 'the sentence ends here', add up "
         "to 1.",
         "Systems use it to rank candidates: speech recognition, spelling correction and translation keep "
         "the candidate sentence that the model finds most likely.",
         "The model only knows the text it was built from. Usual word orders get a high probability, and "
         "text from another domain gets a low one, however good it is.",
         "A low probability means 'unusual in the training text', not 'wrong'. Long sentences and rare words "
         "lower it too."],
        example="""
after "namaste, aap":
  kaise   0.60
  kahan   0.25
  kaun    0.10
  (all other words together)  0.05
                      total   1.00
keyboard suggests: kaise
""",
        lang="text",
        trap="Reading the probability as a grammar check. A correct sentence about a rare topic can score "
             "below a broken sentence made of very common words. Compare candidates for the same input, of "
             "similar length."),
    "chain-markov": lesson(
        "A whole sentence is too rare to count directly, so its probability is split into one small "
        "prediction per word. The chain rule does that exactly; the Markov assumption then makes each "
        "prediction short enough to count.",
        ["Chain rule: P(w1 w2 w3) = P(w1) x P(w2 | w1) x P(w3 | w1 w2). It is exact for any distribution.",
         "The Markov assumption keeps only the last few words of the history. A bigram model uses 1 previous "
         "word, a trigram model 2, an n-gram model n - 1.",
         "An n-gram is a run of n words in a row. `<s>` marks the start of a sentence and `</s>` the end, so "
         "the first word has a context and the sentence has a probability of ending.",
         "A longer context is more specific but is seen less often, so its counts are less reliable. That "
         "is the basic trade-off in choosing n."],
        example="""
s = ["<s>"] + "kal baarish hogi".split() + ["</s>"]
for prev, word in zip(s, s[1:]):
    print(f"P({word} | {prev})")
# P(kal | <s>)
# P(baarish | kal)
# P(hogi | baarish)
# P(</s> | hogi)
""",
        trap="Thinking the Markov assumption says far-apart words are unrelated. It only says the model "
             "cannot see them: in 'the boys in the red bus are', a bigram model picks the verb from 'bus' "
             "alone."),
    "counting-mle": lesson(
        "The probabilities of an n-gram model are counts divided by counts. Once you can fill a small count "
        "table by hand, you can build the whole model.",
        ["Maximum-likelihood estimate (MLE) for a bigram: P(word | prev) = count(prev word) / count(prev), "
         "the share of times `prev` was followed by `word`.",
         "Order matters: ('garam', 'dosa') and ('dosa', 'garam') are different bigrams with separate counts.",
         "Add `<s>` and `</s>` to every sentence before counting, and never count a pair that runs from the "
         "end of one sentence into the start of the next.",
         "A trigram uses the same rule one step up: count(a b c) / count(a b).",
         "MLE makes the training text as probable as possible, so anything that was not seen in training "
         "gets probability 0."],
        example="""
from collections import Counter
corpus = ["dosa garam hai", "idli garam hai", "dosa lao"]
sents = [["<s>"] + s.split() + ["</s>"] for s in corpus]
uni = Counter(w for s in sents for w in s)
bi = Counter(p for s in sents for p in zip(s, s[1:]))
print(bi[("<s>", "dosa")], uni["<s>"])      # 2 3
print(bi[("dosa", "garam")] / uni["dosa"])  # 0.5
print(bi[("garam", "hai")] / uni["garam"])  # 1.0
""",
        trap="Dividing by the wrong count. P(garam | dosa) divides by how often 'dosa' occurred, not by how "
             "often 'garam' occurred and not by the total number of bigrams."),
    "sentence-prob": lesson(
        "To score a sentence, multiply one probability per word, plus one for ending. In practice we add "
        "logarithms, because a product of many small numbers is awkward to store and to compare.",
        ["Bigram sentence probability = P(w1 | <s>) x P(w2 | w1) x ... x P(</s> | last word). A sentence of "
         "3 words has 4 factors.",
         "A sentence never seen in training can still get a probability above 0, as long as each of its "
         "bigrams was seen.",
         "The log of a product is the sum of the logs, so models store log-probabilities and add them. The "
         "total is negative, and closer to 0 means more probable.",
         "Adding a word can never raise the product, so long sentences tend to score lower. Compare per-word "
         "averages when the lengths differ.",
         "One factor of 0 makes the whole product 0, and log(0) is undefined. This is why smoothing is "
         "needed."],
        example="""
import math
factors = [0.4, 0.5, 0.1, 0.5]   # last one: P(</s> | ...)
print(round(math.prod(factors), 3))        # 0.01
logs = [math.log10(p) for p in factors]
print(round(sum(logs), 3))                 # -2.0
print(round(sum(logs) / len(logs), 3))     # -0.5
""",
        trap="Leaving out the end marker. Without P(</s> | last word), a half-finished sentence such as "
             "'I want to' scores at least as high as every complete sentence that begins with it."),
    "smoothing": lesson(
        "A new sentence almost always contains a word pair that the training text never had. With raw "
        "counts that pair gets probability 0 and wipes out the whole sentence. Smoothing moves a little "
        "probability to unseen pairs.",
        ["Add-one (Laplace): P(word | prev) = (count(prev word) + 1) / (count(prev) + V). V is the number of "
         "different words that can be predicted, including `</s>`.",
         "Add-k uses a fraction k in place of 1: (count + k) / (count(prev) + k x V). A small k such as 0.05 "
         "moves much less probability.",
         "The extra probability is taken from the pairs that were seen, so their estimates drop.",
         "With a large vocabulary almost every pair is unseen, so add-one hands most of the probability to "
         "unseen pairs. That is why it works poorly for n-gram models.",
         "Add-k gives every unseen pair in a context the same probability, whether its word is common or "
         "rare."],
        example="""
c_pair, c_prev, V = 6, 10, 40     # "masala dosa", "masala"
print(c_pair / c_prev)                         # 0.6
print((c_pair + 1) / (c_prev + V))             # 0.14
k = 0.05
print(round((c_pair + k) / (c_prev + k * V), 3))   # 0.504
print(1 / (c_prev + V))                        # 0.02
""",
        trap="Using the wrong V. V is the number of different words, not the number of words in the corpus "
             "and not the number of words seen after this context. With the wrong V, the probabilities of a "
             "context no longer add up to 1."),
    "backoff-interp": lesson(
        "When a three-word pattern is missing, the last two words or the last word still carry "
        "information. Backoff and interpolation are two ways to use shorter contexts when the long one has "
        "little or no data.",
        ["Backoff: use the trigram estimate if its count is above zero; otherwise fall back to the bigram, "
         "then to the unigram.",
         "Interpolation: always mix the orders, P = l3 x P(trigram) + l2 x P(bigram) + l1 x P(unigram), with "
         "weights that add up to 1.",
         "The weights are chosen on held-out text, which is text kept aside from training. On the training "
         "text itself the trigram would always win.",
         "For true probabilities, backoff must first discount the seen counts so that something is left for "
         "the lower order. 'Stupid backoff' skips this and returns scores, not probabilities.",
         "Kneser-Ney smoothing adds one idea to the lower order: rate a word by how many different words it "
         "has followed (its continuation count), not by how often it occurred."],
        example="""
P(aaya | ghar par) from three models
  trigram  P(aaya | ghar par) = 0.00   (never seen)
  bigram   P(aaya | par)      = 0.20
  unigram  P(aaya)            = 0.02
weights 0.5, 0.4, 0.1

0.5 x 0.00 + 0.4 x 0.20 + 0.1 x 0.02 = 0.082
""",
        lang="text",
        trap="Trusting raw frequency in the lower order. 'Lanka' may be frequent in a news corpus, but it "
             "nearly always follows 'Sri'. After a new context it is a poor guess, and continuation counts "
             "are what correct this."),
    "perplexity": lesson(
        "Perplexity turns 'how well does this model predict new text?' into one number. It is the standard "
        "score for comparing language models, so you should be able to work it out by hand and to know when "
        "a comparison is unfair.",
        ["Take the probability the model gave to each token of a test text. Cross-entropy is the average of "
         "-log2 of those probabilities, in bits per word.",
         "Perplexity = 2 to the power of the cross-entropy, which equals the N-th root of 1 / P(test text). "
         "N counts every predicted token: `</s>` yes, `<s>` no.",
         "Lower is better. At a perplexity of 50 the model is, on average, in the position of someone "
         "guessing between 50 words with nothing to favour any of them.",
         "Measure it on text that was not used for training, and compare two models only on the same test "
         "text with the same vocabulary.",
         "One test word with probability 0 makes the perplexity infinite, so an unsmoothed model cannot be "
         "scored on text that has an unseen n-gram."],
        example="""
import math
probs = [0.25, 0.5, 0.25, 0.125]   # one per test token
bits = [-math.log2(p) for p in probs]
print(bits)                 # [2.0, 1.0, 2.0, 3.0]
H = sum(bits) / len(bits)
print(H, 2 ** H)            # 2.0 4.0
""",
        trap="Comparing perplexities that were measured differently. A model with a small vocabulary that "
             "turns rare words into `<unk>` has an easier task and gets a lower number without being a "
             "better model."),
    "unk-vocab": lesson(
        "Real text always contains words the model has never met: names, typos, new slang. A model needs a "
        "rule for them, or its first unknown word breaks every calculation.",
        ["The vocabulary is the fixed list of words the model can predict. A test word outside it is called "
         "out-of-vocabulary (OOV).",
         "Closed vocabulary: the task guarantees that only known words occur. Open vocabulary: unknown words "
         "can occur, and each is replaced by the special token `<unk>`.",
         "`<unk>` must occur in training. The usual recipe: fix the vocabulary (say, words seen at least "
         "twice), replace every other training word by `<unk>`, then count as usual.",
         "Smoothing does not solve this. It gives probability to unseen combinations of known words, not to "
         "words outside the vocabulary.",
         "The OOV rate is the share of test tokens outside the vocabulary. The more words become `<unk>`, "
         "the easier the task and the lower the perplexity."],
        example="""
vocab = {"bus", "late", "hai", "<unk>"}
test = "bus bahut late hai yaar".split()
mapped = [w if w in vocab else "<unk>" for w in test]
print(mapped)
# ['bus', '<unk>', 'late', 'hai', '<unk>']
print(mapped.count("<unk>") / len(mapped))   # 0.4
""",
        trap="Adding `<unk>` to the vocabulary but never to the training text. Its count stays 0, so the "
             "first unknown test word still gets probability 0, or only what smoothing hands out."),
    "generation": lesson(
        "An n-gram model can write: start at `<s>`, draw a next word from the counts, and repeat until "
        "`</s>` comes out. What it writes shows clearly what the model has learned and what it has not.",
        ["Sampling means drawing the next word with its probability: a word that follows the context 70% of "
         "the time is drawn about 70% of the time.",
         "Always taking the most likely word gives the same text every time and can get stuck in a loop.",
         "A unigram model produces a jumble of frequent words; bigrams give sensible pairs; trigrams and "
         "4-grams give fluent phrases.",
         "Without smoothing, every n-gram in the output occurred in the training text, because unseen ones "
         "have probability 0.",
         "With a high n and a small corpus, most contexts have only one continuation, so the model replays "
         "its training text word for word."],
        example="""
nxt = {"<s>": ["aaj", "kal"], "aaj": ["chutti"],
       "kal": ["chutti", "kaam"], "chutti": ["hai"],
       "kaam": ["hai"], "hai": ["</s>"]}
draws = [1, 0, 1, 0, 0]      # stand-ins for random picks
word, text = "<s>", []
for d in draws:
    word = nxt[word][d % len(nxt[word])]
    if word == "</s>":
        break
    text.append(word)
print(" ".join(text))        # kal chutti hai
""",
        trap="Taking fluent output as proof of a good model. A 4-gram model trained on a small corpus sounds "
             "perfect because it is quoting. Check how much of the output is copied from the training text."),
    "to-neural": lesson(
        "For many years n-gram models were a standard part of speech recognition and translation. Their three "
        "weaknesses explain why neural language models replaced them, and what word vectors were meant to fix.",
        ["Sparsity: with V words there are V x V possible bigrams and V x V x V trigrams. No corpus contains "
         "more than a tiny share, so most counts are 0.",
         "No sharing: words are unrelated symbols. Counts for 'red car' say nothing about 'blue car' or "
         "'red bus'.",
         "Fixed window: nothing before the last n - 1 words can affect the prediction, and raising n makes "
         "the sparsity worse.",
         "A neural language model gives each word a vector (an embedding). Similar words get similar "
         "vectors, so what is learned for one word carries over to its neighbours.",
         "Recurrent networks have no fixed window, and a transformer's window is far longer than an n-gram's. "
         "The task stays the same: predict the next word, scored by perplexity."],
        example="""
            n-gram model         neural model
stores      a count per n-gram   vectors + weights
"red" vs    two unrelated        two nearby vectors
"blue"      symbols
unseen      probability 0,       a sensible value,
n-gram      needs smoothing      from similar words
context     last n - 1 words     long (RNN, transformer)
""",
        lang="text",
        trap="Thinking neural models made the n-gram ideas obsolete. The chain rule, next-word prediction, "
             "cross-entropy and perplexity are exactly the same; only the way P(next word | history) is "
             "computed has changed."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- lm-basics
    mcq("What does a language model do with a piece of text?",
        ["It gives the text a probability: how likely this word sequence is",
         "It gives the text a label, such as its topic or its sentiment",
         "It gives the text a tree that shows its full grammatical structure",
         "It gives each word a dictionary meaning and a part of speech"], 0,
        "Think of what a keyboard needs in order to suggest your next word.",
        "A language model scores word sequences: it says how probable a sentence is, or how probable each "
        "next word is after the words so far. Labels, parse trees and dictionary entries are the outputs of "
        "other tools.",
        topic="lm-basics", level=1),
    mcq("A speech recogniser hears a sound that fits both 'please bring some rice' and 'please bring some "
        "rise'. The audio alone cannot decide. How does a language model help?",
        ["It scores both word sequences and prefers the more usual one",
         "It replays the audio and measures the sound more precisely",
         "It checks both spellings in a dictionary and drops the bad one",
         "It keeps whichever candidate has the smaller number of words"], 0,
        "Both candidates are made of real, correctly spelt words.",
        "'bring some rice' is far more common in text than 'bring some rise', so the model gives the first "
        "sentence a higher probability and the recogniser keeps it. A dictionary cannot help: 'rise' is a "
        "real word.",
        analogy="A friend on a noisy phone line: you fill in the word you could not hear with the one that "
                "makes a normal sentence.",
        diagram="""
 sound ->  "please bring some rice"   candidate 1
       ->  "please bring some rise"   candidate 2
            which is the more likely sentence?
""",
        topic="lm-basics", level=1),
    out("from collections import Counter\n"
        "after_good = Counter({'morning': 6, 'night': 3, 'luck': 1})\n"
        "total = sum(after_good.values())\n"
        "print(after_good['night'] / total)",
        ["0.3", "3", "0.5", "0.33"], 0,
        "A probability is a share: this word's count out of all the counts.",
        "'good' was followed by some word 6 + 3 + 1 = 10 times, and 3 of those were 'night': 3 / 10 = 0.3. "
        "3 is the raw count, 0.5 divides by the largest count, and 0.33 leaves 'luck' out of the total.",
        question="Words seen right after 'good' in some chat messages, with their counts. What does this print?",
        topic="lm-basics", level=1),
    fill("After 'ek cup', a language model gives 'chai' a probability of 0.5 and 'coffee' 0.3. Everything "
         "else that could come next (all other words, or the end of the sentence) must share ____ (write a decimal with one place, like 0.4).", "0.2",
         "What must all the next-word probabilities add up to?",
         "The probabilities of all possible next words add up to 1, so the rest share 1 - 0.5 - 0.3 = 0.2.",
         diagram="""
 after "ek cup"
   chai      0.5   ##########
   coffee    0.3   ######
   the rest   ?    ????
""",
         topic="lm-basics", level=1),
    mcq("A user types 'I will meat you at 5'. Every word is in the dictionary, so a dictionary-based spell "
        "checker stays silent. How can a language model catch the mistake?",
        ["It finds 'will meat you' far less probable than 'will meet you'",
         "It flags 'meat' because it is a rarer word overall than 'meet' is",
         "It looks up 'meat' and learns that the word cannot be a verb",
         "It counts how many letters differ between 'meat' and 'meet'"], 0,
        "'meat' is fine in 'we eat meat'. What makes it odd here?",
        "The model compares word sequences in context: 'will meet you' is common and 'will meat you' almost "
        "never occurs. Word frequency alone would flag 'meat' everywhere, including where it is right.",
        topic="lm-basics", level=2),
    tf("After any history, a language model's probabilities for the next token, taken over the whole "
       "vocabulary and the end-of-sentence marker, add up to 1.", True,
       "Something must come next, even if it is 'the sentence stops here'.",
       "The next token is certainly one of the vocabulary words or the end marker, so their probabilities "
       "form a distribution that sums to 1. This is what lets us multiply them into a sentence probability.",
       topic="lm-basics", level=2),
    out("acoustic = {'recognise speech': 0.4, 'wreck a nice beach': 0.6}\n"
        "lm = {'recognise speech': 0.01, 'wreck a nice beach': 0.0001}\n"
        "score = {c: acoustic[c] * lm[c] for c in acoustic}\n"
        "best = max(score, key=score.get)\n"
        "print(best, round(score[best], 4))",
        ["recognise speech 0.004", "wreck a nice beach 0.6", "wreck a nice beach 0.0001",
         "recognise speech 0.41"], 0,
        "The two scores are multiplied, so a tiny factor can outweigh a small lead.",
        "0.4 x 0.01 = 0.004 beats 0.6 x 0.0001 = 0.00006. The sound fits 'wreck a nice beach' slightly "
        "better, but the language model finds it 100 times less likely as a sentence, and that decides. "
        "0.41 would come from adding the two scores.",
        question="A recogniser multiplies how well each candidate fits the sound by the language model's "
                 "probability for it. What does this print?",
        topic="lm-basics", level=2),
    mcq("A next-word model built only from newspaper English is put into a chat keyboard used for messages "
        "such as 'kal milte hain bro'. Its suggestions are poor. What is the most direct reason?",
        ["Its probabilities describe newspaper text, not chat text",
         "Chat messages are too short for any model to predict",
         "Newspaper text has too few words to build a model from",
         "Mixed-language words cannot be stored as counted symbols"], 0,
        "Where did every one of its probabilities come from?",
        "A language model is a summary of its training text. Word orders that are common in chat never "
        "occurred in the newspaper text, so they get low or zero probability. The fix is training text "
        "from the same domain as the use.",
        analogy="A cricket commentator asked to commentate on kabaddi: fluent, but with the wrong phrases "
                "ready.",
        topic="lm-basics", level=3),
    tf("If a language model gives a sentence a very low probability, the sentence must be ungrammatical.",
       False,
       "Think of a correct sentence that is 40 words long, or one full of rare names.",
       "Low probability means 'unlike the training text'. A long sentence multiplies many factors below 1, "
       "and a rare word or an unusual topic lowers the score too, while a short broken sentence of common "
       "words can score higher.",
       topic="lm-basics", level=3),
    mcq("A spelling corrector scores each candidate c for a typed word x as P(x | c) x P(c)^w, where P(c) "
        "comes from a language model over the sentence and w is a weight. After w is raised from 1 to 5, "
        "it starts 'correcting' rare names that were typed correctly into common words. Why?",
        ["The language model now outweighs the evidence of what was typed",
         "The error model P(x | c) is now counted five times for each word",
         "Raising w makes the candidate probabilities add up to more than 1",
         "A larger w makes the language model forget the frequent words"], 0,
        "Raising a number below 1 to the 5th power widens the gap between common and rare words.",
        "P(c)^5 stretches the frequency gap: if the model rates one word 10 times higher than another, it is "
        "now favoured 100,000 to 1. That overrules P(x | c), which says the typed word matches the rare name exactly. The weight trades "
        "fluency against faithfulness to the input and must be tuned on held-out examples.",
        topic="lm-basics", level=4),
    # ---------------------------------------------------------------- chain-markov
    mcq("Which line is the chain rule for the three-word sentence 'main ghar gaya'?",
        ["P(main) x P(ghar | main) x P(gaya | main ghar)",
         "P(main) x P(ghar) x P(gaya), each word on its own",
         "P(main) + P(ghar | main) + P(gaya | main ghar)",
         "P(ghar | main) x P(gaya | ghar), with no P(main)"], 0,
        "Each word is predicted from everything before it, and 'and' means multiply.",
        "The chain rule multiplies one factor per word, each conditioned on all the earlier words. "
        "Multiplying plain P(word) values assumes the words are independent, and probabilities of steps "
        "that must all happen are multiplied, not added.",
        diagram="""
 main      ghar          gaya
  |         |             |
 P(main) x P(ghar|main) x P(gaya|main ghar)
""",
        topic="chain-markov", level=1),
    mcq("A bigram model makes the Markov assumption. What does that assumption say about predicting the "
        "next word?",
        ["Only the one word just before it matters",
         "Only the first word of the sentence matters",
         "Every earlier word matters to the same degree",
         "No earlier word in the sentence matters"], 0,
        "'Bi' means two: the word being predicted and how many others?",
        "A bigram model approximates P(word | whole history) by P(word | previous word). Using no earlier "
        "word at all would be a unigram model.",
        analogy="A shopkeeper who remembers only the last thing you said: after '...and two samosas' he has "
                "forgotten that you first asked for tea.",
        topic="chain-markov", level=1),
    fill("An n-gram model predicts each word from the n - 1 words before it. So a trigram model looks back "
         "at the previous ____ words (write a whole number in digits).", "2",
         "A trigram is three words in a row: the predicted word and its context.",
         "A trigram is 3 words: the 2 context words plus the word being predicted. A bigram model looks "
         "back 1 word and a 4-gram model 3 words.",
         topic="chain-markov", level=1),
    out("words = ['<s>'] + 'chai garam hai'.split() + ['</s>']\n"
        "bigrams = list(zip(words, words[1:]))\n"
        "print(len(bigrams), bigrams[0])",
        ["4 ('<s>', 'chai')", "2 ('chai', 'garam')", "5 ('<s>', 'chai')", "3 ('<s>', 'chai')"], 0,
        "Count the tokens after the markers are added; a list of k tokens has k - 1 neighbouring pairs.",
        "With both markers there are 5 tokens and so 4 bigrams, the first being ('<s>', 'chai'). Without "
        "markers there would be only 2; 5 is the number of tokens, not of pairs; 3 forgets the end marker.",
        question="A sentence is wrapped in a start marker and an end marker before its bigrams are listed. "
                 "What does this print?",
        topic="chain-markov", level=2),
    out("n = 3\n"
        "words = ['<s>'] * (n - 1) + 'woh kal aayega'.split() + ['</s>']\n"
        "grams = [tuple(words[i:i + n]) for i in range(len(words) - n + 1)]\n"
        "print(len(grams))\n"
        "print(grams[0])",
        ["4\n('<s>', '<s>', 'woh')", "3\n('<s>', 'woh', 'kal')", "1\n('woh', 'kal', 'aayega')",
         "6\n('<s>', '<s>', 'woh')"], 0,
        "A trigram model needs two context tokens even for the very first word.",
        "Two start markers give 6 tokens and 6 - 3 + 1 = 4 trigrams, one per predicted token (woh, kal, "
        "aayega, </s>). The first is ('<s>', '<s>', 'woh'). With one start marker the first word would have "
        "no full context and there would be 3 trigrams.",
        question="Padding a sentence for a trigram model. What does this print?",
        topic="chain-markov", level=2),
    tf("The chain rule itself involves no approximation; an n-gram model becomes approximate only when it "
       "cuts the history down to the last n - 1 words.", True,
       "One of the two steps is plain probability theory. Which?",
       "P(w1 ... wk) = P(w1) x P(w2 | w1) x ... holds for every distribution. The approximation is the "
       "Markov assumption, which replaces the full history by a short one so that the factors can be "
       "counted.",
       topic="chain-markov", level=2),
    mcq("A trigram model must choose between 'is' and 'are' for the blank in 'The keys to the old wooden "
        "cupboard ___'. What does it base the choice on, and which way does it lean?",
        ["On 'wooden cupboard', so it leans towards 'is'",
         "On 'keys', so it correctly leans towards 'are'",
         "On the whole sentence, so it leans towards 'are'",
         "On 'cupboard' alone, so it leans towards 'is'"], 0,
        "A trigram model sees exactly two words of context.",
        "The context of a trigram model is the last two words, 'wooden cupboard', a singular noun phrase, so "
        "'is' looks likely. The real subject 'keys' is six words back and invisible. Using 'cupboard' alone "
        "is what a bigram model does.",
        diagram="""
 The keys to the old wooden cupboard  ___
      ^                 ^------^       ^
   subject (plural)     context     is / are ?
""",
        topic="chain-markov", level=3),
    out("from collections import Counter\n"
        "text = 'aaj chai garam hai aaj pani garam hai aaj chai thandi hai'.split()\n"
        "for k in (1, 2, 3):\n"
        "    hist = Counter(tuple(text[i:i + k]) for i in range(len(text) - k))\n"
        "    print(k, sum(c > 1 for c in hist.values()))",
        ["1 4\n2 3\n3 1", "1 6\n2 7\n3 8", "1 4\n2 2\n3 0", "1 11\n2 10\n3 9"], 0,
        "For each length, list the runs of k words that have a next word, and see which ones repeat.",
        "Repeated histories: 4 single words (aaj, chai, garam, hai), 3 pairs (aaj chai, garam hai, hai aaj) "
        "and only 1 triple (garam hai aaj). Longer histories repeat less, so there is less to count from. "
        "6, 7, 8 are the numbers of different histories; 11, 10, 9 are the numbers of positions.",
        question="A 12-word text. For history lengths 1, 2 and 3, how many different histories occur more "
                 "than once? What does this print?",
        topic="chain-markov", level=3),
    mcq("A team has a 2-million-word corpus and moves from a trigram to a 6-gram model, with no other "
        "change. Perplexity on held-out text gets worse. What is the most likely explanation?",
        ["Most 5-word contexts were seen once or never, so the estimates rest on almost no data",
         "The chain rule stops being exact once the history is longer than three or four words",
         "A 6-gram model must multiply twice as many factors for each sentence that it has to score",
         "Longer contexts ignore the most recent words, which carry most of the information"], 0,
        "How often does one exact run of five words repeat in two million words?",
        "A longer context is more specific and therefore rarer. With the same data, most 5-word contexts "
        "have a count of 0 or 1, so the model falls back on smoothing most of the time. The number of "
        "factors per sentence does not change with n, and a longer context still contains the recent words.",
        analogy="Asking for a witness who saw all five events in order: far fewer people qualify than for "
                "'who saw the last one?'.",
        topic="chain-markov", level=4),
    tf("The chain rule can also be applied from right to left: P(w1 w2 w3) = P(w3) x P(w2 | w3) x "
       "P(w1 | w2 w3). Language models go left to right because that matches how text is read and "
       "generated, not because the mathematics requires it.", True,
       "The product rule P(A and B) = P(A) x P(B | A) does not care which event is called A.",
       "Any ordering of the variables gives a valid factorisation of the joint probability. Left-to-right "
       "is chosen because next-word prediction is the useful task; a right-to-left model is a valid "
       "language model and both directions are used in practice.",
       topic="chain-markov", level=4),
    # ---------------------------------------------------------------- counting-mle
    out("words = 'mujhe chai chahiye'.split()\n"
        "print(list(zip(words, words[1:])))",
        ["[('mujhe', 'chai'), ('chai', 'chahiye')]",
         "[('mujhe', 'chai'), ('chai', 'chahiye'), ('chahiye', 'mujhe')]",
         "[('mujhe', 'chai', 'chahiye')]",
         "[('mujhe', 'mujhe'), ('chai', 'chai'), ('chahiye', 'chahiye')]"], 0,
        "`words[1:]` is the same list moved one place to the left; `zip` stops at the shorter list.",
        "zip pairs each word with the word after it: two neighbouring pairs, the bigrams of the sentence. "
        "The last word has no word after it, so there is no wrap-around pair.",
        question="A bigram is two words in a row. What does this print?",
        topic="counting-mle", level=1),
    out("from collections import Counter\n"
        "corpus = ['ravi likes chai', 'meena likes coffee', 'ravi likes coffee']\n"
        "uni = Counter(w for s in corpus for w in s.split())\n"
        "print(uni['likes'], uni['chai'], len(uni))",
        ["3 1 5", "3 1 9", "1 1 5", "3 1 3"], 0,
        "`len` of a Counter is the number of different keys, not the sum of the counts.",
        "'likes' occurs 3 times and 'chai' once. The corpus has 9 words in all (tokens) but only 5 "
        "different ones (types): ravi, likes, chai, meena, coffee. len(uni) counts the types.",
        question="Counting single words (unigrams) in three sentences. What does this print?",
        topic="counting-mle", level=1),
    mcq("How is the maximum-likelihood estimate of the bigram probability P(garam | chai) worked out from "
        "counts?",
        ["count('chai garam') / count('chai')",
         "count('chai garam') / count('garam')",
         "count('chai garam') / count(all bigrams)",
         "count('garam') / count(all the words)"], 0,
        "Of all the times 'chai' occurred, in what share was 'garam' the next word?",
        "P(garam | chai) is the share of 'chai' occurrences that were followed by 'garam', so the pair "
        "count is divided by the count of the context word 'chai'. Dividing by all bigrams gives the "
        "probability of the pair itself, and the last option is the unigram probability of 'garam'.",
        analogy="A batter's boundary rate: boundaries hit divided by balls that this batter faced, not by "
                "all the balls in the match.",
        topic="counting-mle", level=1),
    fill("In a small corpus the word 'chai' occurs 4 times, and 3 of those times the next word is 'garam'. "
         "The maximum-likelihood estimate of P(garam | chai) is ____ (write a decimal with two places, like "
         "0.25).", "0.75",
         "Pair count divided by the count of the first word.",
         "P(garam | chai) = count('chai garam') / count('chai') = 3 / 4 = 0.75.",
         topic="counting-mle", level=1),
    tf("The bigrams ('chai', 'garam') and ('garam', 'chai') contain the same two words, so a bigram model "
       "keeps one shared count for them.", False,
       "'chai garam hai' and 'garam chai lao' are different word orders.",
       "A bigram is an ordered pair: the first word is the context and the second is the word predicted. "
       "P(garam | chai) and P(chai | garam) come from two separate counts and are usually different.",
       topic="counting-mle", level=1),
    out("from collections import Counter\n"
        "corpus = ['ravi likes chai', 'meena likes coffee', 'ravi likes coffee']\n"
        "sents = [['<s>'] + s.split() + ['</s>'] for s in corpus]\n"
        "uni = Counter(w for s in sents for w in s)\n"
        "bi = Counter(p for s in sents for p in zip(s, s[1:]))\n"
        "print(round(bi[('likes', 'coffee')] / uni['likes'], 3))\n"
        "print(round(bi[('chai', '</s>')] / uni['chai'], 3))",
        ["0.667\n1.0", "1.0\n0.333", "0.167\n0.083", "0.667\n0.0"], 0,
        "For each line: how often did the first word occur, and how often was it followed by the second?",
        "'likes' occurs 3 times and is followed by 'coffee' twice: 2/3 = 0.667. 'chai' occurs once and is "
        "followed by the end marker: 1/1 = 1.0. Dividing by the count of the second word gives 1.0 and "
        "0.333; dividing by all 12 bigrams gives 0.167 and 0.083.",
        question="Bigram estimates from three sentences with start and end markers. What does this print?",
        topic="counting-mle", level=2),
    mcq("The table holds bigram counts: the row is the previous word, the column is the next word. What is "
        "the maximum-likelihood estimate of P(doodh | garam)?",
        ["2/4 = 0.50: divide by the total of the 'garam' row",
         "2/3 = 0.67: divide by the total of the 'doodh' column",
         "2/8 = 0.25: divide by the total of the whole table",
         "2/2 = 1.00: divide by the largest count in the row"], 0,
        "The context word is fixed. Which total says how often that context occurred?",
        "'garam' was followed by something 1 + 2 + 1 = 4 times, and by 'doodh' twice: 2/4 = 0.5. The "
        "column total answers a different question, P(garam | next word is doodh), and the table total "
        "gives the probability of the pair.",
        code="prev \\ next    pani   doodh   </s>\n"
             "thanda           3      1      0\n"
             "garam            1      2      1",
        lang="text",
        topic="counting-mle", level=2),
    out("from collections import Counter\n"
        "sents = [s.split() for s in ['garam chai', 'chai garam hai', 'thandi chai']]\n"
        "uni = Counter(w for s in sents for w in s)\n"
        "bi = Counter(p for s in sents for p in zip(s, s[1:]))\n"
        "after_chai = sum(c for (a, b), c in bi.items() if a == 'chai')\n"
        "print(uni['chai'], after_chai)",
        ["3 1", "3 3", "3 2", "1 1"], 0,
        "Look at where 'chai' stands in each of the three sentences.",
        "'chai' occurs 3 times, but only once is there a word after it. Dividing the bigram counts by 3 "
        "makes the next-word probabilities after 'chai' add up to 1/3. With an end marker the two "
        "sentence-final cases are counted as ('chai', '</s>') and the total is 1 again.",
        question="No end markers are added here. How often does 'chai' occur, and how often is it followed "
                 "by a word? What does this print?",
        topic="counting-mle", level=3),
    out("from collections import Counter\n"
        "corpus = ['aaj mausam accha hai', 'kal mausam accha tha',\n"
        "          'khana accha hai', 'aaj mausam accha tha']\n"
        "sents = [['<s>', '<s>'] + s.split() + ['</s>'] for s in corpus]\n"
        "tri = Counter(t for s in sents for t in zip(s, s[1:], s[2:]))\n"
        "bi = Counter(p for s in sents for p in zip(s, s[1:]))\n"
        "print(round(tri[('mausam', 'accha', 'hai')] / bi[('mausam', 'accha')], 3))",
        ["0.333", "0.5", "0.25", "0.667"], 0,
        "The context is now two words. Count how often that pair occurs, then how often 'hai' follows it.",
        "'mausam accha' occurs 3 times and is followed by 'hai' once: 1/3 = 0.333. 0.5 is the bigram "
        "estimate P(hai | accha) = 2/4, which ignores 'mausam'; 0.25 divides the trigram count by the "
        "count of 'accha' alone; 0.667 is P(tha | mausam accha).",
        question="A trigram estimate, P(hai | mausam accha), from four sentences. What does this print?",
        topic="counting-mle", level=3),
    out("from collections import Counter\n"
        "corpus = ['ravi likes chai', 'meena likes coffee']\n"
        "flat = ' '.join(corpus).split()\n"
        "bi = Counter(zip(flat, flat[1:]))\n"
        "print(bi[('chai', 'meena')], bi[('likes', 'chai')], sum(bi.values()))",
        ["1 1 5", "0 1 4", "0 1 5", "1 1 6"], 0,
        "After the join, what comes right after 'chai' in the flat list?",
        "Joining the sentences makes 'chai meena' look like a real bigram, so the model learns a pair that "
        "nobody wrote: 5 bigrams where the two sentences have only 4. Count each sentence separately, "
        "between its own start and end markers.",
        question="A bug to spot: the sentences are joined into one list before counting. What does this "
                 "print?",
        topic="counting-mle", level=3),
    mcq("In a 50-million-word corpus the context 'saffron kulfi' occurs twice, once followed by 'recipe'. "
        "The maximum-likelihood estimate is P(recipe | saffron kulfi) = 0.5. Why do practitioners distrust "
        "this number even though it is not zero?",
        ["Two observations are too few: one more example would move it to 0.33 or 0.67",
         "The estimate is pulled towards 0.5 whenever a context is made of two words",
         "A trigram probability can never be larger than the matching bigram probability",
         "The corpus is so large that every estimate taken from it is close to zero"], 0,
        "How much would the estimate change if a third occurrence turned up?",
        "A ratio of two tiny counts swings wildly with each new example, so it says little about the true "
        "rate. This is why models mix in the better-supported bigram and unigram estimates when a context "
        "is rare, and not only when a count is exactly zero.",
        topic="counting-mle", level=4),
    mcq("A bigram model was counted from text that had been lower-cased and stripped of punctuation. In "
        "production it gives probability 0 to 'Chai lao!', although 'chai lao' occurs 500 times in the "
        "training text. What is the bug?",
        ["Scoring skips the cleaning used in training, so 'Chai' and 'lao!' are unknown symbols",
         "The model needs more smoothing, because a count of 500 is far too small to be reliable",
         "Production sentences are shorter than training ones, so they lack enough context",
         "The start and end markers were added twice, which doubles every bigram count"], 0,
        "To a count table, is 'Chai' the same key as 'chai'?",
        "An n-gram model matches exact strings. 'Chai' and 'lao!' never occurred in the cleaned training "
        "text, so every bigram that contains them has a count of 0. The same tokenising and normalising "
        "must be applied to training text and to every input that is scored.",
        topic="counting-mle", level=4),
    # ---------------------------------------------------------------- sentence-prob
    out("p = {('<s>', 'aaj'): 0.5, ('aaj', 'chutti'): 0.2,\n"
        "     ('chutti', 'hai'): 0.5, ('hai', '</s>'): 0.4}\n"
        "words = ['<s>', 'aaj', 'chutti', 'hai', '</s>']\n"
        "prob = 1.0\n"
        "for pair in zip(words, words[1:]):\n"
        "    prob *= p[pair]\n"
        "print(round(prob, 3))",
        ["0.02", "0.05", "1.6", "0.04"], 0,
        "One factor for each neighbouring pair, the pair with the end marker included.",
        "0.5 x 0.2 x 0.5 x 0.4 = 0.02. Leaving out the end-marker factor gives 0.05, leaving out the "
        "start factor gives 0.04, and adding the four numbers gives 1.6, which is not even a probability.",
        question="The probability of the sentence 'aaj chutti hai' under a bigram model. What does this "
                 "print?",
        topic="sentence-prob", level=1),
    mcq("A bigram model scores the sentence 'chai garam hai' with four factors: P(chai | <s>), "
        "P(garam | chai), P(hai | garam) and one more. Which one?",
        ["P(</s> | hai): the sentence ends after 'hai'",
         "P(hai | </s>): 'hai' comes after the end marker",
         "P(<s> | hai): a new sentence starts after 'hai'",
         "P(hai): how common 'hai' is in the whole corpus"], 0,
        "Once 'hai' has been written, what is still left for the model to predict?",
        "The last factor is the probability that the sentence stops after 'hai'. Without it 'chai garam' "
        "would score at least as high as 'chai garam hai', and a sentence that stops in an odd place "
        "would not be penalised.",
        diagram="""
 <s> -> chai -> garam -> hai -> </s>
     f1      f2       f3     f4
""",
        topic="sentence-prob", level=1),
    tf("Each factor in a sentence's probability is at most 1, so a normal 30-word sentence usually gets a "
       "much smaller probability than a normal 5-word sentence.", True,
       "What happens to a product each time you multiply by a number such as 0.1?",
       "Every word adds a factor below 1, so the product shrinks as the sentence grows. That is why raw "
       "sentence probabilities are compared only between candidates of similar length, or averaged per "
       "word.",
       topic="sentence-prob", level=1),
    out("import math\n"
        "probs = [0.5, 0.25, 0.5, 0.25]      # the four bigram factors of a sentence\n"
        "logp = sum(math.log2(p) for p in probs)\n"
        "print(logp, 2 ** logp)",
        ["-6.0 0.015625", "6.0 64.0", "-4.0 0.0625", "-6.0 0.0"], 0,
        "log2(0.5) is -1 and log2(0.25) is -2. What do you do with logs where the probabilities multiply?",
        "The logs add: -1 - 2 - 1 - 2 = -6. Raising 2 to that power gives back the product of the four "
        "probabilities, 1/64 = 0.015625. So nothing is lost by storing and adding logs. -4 counts one unit "
        "per factor, and 6.0 drops the minus sign: a log-probability is never positive.",
        question="A sentence score kept as a base-2 log-probability, then turned back into a probability. "
                 "What does this print?",
        topic="sentence-prob", level=2),
    out("import math\n"
        "p = {('<s>', 'chai'): 0.5, ('chai', 'lao'): 0.2, ('lao', '</s>'): 0.5}\n"
        "test = ['<s>', 'chai', 'piyo', '</s>']\n"
        "total = 0.0\n"
        "for pair in zip(test, test[1:]):\n"
        "    total += math.log(p.get(pair, 0.0))\n"
        "print(round(total, 2))",
        ["ValueError", "KeyError", "-inf", "-0.69"], 0,
        "The pair ('chai', 'piyo') is not in the table. What number does `.get` hand to `math.log`?",
        "The unseen bigram gets probability 0.0, and math.log(0.0) raises ValueError (math domain error). "
        "`.get` avoids the KeyError, but the zero is still there: an unsmoothed model cannot score a "
        "sentence that has an unseen bigram. -0.69 would come from silently skipping the two unseen pairs, "
        "('chai', 'piyo') and ('piyo', '</s>').",
        question="Scoring a sentence that contains a word pair the model never saw. What does this print?",
        topic="sentence-prob", level=2),
    fill("The log10 probabilities of the four bigram factors of a sentence are -1, -2, -1 and -1. The log10 "
         "probability of the whole sentence is ____ (write a whole number with its sign, like -3).", "-5",
         "The probabilities multiply. What do their logs do?",
         "Logs of multiplied numbers add: -1 - 2 - 1 - 1 = -5, so the sentence probability is 10 to the "
         "power -5, or 0.00001. Multiplying the logs would give 2, which is not a log-probability.",
         topic="sentence-prob", level=2),
    mcq("A system must pick the more natural of two candidate replies, one of 4 words and one of 12 words, "
        "using a bigram model. Comparing total log-probabilities, it nearly always picks the short one. "
        "What is the standard fix?",
        ["Compare the average log-probability per word",
         "Compare the largest single factor of each reply",
         "Compare the probabilities instead of their logs",
         "Compare the replies after dropping the end marker"], 0,
        "Twelve words mean about twelve negative numbers added up, against four.",
        "Each word adds a negative term, so a longer text has a lower total however natural it is. Dividing "
        "by the number of tokens gives a per-word score that can be compared across lengths, which is the "
        "idea behind perplexity. Probabilities instead of logs give the same ranking as before.",
        analogy="Comparing two cricket innings of different lengths by run rate, not by total runs.",
        topic="sentence-prob", level=3),
    out("from collections import Counter\n"
        "from fractions import Fraction as F\n"
        "corpus = ['bus late hai', 'train late thi', 'bus aa gayi']\n"
        "sents = [['<s>'] + s.split() + ['</s>'] for s in corpus]\n"
        "uni = Counter(w for s in sents for w in s)\n"
        "bi = Counter(p for s in sents for p in zip(s, s[1:]))\n"
        "test = ['<s>', 'bus', 'late', 'thi', '</s>']\n"
        "prob = F(1)\n"
        "for a, b in zip(test, test[1:]):\n"
        "    prob *= F(bi[(a, b)], uni[a])\n"
        "print(prob)",
        ["1/6", "0", "1/3", "1/12"], 0,
        "The whole sentence is new, but look at each of its bigrams in turn.",
        "P(bus | <s>) = 2/3, P(late | bus) = 1/2, P(thi | late) = 1/2, P(</s> | thi) = 1, so the product is "
        "1/6. 'bus late thi' never occurred, yet all its bigrams did, so it gets a probability above 0: "
        "this is how an n-gram model generalises. 1/3 stops after 'late'; 1/12 starts with 1/3.",
        question="The sentence 'bus late thi' is not in the training corpus. What does a bigram model say "
                 "about it? What does this print?",
        topic="sentence-prob", level=3),
    out("p_word, p_end = 0.5, 0.5      # after 'ha': say 'ha' again, or stop\n"
        "total = 0.0\n"
        "for length in range(1, 11):   # 'ha', 'ha ha', ... up to 10 words\n"
        "    total += p_word ** (length - 1) * p_end\n"
        "print(round(total, 3))",
        ["0.999", "10.0", "5.0", "0.5"], 0,
        "The first three terms are 0.5, 0.25 and 0.125.",
        "0.5 + 0.25 + 0.125 + ... gets closer and closer to 1. With an end marker, the sentences of all "
        "lengths together share one total of 1, so the model is a single distribution over sentences. "
        "Without `</s>`, the sentences of each length would add up to 1 on their own: 10.0 for ten lengths.",
        question="A toy bigram model knows one word: P(ha | <s>) = 1, P(ha | ha) = 0.5, P(</s> | ha) = 0.5. "
                 "This adds the probabilities of the sentences 'ha', 'ha ha', and so on up to 10 words. "
                 "What does it print?",
        topic="sentence-prob", level=4),
    # ---------------------------------------------------------------- smoothing
    mcq("In add-one smoothing for a bigram model, P(word | prev) = (count(prev word) + 1) / (count(prev) + "
        "V). What is V?",
        ["The number of different words in the vocabulary",
         "The number of words in the training corpus",
         "The number of different bigrams seen in training",
         "The number of sentences in the training corpus"], 0,
        "One imaginary count is added for each word that could come next.",
        "Every possible next word gets one extra count, so the context's total grows by the number of "
        "possible next words: the vocabulary size, counted in different words (types), with the end marker "
        "as one of them. Using the corpus "
        "length would make every probability far too small.",
        topic="smoothing", level=1),
    fill("Add-one smoothing: the bigram 'garam lassi' was never seen, 'garam' was seen 3 times, and the "
         "vocabulary has 7 words, the end marker included. P(lassi | garam) = (0 + 1) / (3 + 7) = ____ (write a decimal with one "
         "place, like 0.5).", "0.1",
         "Work out the top and the bottom separately, then divide.",
         "(0 + 1) / (3 + 7) = 1/10 = 0.1. Without smoothing the estimate would be 0/3 = 0, and any sentence "
         "containing 'garam lassi' would get probability 0.",
         diagram="""
 after "garam"    chai   pani   lassi   (4 more words)
 real counts        2      1      0       0 each
 add one            3      2      1       1 each
""",
         topic="smoothing", level=1),
    out("from collections import Counter\n"
        "corpus = ['chai garam hai', 'pani thanda hai']\n"
        "sents = [['<s>'] + s.split() + ['</s>'] for s in corpus]\n"
        "uni = Counter(w for s in sents for w in s)\n"
        "bi = Counter(p for s in sents for p in zip(s, s[1:]))\n"
        "V = len(set(w for s in sents for w in s[1:]))   # tokens that can be predicted\n"
        "p = (bi[('hai', 'garam')] + 1) / (uni['hai'] + V)\n"
        "print(V, round(p, 3))",
        ["6 0.125", "5 0.143", "7 0.111", "6 0.333"], 0,
        "`s[1:]` leaves out the start marker but keeps the end marker.",
        "The tokens that can be predicted are chai, garam, hai, pani, thanda and </s>: V = 6. 'hai' occurs "
        "twice and is never followed by 'garam', so P = (0 + 1) / (2 + 6) = 0.125. Forgetting </s> gives "
        "V = 5; counting <s>, which is never predicted, gives 7; 0.333 adds 1 below in place of V.",
        question="Add-one smoothing with V taken from the corpus. What does this print?",
        topic="smoothing", level=2),
    mcq("Add-k smoothing with k = 0.5 pretends that every possible bigram was seen half a time more. With "
        "c = count(prev word), n = count(prev) and V = vocabulary size, which formula is right?",
        ["(c + 0.5) / (n + 0.5 x V)",
         "(c + 0.5) / (n + 1 x V)",
         "(c + 0.5) / (n + 0.5)",
         "(c + 1) / (n + 0.5 x V)"], 0,
        "If each of the V possible next words gains 0.5, how much does the context total gain?",
        "Each of the V next words gets k extra, so the total for the context grows by k x V. Only then do "
        "the probabilities for the context still add up to 1: the sum of the tops is n + 0.5 x V, which "
        "matches the bottom.",
        topic="smoothing", level=2),
    out("c, c_prev, V = 3, 4, 8      # 'chai' followed 'masala' 3 times out of 4\n"
        "p = (c + 1) / (c_prev + V)\n"
        "print(round(p, 3), round(p * c_prev, 2))",
        ["0.333 1.33", "0.75 3.0", "0.8 3.2", "0.333 4.0"], 0,
        "The top grows by 1 but the bottom grows by 8.",
        "Add-one turns 3/4 = 0.75 into 4/12 = 0.333. Out of the 4 times 'masala' occurred, that is worth "
        "only 1.33 occurrences where 3 were really seen: more than half of this bigram's probability has "
        "gone to unseen pairs. 0.8 adds 1 below in place of V.",
        question="Add-one smoothing on a bigram that was seen often. The second number is the count that "
                 "the new probability is worth, out of the 4 times the context occurred. What does this "
                 "print?",
        diagram="""
 P(chai | masala)
   before   0.75   ###############
   after     ?     ???
""",
        topic="smoothing", level=3),
    out("c_prev, seen_types, V = 20, 5, 1000\n"
        "for k in (1, 0.01):\n"
        "    unseen_mass = (V - seen_types) * k / (c_prev + k * V)\n"
        "    print(k, round(unseen_mass, 3))",
        ["1 0.975\n0.01 0.332", "1 0.995\n0.01 0.995", "1 0.025\n0.01 0.668", "1 0.975\n0.01 0.975"], 0,
        "Each of the 995 unseen words gets k / (20 + k x 1000).",
        "With k = 1 the 995 unseen words get 995 / 1020 = 0.975 of the probability, leaving 2.5% for the "
        "five words that were really seen. With k = 0.01 they get 9.95 / 30 = 0.332. Add-one moves far too "
        "much when the vocabulary is much larger than the context count. 0.995 is only the share of word "
        "types that are unseen; 0.025 and 0.668 are what the seen words keep.",
        question="A context seen 20 times, followed by 5 different words, in a 1,000-word vocabulary. How "
                 "much probability goes to the words never seen after it, for add-one and for add-0.01? "
                 "What does this print?",
        topic="smoothing", level=3),
    tf("Under add-k smoothing, an unseen bigram whose second word is very common gets a higher probability "
       "than an unseen bigram, in the same context, whose second word is very rare.", False,
       "Look at the formula: which counts does it use when the bigram count is 0?",
       "For an unseen bigram the estimate is k / (count(prev) + k x V), which does not involve the second "
       "word at all. Add-k cannot tell a likely unseen word from an unlikely one; using the unigram "
       "frequency of the second word is what backoff and interpolation add.",
       topic="smoothing", level=3),
    out("counts = {'chai': 2, 'pani': 1}       # words seen after 'garam'\n"
        "vocab = ['chai', 'pani', 'doodh', 'lassi', '</s>']\n"
        "c_prev = sum(counts.values())\n"
        "V = len(counts)                       # is this the right V?\n"
        "total = sum((counts.get(w, 0) + 1) / (c_prev + V) for w in vocab)\n"
        "print(round(total, 2))",
        ["1.6", "1.0", "0.62", "2.67"], 0,
        "Five words each get one extra count, but the bottom grows by only 2.",
        "The tops add up to 3 + 5 = 8 and the bottom is 3 + 2 = 5, so the 'probabilities' total 1.6. V must "
        "be the size of the whole vocabulary (5 here), not the number of words seen after this context; "
        "then the total is 8/8 = 1. A total that is not 1 is the quickest test for a smoothing bug.",
        question="A debugging check on an add-one implementation: the smoothed probabilities of every "
                 "vocabulary word after 'garam' are added up. What does this print?",
        topic="smoothing", level=4),
    mcq("Add-one smoothing is a reasonable default for a Naive Bayes text classifier, but a poor one for a "
        "bigram language model with a 50,000-word vocabulary. What is the main reason?",
        ["Most bigram contexts are seen far fewer than 50,000 times, so adding V swamps their real counts",
         "A classifier's word counts are never zero, so the extra 1 has no effect on which class wins",
         "Bigram counts are much larger than word counts, so adding 1 to them makes hardly any difference",
         "A language model works with log-probabilities, and adding 1 to a count has no meaning in logs"], 0,
        "Compare the size of the bottom line, count + V, in the two cases.",
        "A class pools the words of all its documents, so its total count is often large next to V: with "
        "1,000,000 words, adding 50,000 changes little. (With little text per class, add-one distorts a "
        "classifier too.) A single word as context may occur only 20 times: 20 + 50,000 below means nearly "
        "all probability goes to unseen pairs. Language models therefore "
        "use add-k with a small k, interpolation or Kneser-Ney.",
        topic="smoothing", level=4),
    # ---------------------------------------------------------------- backoff-interp
    mcq("A trigram model has never seen 'peeli masala chai', so the trigram count is 0. What does a backoff "
        "model do to estimate P(chai | peeli masala)?",
        ["It uses the shorter context: P(chai | masala)",
         "It uses a longer context: three words back",
         "It returns 0, as the trigram count says",
         "It picks the most frequent word in the corpus"], 0,
        "Which part of the pattern might the training text still know something about?",
        "Backoff falls back to a shorter history when the long one has no count: from the trigram to the "
        "bigram P(chai | masala), usually scaled down a little, and to the unigram P(chai) if that is missing too. A longer context "
        "would have even less data.",
        analogy="Asking for an address: nobody knows the house, so you ask for the street; nobody knows the "
                "street, so you ask for the area.",
        diagram="""
 P(chai | peeli masala)   count 0  -> go down
 P(chai | masala)         count 7  -> use this
 P(chai)                  (not needed)
""",
        topic="backoff-interp", level=1),
    out("tri = {('ek', 'garam', 'chai'): 0.5}\n"
        "bi = {('garam', 'chai'): 0.4, ('garam', 'samosa'): 0.2}\n"
        "def order_used(a, b, w):\n"
        "    if (a, b, w) in tri:\n"
        "        return 3\n"
        "    if (b, w) in bi:\n"
        "        return 2\n"
        "    return 1\n"
        "print(order_used('ek', 'garam', 'chai'), order_used('do', 'garam', 'samosa'),\n"
        "      order_used('do', 'garam', 'jalebi'))",
        ["3 2 1", "3 3 1", "3 2 2", "3 1 1"], 0,
        "For each call, check the trigram table first, then the bigram table.",
        "'ek garam chai' is in the trigram table (3). 'do garam samosa' is not, but 'garam samosa' is in "
        "the bigram table (2). 'garam jalebi' is in neither, so the model falls all the way back to the "
        "unigram (1).",
        question="Which n-gram order does a backoff model end up using for each of three predictions? What "
                 "does this print?",
        topic="backoff-interp", level=1),
    out("p_tri, p_bi, p_uni = 0.0, 0.3, 0.05\n"
        "lam = (0.6, 0.3, 0.1)       # weights for trigram, bigram, unigram\n"
        "p = lam[0] * p_tri + lam[1] * p_bi + lam[2] * p_uni\n"
        "print(round(p, 3))",
        ["0.095", "0.0", "0.35", "0.117"], 0,
        "Each estimate is multiplied by its own weight, and the three results are added.",
        "0.6 x 0 + 0.3 x 0.3 + 0.1 x 0.05 = 0.09 + 0.005 = 0.095. The trigram's zero no longer wipes out the "
        "estimate, because the terms are added, not multiplied. 0.35 is the unweighted sum and 0.117 the "
        "plain average.",
        question="Linear interpolation for a word whose trigram was never seen. What does this print?",
        diagram="""
 estimate          weight
 trigram   0.00  x  0.6
 bigram    0.30  x  0.3
 unigram   0.05  x  0.1      then add the three rows
""",
        topic="backoff-interp", level=2),
    tf("In linear interpolation, the bigram and unigram estimates are used only when the trigram count is "
       "zero.", False,
       "Write out the interpolation formula. Does it contain an 'if'?",
       "Interpolation always adds the weighted estimates of all the orders, whether or not the trigram "
       "was seen. Using the lower orders only when the higher count is zero is the definition of backoff.",
       topic="backoff-interp", level=2),
    fill("An interpolated model mixes three estimates: the trigram's with a weight of 0.6, the bigram's with "
         "a weight of 0.25, and the unigram's. For the result to be a valid probability, the unigram weight must be ____ (write a "
         "decimal with two places, like 0.35).", "0.15",
         "What must the three weights add up to?",
         "The weights must add up to 1 so that the mixture is still a probability distribution: "
         "1 - 0.6 - 0.25 = 0.15.",
         topic="backoff-interp", level=2),
    mcq("The interpolation weights for the trigram, bigram and unigram estimates are tuned to maximise the "
        "probability of some text. What happens if that text is the training corpus itself?",
        ["Nearly all the weight goes to the trigram estimate",
         "Nearly all the weight goes to the unigram estimate",
         "The three weights come out equal, at one third each",
         "The weights stop adding up to 1 and must be rescaled"], 0,
        "On text the counts were taken from, which estimate is never caught out by a zero?",
        "The trigram counts fit the training text best, since every trigram in it was seen, so tuning there "
        "says 'trust the trigram completely'. Held-out text, kept aside from counting, contains unseen "
        "trigrams and shows how much weight the lower orders really deserve.",
        analogy="Setting a practice test from questions the students have already memorised: it tells you "
                "nothing about how much revision they still need.",
        topic="backoff-interp", level=3),
    out("tri = {('ek', 'garam', 'chai'): 3}\n"
        "bi = {('ek', 'garam'): 4, ('garam', 'chai'): 6, ('garam', 'samosa'): 2}\n"
        "uni = {'garam': 10, 'chai': 20, 'samosa': 5}\n"
        "def score(a, b, w):\n"
        "    if tri.get((a, b, w), 0) > 0:\n"
        "        return tri[(a, b, w)] / bi[(a, b)]\n"
        "    if bi.get((b, w), 0) > 0:\n"
        "        return 0.4 * bi[(b, w)] / uni[b]\n"
        "    return 0.4 * 0.4 * uni[w] / 1000     # the corpus has 1000 words\n"
        "print(score('ek', 'garam', 'chai'), round(score('ek', 'garam', 'samosa'), 3))",
        ["0.75 0.08", "0.75 0.2", "0.75 0.0", "0.75 0.5"], 0,
        "'ek garam samosa' is not in the trigram table, so the second call takes the bigram branch.",
        "'ek garam chai' was seen: 3/4 = 0.75. 'ek garam samosa' was not, so the score is 0.4 times the "
        "bigram ratio: 0.4 x 2/10 = 0.08. 0.2 forgets the 0.4 penalty and 0.5 divides by the count of "
        "'ek garam'. The seen ratios are not discounted, so over the vocabulary the scores in general "
        "do not add up to 1: they rank candidates but are not probabilities.",
        question="'Stupid backoff': use the count ratio if the n-gram was seen, otherwise 0.4 times the "
                 "score from the shorter context. What does this print?",
        topic="backoff-interp", level=3),
    mcq("In an Indian news corpus 'Nadu' is a frequent word, but it almost always follows 'Tamil'. A model "
        "falls back to a lower-order estimate to fill the blank in 'I bought a new ___'. Plain word "
        "frequency would rate 'Nadu' highly. What does Kneser-Ney smoothing use instead?",
        ["The number of different words that 'Nadu' has followed",
         "The number of times 'Nadu' occurs in the whole corpus",
         "The number of different words that have followed 'Nadu'",
         "The number of sentences in which 'Nadu' occurs at least once"], 0,
        "What is unusual about the places where 'Nadu' turns up?",
        "Kneser-Ney's lower-order estimate uses the continuation count: in how many different contexts has "
        "this word appeared as the next word? 'Nadu' follows essentially one word, so it is a poor guess "
        "in a new context however frequent it is; a word like 'phone' follows many different words.",
        diagram="""
            times seen   different words before it
 Nadu          900              2
 phone         400            150
""",
        topic="backoff-interp", level=3),
    out("from collections import Counter\n"
        "bigrams = [('tamil', 'nadu')] * 5 + [('old', 'temple'), ('big', 'temple'),\n"
        "                                     ('the', 'temple')]\n"
        "freq = Counter(w for _, w in bigrams)\n"
        "cont = Counter(w for _, w in set(bigrams))\n"
        "types = len(set(bigrams))\n"
        "print(freq['nadu'], freq['temple'])\n"
        "print(cont['nadu'] / types, cont['temple'] / types)",
        ["5 3\n0.25 0.75", "5 3\n0.625 0.375", "1 3\n0.25 0.75", "5 3\n0.125 0.375"], 0,
        "`set(bigrams)` keeps each different pair once, however often it occurred.",
        "'nadu' occurs 5 times and 'temple' 3 times, but there are only 4 different bigrams: one ends in "
        "'nadu' and three end in 'temple'. The continuation probabilities are 1/4 and 3/4, the reverse of "
        "the frequency order (0.625 and 0.375). Dividing by the 8 bigram occurrences gives 0.125 and 0.375.",
        question="Word frequency against the Kneser-Ney continuation probability (the share of different "
                 "bigram types that end in the word). What does this print?",
        topic="backoff-interp", level=4),
    mcq("An interpolated trigram model uses one fixed set of weights for every context. The context 'of "
        "the' occurs 90,000 times in training and 'saffron kulfi' twice. Which change makes use of that difference?",
        ["Let the weights depend on the context: trust the trigram more after a frequent one",
         "Give the unigram estimate the largest weight everywhere, since it has the most data",
         "Switch to backoff: use the trigram alone whenever its own count is above zero",
         "Tune one set of weights on the test set, so that they fit the real use best"], 0,
        "After which of the two contexts is the trigram estimate built on solid counts?",
        "A trigram estimate from 90,000 observations is reliable; one from 2 is close to noise. "
        "Context-dependent weights (often set per group of contexts with similar counts) give the trigram "
        "a high weight in the first case and lean on the bigram and unigram in the second. Plain "
        "backoff would trust a trigram seen once after 'saffron kulfi' completely, and tuning on the test "
        "set makes the reported score meaningless.",
        topic="backoff-interp", level=4),
    # ---------------------------------------------------------------- perplexity
    mcq("A language model has a perplexity of 20 on a test text. What is a good way to read that number?",
        ["It is as unsure as if it chose among 20 equally likely words each time",
         "It gets the next word wrong about 20 times in every 100 test words",
         "It gives the correct next word a probability of 20% on average",
         "It needs about 20 earlier words of context to predict each word"], 0,
        "Perplexity is sometimes called the 'branching factor' of the model on that text.",
        "Perplexity is the effective number of equally likely choices the model is torn between at each "
        "word. A model that gave every test word a probability of 1/20 would score exactly 20. It is not "
        "an error rate and not an average probability.",
        analogy="A multiple-choice paper on which you must guess every answer: with 4 options a question "
                "you are '4-way unsure', with 20 options '20-way unsure'.",
        topic="perplexity", level=1),
    out("import math\n"
        "for p in (0.5, 0.125):\n"
        "    print(-math.log2(p))",
        ["1.0\n3.0", "-1.0\n-3.0", "2.0\n8.0", "0.5\n0.125"], 0,
        "0.5 is 2 to the power -1, and 0.125 is 2 to the power -3.",
        "-log2(p) is the 'surprise' of a word in bits: 1 bit for a word the model gave a 1 in 2 chance, 3 "
        "bits for a 1 in 8 chance. The less probable the word, the more bits. Cross-entropy is the average "
        "of these over a test text. 2.0 and 8.0 are 1/p, not the log.",
        question="The building block of cross-entropy: -log2 of the probability a model gave to a word. "
                 "What does this print?",
        topic="perplexity", level=1),
    tf("A language model's perplexity on its own training text is a fair estimate of how well it will "
       "predict new text.", False,
       "The counts were taken from that very text.",
       "The model has already seen every n-gram of its training text, so it predicts that text far better "
       "than anything new. Perplexity must be measured on test text kept out of training; the training "
       "figure is always too optimistic.",
       analogy="Marking yourself on a quiz whose answers you have already seen.",
       topic="perplexity", level=1),
    out("import math\n"
        "p = {('<s>', 'chai'): 0.5, ('chai', 'lao'): 0.25, ('lao', '</s>'): 0.5}\n"
        "test = ['<s>', 'chai', 'lao', '</s>']\n"
        "logs = [math.log2(p[pair]) for pair in zip(test, test[1:])]\n"
        "N = len(logs)\n"
        "H = -sum(logs) / N\n"
        "print(N, round(H, 3), round(2 ** H, 2))",
        ["3 1.333 2.52", "4 1.0 2.0", "2 1.5 2.83", "3 -1.333 0.4"], 0,
        "N is the number of predictions the model had to make: is `<s>` ever predicted? Is `</s>`?",
        "Three tokens are predicted: chai, lao and </s>. Their bits are 1, 2 and 1, so the cross-entropy "
        "is 4/3 = 1.333 bits and the perplexity is 2 to that power, 2.52. Counting <s> as well gives N = "
        "4; leaving out the </s> step gives N = 2 and 3/2 = 1.5 bits; forgetting the minus sign gives a 'perplexity' below 1, which "
        "cannot happen.",
        question="Cross-entropy H and perplexity of a bigram model on the test sentence 'chai lao'. What "
                 "does this print?",
        topic="perplexity", level=2),
    fill("Perplexity is 2 raised to the cross-entropy in bits per word. A model with a cross-entropy of 5 "
         "bits per word has a perplexity of ____ (write a whole number).", "32",
         "Each extra bit doubles the number of equally likely choices.",
         "2 to the power 5 is 32. Each extra bit of cross-entropy doubles the perplexity, so a difference "
         "of 1 bit per word is a large one.",
         topic="perplexity", level=2),
    mcq("Model A has a perplexity of 80 on a set of cricket commentary. Model B has a perplexity of 200 on "
        "a set of court judgments. What can you conclude?",
        ["Nothing yet: the two test texts differ in how predictable they are",
         "A is the better model, because the lower perplexity always wins",
         "B is the better model, because legal text is harder to predict",
         "They are equally good once each score is divided by text length"], 0,
        "Would model A still score 80 on the court judgments?",
        "Perplexity depends on the test text as much as on the model: repetitive commentary is easier to "
        "predict than varied legal prose. Two perplexities can be compared only when both models are "
        "scored on the same test text with the same vocabulary. Perplexity is already a per-word figure.",
        diagram="""
                 cricket text   court text
 model A             80             ?
 model B              ?            200
""",
        topic="perplexity", level=2),
    tf("If a model gives probability 0 to even one word of the test text, its perplexity on that text is "
       "infinite.", True,
       "Perplexity is built from 1 / P(test text). What is P(test text) when one factor is 0?",
       "One zero factor makes the probability of the whole test text 0, and 1/0 is unbounded (in logs: "
       "-log2(0) is infinite). So an unsmoothed model cannot be usefully evaluated on text that has an "
       "unseen n-gram, which is a practical reason for smoothing n-gram models.",
       topic="perplexity", level=2),
    out("import math\n"
        "p = {'0': 0.91, '3': 0.01}\n"
        "test = '0 0 0 0 3 0 0 0 0 0'.split()\n"
        "H = -sum(math.log2(p[d]) for d in test) / len(test)\n"
        "print(round(2 ** H, 2))",
        ["1.73", "10.0", "1.1", "100.0"], 0,
        "Nine of the ten test digits are the one the model expects; one is a surprise.",
        "The model is rarely surprised on this text, so the perplexity is 1.73, far below the 10 you would "
        "get from treating all ten digits as equally likely. Perplexity counts the choices weighted by how "
        "likely the model thinks they are. 1.1 is 1/0.91, which ignores the surprising '3', and 100 is "
        "1/0.01, which looks at nothing else.",
        question="A model for spoken digits gives '0' a probability of 0.91 and each of the other nine "
                 "digits 0.01. Its perplexity on a test string that is mostly zeros: what does this print?",
        topic="perplexity", level=3),
    mcq("A team's trigram models have all scored between 90 and 130 on their news test set. A new trigram "
        "model with the same vocabulary, trained on a freshly collected corpus, scores 6 on that test set. "
        "What should they check first?",
        ["Whether test sentences also appear in the training text",
         "Whether the test text has more sentences than the training text",
         "Whether n = 3 is too small a context for news text",
         "Whether add-one smoothing moved probability to unseen words"], 0,
        "Which mistake makes a model look better than it is, rather than worse?",
        "A sudden, huge drop with the same kind of model suggests that it has seen the test text. News sites "
        "reprint the same stories, so a freshly collected corpus can easily contain the test articles, and "
        "the model then recites them. Too small a context or heavy smoothing would raise the perplexity, not lower "
        "it.",
        analogy="When a whole batch scores 98% on a quiz, first ask whether the answers leaked, then "
                "praise the teaching.",
        topic="perplexity", level=3),
    mcq("A new language model lowers test perplexity by 10%. When it is plugged into a speech recogniser, "
        "the word error rate does not improve. Which reading is the soundest?",
        ["Perplexity is an intrinsic score: gains on it need not carry over to the task",
         "The perplexity was measured wrongly, since it always predicts the word error rate",
         "The recogniser must have a bug, since a better model cannot fail to help it",
         "Perplexity gains only count once they are larger than 50% on the test text"], 0,
        "Perplexity averages over every word; the recogniser only needs help where the audio is unclear.",
        "Perplexity is an intrinsic measure: it scores the model on text alone. The improvement may sit on "
        "words the recogniser already got right, or the test text may differ from what users say. It is a "
        "quick guide during development, but the final judge is the extrinsic result on the task.",
        topic="perplexity", level=4),
    out("import math\n"
        "def pp(probs):\n"
        "    return round(math.exp(-sum(math.log(p) for p in probs) / len(probs)), 1)\n"
        "print(pp([0.1] * 4), pp([0.5, 0.5, 0.5, 0.0001]))",
        ["10.0 16.8", "10.0 2.0", "10.0 2501.5", "10.0 10000.0"], 0,
        "Perplexity averages the logs of the probabilities, so one tiny probability weighs heavily.",
        "The first model gives every word 0.1: perplexity 10. The second is right half the time on three "
        "words (perplexity 2 on those alone) but gives the fourth 0.0001, and the average log makes the "
        "result 16.8, worse than the first. 2501.5 is the plain average of 1/p; perplexity is the "
        "geometric mean, which is why a few near-zero probabilities can ruin a model's score.",
        question="Two models score a 4-word test text; the lists hold the probability each gave to each "
                 "word. Which has the lower perplexity? What does this print?",
        topic="perplexity", level=4),
    # ---------------------------------------------------------------- unk-vocab
    mcq("A model's vocabulary was fixed from its training text. What is an out-of-vocabulary (OOV) word?",
        ["A word in new text that is not in the model's vocabulary",
         "A word in the vocabulary that never occurs in new text",
         "A word pair that the training text did not contain",
         "A word that was spelt wrongly in the training text"], 0,
        "'Out of' the vocabulary: on which side is the word missing?",
        "An OOV word turns up when the model is used but is not on its fixed word list: a new name, a "
        "typo, new slang. An unseen pair of known words is a different problem, which smoothing handles.",
        analogy="A customer asks for an item that is not on the shop's price list at all.",
        topic="unk-vocab", level=1),
    mcq("Which of these is a closed-vocabulary task, where no unknown word can turn up?",
        ["Recognising the spoken digits 'zero' to 'nine' for a PIN",
         "Suggesting the next word while a user types a chat message",
         "Transcribing names and addresses for a delivery service",
         "Scoring the sentences of tomorrow's newspaper articles"], 0,
        "In which task do you know every possible word before the system is built?",
        "A PIN can only contain the ten digit words, so the vocabulary is closed and no unknown-word token "
        "is needed. Chat, names and news keep producing new words, so those are open-vocabulary tasks and "
        "need a rule for unknown words.",
        topic="unk-vocab", level=1),
    out("from collections import Counter\n"
        "train = 'chai lao chai piyo pani lao samosa khao'.split()\n"
        "cnt = Counter(train)\n"
        "mapped = [w if cnt[w] >= 2 else '<unk>' for w in train]\n"
        "print(mapped.count('<unk>'), mapped.count('<unk>') / len(mapped))",
        ["4 0.5", "2 0.25", "0 0.0", "4 1.0"], 0,
        "Which training words occur only once?",
        "'chai' and 'lao' occur twice and are kept; piyo, pani, samosa and khao occur once and become "
        "<unk>: 4 of the 8 tokens, so the unigram estimate of P(<unk>) is 0.5. Because the replacement "
        "is done in the training text, <unk> has real counts like any other word.",
        question="Training words seen fewer than 2 times are replaced by `<unk>` before counting. What "
                 "does this print?",
        topic="unk-vocab", level=2),
    mcq("Why are rare training words replaced by `<unk>` before counting, instead of adding `<unk>` to the "
        "vocabulary only when the model is used?",
        ["So that `<unk>` gets real counts and a probability in each context",
         "So that the training text becomes shorter and faster to count",
         "So that rare words get a higher probability than common words",
         "So that the model no longer needs start and end markers at all"], 0,
        "A token that never occurs in the training text has what count?",
        "The model can only estimate what it has counted. Rare training words stand in for the unknown "
        "words of the future: after the replacement the model knows how often an unknown word occurs and "
        "what tends to come before and after one.",
        diagram="""
 train:  "ravi ne biryani khayi"
 ->      "ravi ne <unk>   khayi"     (biryani seen once)
 counts: (ne, <unk>) +1, (<unk>, khayi) +1
""",
        topic="unk-vocab", level=2),
    out("vocab = {'mera', 'naam', 'hai', 'ghar'}\n"
        "test = 'mera naam kabir hai aur mera ghar pune hai'.split()\n"
        "oov = [w for w in test if w not in vocab]\n"
        "print(sorted(set(oov)), round(len(oov) / len(test), 2))",
        ["['aur', 'kabir', 'pune'] 0.33", "['kabir', 'aur', 'pune'] 0.33", "['aur', 'kabir', 'pune'] 0.43",
         "['kabir', 'pune'] 0.22"], 0,
        "The rate is counted over the test tokens, repeats included.",
        "Three of the nine test tokens (kabir, aur, pune) are not in the vocabulary, so the OOV rate is "
        "3/9 = 0.33; `sorted` puts them in alphabetical order. 0.43 divides by the 7 different test words. "
        "'aur' is a common word, but if it is not in the vocabulary it is OOV like any name.",
        question="The out-of-vocabulary (OOV) rate of a test sentence. What does this print?",
        topic="unk-vocab", level=2),
    tf("Add-one smoothing already gives a sensible probability to a test word that is not in the "
       "vocabulary, so no `<unk>` token is needed.", False,
       "Smoothing adds 1 to the count of each of the V words. Is the new word one of them?",
       "Smoothing spreads probability over unseen combinations of words that are in the vocabulary. A "
       "word outside it has no entry at all: it is not among the V words that received an extra count. "
       "Unknown words need their own token, counted in training.",
       topic="unk-vocab", level=2),
    out("from collections import Counter\n"
        "train = ['ravi khush hai', 'meena khush hai', 'kabir udaas hai']\n"
        "cnt = Counter(w for s in train for w in s.split())\n"
        "unk = lambda w: w if cnt[w] >= 2 else '<unk>'\n"
        "sents = [[unk(w) for w in s.split()] for s in train]\n"
        "uni = Counter(w for s in sents for w in s)\n"
        "bi = Counter(p for s in sents for p in zip(s, s[1:]))\n"
        "test = [unk(w) for w in 'sita khush'.split()]\n"
        "print(test, bi[tuple(test)] / uni['<unk>'])",
        ["['<unk>', 'khush'] 0.5", "['sita', 'khush'] 0.0", "['<unk>', 'khush'] 1.0",
         "['<unk>', 'khush'] 0.0"], 0,
        "First rewrite the three training sentences with `<unk>` for every word seen only once.",
        "ravi, meena, kabir and udaas occur once, so training becomes '<unk> khush hai' twice and "
        "'<unk> <unk> hai'. <unk> occurs 4 times and is followed by 'khush' twice: 0.5. 'sita' was never "
        "seen, is mapped to <unk> as well, and so gets a real estimate where it would otherwise get 0. "
        "1.0 divides by the count of 'khush'.",
        question="A new name at test time, with `<unk>` trained from rare words. What does this print?",
        topic="unk-vocab", level=3),
    out("import math\n"
        "def pp(probs):\n"
        "    return round(math.exp(-sum(math.log(p) for p in probs) / len(probs)), 1)\n"
        "small_vocab = [0.2, 0.1, 0.2, 0.1]      # third word scored as <unk>\n"
        "big_vocab = [0.2, 0.1, 0.002, 0.1]      # third word scored as itself\n"
        "print(pp(small_vocab), pp(big_vocab))",
        ["7.1 22.4", "22.4 7.1", "7.1 7.1", "5.0 500.0"], 0,
        "Predicting 'some unknown word' is much easier than predicting which word it is.",
        "The small-vocabulary model lumps thousands of rare words into one <unk> token and gives that "
        "token 0.2; the large-vocabulary model has to name the exact word and gives it 0.002. The first "
        "gets perplexity 7.1 and the second 22.4, although the second tells you more. Perplexities are "
        "comparable only between models with the same vocabulary. 5.0 and 500.0 are 1/p of the third word "
        "alone.",
        question="The same 4-word test sentence scored by two models. Its third word is a rare place name: "
                 "the small-vocabulary model scores it as `<unk>`, the large-vocabulary model as the word "
                 "itself. What does this print?",
        topic="unk-vocab", level=3),
    mcq("A voice assistant's language model maps every word seen fewer than 50 times to `<unk>`. Its "
        "perplexity is the best the team has measured, yet users complain that it never gets contact "
        "names right. What explains both facts?",
        ["Names are scored as one easy `<unk>` token, which lowers perplexity but cannot output a name",
         "Names are frequent words, so the model predicts them well but the microphone often mishears them",
         "A low perplexity means that the model is overfitted, so it fails on every unfamiliar word",
         "The cut-off is too low: with a cut-off of 500 the model would learn the names properly"], 0,
        "What does the recogniser write down when the model's best guess is `<unk>`?",
        "A high cut-off turns most names into <unk>. That one token is frequent and easy to predict, so "
        "perplexity drops, but the system can no longer tell one name from another. Vocabulary size is a "
        "trade-off between reliable counts and useful output, and it must be judged on the task, not on a "
        "perplexity that changes meaning with the vocabulary.",
        topic="unk-vocab", level=4),
    # ---------------------------------------------------------------- generation
    fill("After the word 'garam' a bigram model has these counts: chai 6, pani 3, doodh 1. If the next "
         "word is sampled 1,000 times from the model, 'pani' should come up about ____ times (write a whole "
         "number).", "300",
         "Sampling draws each word with its probability.",
         "P(pani | garam) = 3 / (6 + 3 + 1) = 0.3, and sampling picks a word in proportion to its "
         "probability: about 0.3 x 1,000 = 300 times. Always picking the top word would give 'chai' every "
         "time and 'pani' never.",
         topic="generation", level=1),
    mcq("A bigram model generates a sentence by sampling one word at a time. Where does it start, and "
        "when does it stop?",
        ["It starts from `<s>` and stops when it draws `</s>`",
         "It starts from `</s>` and stops when it draws `<s>`",
         "It starts from a random word and stops after n words",
         "It starts from the most frequent word and never stops"], 0,
        "The two markers that were added for counting are used again here.",
        "The first word is drawn from P(word | <s>), each later word from P(word | previous word), and "
        "the sentence is finished when the end marker is drawn. The markers are what let the model learn "
        "how sentences begin and how long they are.",
        diagram="""
 <s> -> aaj -> mausam -> accha -> hai -> </s>
 start                                   stop
""",
        topic="generation", level=1),
    out("nxt = {'<s>': {'bahut': 3}, 'bahut': {'bahut': 4, 'accha': 3},\n"
        "       'accha': {'</s>': 3}}\n"
        "w, words = '<s>', []\n"
        "for _ in range(4):\n"
        "    w = max(nxt[w], key=nxt[w].get)\n"
        "    if w == '</s>':\n"
        "        break\n"
        "    words.append(w)\n"
        "print(' '.join(words))",
        ["bahut bahut bahut bahut", "bahut accha", "bahut bahut accha", "bahut"], 0,
        "After 'bahut', which next word has the highest count?",
        "After 'bahut' the most frequent next word is 'bahut' again (4 against 3), so always taking the "
        "top word repeats it until the 4-step limit. Sampling would pick 'accha' 3 times in 7 and escape "
        "the loop, which is one reason text is sampled and not always taken greedily.",
        question="Generating by always taking the most frequent next word. What does this print?",
        topic="generation", level=2),
    out("probs = {'garam': 0.6, 'thandi': 0.3, 'patti': 0.1}   # next words after 'chai'\n"
        "def pick(r):\n"
        "    total = 0.0\n"
        "    for word, p in probs.items():\n"
        "        total += p\n"
        "        if r < total:\n"
        "            return word\n"
        "print(pick(0.2), pick(0.75), pick(0.95))",
        ["garam thandi patti", "garam garam patti", "garam thandi thandi", "garam garam garam"], 0,
        "Lay the three probabilities end to end on a line from 0 to 1 and see where each number lands.",
        "'garam' owns 0 to 0.6, 'thandi' 0.6 to 0.9 and 'patti' 0.9 to 1. So 0.2 falls on 'garam', 0.75 on "
        "'thandi' and 0.95 on 'patti'. A random number between 0 and 1 lands on each word with exactly its "
        "probability, which is how sampling is implemented.",
        question="Sampling a next word: `r` plays the part of a random number between 0 and 1. What does "
                 "this print?",
        diagram="""
 0        0.6       0.9   1
 |--garam--|--thandi--|patti|
""",
        topic="generation", level=2),
    mcq("A 4-gram model trained on a single 50,000-word novel 'writes' long passages that are word for word "
        "from the novel. Why?",
        ["Most three-word contexts in it were followed by only one word",
         "Sampling always returns the most frequent continuation",
         "A 4-gram model stores whole paragraphs in place of counts",
         "The novel has too many different words to sample from"], 0,
        "After a given run of three words, how many different next words did the novel offer?",
        "In a small corpus most three-word contexts occur once, with one next word. Where there is only one "
        "choice, sampling can only replay the training text. A bigram model on the same novel "
        "has many continuations per context and produces new, if less fluent, sentences.",
        analogy="A student who learnt the model answers by heart: perfect sentences, none of them their "
                "own.",
        diagram="""
 context (3 words)      next words seen in the novel
 "he opened the"        door
 "opened the door"      and
 "the door and"         stepped
""",
        topic="generation", level=3),
    tf("Without smoothing, text sampled from a trigram model can contain only trigrams that occurred in "
       "the training text.", True,
       "What is the probability of drawing a word whose trigram count is 0?",
       "Each word is drawn from the counts for its two-word context, and a continuation with count 0 has "
       "probability 0, so it is never drawn. The output can combine seen trigrams in new ways, but every "
       "single trigram in it comes from the training text.",
       topic="generation", level=3),
    mcq("A trigram generator trained on 60 short FAQ answers returns those answers almost word for word. "
        "The team wants more varied text from the same data. Which change helps?",
        ["Lower n to 2, so that more contexts have several continuations",
         "Raise n to 5, so that every context becomes more specific",
         "Change the random seed, so that the samples start differently",
         "Remove the `</s>` marker, so that sentences can run on longer"], 0,
        "What would let the model leave one answer halfway and carry on with another?",
        "With so little text, a two-word context nearly always has one continuation. A one-word context "
        "has been followed by several words, so a bigram model can recombine the answers; mixing in "
        "lower orders by interpolation has a similar effect. A higher n copies even more, and a new seed "
        "only chooses which answer gets copied.",
        topic="generation", level=4),
    out("import math\n"
        "from collections import Counter\n"
        "from fractions import Fraction as F\n"
        "train = ['ravi ne chai pi', 'meena ne roti khai']\n"
        "def grams(s, n):\n"
        "    w = ['<s>'] * (n - 1) + s.split() + ['</s>']\n"
        "    return [tuple(w[i:i + n]) for i in range(len(w) - n + 1)]\n"
        "def prob(sentence, n):\n"
        "    full = Counter(g for s in train for g in grams(s, n))\n"
        "    ctx = Counter(g[:-1] for s in train for g in grams(s, n))\n"
        "    return math.prod(F(full[g], ctx[g[:-1]]) for g in grams(sentence, n))\n"
        "print(prob('ravi ne roti khai', 2), prob('ravi ne roti khai', 3))",
        ["1/4 0", "1/4 1/4", "0 0", "1/4 1/2"], 0,
        "With n = 2, what can follow 'ne'? With n = 3, what can follow 'ravi ne'?",
        "As a bigram model, 'ne' was followed by 'chai' and by 'roti', so the new sentence gets 1/2 x 1/2 "
        "= 1/4, the same as each training sentence. As a trigram model, 'ravi ne' was only ever followed "
        "by 'chai', so the new sentence gets 0 and each training sentence gets 1/2. A higher n leaves less "
        "room for anything but the training text.",
        question="The probability of a new sentence, made of pieces of two training sentences, under a "
                 "bigram (n = 2) and a trigram (n = 3) model. What does this print?",
        topic="generation", level=4),
    # ---------------------------------------------------------------- to-neural
    mcq("Many perfectly normal word pairs never occur in a training corpus, even a large one. "
        "What is this problem called, and why does it happen?",
        ["Sparsity: possible n-grams far outnumber those in any corpus",
         "Underflow: products of probabilities become too small to store",
         "Overfitting: the corpus repeats the same n-grams too many times",
         "Ambiguity: one word pair can have several different meanings"], 0,
        "Compare the number of possible pairs of 50,000 words with the size of a corpus.",
        "With V words there are V x V possible bigrams: 2.5 billion for a 50,000-word vocabulary, and "
        "far more trigrams. Even a huge corpus contains a small share of them, so most counts are zero. "
        "This sparsity is the root weakness of count-based models.",
        diagram="""
          chai  pani  bus  kitab ...
 garam      9     4    0     0
 nayi       0     0    2     5
 meri       3     0    0     7
 ...        most cells of the table are 0
""",
        topic="to-neural", level=1),
    tf("To an n-gram model, 'chai' and 'coffee' are two unrelated symbols: seeing 'garam chai' many times "
       "does not make it rate 'garam coffee' any higher.", True,
       "An n-gram model stores a count for each exact string of words.",
       "Counts are kept per exact word, and nothing in the model says that two words are alike. Whatever "
       "it learns about 'chai' must be learned again, from separate examples, for 'coffee'. Word vectors "
       "in neural models were introduced to share this knowledge between similar words.",
       analogy="Roll numbers 41 and 42 are next to each other, but that says nothing about the two "
               "students being alike.",
       topic="to-neural", level=1),
    fill("A vocabulary has 1,000 different words. The number of different bigrams (ordered pairs of words) "
         "that could occur is ____ (write the whole number in digits, zeros included, with no commas or spaces).", "1000000",
         "Any of the 1,000 words can be followed by any of the 1,000 words.",
         "1,000 x 1,000 = 1,000,000 possible bigrams, and 1,000 times as many trigrams. A corpus would "
         "have to be enormous to show each of them even once, which is why most n-gram counts are zero.",
         topic="to-neural", level=1),
    out("V = 10_000                   # vocabulary size\n"
        "corpus_words = 1_000_000     # so at most a million different trigrams were seen\n"
        "possible = V ** 3\n"
        "print(f'{possible:.0e}', f'{corpus_words / possible:.0e}')",
        ["1e+12 1e-06", "1e+08 1e-02", "3e+04 3e+01", "1e+12 1e+06"], 0,
        "10,000 is 10 to the power 4. `.0e` prints a number as a power of ten.",
        "There are 10^4 x 10^4 x 10^4 = 10^12 possible trigrams. A million-word corpus can contain at "
        "most 10^6 of them, a share of one in a million. Almost every possible trigram is unseen, however "
        "the text is chosen. 1e+08 is V squared, the number of bigrams.",
        question="How many trigrams are possible, and what share of them can a million-word corpus "
                 "contain at most? What does this print?",
        topic="to-neural", level=2),
    mcq("A neural language model has often seen 'garam chai' but never 'garam coffee'. Why can it still "
        "give 'garam coffee' a sensible probability?",
        ["'chai' and 'coffee' have similar vectors, so what it learned carries over",
         "It adds 1 to the count of every possible word pair before it divides",
         "It backs off to the unigram probability of the single word 'coffee'",
         "It replaces 'coffee' by the unknown-word token before it scores the pair"], 0,
        "The two words occur in similar surroundings elsewhere in the training text.",
        "The network works on word vectors (embeddings), and words used in similar ways end up with "
        "similar vectors. A prediction learned for one word then applies, almost for free, to its "
        "neighbours. An n-gram model can only fall back on smoothing, which knows nothing about the "
        "likeness of the two drinks.",
        analogy="Someone who has learnt to ride a scooter needs very little to ride another make of "
                "scooter: the skill is attached to what the machines share.",
        diagram="""
 chai     [0.8, 0.1]   \\  close together
 coffee   [0.7, 0.2]   /
 bus      [0.0, 0.9]      far away
""",
        topic="to-neural", level=2),
    mcq("An early kind of neural language model feeds the vectors of the previous 4 words into a "
        "feed-forward network to predict the next word. Which n-gram weakness does it still have?",
        ["A fixed window: words further back cannot affect it",
         "Sparsity: unseen word sequences get probability zero",
         "No sharing: similar words are unrelated symbols to it",
         "Storage: it must keep a count for every 5-gram seen"], 0,
        "What happens to the word that is 6 places back?",
        "Word vectors remove the 'no sharing' problem and the network gives unseen sequences a non-zero "
        "probability, but its input is still exactly 4 words. Anything earlier is invisible, as in a "
        "5-gram model. Recurrent networks and later transformers were introduced to read a much longer "
        "history.",
        diagram="""
 ... kal  [ raat  ko  bahut  tez ]  ->  ?
     ^      the 4 words it can see
     outside the window
""",
        topic="to-neural", level=3),
    out("V, d, h = 10_000, 50, 100      # vocabulary, vector size, hidden units\n"
        "for n in (3, 5):\n"
        "    table = V ** n\n"
        "    neural = V * d + (n - 1) * d * h + h * V\n"
        "    print(n, f'{table:.0e}', neural)",
        ["3 1e+12 1510000\n5 1e+20 1520000", "3 1e+12 1510000\n5 1e+12 1520000",
         "3 1e+12 1510000\n5 1e+20 151000000", "3 3e+04 1510000\n5 5e+04 1520000"], 0,
        "In the neural formula, only the middle term contains n.",
        "The table of possible n-grams grows as V to the power n: 10^12 for trigrams, 10^20 for 5-grams. "
        "The network has 500,000 weights in its word vectors, 1,000,000 in its output layer and only "
        "(n - 1) x 5,000 in between, so a longer context adds just 10,000 weights. This is why neural "
        "models could afford longer contexts.",
        question="Possible n-gram table entries against the number of weights (biases left out) in a small "
                 "feed-forward neural language model with word vectors, one hidden layer and an output "
                 "layer, for n = 3 and n = 5. What does this print?",
        topic="to-neural", level=3),
    mcq("A keyboard app must learn from the 20,000 words each user has typed, update itself on a cheap "
        "phone after every message, and answer in a millisecond. The team picks a smoothed n-gram model "
        "over training a neural one from scratch. Which argument for this choice is sound?",
        ["Learning is adding to a few counts and predicting is a table lookup",
         "With only 20,000 words, few of the possible n-grams have a zero count",
         "Counts carry over from one word to similar words better than vectors do",
         "An n-gram model can use more of a long message than a neural model can"], 0,
        "Three of these claim a strength that n-gram models do not have.",
        "Counting is cheap: a new message changes a handful of table entries, with no training run, and a "
        "prediction is a lookup. The price is the usual three weaknesses, which the other options turn "
        "upside down: with so little text almost every possible n-gram has a zero count, similar words "
        "share nothing, and only the last n - 1 words are seen.",
        topic="to-neural", level=4),
]  # end of QUESTIONS
