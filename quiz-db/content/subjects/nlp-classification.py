from helpers import mcq, tf, out, fill, lesson

SUBJECT = "nlp-classification"

TOPICS = [
    ("task", "The task and its uses"),
    ("features", "Features from text: words, n-grams, TF-IDF"),
    ("naive-bayes", "Naive Bayes for text"),
    ("linear", "Logistic regression and linear models on sparse text"),
    ("evaluation", "Evaluating text classifiers"),
    ("sentiment", "Sentiment and its traps"),
    ("multi-label", "Multi-label and hierarchical labels"),
    ("encoders", "From features to fine-tuned encoders"),
    ("data-labels", "Data and labels"),
    ("deployment", "Deploying and maintaining a classifier"),
]

LESSONS = {
    "task": lesson(
        "Text classification gives each piece of text one label from a fixed list. Spam filters, news "
        "topics, chatbot intents, sentiment and language detection are all this one task with different "
        "label lists.",
        ["A classifier takes a text and returns a label from a list fixed in advance, usually with a "
         "probability for each label.",
         "Two labels (spam or not) is binary classification. One label out of three or more (which topic) "
         "is multi-class classification.",
         "Intent classification maps what a user typed to the action they want. Language identification "
         "names the language a text is written in.",
         "A learned classifier picks up patterns from labelled examples. Hand-written keyword rules miss "
         "new wordings and fire on innocent ones.",
         "A classifier always answers with one of the labels it knows, so real systems add an 'other' label "
         "or pass low-confidence texts to a person."],
        example="""
rules = {"refund": "billing", "late": "delivery"}
def route(ticket):
    for word, label in rules.items():
        if word in ticket.lower().split():
            return label
    return "other"
print(route("Refund not credited"))     # billing
print(route("Parcel is late again"))    # delivery
print(route("Paisa wapas chahiye"))     # other
""",
        trap="Forgetting the texts that fit no label. A model trained on ten intents will confidently put "
             "'tell me a joke' into one of the ten unless you plan a fallback."),
    "features": lesson(
        "A classifier needs numbers, so each text becomes a row of features. The choice of features decides "
        "what the model can and cannot see.",
        ["Bag-of-words gives one column per vocabulary word and stores how often that word occurs in the "
         "text. Word order is thrown away.",
         "Word n-grams are runs of n neighbouring words. Bigrams (n = 2) keep local order, so 'not good' "
         "becomes a feature of its own, at the price of many more columns.",
         "Character n-grams are runs of n letters. Misspellings and different forms of a word share most of "
         "them, so they cope with typos and with words never seen before.",
         "TF-IDF keeps the same columns and rescales them: a word found in nearly every document is weighted "
         "down, a rarer word up.",
         "The vocabulary and the IDF weights are learned from the training texts only, then reused unchanged "
         "on validation, test and live text."],
        example="""
from sklearn.feature_extraction.text import CountVectorizer
docs = ["late delivery", "never late"]
uni = CountVectorizer().fit(docs)
print(sorted(uni.vocabulary_))
# ['delivery', 'late', 'never']
bi = CountVectorizer(ngram_range=(2, 2)).fit(docs)
print(sorted(bi.vocabulary_))
# ['late delivery', 'never late']
""",
        trap="Fitting a second vectoriser on the test texts. Its columns stand for different words than the "
             "ones the model was trained on, so the predictions mean nothing. Fit once on training text, "
             "then only transform."),
    "naive-bayes": lesson(
        "Naive Bayes classifies text by counting. It trains in one pass, works with little data, and is the "
        "baseline that any heavier model has to beat.",
        ["Multinomial Naive Bayes learns two things by counting: how common each class is (the prior) and "
         "each word's share of all the words in that class.",
         "A text's score for a class is the prior times one factor per word occurrence. Word order plays no "
         "part: this is the bag assumption.",
         "A word that is several times as likely in spam as in ham pushes towards spam. What counts is this "
         "ratio, not how frequent the word is overall.",
         "Add-one smoothing adds 1 to every word count, so a word never seen in a class gets a small "
         "probability, not a zero that wipes out the whole score.",
         "Words outside the training vocabulary are dropped, so a text made only of new words is decided by "
         "the prior alone."],
        example="""
2 spam SMS (8 words), 2 ham SMS (8 words), vocabulary V = 6
add-one: P(w | class) = (count + 1) / (8 + 6)

word     in spam   in ham    P(w|spam)   P(w|ham)
prize       3         0        4/14        1/14
lunch       0         2        1/14        3/14

SMS "prize lunch", priors 1/2 each
spam: 1/2 x 4/14 x 1/14 = 0.0102   <- larger: spam
ham : 1/2 x 1/14 x 3/14 = 0.0077
""",
        lang="text",
        trap="Reading the most frequent words of a class as its tell-tale words. 'you' may top the spam "
             "counts and be just as common in ham. Compare each word's probability across the classes."),
    "linear": lesson(
        "A linear classifier gives every feature a weight and adds up the weights of the words in a text. On "
        "sparse text features this simple model is hard to beat, and you can read what it learned.",
        ["Score = bias + sum of (feature value x weight). Logistic regression turns the score into a "
         "probability, and a score above 0 means the positive class.",
         "A positive weight pushes towards the positive class, a negative weight away from it, and a weight "
         "near 0 means the word says little.",
         "Text gives tens of thousands of features, each a small clue. With so many dimensions a straight "
         "boundary is usually enough to separate the classes.",
         "Each text contains few distinct words, so its row is almost all zeros. Sparse storage keeps only "
         "the non-zero entries.",
         "With more features than texts the model can memorise rare words. Regularisation, a penalty on "
         "large weights, holds this back."],
        example="""
weights:  refund +1.2   late +0.9   thanks -0.8
bias   :  -0.5

"refund late" : -0.5 + 1.2 + 0.9 = +1.6 -> complaint
"thanks team" : -0.5 - 0.8       = -1.3 -> no complaint
                ("team" has no weight, so it adds 0)
""",
        lang="text",
        trap="Trusting a top-weighted word without asking why. If an order number or a brand name sits among "
             "the strongest words, the model has learned a quirk of the training set that will not hold on "
             "new text."),
    "evaluation": lesson(
        "One accuracy number hides which classes fail and why. Per-class scores, the confusion matrix and "
        "reading the mistakes show where a text classifier really stands.",
        ["When one class dominates, accuracy mostly reports on that class. Look at precision and recall for "
         "every class.",
         "Micro-averaging pools all decisions, so big classes dominate. Macro-averaging takes the plain mean "
         "of the per-class scores, so a failing rare class pulls it down.",
         "A confusion matrix counts, for each true class, what was predicted. Large cells off the diagonal "
         "show which pairs of classes get mixed up.",
         "Error analysis means reading the misclassified texts and grouping them by cause: negation, very "
         "short texts, mixed language, wrong gold labels.",
         "A score for a class with only a handful of test examples is noisy: one text can move it by many "
         "points."],
        example="""
from sklearn.metrics import recall_score
true = ["ham"] * 8 + ["spam"] * 2
pred = ["ham"] * 8 + ["ham", "spam"]
acc = sum(t == p for t, p in zip(true, pred)) / 10
print(acc)                                    # 0.9
print(recall_score(true, pred, average=None).tolist())
# [1.0, 0.5]
print(recall_score(true, pred, average="macro"))   # 0.75
""",
        trap="Stopping at the numbers. Two classes that are confused in both directions often point to "
             "overlapping label definitions, which no model change will fix. Read the examples before "
             "tuning."),
    "sentiment": lesson(
        "Sentiment analysis labels the opinion in a text, most simply as positive or negative. It looks easy "
        "until language does what it does: negates, exaggerates, jokes and mixes opinions.",
        ["Counting positive and negative words is the simplest method, and it treats 'not good' as positive "
         "because it sees 'good'.",
         "Negation flips meaning, and intensifiers ('very', 'barely') scale it. Single-word features cannot "
         "express either; bigrams or context-aware models can.",
         "Sarcasm uses positive words for a negative opinion, so the words alone mislead.",
         "One review can praise one aspect and criticise another. Aspect-level sentiment gives a label per "
         "aspect, not one per review.",
         "Sentiment words depend on the domain: 'unpredictable' praises a film plot and condemns a car's "
         "brakes. A model moved to a new domain needs re-checking."],
        example="""
"Screen is brilliant but the charger died in a week"

one label for the review :  mixed / unclear
aspect-level             :  screen  -> positive
                            charger -> negative

"Not bad at all"  -> word counting says negative (bad)
                     a reader says positive
""",
        lang="text",
        trap="Judging a sentiment model by overall accuracy. Most reviews are plainly worded and easy, so a "
             "high score can hide failure on negation and sarcasm. Test those cases separately."),
    "multi-label": lesson(
        "Some texts deserve several labels at once, and some label lists form a tree. Both change the output "
        "layer, the thresholds and the way you score the model.",
        ["Multi-class means exactly one label per text. Multi-label means any number of labels per text, "
         "including none.",
         "Softmax makes the label probabilities add up to 1, which suits one-label tasks. Multi-label uses "
         "one sigmoid per label, each an independent yes/no.",
         "Each label is switched on when its probability passes a threshold. Rare or costly-to-miss labels "
         "often need their own, lower threshold.",
         "Exact-match accuracy counts a text as right only if every label is right. Per-label precision, "
         "recall and F1 give partial credit.",
         "In a hierarchy (Electronics > Mobiles), predicting level by level keeps each decision small, but a "
         "wrong first step cannot be repaired lower down."],
        example="""
import numpy as np
z = np.array([3.0, 1.0, -1.0])    # scores for three tags
soft = np.exp(z) / np.exp(z).sum()
sig = 1 / (1 + np.exp(-z))
print(soft.round(2).tolist())     # [0.87, 0.12, 0.02]
print(sig.round(2).tolist())      # [0.95, 0.73, 0.27]
print((sig >= 0.5).tolist())      # [True, True, False]
""",
        trap="Using softmax for tags. Two tags that both apply must share a total of 1, so they cannot both "
             "be above 0.5, and a 0.5 threshold drops at least one of them."),
    "encoders": lesson(
        "A pretrained encoder has already read a huge amount of text. Fine-tuning it for your labels often "
        "beats word-count features, but the simple model still wins some contests.",
        ["A pretrained encoder turns a text into a dense vector that reflects meaning in context, so "
         "'refund' and 'money back' end up close together.",
         "Encoders such as BERT put a special classification token at the start of the input. Its final "
         "vector summarises the text and feeds a small linear layer with one output per class.",
         "Fine-tuning continues training on your labelled texts, adjusting the encoder and the new layer "
         "together.",
         "A cheaper route freezes the encoder, computes each text's vector once and trains only a linear "
         "classifier on top.",
         "TF-IDF with a linear model stays attractive when you need millisecond CPU predictions or "
         "word-level explanations, and it is the baseline to compare against."],
        example="""
text -> [CLS] mera refund kab aayega [SEP]
          |
     pretrained encoder (many layers)
          |
     vector at the [CLS] position (e.g. 768 numbers)
          |
     linear layer -> one score per class -> softmax
""",
        lang="text",
        trap="Reporting one fine-tuning run. With a few hundred labelled texts the result can swing by "
             "several points from one random seed to the next, so run several seeds and compare with the "
             "simple baseline."),
    "data-labels": lesson(
        "A classifier can only be as good as its labels and its test set. Most surprising results, good or "
        "bad, trace back to how the data was labelled and split.",
        ["Annotation guidelines are written rules with examples that say which label a text gets, above all "
         "in the borderline cases.",
         "Inter-annotator agreement measures how often two people give the same label to the same text. Low "
         "agreement means the task or the guideline is unclear.",
         "Cohen's kappa = (observed agreement - chance agreement) / (1 - chance agreement). 1 is perfect "
         "agreement and 0 is no better than chance.",
         "Copies and near-copies of one text on both sides of the train/test split inflate the test score. "
         "Remove or group them before splitting.",
         "Wrong labels in the training set blur what the model learns; wrong labels in the test set distort "
         "the score itself."],
        example="""
two annotators label the same 100 tickets
same label on 90 tickets  -> observed agreement 0.90
agreement by pure chance  -> 0.60

kappa = (0.90 - 0.60) / (1 - 0.60) = 0.75
""",
        lang="text",
        trap="Checking only for exact duplicates. Bank alerts, OTP messages and forwarded offers differ in a "
             "number or a name, so they slip through and the model is tested on texts it has in effect "
             "already seen."),
    "deployment": lesson(
        "Shipping the model is the start. You choose a threshold that matches the cost of each kind of "
        "mistake, then watch the classes one by one as language moves on.",
        ["The threshold turns a probability into an action. If wrongly blocking a real message costs far "
         "more than letting spam through, set the bar for 'spam' high.",
         "Language drifts: new slang, new products and new scam wordings appear, and words the model never "
         "saw carry no weight.",
         "Code-mixed text such as Hinglish switches language inside a sentence and spells Hindi words in "
         "Roman letters in many ways, which splits one word across several features.",
         "Without fresh labels you can still track the share of each predicted class, the confidence scores "
         "and the share of unknown words.",
         "Check quality per class on a labelled sample, because a collapse in a small class barely moves "
         "overall accuracy."],
        example="""
cost_miss, cost_block = 2, 30     # rupees per mistake
table = {0.5: (10, 6), 0.9: (25, 1)}   # missed, blocked
for t, (miss, block) in table.items():
    print(t, miss * cost_miss + block * cost_block)
# 0.5 200
# 0.9 80
""",
        trap="Carrying the old threshold over to a retrained model. The new model's scores are spread "
             "differently, so 0.8 no longer means the same precision. Pick the threshold again on fresh "
             "validation data."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- task
    mcq("What does a text classifier do?",
        ["Assigns each text one label from a list fixed in advance",
         "Rewrites each text as a shorter text with the same meaning",
         "Groups similar texts together without being given any labels",
         "Predicts the next word of a text from the words before it"], 0,
        "Think of what a spam filter hands back for each SMS.",
        "Classification maps a text to one of a fixed set of labels (spam or ham, a topic, an intent). "
        "Shortening is summarisation, grouping without labels is clustering, and next-word prediction is "
        "language modelling.",
        diagram="""
"Your KYC expires today, click here"
              |
        [ classifier ]
              |
   spam  0.97      ham  0.03
""",
        topic="task", level=1),
    tf("Deciding whether a tweet is written in Hindi, Tamil, Bengali or English is a text classification "
       "task.", True,
       "Is the answer one item from a fixed list?",
       "Language identification gives each text one label (the language) from a known list, which is "
       "exactly what a classifier does. It is usually the first step before routing text to a "
       "language-specific model.",
       topic="task", level=1),
    tf("A sentiment model that labels each review as positive, negative or neutral is a binary classifier.",
       False,
       "Count the possible labels.",
       "Binary means two labels. Three or more labels, with exactly one per text, is multi-class "
       "classification. Spam versus ham is binary; positive / negative / neutral is multi-class.",
       topic="task", level=1),
    out("def is_spam(sms):\n    words = sms.lower().split()\n    return any(w in words for w in [\"free\", \"win\", \"prize\"])\n"
        "msgs = [\"WIN a FREE prize\", \"Are you free tonight\", \"Your OTP is 4821\"]\n"
        "print([is_spam(m) for m in msgs])",
        ["[True, True, False]", "[True, False, False]", "[True, True, True]", "[False, True, False]"], 0,
        "The rule only asks whether one of three words is present.",
        "The first SMS matches after lower-casing. The second is a friendly message, yet it contains 'free', "
        "so the rule fires: a false alarm. Keyword rules cannot weigh the rest of the message, which is why "
        "classifiers are learned from labelled examples.",
        question="A hand-written keyword rule for spam SMS. What does this print?",
        topic="task", level=1),
    mcq("An app must name the one language each tweet is written in, out of 22 Indian languages. Which "
        "framing fits?",
        ["Multi-class classification: one label out of 22",
         "Binary classification: one yes/no answer per tweet",
         "Regression: predict a number between 1 and 22",
         "Clustering: group the tweets into 22 clusters"], 0,
        "How many possible answers are there, and are they given in advance?",
        "There are 22 known labels and each tweet gets exactly one: multi-class classification. Numbering "
        "the languages and using regression would pretend that language 7 lies 'between' 6 and 8. "
        "Clustering finds groups on its own and would not know which group is Kannada.",
        topic="task", level=2),
    out("import numpy as np\nlabels = [\"balance\", \"recharge\", \"complaint\"]\n"
        "probs = np.array([[0.90, 0.05, 0.05],\n                  [0.40, 0.35, 0.25],\n                  [0.10, 0.20, 0.70]])\n"
        "for p in probs:\n    print(labels[p.argmax()] if p.max() >= 0.6 else \"human\")",
        ["balance\nhuman\ncomplaint", "balance\nbalance\ncomplaint", "balance\nrecharge\ncomplaint",
         "human\nhuman\ncomplaint"], 0,
        "A label is used only when its probability reaches 0.6.",
        "Row 1 is confident (0.90) and row 3 is confident (0.70). In row 2 the best label has only 0.40, "
        "below the bar, so the message goes to a person. Without the bar the bot would answer 'balance' "
        "while being more likely wrong than right.",
        question="An intent classifier's probabilities for three chat messages. What does this print?",
        analogy="A new bank teller who is unsure about a request calls the manager instead of guessing.",
        topic="task", level=2),
    fill("A classifier for 5 news topics gives one article the probabilities 0.5, 0.2, 0.1 and 0.1 for the "
         "first four topics. Every article gets exactly one topic, so the probability of the fifth topic is "
         "____ (a decimal such as 0.3).", "0.1",
         "What must the five numbers add up to?",
         "With one label per text, the class probabilities add up to 1: 1 - (0.5 + 0.2 + 0.1 + 0.1) = 0.1. "
         "This is what a softmax output layer guarantees.",
         topic="task", level=2),
    mcq("A chatbot's intent classifier was trained on 10 banking intents and ends in a softmax. A user types "
        "'suggest a good biryani place'. What does the classifier do, and what is the usual remedy?",
        ["It still picks one of the 10 intents; add an 'other' class or a confidence cut-off",
         "It returns no label at all; add more examples of the 10 banking intents",
         "It gives all 10 intents probability 0; lower the learning rate and retrain",
         "It raises an error on the unknown words; enlarge the vocabulary of the tokeniser first"], 0,
        "A softmax spreads a total of 1 over the labels it knows.",
        "The 10 probabilities always add up to 1, so some banking intent wins, sometimes with high "
        "confidence. The model has no way to say 'none of these' unless you give it one: an out-of-scope "
        "class trained on such messages, or a rule that hands low-confidence messages to a fallback.",
        analogy="A multiple-choice paper with no 'none of the above': even a student who has no idea must tick one of the boxes.",
        topic="task", level=3),
    mcq("A support-ticket classifier has the labels billing, delivery, login and other. After three months "
        "40% of tickets are predicted 'other', and a sample shows these predictions are mostly correct. What "
        "is the most useful next step?",
        ["Read a sample of the 'other' tickets and split the common themes out as new labels",
         "Raise the confidence threshold so that fewer tickets end up predicted as 'other'",
         "Delete the 'other' tickets from the training data so the model stops predicting it",
         "Switch to a larger model, because a big 'other' class shows the model is underfitting"], 0,
        "The model is right about these tickets. What is wrong, then?",
        "The model is doing its job; the label list no longer covers what customers write about. A label "
        "set is a design decision that needs revisiting: read the catch-all bin, find the recurring themes "
        "(say, refunds and app crashes) and give them their own labels.",
        diagram="""
predicted label    share of tickets
billing       ######              15%
delivery      ############        30%
login         ######              15%
other         ################    40%
""",
        topic="task", level=3),
    mcq("A team needs the sentiment (3 values), the topic (20 values) and the language (5 values) of every "
        "review. One engineer proposes a single classifier over all 300 combined labels such as "
        "'negative+delivery+Hindi'. With 6,000 labelled reviews, what is the main objection?",
        ["Each combined label gets about 20 examples, while three separate classifiers would each learn from all 6,000",
         "A softmax layer cannot have more than about 100 outputs, so the 300 combined labels will not train at all",
         "Combined labels make the classes overlap, so the task turns into multi-label and needs sigmoid outputs",
         "Three separate classifiers would triple the labelling work, since every review must be annotated three times"], 0,
        "Divide the data by the number of labels in each design.",
        "6,000 / 300 is about 20 examples per combined label, and many combinations will have none. The "
        "three questions are largely independent, so three classifiers (3, 20 and 5 labels) each use every "
        "review. The annotation effort is the same either way: all three facts must be labelled.",
        topic="task", level=4),
    # ------------------------------------------------------------ features
    fill("A bag-of-words vectoriser learned a vocabulary of 800 different words from the training SMS. Every "
         "SMS, long or short, is then turned into a row of ____ numbers.", "800",
         "One column per vocabulary word.",
         "Each column stands for one vocabulary word and holds how often that word occurs in the SMS. A "
         "5-word SMS and a 50-word SMS both become rows of 800 numbers, mostly zeros. That fixed width is "
         "what lets a classifier take them as input.",
         topic="features", level=1),
    mcq("Why is the bag-of-words representation called a 'bag'?",
        ["It keeps how often each word occurs but not the order of the words",
         "It keeps the order of the words but not how often each one of them occurs",
         "It keeps only the first and the last word of every sentence",
         "It keeps one entry per sentence instead of one entry per word"], 0,
        "What can you still tell after shaking the words up?",
        "A bag-of-words row is a list of word counts. Which word came before which is lost, so 'the bank "
        "blocked my card' and 'my card blocked the bank' look identical to the model.",
        analogy="Tip a shopping bag onto the table: you can count the items, but you cannot tell the order "
                "they went in.",
        topic="features", level=1),
    mcq("The text is 'very good phone'. Which are its word bigrams (runs of two neighbouring words)?",
        ["'very good' and 'good phone'",
         "'very phone' and 'good phone'",
         "'ve', 'er', 'ry' and so on",
         "'very', 'good' and 'phone'"], 0,
        "Slide a window that is two words wide along the text.",
        "A window of two words gives 'very good', then 'good phone'. 'very phone' skips a word, so it is "
        "not a run of neighbours. Single words are unigrams, and two-letter pieces are character bigrams.",
        diagram="""
 very   good   phone
 [---------]            very good
        [----------]    good phone
""",
        topic="features", level=1),
    tf("TF-IDF rescales word counts so that words found in most documents weigh less. Switching from raw "
       "counts to TF-IDF therefore adds new columns to the feature matrix.", False,
       "Rescaling a column is not the same as adding one.",
       "TF-IDF uses exactly the same vocabulary, so the matrix keeps its shape and its zeros stay zeros. "
       "Only the non-zero values change: 'the' now counts for less, a rarer word such as 'refund' for more.",
       topic="features", level=2),
    out("from sklearn.feature_extraction.text import CountVectorizer\ncv = CountVectorizer(ngram_range=(1, 2))\n"
        "X = cv.fit_transform([\"not good\", \"good\"])\nprint(cv.get_feature_names_out().tolist())\n"
        "print(X.toarray().tolist())",
        ["['good', 'not', 'not good']\n[[1, 1, 1], [1, 0, 0]]",
         "['good', 'not']\n[[1, 1], [1, 0]]",
         "['good', 'not', 'not good']\n[[1, 1, 1], [1, 0, 1]]",
         "['not good', 'good']\n[[1, 1], [0, 1]]"], 0,
        "ngram_range=(1, 2) asks for single words and pairs of neighbouring words.",
        "The features are the unigrams 'good' and 'not' plus the bigram 'not good', in alphabetical order. "
        "Both reviews contain 'good', but only the first has the 'not good' column switched on. That extra "
        "column is what lets a model tell the two reviews apart.",
        question="Two tiny reviews are turned into unigram and bigram counts. What does this print?",
        topic="features", level=2),
    out("def trigrams(w):\n    return {w[i:i + 3] for i in range(len(w) - 2)}\n"
        "a, b = trigrams(\"recharge\"), trigrams(\"recharj\")\nprint(len(a), len(b), len(a & b))\nprint(sorted(a - b))",
        ["6 5 4\n['arg', 'rge']", "6 5 5\n['rge']", "8 7 6\n['arg', 'rge']", "6 5 4\n['arj']"], 0,
        "A word of n letters has n - 2 trigrams. Which ones touch the changed ending?",
        "'recharge' gives rec, ech, cha, har, arg, rge (6) and 'recharj' gives rec, ech, cha, har, arj (5). "
        "Four are shared. As whole words the two have nothing in common, but as character trigrams the "
        "misspelling still looks mostly like the real word.",
        question="Character trigrams of a word and of a common misspelling. What does this print?",
        topic="features", level=2),
    tf("A classifier built on character n-grams can get useful evidence from a word that never appeared in "
       "its training texts.", True,
       "Think of 'refunded' when only 'refund' was seen in training.",
       "The unseen word is cut into short letter runs, and many of those runs did occur in training inside "
       "other words. A word-level model has no column at all for a new word and ignores it.",
       topic="features", level=2),
    mcq("You fit a TF-IDF vectoriser on all your texts, training and test together, and only then split "
        "them. What is wrong with that?",
        ["The vocabulary and IDF weights already reflect the test texts, so the score may look too good",
         "The test rows end up with different columns from the training rows, so the model cannot run",
         "TF-IDF can only be fitted on labelled text, and the test labels have to stay hidden from it",
         "Nothing is wrong, since a vectoriser needs every text in order to build a complete vocabulary"], 0,
        "The test set stands in for text that arrives after the model is built.",
        "Fitting on everything puts the test set's words into the vocabulary and its document counts into "
        "the IDF weights. A live message can contain words the vectoriser has never met, and the test score "
        "should include that effect. The gain is often small, but you cannot know that in advance. Fit on the training texts, then only transform the rest.",
        diagram="""
all texts -> fit vectoriser -> split -> train rows
                                     -> test rows
""",
        topic="features", level=3),
    out("from sklearn.feature_extraction.text import CountVectorizer\n"
        "docs = [\"refund my order\", \"refund not received\", \"order 88213 delayed\"]\n"
        "print(len(CountVectorizer().fit(docs).vocabulary_))\n"
        "print(sorted(CountVectorizer(min_df=2).fit(docs).vocabulary_))",
        ["7\n['order', 'refund']", "7\n['88213', 'delayed', 'my', 'not', 'received']",
         "9\n['order', 'refund']", "6\n['order', 'refund']"], 0,
        "Count the different words, then ask which of them occur in two documents.",
        "There are 7 different tokens (the order number counts as one). Only 'refund' and 'order' occur in "
        "at least 2 documents, so they are all that min_df=2 keeps. One-off tokens such as order numbers "
        "are easy for a model to memorise and useless on new text, which is why they are often dropped.",
        question="min_df=2 keeps only the words found in at least 2 documents. What does this print?",
        topic="features", level=3),
    out("from sklearn.feature_extraction.text import CountVectorizer\n"
        "train_vec = CountVectorizer().fit([\"big cash prize\", \"team meeting\"])\n"
        "test_vec = CountVectorizer().fit([\"cash paid\", \"prize list\"])\n"
        "print(train_vec.vocabulary_[\"cash\"], test_vec.vocabulary_[\"cash\"])\n"
        "print(len(train_vec.vocabulary_), len(test_vec.vocabulary_))",
        ["1 0\n5 4", "1 1\n5 4", "0 0\n5 5", "1 0\n5 5"], 0,
        "Each vectoriser numbers its own words alphabetically.",
        "In the training vectoriser the columns are big, cash, meeting, prize, team, so 'cash' is column 1. "
        "In the second one they are cash, list, paid, prize, so 'cash' is column 0. A model trained on the "
        "first would read the wrong word in every column. Fit once on training text and reuse that same "
        "vectoriser everywhere.",
        question="A colleague fits one vectoriser on the training texts and a second one on the test texts. "
                 "What does this print?",
        analogy="Two phone books numbered separately: entry 1 in one book is not entry 1 in the other.",
        topic="features", level=3),
    mcq("A review classifier on unigram counts has 9,000 features and scores 88% on the test set. Adding "
        "bigrams and trigrams gives 240,000 features, 100% training accuracy and 85% on test, from 3,000 "
        "training reviews. What is the most likely cause, and a sensible response?",
        ["Most long n-grams occur only once, so the model memorises them; drop rare n-grams or regularise harder",
         "Trigrams destroy the word order that the unigrams kept, so remove them and go back to unigrams only",
         "A linear model cannot handle more than about 10,000 features, so switch to a deep network instead",
         "The test set is now too small for 240,000 features, so move more of the reviews from training over to test"], 0,
        "Training accuracy went up while test accuracy went down.",
        "A three-word run rarely repeats in 3,000 reviews, so most of the new columns are non-zero in a "
        "single training text. Each one is a free key for memorising that text's label. Keep only n-grams "
        "seen several times, strengthen the regularisation, or stop at bigrams.",
        topic="features", level=4),
    # --------------------------------------------------------- naive-bayes
    tf("For a Naive Bayes spam filter that works on word counts, the messages 'win cash now' and 'now cash "
       "win' get exactly the same spam score.", True,
       "The score is a product with one factor per word.",
       "The score multiplies the prior by one factor for each word, and a product does not care about the "
       "order of its factors. This is the bag assumption: only which words occur, and how often, matters.",
       topic="naive-bayes", level=1),
    fill("A training set has 6 spam SMS and 14 ham SMS. Naive Bayes estimates the prior P(spam), the chance "
         "that an SMS is spam before any word is read, as ____ (a decimal such as 0.5).", "0.3",
         "It is the share of training messages that are spam.",
         "The prior is the fraction of training texts that carry the label: 6 / (6 + 14) = 0.3. The words of a "
         "message then move the estimate up or down from this starting point.",
         topic="naive-bayes", level=1),
    mcq("How is a Naive Bayes text classifier trained?",
        ["By counting how often each word occurs in the texts of each class",
         "By adjusting word weights a little on each of many passes",
         "By storing every training text and comparing each new text with them",
         "By splitting the texts again and again on the most useful word"], 0,
        "It needs a single pass over the data.",
        "Training is counting: how many texts each class has, and how often each word occurs within each "
        "class. No loop of repeated updates is needed, which is why it trains in seconds. The other options "
        "describe logistic regression, nearest neighbours and a decision tree.",
        analogy="Like a tally sheet per class: one stroke for every word you read, and the training is done "
                "when the pile of messages is finished.",
        topic="naive-bayes", level=1),
    fill("In the training SMS, the word 'prize' makes up 0.08 of all spam words and 0.02 of all ham words. "
         "Each time 'prize' occurs in a message, Naive Bayes multiplies the odds of spam against ham by ____ "
         "(a whole number).",
         "4",
         "Divide one probability by the other.",
         "The factor is P(prize | spam) / P(prize | ham) = 0.08 / 0.02 = 4. A word's pull depends on this "
         "ratio. A word with 0.08 in both classes would be frequent and still tell the model nothing.",
         diagram="""
word      share of spam words   share of ham words
prize           0.08                  0.02
""",
         topic="naive-bayes", level=2),
    out("from sklearn.feature_extraction.text import CountVectorizer\nfrom sklearn.naive_bayes import MultinomialNB\n"
        "docs = [\"lunch at two\", \"see you at lunch\", \"call me later\", \"win cash now\"]\n"
        "y = [\"ham\", \"ham\", \"ham\", \"spam\"]\ncv = CountVectorizer()\n"
        "nb = MultinomialNB().fit(cv.fit_transform(docs), y)\nrow = cv.transform([\"kyc update karo\"])\n"
        "print(row.sum(), nb.predict(row).tolist())",
        ["0 ['ham']", "0 ['spam']", "3 ['ham']", "3 ['spam']"], 0,
        "What is left of the SMS after the vectoriser has looked up each word?",
        "None of the three words is in the vocabulary, so the row is all zeros and no word factor is "
        "applied. Only the prior is left, and 3 of the 4 training texts are ham. A filter can therefore "
        "miss a brand-new scam wording simply because it has never met the words.",
        question="None of the words in the new SMS occur in the training texts. What does this print?",
        topic="naive-bayes", level=2),
    mcq("A team's first model for routing support tickets is Naive Bayes on word counts: 81% accuracy, "
        "trained in two seconds. Why is it worth having this number before trying anything heavier?",
        ["It shows how much a costlier model really adds over a cheap one",
         "It is the highest accuracy that any model can reach on this data",
         "It proves that the labels in the training data contain no errors",
         "It guarantees that a neural model will beat it by a wide margin"], 0,
        "What would '86% with a large neural model' mean without it?",
        "A baseline gives every later result a reference point. If a model that needs a GPU and a week of "
        "work reaches 83%, the baseline tells you the gain is 2 points, and you can decide whether that is "
        "worth the cost. It is neither a ceiling nor a check on the labels.",
        analogy="Before paying for a cab, check how long the bus takes: only then do you know how many minutes the cab saves.",
        topic="naive-bayes", level=2),
    out("spam = {\"free\": 4, \"win\": 2}                 # 6 words of spam\n"
        "ham = {\"call\": 2, \"meeting\": 3, \"win\": 1}    # 6 words of ham\n"
        "V = 4                                        # free, win, call, meeting\n"
        "def score(counts, words, a):\n    s = 0.5                                  # equal priors\n"
        "    for w in words:\n        s *= (counts.get(w, 0) + a) / (6 + a * V)\n    return s\n"
        "sms = [\"free\", \"free\", \"meeting\"]\nprint(score(spam, sms, 0), score(ham, sms, 0))\n"
        "print(round(score(spam, sms, 1), 4), round(score(ham, sms, 1), 4))",
        ["0.0 0.0\n0.0125 0.002", "0.0 0.0\n0.002 0.0125", "0.0 0.004\n0.0125 0.002", "0.0 0.0\n0.0 0.0"], 0,
        "Without smoothing, one unseen word is enough to zero a class. Which word is unseen in which class?",
        "'meeting' never occurs in spam and 'free' never occurs in ham, so with a = 0 both scores are 0 and "
        "the model cannot choose. With add-one, spam = 0.5 x 5/10 x 5/10 x 1/10 = 0.0125 and ham = 0.5 x "
        "1/10 x 1/10 x 4/10 = 0.002, so two 'free's outweigh one 'meeting'.",
        question="The SMS 'free free meeting' is scored without smoothing (a = 0) and with add-one "
                 "smoothing (a = 1). What does this print?",
        topic="naive-bayes", level=3),
    out("from sklearn.feature_extraction.text import CountVectorizer\nfrom sklearn.naive_bayes import MultinomialNB\n"
        "docs = [\"you won a prize\", \"you get a prize you lucky you\",\n"
        "        \"are you home\", \"you free today\", \"call you later\"]\n"
        "y = [1, 1, 0, 0, 0]                       # 1 = spam\ncv = CountVectorizer()\n"
        "nb = MultinomialNB().fit(cv.fit_transform(docs), y)\nwords = cv.get_feature_names_out()\n"
        "lp = nb.feature_log_prob_                 # row 0 = ham, row 1 = spam\n"
        "print(words[lp[1].argmax()], words[(lp[1] - lp[0]).argmax()])",
        ["you prize", "you you", "prize prize", "prize you"], 0,
        "The first asks what is frequent in spam. The second asks what is far more frequent in spam than "
        "in ham.",
        "'you' is the most frequent spam word (4 times), but every ham message has it too, so it barely "
        "separates the classes. 'prize' occurs twice in spam and never in ham, which gives it the largest "
        "gap in log-probability. To see what a Naive Bayes model keys on, compare the classes.",
        question="Row 1 of lp holds log P(word | spam) and row 0 holds log P(word | ham). What does this "
                 "print?",
        topic="naive-bayes", level=3),
    mcq("Two spam models are compared, with test accuracy averaged over 50 random splits. Trained on 200 "
        "SMS, Naive Bayes gets 84% and logistic regression 80%. Trained on 200,000 SMS, logistic regression "
        "gets 95% and Naive Bayes 90%. Which explanation fits best?",
        ["Naive Bayes needs little data to settle but its assumption caps it; logistic regression keeps improving",
         "Naive Bayes led on the small set by luck alone; with one more random split the order would reverse",
         "Logistic regression needs at least 100,000 examples before its training procedure is able to converge at all",
         "Naive Bayes was hurt by smoothing on the large set; with the smoothing turned off it would win again"], 0,
        "One model makes a strong assumption, the other makes almost none.",
        "Naive Bayes estimates each word on its own, so its numbers become stable with few examples. The "
        "same independence assumption is false for real text, and that leaves an error more data cannot "
        "remove. Logistic regression fits the words jointly: it is often shakier on little data and better "
        "with plenty. This is a common pattern, not a law, so test both on your own data.",
        diagram="""
accuracy
  |                    ........ logistic regression
  |        ----.-------------- Naive Bayes
  |     --   .
  |   -    .
  |  -   .
  +----------------------------> training examples
""",
        topic="naive-bayes", level=3),
    out("import math\nspam_words = 3     # each is 8 times as likely in spam as in ham\n"
        "padding = 15       # each is half as likely in spam as in ham\n"
        "before = spam_words * math.log2(8)\nafter = before + padding * math.log2(0.5)\n"
        "print(before, after)\nprint(\"spam\" if after > 0 else \"ham\")",
        ["9.0 -6.0\nham", "9.0 -6.0\nspam", "9.0 9.0\nspam", "24.0 16.5\nspam"], 0,
        "log2(8) is 3 and log2(0.5) is -1. Every word adds its own term.",
        "Three strong spam words give 3 x 3 = 9. The spammer then appends 15 ordinary words, each adding "
        "-1, and the total falls to -6: ham. Naive Bayes adds evidence word by word without limit, so "
        "enough harmless padding can outvote the words that matter. Scoring only the most telling words of "
        "a message, or retraining on padded spam, makes the trick harder.",
        question="A Naive Bayes filter's log-odds for spam (positive means spam, priors equal) before and "
                 "after a spammer pads the message with everyday words. What does this print?",
        analogy="A crate of mangoes judged by counting good against bad: a few rotten ones can be hidden by adding plenty of good ones on top.",
        topic="naive-bayes", level=4),
    # -------------------------------------------------------------- linear
    out("w = {\"great\": 2.0, \"boring\": -3.0, \"movie\": 0.1}\ntext = \"great movie but boring\"\n"
        "score = sum(w.get(t, 0.0) for t in text.split())\n"
        "print(round(score, 1), \"positive\" if score > 0 else \"negative\")",
        ["-0.9 negative", "-1.0 negative", "2.1 positive", "-0.9 positive"], 0,
        "Add the weight of every word. A word without a weight adds 0.",
        "2.0 + 0.1 + 0 - 3.0 = -0.9, which is below zero, so the review is called negative. A linear "
        "classifier does nothing more than this: look up a weight per word and add them up.",
        question="A linear sentiment model is just a table of word weights. What does this print?",
        analogy="Like a cricket scorecard: every word adds or removes a few runs, and the sign of the total "
                "decides the result.",
        topic="linear", level=1),
    mcq("A linear classifier on word counts flags complaint emails. It has learned a weight of +2.1 for the word 'refund'. "
        "What does that tell you?",
        ["Each 'refund' in an email pushes its score towards 'complaint'",
         "An email with 'refund' is a complaint with probability 2.1",
         "'refund' occurs in 2.1% of all the complaint emails seen in training",
         "'refund' occurs 2.1 times as often as the average word"], 0,
        "A weight is what the word adds to the score.",
        "The weight is added to the score for every occurrence of the word, and a higher score means "
        "'complaint'. It is not a probability (those stay between 0 and 1) and it is not a word frequency.",
        topic="linear", level=1),
    out("from sklearn.feature_extraction.text import CountVectorizer\nfrom sklearn.linear_model import LogisticRegression\n"
        "docs = [\"superb phone\", \"superb camera\", \"superb battery\",\n"
        "        \"useless phone\", \"useless camera\", \"useless battery\"]\n"
        "y = [1, 1, 1, 0, 0, 0]                    # 1 = positive review\ncv = CountVectorizer()\n"
        "clf = LogisticRegression().fit(cv.fit_transform(docs), y)\nwords = cv.get_feature_names_out()\n"
        "w = clf.coef_[0]\nprint(words[w.argmax()], words[w.argmin()])",
        ["superb useless", "useless superb", "phone superb", "superb phone"], 0,
        "Which words occur in both kinds of review, and which in only one?",
        "'phone', 'camera' and 'battery' appear equally in positive and negative reviews, so their weights "
        "stay at about zero. 'superb' occurs only in positive reviews and gets the largest weight; "
        "'useless' occurs only in negative ones and gets the most negative weight. Sorting the weights is "
        "the standard way to see what a linear text model has learned.",
        question="The word with the largest weight, then the word with the smallest. What does this print?",
        topic="linear", level=2),
    mcq("Why does a plain linear model often do well on bag-of-words features, even though it cannot draw "
        "curved boundaries?",
        ["With thousands of word features, the classes can usually be separated by a flat boundary",
         "Bag-of-words features are dense, so each text gives the model thousands of non-zero values",
         "Word counts follow a bell curve, which is exactly the shape a linear model is built for",
         "A linear model reads the words in order, so it captures the grammar of every sentence"], 0,
        "Think about how much room there is in a space with 20,000 dimensions.",
        "Each word is one dimension and one small clue. In a space with tens of thousands of dimensions "
        "there is nearly always a flat boundary that puts most texts of each class on its own side, so "
        "curved boundaries add little. The features are sparse, not dense, and word order is not used.",
        topic="linear", level=2),
    fill("A linear spam model has the weights free = +1.5 and meeting = -2.0, and a bias of -0.5. Its "
         "features are word counts. For the SMS 'free free meeting' the score is ____ (a decimal such as "
         "1.5).", "0.5",
         "A word that occurs twice counts twice.",
         "Score = bias + count x weight for each word = -0.5 + 2 x 1.5 + 1 x (-2.0) = 0.5. The score is "
         "above 0, so the model leans towards spam.",
         diagram="""
word       weight
free        +1.5
meeting     -2.0
(bias)      -0.5
""",
         topic="linear", level=2),
    tf("In a linear model on single-word counts, the weight that 'good' adds to a review's score turns "
       "negative when the word 'not' stands just before it.", False,
       "Does a weight know anything about the neighbouring words?",
       "Each word has one fixed weight, used wherever the word occurs. 'not' has its own weight too, but "
       "the model cannot make one word's effect depend on another. To handle 'not good' it needs a feature "
       "for the pair, such as a bigram.",
       topic="linear", level=2),
    mcq("A complaint classifier (logistic regression on 60,000 word features, 2,500 training emails) reaches "
        "100% training accuracy. Its strongest words include customer names and ticket numbers. What is "
        "going on, and what helps?",
        ["It memorises tokens that occur in one or two emails; stronger regularisation or dropping rare tokens helps",
         "It has too few features to fit the data well; adding bigrams and trigrams to the vocabulary is what helps",
         "It has not been trained for long enough; raising the number of solver iterations until it fully converges helps",
         "It is held back by its linear shape; replacing it with a deep network that has many more layers helps"], 0,
        "There are far more features than emails.",
        "A name that occurs in a single complaint identifies that email perfectly, so giving it a big "
        "weight lowers the training loss. Such weights are useless on new mail. A stronger penalty on "
        "large weights, or removing tokens seen in fewer than a few emails, takes that shortcut away.",
        topic="linear", level=3),
    out("docs, vocab, words_per_doc = 100_000, 50_000, 20\n"
        "dense_gb = docs * vocab * 8 / 1e9            # 8 bytes per number\n"
        "sparse_gb = docs * words_per_doc * 12 / 1e9  # value + column index\n"
        "print(dense_gb, round(sparse_gb, 3))",
        ["40.0 0.024", "40.0 24.0", "0.04 0.024", "5.0 0.002"], 0,
        "Dense stores every cell. Sparse stores only the cells that are not zero.",
        "Dense: 100,000 x 50,000 cells x 8 bytes = 40 GB. Sparse: each document has about 20 non-zero "
        "cells, so 2 million entries x 12 bytes = 0.024 GB. Text matrices are almost entirely zeros, which "
        "is why vectorisers return sparse matrices and why linear models on them train fast.",
        question="A bag-of-words matrix has about 20 non-zero cells per document. Dense storage takes 8 bytes "
                 "for every cell. Sparse storage is counted here as 12 bytes per non-zero cell: 8 for the "
                 "value and 4 for its column index (the small extra list of row positions is ignored). What "
                 "does this print, in GB?",
        analogy="An attendance register that lists only the absent students is far shorter than one with a mark for every student on every day.",
        topic="linear", level=3),
    mcq("A sentiment model for phone reviews lists the brand name 'Zentro' as its most negative word. In the "
        "training data, 90% of the Zentro reviews came from one faulty batch and are negative. What is the "
        "risk, and what would you do?",
        ["It will mark a happy Zentro review as negative; mask brand names or add balanced Zentro reviews",
         "It will ignore Zentro reviews entirely; raise the weight of the word 'Zentro' by hand to fix it",
         "It is underfitting the Zentro reviews; lower the regularisation so that the weight can grow more",
         "Nothing is at risk, since a large weight shows that the word is a reliable sign of the sentiment"], 0,
        "Is the brand name an opinion word?",
        "The weight is a true pattern of this training set, not of language: the name itself carries no "
        "opinion. Next year's good Zentro phone will be dragged towards 'negative'. Reading the top "
        "weights is how such shortcuts are found; replacing names with a placeholder or balancing the "
        "data removes them.",
        diagram="""
most negative words     weight
Zentro                   -3.1
useless                  -2.4
broken                   -2.2
refund                   -1.9
""",
        topic="linear", level=4),
    # ---------------------------------------------------------- evaluation
    mcq("What does 'error analysis' mean for a text classifier?",
        ["Reading the texts it got wrong and grouping them by likely cause",
         "Computing the accuracy again on a second, larger test set",
         "Retraining the model several times and averaging the errors of the runs",
         "Removing the misclassified texts from the training data"], 0,
        "It is something you do with your eyes, not with a formula.",
        "A score says how often the model fails; reading the failures says why. Sorting 50 mistakes into "
        "piles such as 'negation', 'very short text' or 'label looks wrong' tells you what to fix first.",
        analogy="A teacher who only sees the marks knows a student is weak; reading the answer sheet shows "
                "which chapter to revise.",
        topic="evaluation", level=1),
    mcq("A news classifier is scored per topic. Recall is the share of a topic's articles that the model "
        "finds; precision is the share of its predictions for a topic that are right. The table shows three "
        "of its topics. Which statement does it support?",
        ["The model misses most politics articles",
         "The model misses most sports articles",
         "Most articles it calls politics are wrong",
         "Politics has too few test articles to judge"], 0,
        "Find the one number in the table that stands out.",
        "Politics has a recall of 0.40: only 4 in 10 politics articles are found. Its precision is 0.88, "
        "so when the model does say 'politics' it is usually right. With 250 test articles the number is "
        "not a fluke.",
        code="""
topic       precision   recall   test articles
sports         0.95      0.96        400
business       0.90      0.91        350
politics       0.88      0.40        250
""", lang="text",
        topic="evaluation", level=1),
    tf("A news classifier with 90% overall accuracy must be finding most of the articles of every topic.",
       False,
       "Imagine one topic that makes up only 5% of the articles.",
       "Accuracy is dominated by the big topics. If 'science' is 5% of the articles and the model never "
       "predicts it, accuracy can still be 90% or more. Only per-topic recall shows that a whole topic is "
       "being missed.",
       topic="evaluation", level=1),
    out("from collections import Counter\n"
        "true = [\"sports\", \"politics\", \"business\", \"politics\", \"business\", \"politics\"]\n"
        "pred = [\"sports\", \"business\", \"business\", \"business\", \"politics\", \"politics\"]\n"
        "errors = Counter((t, p) for t, p in zip(true, pred) if t != p)\nprint(errors.most_common(1))",
        ["[(('politics', 'business'), 2)]", "[(('business', 'politics'), 2)]",
         "[(('politics', 'business'), 3)]", "[(('politics', 'politics'), 1)]"], 0,
        "Only the mismatches are counted, as (true label, predicted label).",
        "Three predictions are wrong. Two of them are politics articles called business, and one is a "
        "business article called politics. Counting the (true, predicted) pairs is a confusion matrix in "
        "list form: it shows which mix-up to look at first.",
        question="Which mix-up between topics is the most common? What does this print?",
        topic="evaluation", level=2),
    out("from sklearn.metrics import f1_score\ntrue = [\"sports\"] * 6 + [\"politics\"] * 2 + [\"tech\"] * 2\n"
        "pred = [\"sports\"] * 6 + [\"sports\"] * 2 + [\"tech\"] * 2\n"
        "micro = f1_score(true, pred, average=\"micro\")\n"
        "macro = f1_score(true, pred, average=\"macro\", zero_division=0)\nprint(round(micro, 2), round(macro, 2))",
        ["0.8 0.62", "0.8 0.8", "0.62 0.8", "0.8 0.93"], 0,
        "Micro pools all ten decisions. Macro averages three per-topic scores: what is F1 for 'politics'?",
        "Micro F1 pools everything: 8 of 10 right, 0.8. Per topic, sports has precision 6/8 and recall 1 "
        "(F1 0.86), politics is never predicted (F1 0) and tech is perfect (F1 1). Their plain mean is "
        "0.62. The macro average exposes the topic the model ignores.",
        question="A topic classifier never predicts 'politics'. What does this print for micro and macro F1?",
        topic="evaluation", level=2),
    fill("In the confusion matrix below, each row is a true topic and each column a predicted topic. Recall "
         "for politics, the share of true politics articles that were predicted as politics, is ____ (a "
         "decimal such as 0.5).", "0.6",
         "Stay inside the politics row.",
         "The politics row holds 2 + 12 + 6 = 20 articles, and 12 of them were predicted as politics: "
         "12 / 20 = 0.6. The row also shows where the rest went: 6 were taken for business.",
         code="""
                  predicted
true         sports  politics  business
sports         18       1         1
politics        2      12         6
business        0       3        17
""", lang="text",
         topic="evaluation", level=2),
    mcq("In a ticket classifier's confusion matrix, 'billing' tickets are predicted as 'refund' 60 times and "
        "'refund' tickets as 'billing' 55 times. All other mix-ups are rare. What is the most useful first "
        "step?",
        ["Read those tickets and check whether the two label definitions overlap",
         "Collect more training tickets for every one of the other labels in the set",
         "Raise the decision threshold for both of the confused labels",
         "Report macro F1 so that the two labels weigh less in the score"], 0,
        "The mix-up runs in both directions.",
        "Heavy confusion both ways often means people, not only the model, cannot tell the labels apart: "
        "'I was charged twice, give my money back' is both. Reading the tickets shows whether to sharpen "
        "the guideline, merge the labels or allow both. No amount of tuning fixes an unclear label.",
        diagram="""
                 predicted
true         billing  refund  login
billing        240      60      5
refund          55     190      3
login            4       2    180
""",
        topic="evaluation", level=3),
    out("import pandas as pd\ndf = pd.DataFrame({\"words\": [3, 4, 2, 40, 55, 60, 5, 48],\n"
        "                   \"correct\": [1, 1, 1, 0, 1, 0, 1, 0]})\ndf[\"long\"] = df.words > 20\n"
        "print(round(df.correct.mean(), 3))\nprint(df.groupby(\"long\").correct.mean().to_dict())",
        ["0.625\n{False: 1.0, True: 0.25}", "0.625\n{False: 0.25, True: 1.0}",
         "0.5\n{False: 1.0, True: 0.25}", "0.625\n{False: 0.75, True: 0.5}"], 0,
        "Four texts are long. How many of those were classified correctly?",
        "5 of 8 are right overall: 0.625. All four short texts are right (1.0) and only one of the four "
        "long texts is (0.25). Cutting the test set into slices turns one dull average into a lead: "
        "something goes wrong with long texts.",
        question="Accuracy overall, then split by text length. What does this print?",
        topic="evaluation", level=3),
    fill("A classifier is scored on 1,000 test reviews and gets 100 of them wrong: 90% accuracy. Reading the "
         "100 errors shows that in 30 of them the model was right and the test label was wrong. If only "
         "those 30 labels are corrected, the accuracy becomes ____% (a whole number).", "93",
         "How many of the 1,000 are still counted as wrong?",
         "After the correction 70 errors remain, so 930 of 1,000 are right: 93%. Mislabelled test items "
         "show up as model errors, which is one reason to read the mistakes before believing a score.",
         topic="evaluation", level=3),
    mcq("A 5-class ticket test set has 300 texts, only 4 of them 'legal'. Model A has macro F1 0.78 and "
        "model B 0.74. The other four classes score the same for both; A finds 3 of the 4 legal tickets and "
        "B finds 2. What is the sound conclusion?",
        ["The gap rests on a single legal ticket, so it is not evidence yet; gather more legal test examples",
         "Model A is clearly better, because macro F1 is designed to be a reliable measure for rare classes",
         "Model B is clearly better, because macro F1 always penalises whichever model has the higher recall",
         "The two are equal, because micro F1 would be identical and micro F1 is the correct metric to use"], 0,
        "How many test texts separate the two models?",
        "Macro F1 gives the 4 legal tickets a fifth of the total weight, so one ticket moves the score by "
        "several points. The difference between A and B is one text and could flip on another sample. "
        "Macro F1 shows rare classes; it cannot make four examples into a reliable measurement.",
        diagram="""
class       test texts
billing        120
delivery       100
login           50
other           26
legal            4
""",
        topic="evaluation", level=4),
    mcq("A classifier is trained and tested on random halves of one scraped collection of reviews and scores "
        "96%. In production it scores 82%. Which test design would have warned you?",
        ["Testing on texts from a later period or a different source than the training texts",
         "Testing on a much larger random sample that is drawn from the same collection of reviews",
         "Testing with macro F1 in place of accuracy on the same random test split",
         "Testing after shuffling the training texts with a different random seed"], 0,
        "What does a random split keep the same between training and test?",
        "A random split shares everything between the two halves: the same weeks, sellers, templates and "
        "writers. Live text differs in all of these. Holding out the most recent month, or a source the "
        "model never saw, measures how well it copes with text that is new in the way live text is new.",
        topic="evaluation", level=4),
    # ----------------------------------------------------------- sentiment
    mcq("A company runs sentiment analysis on its app-store reviews. What does the model output for each "
        "review?",
        ["Whether the opinion in it is positive, negative or neutral",
         "Which language the review was written in by the user of the app",
         "Which feature of the app the review is talking about",
         "Whether the review was written by a real customer"], 0,
        "Sentiment is about how the writer feels.",
        "Sentiment analysis classifies the opinion a text expresses, most simply as positive or negative, "
        "often with a neutral class. Naming the language, the topic or a fake review are other "
        "classification tasks with other label lists.",
        topic="sentiment", level=1),
    out("pos, neg = {\"good\", \"great\"}, {\"bad\", \"poor\"}\ndef score(text):\n    words = text.lower().split()\n"
        "    return sum(w in pos for w in words) - sum(w in neg for w in words)\n"
        "print(score(\"great phone\"), score(\"not good at all\"))",
        ["1 1", "1 -1", "1 0", "2 1"], 0,
        "The scorer only checks each word against two lists.",
        "'great phone' has one positive word: 1. 'not good at all' also has one positive word, 'good', "
        "and 'not' is on neither list, so it scores 1 as well. A word counter cannot see that 'not' "
        "turned the meaning round.",
        question="A sentiment scorer counts positive words minus negative words. What does this print?",
        topic="sentiment", level=1),
    tf("The same word can signal opposite opinions for different products: 'long' is praise in 'long battery "
       "life' and a complaint in 'long delivery time'.", True,
       "Ask what is being described as long.",
       "Many opinion words have no fixed polarity: it depends on what they describe. This is why a list of "
       "'positive' and 'negative' words, or a model trained on one kind of review, can mislead on another.",
       topic="sentiment", level=1),
    mcq("A customer tweets: 'Wah, great service! Only 3 hours on hold.' A classifier trained on word counts "
        "labels it positive. Why?",
        ["The positive words are there, but the meaning comes from the situation described",
         "The tweet is too short for the classifier to find any words that it knows",
         "The number 3 is treated as a strongly positive word by word-count models",
         "The word 'only' flips the sign of every word that comes after it in the same tweet"], 0,
        "Which words would you expect in a happy tweet?",
        "Sarcasm says the opposite of what it means. 'Great' and 'service' look positive to a model that "
        "sees words; a reader knows that three hours on hold is bad and reads the praise as mockery. That "
        "takes knowledge of the world, which word counts do not have.",
        topic="sentiment", level=2),
    mcq("A linear sentiment model uses single-word counts and keeps every word as a feature. It sees 'good', "
        "'very good' and 'barely good' in reviews. How does it treat the words 'very' and 'barely'?",
        ["Each is a separate word with one fixed weight, added to the score on its own",
         "Each multiplies the weight of the word that follows it by a learned factor",
         "Both get a weight of zero, because they carry no opinion by themselves",
         "Both are merged with 'good' into a single feature that has its own weight"], 0,
        "What does a single-word column know about the word next to it?",
        "Intensifiers such as 'very' and downtoners such as 'barely' change the strength of the next word. "
        "A single-word model can only add a fixed amount per word, so 'very' gets the same weight before "
        "'good' and before 'bad'. Merging the pair into one feature is what bigrams do.",
        topic="sentiment", level=2),
    mcq("'Camera is superb but the battery dies by noon.' The product team wants to know what to fix. Which "
        "output serves them?",
        ["A label per aspect: camera positive, battery negative",
         "One label for the whole review: neutral, as it balances out",
         "One label for the whole review: positive, as it starts well",
         "A count of the opinion words: one positive, one negative"], 0,
        "Which output tells the team which part to work on?",
        "A single label for the review has to throw one opinion away or blur both into 'neutral'. "
        "Aspect-level sentiment pairs each opinion with what it is about, which is the form a product team "
        "can act on: keep the camera, fix the battery.",
        diagram="""
"Camera is superb but the battery dies by noon"
    |                        |
 camera: positive      battery: negative
""",
        topic="sentiment", level=2),
    out("def mark(text):\n    out, flip = [], False\n    for w in text.split():\n"
        "        if w in {\".\", \",\", \"but\"}:\n            flip = False\n"
        "        out.append(\"NOT_\" + w if flip else w)\n        if w in {\"not\", \"never\"}:\n"
        "            flip = True\n    return out\nprint(mark(\"not good but cheap\"))",
        ["['not', 'NOT_good', 'but', 'cheap']", "['not', 'NOT_good', 'NOT_but', 'NOT_cheap']",
         "['NOT_not', 'NOT_good', 'but', 'cheap']", "['not', 'good', 'but', 'cheap']"], 0,
        "The flag switches on after a negation word and off again at 'but' or punctuation.",
        "After 'not' every word gets the prefix until the clause ends, so 'good' becomes the new token "
        "'NOT_good' while 'cheap', after 'but', stays as it is. A bag-of-words model can now learn a "
        "negative weight for 'NOT_good' and a positive one for 'good'.",
        question="A classic trick for handling negation with bag-of-words features. What does this print?",
        topic="sentiment", level=3),
    mcq("A sentiment model trained on 50,000 film reviews scores 91% on held-out film reviews and 68% on "
        "reviews of kitchen appliances. What is the most likely reason?",
        ["Opinion words differ between the two domains, and some of them change polarity",
         "Appliance reviews are much shorter, so the model has too few words to count",
         "The model memorised its training reviews, as the 91% on film reviews shows",
         "Film reviews are full of sarcasm, while appliance reviews contain none at all"], 0,
        "Think of 'gripping', 'predictable', 'noisy' and 'leaks'.",
        "The film model learned weights for 'gripping' and 'predictable'; appliance reviews speak of "
        "'noisy' and 'leaks', words it has barely seen, and 'unpredictable' flips from praise to "
        "complaint. The 91% on unseen film reviews shows it did not just memorise: it learned one domain. "
        "Labelled examples from the new domain are the fix.",
        diagram="""
trained on: film reviews

tested on                  accuracy
film reviews (held out)      91%
kitchen appliances           68%
""",
        topic="sentiment", level=3),
    mcq("A sentiment model scores 93% on a random test set of product reviews. On 200 hand-picked reviews "
        "that contain negation or sarcasm it scores 55%. Which reading is right?",
        ["Hard cases are rare in a random sample, so the 93% says little about them; track both test sets",
         "The 200 reviews are too few to mean anything, so the 93% on the random test set is what to trust",
         "The model is overfitting, so training should be stopped earlier in order to raise the 55% figure",
         "Hand-picked reviews are biased by whoever picked them, so the 55% figure should be thrown away"], 0,
        "What share of ordinary reviews contain sarcasm?",
        "A random sample is mostly plain reviews, so a model can score well by handling only those. A "
        "targeted set measures one named weakness. Being selected on purpose is its job, not a flaw, and "
        "200 items are plenty to tell 55% from 93%. Report both, and choose by what matters in use.",
        analogy="A driving test held only on empty straight roads says little about how the driver copes with a crowded junction.",
        topic="sentiment", level=4),
    # --------------------------------------------------------- multi-label
    mcq("A film can be tagged with any of action, comedy, romance and thriller, and many films get two or "
        "three of these tags. What kind of task is this?",
        ["Multi-label: each film may get several labels at once",
         "Multi-class: each film gets exactly one of the labels",
         "Binary: each film gets a single yes/no answer in total",
         "Regression: each film gets a score between 1 and 4"], 0,
        "How many tags can one film have?",
        "When an item can carry any number of labels, including none, the task is multi-label. Multi-class "
        "also has several labels to choose from, but exactly one applies to each item.",
        analogy="Multi-class is a radio button (pick one). Multi-label is a row of checkboxes (tick all that "
                "apply).",
        topic="multi-label", level=1),
    out("probs = {\"sports\": 0.9, \"business\": 0.7, \"politics\": 0.2}\n"
        "tags = sorted(t for t, p in probs.items() if p >= 0.5)\nprint(tags, round(sum(probs.values()), 1))",
        ["['business', 'sports'] 1.8", "['sports'] 1.8", "['business', 'sports'] 1.0",
         "['business', 'politics', 'sports'] 1.8"], 0,
        "Each tag is judged by itself against 0.5.",
        "Two tags pass the bar, so the article gets both: an article on the business of cricket can be "
        "sports and business. The three probabilities add up to 1.8, which is fine here: each one answers "
        "its own yes/no question.",
        question="One article's tag probabilities from a multi-label model. What does this print?",
        topic="multi-label", level=1),
    mcq("A shopping site files products in a tree: Electronics > Mobiles > Covers. What makes such labels "
        "'hierarchical'?",
        ["Each label sits inside a broader parent label",
         "Each product gets every label at the same time",
         "Each label is a number that can be sorted",
         "Each product gets exactly two of the labels"], 0,
        "Look at what the > signs say.",
        "In a hierarchy the labels form a tree: 'Covers' is a kind of 'Mobiles' product, which is a kind of "
        "'Electronics'. A classifier can use this, for instance by choosing the broad category first and "
        "the narrow one after it.",
        diagram="""
            Electronics
            /         \\
        Mobiles      Laptops
        /     \\
    Covers   Chargers
""",
        topic="multi-label", level=1),
    out("import numpy as np\nz = np.array([2.0, 2.0, -2.0])     # scores: sports, business, politics\n"
        "softmax = np.exp(z) / np.exp(z).sum()\nsigmoid = 1 / (1 + np.exp(-z))\n"
        "print(softmax.round(2).tolist())\nprint(sigmoid.round(2).tolist())",
        ["[0.5, 0.5, 0.01]\n[0.88, 0.88, 0.12]", "[0.88, 0.88, 0.12]\n[0.5, 0.5, 0.01]",
         "[0.5, 0.5, 0.0]\n[1.0, 1.0, 0.0]", "[0.5, 0.5, 0.01]\n[0.5, 0.5, 0.01]"], 0,
        "Softmax shares a total of 1 among the labels. A sigmoid looks at one score alone.",
        "Softmax must split 1 between the labels, so two equally strong tags get just under half each "
        "(0.4955, shown as 0.5), and neither reaches a 0.5 bar. A sigmoid per tag turns the same "
        "scores into 0.88 and 0.88, so both tags are clearly on.",
        question="An article fits two tags equally well. The same scores go through a softmax and through "
                 "one sigmoid per tag. What does this print?",
        analogy="Softmax is one cake that the tags must share. Sigmoids are separate light switches, one per tag.",
        topic="multi-label", level=2),
    fill("A multi-label model has 4 tags, and each tag can be on or off independently. Counting the case "
         "with no tag at all, the number of different tag sets it can output is ____.", "16",
         "Two choices for the first tag, two for the second, and so on.",
         "Each tag is an independent yes/no, so there are 2 x 2 x 2 x 2 = 16 possible sets. A multi-class "
         "model over the same 4 labels has only 4 possible answers.",
         topic="multi-label", level=2),
    tf("In a multi-label classifier with one sigmoid per tag, the tag probabilities of an article must add "
       "up to 1.", False,
       "Could an article be 'sports' with 0.9 and 'business' with 0.8?",
       "Each sigmoid answers a separate yes/no question, so the outputs are not tied together: they can "
       "add up to 2.3 or to 0.1. Adding up to 1 is a property of softmax, which is for tasks with exactly "
       "one label.",
       topic="multi-label", level=2),
    out("import numpy as np\nlabels = [\"billing\", \"delivery\", \"fraud\"]\n"
        "cut = np.array([0.5, 0.5, 0.2])        # lower bar for the rare tag\n"
        "P = np.array([[0.8, 0.1, 0.3],\n              [0.4, 0.6, 0.1]])\n"
        "for row in P:\n    print([l for l, on in zip(labels, row >= cut) if on])",
        ["['billing', 'fraud']\n['delivery']", "['billing']\n['delivery']",
         "['billing', 'fraud']\n['delivery', 'fraud']", "['billing']\n[]"], 0,
        "Compare each probability with the cut-off in the same position.",
        "Ticket 1: billing 0.8 passes 0.5 and fraud 0.3 passes its own bar of 0.2. Ticket 2: only delivery "
        "0.6 passes; fraud 0.1 is below 0.2. With one shared bar of 0.5 the fraud tag on ticket 1 would be "
        "lost. A rare tag that is costly to miss gets a lower bar, chosen on validation data.",
        question="A multi-label ticket tagger with its own threshold for each tag. What does this print?",
        topic="multi-label", level=3),
    out("import numpy as np\nY = np.array([[1, 1, 0], [0, 1, 1], [1, 0, 0], [0, 0, 1]])   # true tags\n"
        "P = np.array([[1, 1, 0], [0, 1, 0], [1, 0, 1], [0, 0, 1]])   # predicted\n"
        "exact = (Y == P).all(axis=1).mean()\nper_tag = (Y == P).mean()\n"
        "print(float(exact), round(float(per_tag), 2))",
        ["0.5 0.83", "0.83 0.5", "0.5 0.5", "0.75 0.83"], 0,
        "The first number needs a whole row to match. The second counts single cells.",
        "Rows 1 and 4 match completely, so exact match is 2 / 4 = 0.5. Of the 12 single tag decisions, 10 "
        "are right: 0.83. Exact match gives no credit for a nearly right answer, so it looks harsh as the "
        "number of tags grows; per-tag scores show how close the model really is.",
        question="Four texts, three tags each. What does this print for exact-match accuracy and for the "
                 "share of single tag decisions that are right?",
        topic="multi-label", level=3),
    mcq("A product classifier first predicts the top level (Electronics, Fashion, Home), and then a separate "
        "model picks the sub-category inside it. Compared with one flat classifier over all 600 leaf "
        "categories, what is the main weakness of this top-down design?",
        ["A mistake at the top level cannot be corrected by the models further down",
         "The models further down each need all 600 leaf categories as their outputs",
         "The top-level model has to be trained on far fewer products than a flat one",
         "A product can no longer be placed in a leaf category, only at the top level"], 0,
        "What happens to a phone cover that the first model sends to Fashion?",
        "Errors pile up along the path: once the first model says Fashion, the Fashion model can only "
        "choose among fashion leaves. In return, each model has a small, easier choice and all the data of "
        "its branch. A flat model avoids the pile-up but must tell 600 classes apart, many with few "
        "examples.",
        diagram="""
product title
     |
[ top-level model ] -> Electronics | Fashion | Home
     |
[ model of that branch ] -> leaf category
""",
        topic="multi-label", level=3),
    mcq("A multi-label model has one independent sigmoid per node of a category tree. For one product it "
        "outputs Mobiles = 0.85 and the parent Electronics = 0.30, so with a 0.5 threshold the product is "
        "tagged Mobiles but not Electronics. What does this show, and what is a reasonable fix?",
        ["Independent outputs ignore the tree; add a rule or a loss term that makes a child imply its parent",
         "The sigmoid for Electronics is saturated; switch all the outputs to one softmax over the whole tree",
         "A threshold of 0.5 is too high for parent labels; use 0.4 for every label at every level of the tree",
         "The model is overfitting the leaf labels; remove the parent labels from the training data entirely"], 0,
        "Can something be a mobile and not be electronics?",
        "Each sigmoid is trained as its own yes/no question, so nothing stops the set of answers from "
        "being impossible. Common repairs: switch a parent on whenever a child is on, cap a child's "
        "probability by its parent's, or penalise such violations in training. One softmax over all nodes "
        "would forbid a product from having a parent and a child together.",
        diagram="""
Electronics   0.30
    |
 Mobiles      0.85
""",
        topic="multi-label", level=4),
    # ------------------------------------------------------------ encoders
    mcq("What does it mean that an encoder such as BERT is 'pretrained'?",
        ["It has already learned general language patterns from a very large amount of unlabelled text",
         "It has already been trained on the labelled examples of the task that you want to solve",
         "It comes with a fixed list of grammar rules that were written down by language experts",
         "It has been compressed so that it can run on a phone without any network connection"], 0,
        "Pre- means before: before your task came along.",
        "Pretraining teaches a model the language itself, by making it predict hidden words in huge "
        "amounts of ordinary text. No task labels are involved. You then start from that knowledge and "
        "need far fewer labelled examples of your own.",
        analogy="Hiring a graduate who already reads and writes fluently: you only teach the job, not the "
                "language.",
        topic="encoders", level=1),
    tf("Fine-tuning means continuing to train a pretrained model on your own labelled examples, so that its "
       "weights adjust to your task.", True,
       "The model is not built again from nothing.",
       "Fine-tuning starts from the pretrained weights and nudges them with a small learning rate on the "
       "task's labelled data. A new output layer for your classes is trained along with them.",
       topic="encoders", level=1),
    mcq("BERT-style encoders add a special classification token, [CLS], at the start of every input. How is "
        "it used when the model is fine-tuned as a classifier?",
        ["Its final vector stands for the whole text and feeds a small layer that scores each class",
         "Its final vector is thrown away, and the last word's vector is used to score each class",
         "It marks the text as a classification input, so that the encoder skips its attention layers",
         "It stores the correct label during training, so that the model can look the answer up later"], 0,
        "Through attention, this one position can gather information from every word.",
        "The token's output vector has attended to all the words, so it can serve as a summary of the "
        "text. A linear layer on top of it gives one score per class, and fine-tuning trains the encoder "
        "so that this summary carries what the task needs.",
        diagram="""
[CLS]  mera  refund  kab  aayega
  |      |      |     |      |
  +------ encoder layers ----+
  |
  v
linear layer -> billing 0.91, delivery 0.06, other 0.03
""",
        topic="encoders", level=2),
    out("import numpy as np\nemb = {\"money\": [0.9, 0.1], \"back\": [0.7, 0.3], \"hello\": [0.0, 1.0]}\n"
        "def sentence(text):\n    return np.mean([emb[w] for w in text.split()], axis=0)\n"
        "print(sentence(\"money back\").round(2).tolist())\nprint(sentence(\"hello money\").round(2).tolist())",
        ["[0.8, 0.2]\n[0.45, 0.55]", "[1.6, 0.4]\n[0.9, 1.1]", "[0.8, 0.2]\n[0.9, 0.1]",
         "[0.5, 0.5]\n[0.5, 0.5]"], 0,
        "np.mean with axis=0 averages the word vectors position by position.",
        "'money back': ((0.9 + 0.7) / 2, (0.1 + 0.3) / 2) = [0.8, 0.2]. 'hello money': [0.45, 0.55]. "
        "Averaging word vectors turns a text of any length into one dense vector that a linear classifier "
        "can use. It still ignores word order, which contextual encoders do not.",
        question="The simplest sentence vector is the average of the word vectors. What does this print?",
        topic="encoders", level=2),
    mcq("A ticket classifier on bag-of-words features was trained on tickets that say 'refund'. A new ticket "
        "says 'I want my money back'. Why does a classifier built on pretrained sentence vectors have a "
        "better chance with it?",
        ["Texts with a similar meaning get nearby vectors, even when they share no words",
         "Pretrained vectors contain a separate column for every phrase in the language",
         "Pretrained models rewrite the customer's wording to 'refund' before classifying",
         "Sentence vectors are longer than count vectors, so they can hold more words"], 0,
        "Which columns of a count matrix do the two tickets share?",
        "In a count matrix 'refund' and 'money back' are unrelated columns, so the weight learned for one "
        "says nothing about the other. A pretrained encoder has seen both wordings in similar contexts "
        "and places them close together, so what the classifier learned from one carries over.",
        topic="encoders", level=2),
    fill("A fine-tuned encoder gives each text a vector of 768 numbers. The classification layer on top is a "
         "single linear layer for 4 classes: one weight per input number for each class, plus one bias per "
         "class. That layer has ____ parameters (digits only, no comma).", "3076",
         "Weights first, then add the biases.",
         "768 x 4 = 3,072 weights plus 4 biases = 3,076. The new layer is tiny next to the encoder (BERT-base "
         "has about 110 million parameters); nearly all the knowledge sits in the pretrained part.",
         topic="encoders", level=3),
    out("msgs_per_day = 20_000_000\nms_per_msg = {\"tfidf+lr\": 0.2, \"encoder\": 15}\n"
        "for name, ms in ms_per_msg.items():\n    hours = msgs_per_day * ms / 1000 / 3600\n"
        "    print(name, round(hours, 1))",
        ["tfidf+lr 1.1\nencoder 83.3", "tfidf+lr 4.0\nencoder 300.0", "tfidf+lr 1.1\nencoder 15.0",
         "tfidf+lr 66.7\nencoder 5000.0"], 0,
        "Milliseconds to seconds, then seconds to hours.",
        "20 million x 0.2 ms = 4,000 s, about 1.1 hours of CPU a day. At 15 ms it is 300,000 s, about 83 "
        "hours, so several machines running all day. A few points of accuracy may or may not be worth 75 "
        "times the compute; the sum has to be done before choosing.",
        question="A team measured the CPU time per SMS of its two models, in milliseconds. How many CPU-hours a "
                 "day does each need for 20 million SMS? What does this print?",
        topic="encoders", level=3),
    mcq("A team fine-tunes an encoder on the same 400 labelled complaints three times, changing only the "
        "random seed. On the same 1,000 test complaints the runs get 71%, 88% and 84%. What should they "
        "conclude?",
        ["The result depends heavily on the seed here; report the spread over seeds, not the best run",
         "The 88% run found the right weights; the other two runs can safely be thrown away",
         "The test set must contain errors, since one model cannot give three different scores",
         "The seed should be picked on this test set, and its 88% quoted as the expected accuracy"], 0,
        "Nothing changed between the runs except chance.",
        "The seed sets the new layer's starting weights and the order of the examples. With a few hundred "
        "examples those accidents can move the result by many points. Quoting the best run reports luck. "
        "Run several seeds, give the mean and the range, and compare that with a simple baseline.",
        topic="encoders", level=4),
    mcq("A lender must sort loan-complaint emails into 5 types and has 300 labelled examples. Each decision "
        "must be explained to an auditor word by word, and it has to run on a CPU within 5 ms. A colleague "
        "wants to fine-tune a large encoder. What is the strongest argument for starting with TF-IDF and "
        "logistic regression?",
        ["It meets the speed and explanation needs, and on 300 examples the encoder's edge is uncertain",
         "It is certain to be more accurate, since encoders cannot learn from under 1,000 examples",
         "It needs no labelled data at all, so the 300 labelled emails can all be kept for testing",
         "It understands word order and context better than an encoder does on short formal emails"], 0,
        "List the constraints, then see which model meets them without extra work.",
        "The linear model fits easily within 5 ms on a CPU for an email, and its decision is a sum of word weights "
        "that can be shown to an auditor. A fine-tuned encoder may well be more accurate, but with 300 "
        "examples that is not assured, and the other two requirements are much harder for it. Start simple and switch "
        "only if a measured gain justifies the cost.",
        topic="encoders", level=4),
    # --------------------------------------------------------- data-labels
    mcq("Three people are hired to label 10,000 support tickets. Why are they first given written annotation "
        "guidelines with examples?",
        ["So that different people give the same label to the same ticket",
         "So that the labelling can be finished without reading every ticket",
         "So that the classifier can read the guidelines during its training",
         "So that each person is free to apply their own idea of each label"], 0,
        "What goes wrong if each person decides alone what 'complaint' means?",
        "Guidelines define every label and settle the borderline cases with examples ('is a refund request "
        "a complaint?'). Without them each annotator draws the line in a different place, and the model is "
        "trained on labels that contradict each other.",
        analogy="Like the rule book for cricket umpires: without one, the same ball is a wide for one "
                "umpire and fair for another.",
        topic="data-labels", level=1),
    out("a = [\"spam\", \"ham\", \"ham\", \"spam\", \"ham\"]\nb = [\"spam\", \"ham\", \"spam\", \"spam\", \"ham\"]\n"
        "same = sum(x == y for x, y in zip(a, b))\nprint(same, same / len(a))",
        ["4 0.8", "4 0.4", "1 0.2", "5 1.0"], 0,
        "Compare the two lists position by position.",
        "The two annotators differ only on the third SMS, so they agree on 4 of 5: 0.8. This raw agreement "
        "is the simplest check on how clear a labelling task is.",
        question="Two annotators labelled the same five SMS. What does this print?",
        topic="data-labels", level=1),
    tf("Two careful annotators who follow the same vague guideline can still give different labels to the "
       "same text.", True,
       "Is 'Where is my refund?' a query or a complaint?",
       "Care does not help when the rule itself leaves room. If the guideline does not say how to label a "
       "polite question about a late refund, both 'query' and 'complaint' are honest answers. "
       "Disagreement is a sign that the guideline needs work.",
       topic="data-labels", level=1),
    out("from collections import Counter\n"
        "votes = [[\"pos\", \"pos\", \"neg\"], [\"neg\", \"neg\", \"neg\"], [\"pos\", \"neu\", \"neg\"]]\n"
        "for v in votes:\n    label, n = Counter(v).most_common(1)[0]\n    print(label if n >= 2 else \"review\")",
        ["pos\nneg\nreview", "pos\nneg\npos", "pos\nneg\nneu", "review\nneg\nreview"], 0,
        "A label is accepted only when at least two of the three people chose it.",
        "Review 1 has two votes for pos and review 2 has three for neg, so both get a label. In review 3 "
        "all three annotators differ, so no label has a majority and the text is sent for a second look. "
        "Texts without a majority are often the unclear ones, and worth reading.",
        question="Three annotators labelled each review and the majority label is kept. What does this "
                 "print?",
        topic="data-labels", level=2),
    fill("Two annotators agree on 80% of the texts. By chance alone they would be expected to agree on 50%. "
         "Cohen's kappa = (observed - chance) / (1 - chance) = ____ (a decimal such as 0.5).", "0.6",
         "Put 0.8 and 0.5 into the formula.",
         "(0.8 - 0.5) / (1 - 0.5) = 0.3 / 0.5 = 0.6. Kappa asks how much of the possible improvement over "
         "chance the annotators achieved. It is lower than the raw 80% because agreement on 50% of the "
         "texts was to be expected from chance alone.",
         topic="data-labels", level=2),
    tf("A Cohen's kappa of 0 between two annotators means that they disagreed on every single text.", False,
       "In kappa = (observed - chance) / (1 - chance), what makes the top line 0?",
       "Kappa is 0 when the observed agreement equals the agreement expected by chance. Two people who "
       "each label 'ham' 90% of the time at random would still agree on most texts and score about 0. "
       "If each of them used both labels equally often and they disagreed on every text, kappa would be -1.",
       topic="data-labels", level=2),
    out("import re\ndef norm(s):\n    return re.sub(r\"\\d+\", \"#\", s.lower())\n"
        "train = [\"Your OTP is 4821\", \"Win Rs 5000 now\", \"Meeting at 5\"]\n"
        "test = [\"your otp is 9930\", \"Lunch at 1?\", \"WIN Rs 9000 now\"]\n"
        "seen = {norm(s) for s in train}\nprint(norm(test[0]))\nprint([norm(s) in seen for s in test])",
        ["your otp is #\n[True, False, True]", "your otp is #\n[False, False, False]",
         "your otp is ####\n[True, False, True]", "your otp is #\n[True, True, True]"], 0,
        "\\d+ matches a whole run of digits, and the whole run becomes one '#'.",
        "After lower-casing and replacing each number with '#', the OTP message and the prize message in "
        "the test set are identical to training messages. As exact strings none of them match. Template "
        "messages like these leak between train and test, so the test score partly measures memory. Remove "
        "or group such near-copies before splitting.",
        question="Test SMS are compared with the training SMS after lower-casing and replacing every "
                 "number with '#'. What does this print?",
        topic="data-labels", level=3),
    mcq("Two annotators label 500 tickets as 'complaint' or 'query' and reach a Cohen's kappa of 0.3, which "
        "is low. What is the best next step before the remaining 20,000 tickets are labelled?",
        ["Review the tickets they disagree on and sharpen the guidelines",
         "Train the model anyway, since it will average out the noise",
         "Keep only the labels of whichever annotator worked faster",
         "Hire a third annotator and carry on with the same guidelines"], 0,
        "Why do two people who read the same ticket choose differently?",
        "Low agreement on a pilot batch means the label definitions are unclear. Looking at the "
        "disagreements shows which cases the guideline fails to settle; fix those, re-test on a new batch, "
        "and only then label at scale. More annotators working from the same unclear rule add more "
        "contradictory labels.",
        topic="data-labels", level=3),
    mcq("Annotators A and B each label the same 1,000 test comments as 'toxic' or 'not toxic' and agree on "
        "82% of them. A model trained only on A's labels of other comments matches A on 93% of the test "
        "comments and B on 78%. How should the 93% be read?",
        ["The model has learned A's way of labelling; it is not proof of judging toxicity better than people",
         "The model now understands toxicity better than people do, since 93% is well above their 82%",
         "The evaluation has a bug, since a model can never score above the agreement between two annotators",
         "The labels from B must be the faulty ones, so they should be dropped and the 93% reported alone"], 0,
        "Whose labels was the model trained on, and how does it do against the other person's?",
        "A and B differ on 18% of the comments, so part of every label is the annotator's own judgement. A "
        "model trained on A's labels can pick up A's habits and match A more often than B does: no bug is "
        "needed. The 78% against B shows that the extra points do not carry over to another person. Report "
        "both, or score against labels that several people have settled together.",
        diagram="""
pair compared        same label
A and B                 82%
model and A             93%
model and B             78%
""",
        topic="data-labels", level=4),
    mcq("To get 200,000 sentiment labels for free, a team labels every product review by its star rating: 4 "
        "or 5 stars positive, 1 or 2 negative, 3 stars dropped. What is the main caveat?",
        ["The labels are noisy and leave out mixed reviews, so a hand-labelled test set is still needed",
         "Star ratings cannot serve as labels, since a model may only be trained on human annotations",
         "The dataset is too large, so the classifier will overfit unless most of it is thrown away",
         "Dropping the 3-star reviews leaks test information, since those reviews contain the answers"], 0,
        "Does a 5-star review always contain praise for the product?",
        "Ratings are a cheap stand-in for labels, and often good enough to train on. They are also wrong "
        "in known ways: '5 stars, fast delivery' says nothing about the product, some users mix up the "
        "scale, and the dropped middle is where mixed opinions live. A model trained this way has to be "
        "checked on labels made by people, including mixed and neutral reviews.",
        topic="data-labels", level=4),
    # ---------------------------------------------------------- deployment
    tf("A spam filter that was accurate last year can become less accurate this year even though nobody "
       "changed its code or its weights.", True,
       "The model stands still. Does the text it reads stand still?",
       "Scammers change their wording, new products and slang appear, and the mix of messages shifts. The "
       "model still knows only the words and patterns of its training data, so its accuracy tends to drift down "
       "until it is retrained on recent text.",
       analogy="A street map printed five years ago is unchanged, but the city is not: new roads make it "
               "less useful every year.",
       topic="deployment", level=1),
    fill("At a threshold of 0.9 a spam filter blocks 200 SMS in a day, and 190 of them really are spam. Each "
         "genuine SMS that is blocked costs the company Rs 50 in support calls. The day's cost of wrongly "
         "blocked SMS is Rs ____.", "500",
         "How many of the blocked SMS were not spam?",
         "200 - 190 = 10 genuine SMS were blocked, and 10 x Rs 50 = Rs 500. Putting a price on each kind of "
         "mistake is how a threshold is chosen: move it, count both kinds of error again, and keep the "
         "setting with the lowest total cost.",
         topic="deployment", level=1),
    out("scores = [0.05, 0.45, 0.92, 0.61, 0.15, 0.98, 0.33]\nham = sum(s < 0.3 for s in scores)\n"
        "spam = sum(s > 0.7 for s in scores)\nprint(ham, len(scores) - ham - spam, spam)",
        ["2 3 2", "2 2 3", "3 2 2", "2 5 2"], 0,
        "Sort the seven scores into three bins: below 0.3, above 0.7, and in between.",
        "0.05 and 0.15 are passed, 0.92 and 0.98 are blocked, and 0.45, 0.61 and 0.33 fall in between. Two "
        "thresholds let the model act alone where it is sure and send the doubtful middle to a person, "
        "which trades reviewer time for fewer costly mistakes.",
        question="Spam scores below 0.3 are passed, above 0.7 are blocked, and the rest go to a human "
                 "reviewer. What does this print (passed, reviewed, blocked)?",
        diagram="""
score  0.0 ------- 0.3 ----------- 0.7 ------- 1.0
          pass      |    review     |   block
""",
        analogy="Airport security: most bags pass, a few are clearly stopped, and the doubtful ones are opened by an officer.",
        topic="deployment", level=2),
    mcq("A support classifier trained on English tickets starts receiving 'Mera order abhi tak nahi aaya, "
        "very bad service'. What makes such code-mixed (Hinglish) text hard for a word-count model?",
        ["Hindi words in Roman letters have many spellings and were rarely seen in training",
         "Roman letters cannot be split into words, so the vectoriser returns an error",
         "Hinglish sentences are always longer than the model's maximum input length",
         "English words in a ticket cancel the weights of the Hindi words next to them"], 0,
        "How many ways have you seen 'nahi' typed?",
        "Code-mixed text switches language inside a sentence. Romanised Hindi has no standard spelling "
        "('nahi', 'nahin', 'nai', 'nhi'), so one word is spread over several rare features, and a model "
        "trained on English has no weights for any of them. Character n-grams, sub-word models and "
        "labelled Hinglish examples all help.",
        topic="deployment", level=2),
    out("hi = {\"mera\", \"nahi\", \"aaya\", \"paisa\"}\nen = {\"order\", \"refund\", \"please\", \"my\"}\n"
        "def lang(text):\n    w = text.lower().split()\n"
        "    h, e = sum(x in hi for x in w), sum(x in en for x in w)\n"
        "    return \"mixed\" if h and e else (\"hi\" if h else \"en\")\n"
        "msgs = [\"Mera order nahi aaya\", \"Please refund my order\", \"Paisa nahi aaya\"]\n"
        "print([lang(m) for m in msgs])",
        ["['mixed', 'en', 'hi']", "['hi', 'en', 'hi']", "['mixed', 'en', 'mixed']", "['en', 'en', 'hi']"], 0,
        "A ticket is 'mixed' when it has words from both lists.",
        "The first ticket has three Hindi words and the English 'order': mixed. The second is all English "
        "and the third all Hindi. A router with only 'Hindi' and 'English' queues has no right place for "
        "the first ticket, and in Indian support traffic such tickets are common.",
        question="A tiny language tagger for support tickets, built from two word lists. What does this "
                 "print?",
        topic="deployment", level=2),
    out("vocab = {\"your\", \"otp\", \"is\", \"win\", \"a\", \"prize\", \"now\"}\n"
        "weeks = {\"jan\": \"win a prize now\", \"jun\": \"bhai upi collect request now\"}\n"
        "for week, text in weeks.items():\n    words = text.split()\n"
        "    unknown = [w for w in words if w not in vocab]\n    print(week, len(unknown) / len(words))",
        ["jan 0.0\njun 0.8", "jan 0.0\njun 0.2", "jan 1.0\njun 0.2", "jan 0.0\njun 1.0"], 0,
        "For each message, count the words that are missing from the vocabulary.",
        "In January every word of the scam SMS is known: 0.0. In June four of five words are new ('now' "
        "is the only known one): 0.8. The share of unknown words can be tracked every day without any "
        "labels, and a jump like this warns that the model is reading text it was not trained for.",
        question="The share of words that a spam model's vocabulary does not know, for a typical scam SMS "
                 "from two different months. What does this print?",
        topic="deployment", level=3),
    fill("A ticket classifier is right on 90% of all tickets. 'Fraud report' tickets are 2% of the traffic. "
         "If recall on that class falls from 0.9 to 0.4 and nothing else changes, overall accuracy falls "
         "from 90% to ____% (a whole number).", "89",
         "What share of all tickets has just turned from right to wrong?",
         "The class is 2% of traffic and half of it (0.9 - 0.4 = 0.5) is newly wrong: 0.02 x 0.5 = 0.01, "
         "one percentage point. A dashboard that shows only overall accuracy would hardly move while most "
         "fraud reports are being missed, so each class needs its own line.",
         topic="deployment", level=3),
    mcq("A deployed classifier gets no true labels for its live traffic. Which of these can still be "
        "monitored every day as an early warning?",
        ["The share of each predicted class and the share of unknown words",
         "The precision and the recall of each class on the live traffic",
         "The accuracy of the model on the texts that it was trained on",
         "The number of weights that the model keeps in memory"], 0,
        "Which of these can be computed from the inputs and outputs alone?",
        "Predicted-class shares, confidence scores and the unknown-word rate need no labels, and a sudden "
        "shift in any of them says the input has changed. Precision and recall need true labels, which "
        "come later from a labelled sample. Accuracy on the training set and the model's size do not "
        "change after deployment.",
        diagram="""
predicted share   last week   this week
billing              50%         48%
delivery             40%         22%
fraud report         10%         30%    <- look here
""",
        topic="deployment", level=3),
    mcq("A spam model is retrained on fresh data. The old model used a threshold of 0.8, which had been "
        "chosen to give 99% precision. The team keeps 0.8 for the new model. What can go wrong?",
        ["The new model's scores are distributed differently, so 0.8 may no longer give 99% precision",
         "Nothing, because a threshold belongs to the business rule and does not depend on the model",
         "The new model will refuse to load, because the threshold is stored inside the old weights",
         "The threshold must be reset to 0.5 after any retraining, or the probabilities become invalid"], 0,
        "What was the number 0.8 tied to when it was chosen?",
        "The business rule is '99% precision'; 0.8 was only the score at which the old model delivered "
        "it. A retrained model can be more or less confident on the same messages, so the same cut-off "
        "gives a different precision. Choose the threshold again on recent validation data at every "
        "release.",
        topic="deployment", level=4),
    mcq("To check a live ticket classifier, a team labels a random sample of 500 tickets every week. 'Fraud "
        "report' is 1% of the traffic. Why is this sample weak for watching that class, and what is better?",
        ["It holds about 5 fraud tickets; add extra tickets likely to be fraud and weight them back",
         "It holds about 50 fraud tickets; cut the sample to 100 tickets to save labelling effort",
         "It is biased towards fraud tickets; sample only from the tickets predicted as billing",
         "It holds no fraud tickets at all; a random sample can never contain a rare class"], 0,
        "1% of 500.",
        "Five tickets cannot measure recall: one ticket more or less moves it by 20 points. Sampling extra "
        "from tickets the model scored as possible fraud, or that contain fraud-related words, gives "
        "enough examples of the class. Each stratum is then weighted by its true share so that the overall "
        "figures stay honest.",
        topic="deployment", level=4),
]
