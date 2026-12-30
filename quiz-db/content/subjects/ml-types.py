from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-types"

TOPICS = [
    ("supervised", "Supervised: classification and regression"),
    ("unsupervised", "Unsupervised: clustering, dimensionality reduction, anomaly detection"),
    ("semi-self", "Semi-supervised and self-supervised"),
    ("rl", "Reinforcement learning"),
    ("online-batch", "Online vs batch learning"),
    ("transfer", "Transfer learning and fine-tuning"),
    ("gen-disc", "Generative vs discriminative models"),
    ("scenarios", "Picking the learning type for a scenario"),
]

LESSONS = {
    "supervised": lesson(
        "Most everyday ML is supervised. Once you can tell whether a task predicts a category or a "
        "number, you know which models and metrics apply.",
        ["Supervised learning trains on examples that each come with the correct answer, called the label.",
         "Classification predicts a category from a fixed set (spam or not spam); regression predicts a "
         "number on a scale (a flat's rent in rupees).",
         "Binary means two classes, multiclass means exactly one of three or more, and multilabel means "
         "several labels can be on at once, like the genre tags on a film.",
         "A multilabel target is a table of 0s and 1s with one row per example and one column per tag; a "
         "simple way to model it is one yes/no classifier per tag.",
         "scikit-learn guesses the task from the label values with `type_of_target`. A classifier given "
         "decimal targets such as 2.7 raises `ValueError`; numbers need a regressor."],
        example="""
from sklearn.utils.multiclass import type_of_target as t
print(t(["spam", "ham", "spam"]))  # binary
print(t([0, 2, 1, 2]))             # multiclass
print(t([41.5, 18.2, 7.9]))        # continuous
print(t([[1, 0, 1], [0, 1, 1]]))   # multilabel-indicator
""",
        trap="Multiclass and multilabel are different. Multiclass gives each example exactly one class; "
             "multilabel can switch on none, one or many. Using a one-class-only model for tags forces a "
             "single tag per item."),
    "unsupervised": lesson(
        "Most data has no labels. Unsupervised methods still find groups, compress features and flag odd "
        "points, and you need to know how far to trust what they return.",
        ["Unsupervised learning gets data with no correct answers and looks for structure on its own.",
         "Clustering groups similar rows (KMeans), dimensionality reduction squeezes many features into a "
         "few (PCA), and anomaly detection flags rare points that do not fit the rest.",
         "PCA keeps every row and reduces only the columns: 100 rows with 10 features and "
         "`n_components=2` come out with shape `(100, 2)`.",
         "Cluster numbers are arbitrary names: the group called 0 in one run can be called 1 in the next, "
         "so compare which rows are grouped together, not the IDs.",
         "scikit-learn outlier detectors such as `IsolationForest` predict 1 for normal points and -1 for "
         "outliers, and they need no labelled anomalies."],
        example="""
import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
X = np.array([[1.0, 1], [1, 2], [2, 1],
              [9, 9], [9, 8], [8, 9]])
km = KMeans(n_clusters=2, n_init=10, random_state=0)
lab = km.fit_predict(X)
print(lab[0] == lab[1], lab[0] == lab[3])  # True False
Z = PCA(n_components=1).fit_transform(X)
print(X.shape, Z.shape)                    # (6, 2) (6, 1)
""",
        trap="KMeans always returns exactly as many clusters as you ask for, even on pure noise. Getting "
             "5 clusters does not show the data has 5 groups. Its error (inertia) keeps falling as k "
             "grows, so the lowest inertia cannot choose k either."),
    "semi-self": lesson(
        "Labels are costly, raw data is cheap. These two ideas let a model learn from unlabelled data, "
        "and one of them is how every large language model is pre-trained.",
        ["Semi-supervised learning trains one model on a few labelled examples together with a much "
         "larger set of unlabelled ones, spreading the labels to nearby unlabelled points.",
         "In scikit-learn's semi-supervised models, an unlabelled row is marked with the label -1.",
         "Self-supervised learning makes its labels from the data itself: part of the input is hidden and "
         "the model predicts it, so no person labels anything.",
         "Next-token prediction (GPT style) pairs each word with the word that follows it; masked "
         "prediction (BERT style) hides a word in the middle and predicts it from both sides.",
         "Contrastive learning is also self-supervised: it pulls two views of the same item close together "
         "and pushes different items apart."],
        example="""
words = "chai is served hot".split()
pairs = list(zip(words[:-1], words[1:]))  # next-word pairs
print(pairs[0])     # ('chai', 'is')
print(len(pairs))   # 3: four words give three pairs
masked = words[:2] + ["[MASK]"] + words[3:]
print(" ".join(masked), "->", words[2])
# chai is [MASK] hot -> served
""",
        trap="Self-supervised is not learning with no signal. It builds supervised-style targets out of "
             "raw data. LLM pre-training works this way: the text itself supplies the answers, not "
             "people labelling it."),
    "rl": lesson(
        "Some problems have no answer key, only a score after you act: games, robots, recommendations. "
        "Reinforcement learning is learning by trial and error from that score.",
        ["An agent takes an action in an environment (a game, a room, a market), and the environment "
         "replies with a new state, meaning the current situation, and a reward.",
         "The reward is a number saying how good the last action was; nobody tells the agent which action "
         "was the correct one.",
         "The policy is the agent's strategy, a rule that maps each state to an action. Learning means "
         "improving the policy so it collects more total reward over an episode (one full run).",
         "Exploration is trying actions you are unsure about to learn more; exploitation is using the best "
         "action known so far. Epsilon-greedy picks a random action with a small probability epsilon.",
         "Later rewards are usually discounted: a reward that arrives t steps ahead is multiplied by "
         "`gamma ** t`, with gamma between 0 and 1."],
        example="""
import numpy as np
rng = np.random.default_rng(0)
value = [1.0, 0.0]   # guesses so far; action 1 untried
eps = 0.2            # explore 20% of the time
picks = [int(rng.integers(2)) if rng.random() < eps
         else int(np.argmax(value)) for _ in range(1000)]
print(picks.count(0), picks.count(1))   # 900 100
# with eps = 0, action 1 would never be tried at all
""",
        trap="Always taking the action that looks best so far can lock the agent onto a mediocre choice. "
             "If it never tries the others, it never finds out that one of them pays more."),
    "online-batch": lesson(
        "How often should a model learn? Retrain on everything now and then, or update with each new "
        "piece of data? The choice decides how fast the model follows a changing world.",
        ["Batch learning trains on the full dataset in one job, then serves that fixed model until the "
         "next retraining job.",
         "Online learning updates the same model a little every time new data arrives, without starting "
         "again.",
         "In scikit-learn, `fit` trains from scratch while `partial_fit` updates the existing model with "
         "one more chunk. Only some models have it: `SGDClassifier` does, `LinearRegression` does not.",
         "The first `partial_fit` call on a classifier must list all classes with `classes=[...]`, because "
         "later chunks may contain classes the first chunk did not.",
         "Online learning suits streams whose pattern shifts quickly, like ad clicks or fraud. The cost: a "
         "model fed only new data can forget older patterns."],
        example="""
import numpy as np
from sklearn.linear_model import SGDClassifier
rng = np.random.default_rng(0)
clf = SGDClassifier(random_state=0)
for hour in range(5):            # data arrives in chunks
    X = rng.normal(size=(100, 2))
    y = (X[:, 1] > 0).astype(int)
    clf.partial_fit(X, y, classes=[0, 1])
Xt = rng.normal(size=(200, 2))
print(clf.score(Xt, (Xt[:, 1] > 0).astype(int)))  # 0.98
""",
        trap="'Online' does not mean the model sits behind a web API. It describes how the model learns: "
             "bit by bit as data arrives. A model retrained once a week and served on a website is "
             "still batch learning."),
    "transfer": lesson(
        "You rarely have enough data to train a big model from zero. Transfer learning lets a few "
        "hundred examples go a long way by reusing what another model already learned.",
        ["Transfer learning starts from a pretrained model, one already trained on a large general task, "
         "and adapts it to your smaller task. The adapting step is called fine-tuning.",
         "It works because the pretrained model already knows general patterns, such as edges and shapes "
         "in images or grammar in text. Your data only has to teach your specific classes.",
         "The usual first step is to freeze the backbone (the pretrained layers), so its weights stop "
         "changing, and train only a new final layer, the head, for your classes.",
         "In PyTorch you freeze a layer by setting `requires_grad = False` on its parameters.",
         "The more data you have, the more layers you can unfreeze, with a small learning rate so the "
         "pretrained features are not wiped out."],
        example="""
import torch.nn as nn
backbone = nn.Linear(8, 4)   # stands in for a big model
head = nn.Linear(4, 2)       # new layer for 2 classes
for p in backbone.parameters():
    p.requires_grad = False  # freeze
model = nn.Sequential(backbone, head)
n = sum(p.numel() for p in model.parameters()
        if p.requires_grad)
print(n)   # 10: the head's 4*2 weights + 2 biases
""",
        trap="Fine-tuning does not always help. Updating every layer on a few hundred examples with a "
             "high learning rate overfits and erases what the model knew. A very different source "
             "domain can also make results worse (negative transfer)."),
    "gen-disc": lesson(
        "Two models can both classify and still learn very different things. Knowing which kind you have "
        "tells you what else it can do and how much data it needs.",
        ["A discriminative model learns only how to tell classes apart: given an input x, which label y? "
         "In symbols it learns p(y | x).",
         "A generative model learns what the data itself looks like, p(x, y) or just p(x), so it can also "
         "produce new examples.",
         "Logistic regression is discriminative. Naive Bayes is generative: it learns how common each "
         "class is, p(y), and what the features look like inside each class, p(x | y).",
         "A generative model classifies with Bayes' rule: it picks the class under which the input is most "
         "likely, weighted by how common that class is.",
         "With very little data a generative classifier often does better; as labelled data grows, a "
         "discriminative one usually wins."],
        example="""
import numpy as np
from sklearn.naive_bayes import GaussianNB
X = np.array([[1.0], [1.4], [0.6], [6.0], [6.4]])
y = np.array([0, 0, 0, 1, 1])
nb = GaussianNB().fit(X, y)
print(nb.class_prior_)     # [0.6 0.4]  p(y)
print(nb.theta_.ravel())   # [1.  6.2]  mean of x per class
print(nb.predict([[2.0]])) # [0]  closer to class 0
""",
        trap="Generative does not mean 'only for making images and text'. Naive Bayes is generative and "
             "is a classic spam classifier. An LLM asked to pick one label from a list is also doing "
             "classification."),
    "scenarios": lesson(
        "Given a real problem, the first design decision is which kind of learning it is. A few plain "
        "questions about the data settle it.",
        ["First ask whether past examples come with the right answer. If they do, it is supervised: a "
         "category as output means classification, a number means regression.",
         "If there are no answers and you want groups, fewer features or the odd ones out, it is "
         "unsupervised.",
         "If the answers are cut out of the data itself, like the next word of a sentence, it is "
         "self-supervised.",
         "If a system acts, gets a score and improves by trial and error, it is reinforcement learning.",
         "Real products chain several types: cluster customers first, then train a supervised model on "
         "recorded outcomes. LLMs go self-supervised pre-training, supervised fine-tuning, then tuning "
         "from human preferences."],
        example="""
labels given, output is a category  -> classification
labels given, output is a number    -> regression
no labels, want groups              -> clustering
no labels, want the odd ones out    -> anomaly detection
labels come from the data itself    -> self-supervised
act, get a score, try again         -> reinforcement
""",
        lang="text",
        trap="A 1 to 5 star rating looks like five classes, but the values are ordered. Plain multiclass "
             "treats a miss by 4 stars the same as a miss by 1. Regression or an ordinal method keeps "
             "the order, so the task can be framed either way."),
    "rlhf": lesson(
        "A pre-trained LLM can continue text, but that is not the same as giving helpful answers. "
        "Preference tuning is the step that moves it towards answers people actually prefer.",
        ["RLHF (reinforcement learning from human feedback) tunes an already trained LLM towards the "
         "answers people prefer. It comes after pre-training and supervised fine-tuning (SFT).",
         "People see two answers to the same prompt and pick the better one. Judging is much faster and "
         "more consistent than writing an ideal answer for every prompt.",
         "A reward model, a second model that gives any answer a score, is trained on these pairs. It can "
         "then score far more answers than people could ever read.",
         "RL then nudges the LLM towards answers the reward model scores highly.",
         "The reward model is trained so that P(chosen beats rejected) = sigmoid(score difference). DPO "
         "uses the same pairs but needs no separate reward model and no RL loop."],
        example="""
prompt:   "Explain UPI in one line"
answer A: short, clear, correct
answer B: long and vague
human picks A

reward model learns: score(A) > score(B)
LLM is tuned towards answers that score high
""",
        lang="text",
        trap="The reward model is only a stand-in for human judgement. Pushed too hard, the LLM finds "
             "odd or flattering answers that score high but are worse (reward hacking). RLHF adds a "
             "KL penalty that keeps it close to the original model."),
    "label-strategy": lesson(
        "Models need labels, and people's time is limited. Two strategies get more out of a small "
        "labelling budget: choose what to label, or let rough rules do the labelling.",
        ["Labelling by hand is often the slowest and most expensive part of building a supervised model, "
         "especially when it needs experts such as doctors.",
         "Active learning spends a label budget carefully: train on a small labelled set, then ask people "
         "to label the examples the model is least sure about, and repeat.",
         "Uncertainty sampling is the simplest rule: for a yes/no model, pick the examples whose predicted "
         "probability is closest to 0.5. A confident 0.98 or 0.03 teaches the model little.",
         "Weak supervision writes several rough rules (labelling functions) that each vote for a label or "
         "abstain, then combines the votes into training labels.",
         "Rules cover different cases and make different mistakes, so combining them gives more coverage "
         "and less noise than any single rule."],
        example="""
import numpy as np
p_fraud = np.array([0.97, 0.08, 0.55, 0.30])
unsure = np.abs(p_fraud - 0.5)   # distance from 0.5
order = np.argsort(unsure)
print(order.tolist())            # [2, 3, 1, 0]
# send transaction 2 to a person first: 0.55 is a coin toss
""",
        trap="Examples picked by active learning are the hard, unusual ones. Accuracy measured on them "
             "says little about real traffic. Keep a separate, randomly sampled labelled set for "
             "testing."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ L1
    mcq("'Supervised' learning gets its name because:",
        ["Each training example comes with its correct answer",
         "A person watches the training and stops it in time",
         "A second model checks each prediction as it is made",
         "Each good prediction earns the model a small reward"], 0,
        "Think of what a teacher adds to a pupil's exercise.",
        "Supervised data has labels: the right answer for each example, like a teacher marking work. The model learns to map inputs to those answers. Learning from rewards is reinforcement learning.",
        analogy="Like learning with an answer key: every practice question comes with the correct answer to check against.",
        topic="supervised", level=1),
    mcq("Which of these is a CLASSIFICATION task?",
        ["Deciding if an X-ray shows pneumonia",
         "Predicting a flat's rent in rupees",
         "Estimating a delivery time in minutes",
         "Forecasting next month's revenue"], 0,
        "Classification picks from a fixed set of categories.",
        "'Shows pneumonia: yes or no' is a category. Rent, minutes and revenue are numbers, so those are regression.",
        topic="supervised", level=1),
    tf("Predicting a customer's age in years from their purchases is a regression task.", True,
       "Is the output a category or a number?",
       "Age is a number on a continuous scale, so it's regression.",
       topic="supervised", level=1),
    mcq("Sorting emails into 'Primary', 'Social' or 'Promotions' (exactly one each) is:",
        ["Multiclass classification", "Binary classification", "Regression", "Clustering"], 0,
        "How many possible categories, and how many per email?",
        "More than two classes, exactly one per example = multiclass.",
        topic="supervised", level=1),
    mcq("In unsupervised learning, the training data has:",
        ["No labels at all",
         "One label per row",
         "A few labelled rows",
         "Rewards per action"], 0,
        "'Un'-supervised: which part of supervised data is missing?",
        "There are no correct answers given. The model looks for structure by itself: groups, patterns or compressed representations. Labels for a few rows would be semi-supervised learning.",
        analogy="Like sorting a box of mixed LEGO with no instructions: you group pieces by what they look like.",
        topic="unsupervised", level=1),
    mcq("A bank wants to flag card transactions that look very unusual compared with normal ones, without having labelled fraud examples. This is:",
        ["Anomaly detection",
         "Regression",
         "Reinforcement learning",
         "Multiclass classification"], 0,
        "What would the model have to learn from the normal transactions?",
        "Anomaly detection learns what 'normal' looks like and flags points that don't fit. It is usually unsupervised: it doesn't need labelled anomalies.",
        topic="unsupervised", level=1),
    mcq("In reinforcement learning, what is the 'reward'?",
        ["A number that says how good the last action was",
         "The correct action for each state, given as a label",
         "The share of actions that turned out to be correct",
         "The rule that says which action to take in each state"], 0,
        "Think of points in a video game.",
        "The reward is a score the environment gives the agent after an action. The agent learns actions that collect more reward over time. It says how good the action was, not which action was right; the rule for choosing actions is the policy.",
        diagram="""
        action
 Agent ---------> Environment
   ^                  |
   +-- state, reward -+
""",
        topic="rl", level=1),
    mcq("In reinforcement learning, the 'policy' is:",
        ["The agent's rule for choosing an action in each state",
         "The score the environment gives after each action",
         "The list of all the states the agent can be in",
         "The record of all the actions the agent has taken"], 0,
        "It's what the agent is trying to improve.",
        "A policy maps state -> action. RL is about learning a good policy.",
        analogy="Like a request router: given the current state, decide what to do next.",
        topic="rl", level=1),
    mcq("A model that is updated a little bit every time a new data point arrives is doing:",
        ["Online learning", "Batch learning", "Transfer learning", "Unsupervised learning"], 0,
        "How much data does each update use?",
        "Online (incremental) learning updates as data streams in. Batch learning retrains on the whole dataset at once.",
        topic="online-batch", level=1),
    tf("'Online learning' means the model is served behind a web API.", False,
       "It's about how the model learns, not where it runs.",
       "Online learning = updating the model incrementally as new data arrives. A batch-trained model served via an API is still batch learning.",
       topic="online-batch", level=1),
    mcq("Transfer learning means:",
        ["Adapting a model trained on one task to a new task",
         "Copying training data from one server to another",
         "Converting a trained model to another framework",
         "Training two models on two tasks and averaging them"], 0,
        "Think of a guitarist picking up the ukulele.",
        "A model pretrained on a big task already knows general patterns (edges, words). You adapt it with a little data instead of training from zero.",
        analogy="Like forking a mature open-source library instead of writing one from scratch.",
        diagram="""
[pretrained backbone] --> [new head] --> your classes
  (big generic data)      (your small data)
""",
        topic="transfer", level=1),
    mcq("Which model can CREATE new examples, like brand-new images of faces?",
        ["A generative model",
         "A linear regression",
         "A decision tree",
         "A logistic regression"], 0,
        "Which one must know what a whole face looks like, not just how two groups differ?",
        "Generative models learn what the data looks like, so they can sample new data. Discriminative models only separate classes.",
        topic="gen-disc", level=1),
    mcq("A music app learns your taste from songs you skipped or replayed and has no explicit ratings. Each song is labelled 'liked' if replayed. Predicting 'will they like this new song?' is:",
        ["Binary classification",
         "Regression",
         "Clustering",
         "Dimensionality reduction"], 0,
        "What is recorded for each past song, and how many values can it take?",
        "Replays give a label (liked or not) for each past song, so it's supervised, with two classes: binary classification.",
        topic="scenarios", level=1),
    mcq("A robot vacuum learns which routes clean the room fastest by trying routes and getting a score for each run. This is:",
        ["Reinforcement learning", "Supervised learning", "Clustering", "Transfer learning"], 0,
        "Does anyone tell the vacuum the correct route?",
        "The robot acts, gets feedback (time, coverage), and improves its route-picking policy: RL.",
        topic="scenarios", level=1),
    tf("Grouping news articles by topic without knowing the topics in advance is unsupervised learning.", True,
       "Are topic labels given?",
       "No labels are given; the model groups similar articles (clustering or topic modelling).",
       topic="scenarios", level=1),
    tf("Self-supervised learning needs humans to label every example.", False,
       "Where do the labels come from in 'self'-supervised?",
       "The labels are created automatically from the data itself, e.g. hide a word and predict it.",
       topic="semi-self", level=1),
    fill("Classification with exactly two possible classes (like spam / not spam) is called ____ classification.",
         "binary",
         "Two = bi-.",
         "Binary = two classes. More than two (one per example) is multiclass.",
         topic="supervised", level=1),

    # ------------------------------------------------------------------ L2
    out("""from sklearn.utils.multiclass import type_of_target
print(type_of_target([0, 1, 1, 0]))
print(type_of_target([0, 1, 2, 1]))
print(type_of_target([1.5, 2.25, 3.0]))""",
        ["binary\nmulticlass\ncontinuous", "binary\nbinary\ncontinuous", "multiclass\nmulticlass\nmulticlass", "binary\nmulticlass\nmulticlass"], 0,
        "sklearn looks at the label values to guess the task.",
        "Two distinct values = binary, more distinct integers = multiclass, non-integer floats = continuous (regression).",
        topic="supervised", level=2),
    out("""from sklearn.utils.multiclass import type_of_target
print(type_of_target([[1, 0, 1], [0, 1, 1], [1, 0, 0]]))""",
        ["multilabel-indicator", "multiclass", "binary", "multiclass-multioutput"], 0,
        "Each row can have several 1s.",
        "A 0/1 matrix where each row can have more than one 1 is a multilabel target ('multilabel-indicator').",
        topic="supervised", level=2),
    mcq("A movie can be tagged 'action', 'comedy' and 'romance' at the same time. Predicting its tags is:",
        ["Multilabel classification", "Multiclass classification", "Binary classification", "Regression"], 0,
        "How many labels can one movie have?",
        "Several labels can be on at once = multilabel. Multiclass means exactly one class per example.",
        diagram="""
            action comedy romance
 multiclass:   0      1      0     (exactly one 1)
 multilabel:   1      1      0     (any number of 1s)
""",
        topic="supervised", level=2),
    out("""from sklearn.preprocessing import MultiLabelBinarizer
mlb = MultiLabelBinarizer()
Y = mlb.fit_transform([["action", "comedy"], ["drama"], ["action"]])
print(Y.shape, list(mlb.classes_))""",
        ["(3, 3) ['action', 'comedy', 'drama']", "(3, 2) ['action', 'comedy']", "(3, 1) ['action']", "(4, 3) ['action', 'comedy', 'drama']"], 0,
        "One row per movie, one column per distinct tag.",
        "3 movies x 3 distinct tags (sorted alphabetically). Each row has a 1 for every tag the movie has.",
        topic="supervised", level=2),
    out("""import numpy as np
from sklearn.decomposition import PCA
rng = np.random.default_rng(0)
X = rng.normal(size=(100, 10))
Z = PCA(n_components=2).fit_transform(X)
print(Z.shape)""",
        ["(100, 2)", "(2, 10)", "(10, 2)", "(100, 10)"], 0,
        "Rows stay, columns are compressed.",
        "PCA keeps every row and squeezes the 10 features down to 2 new ones: shape (100, 2).",
        topic="unsupervised", level=2),
    out("""import numpy as np
from sklearn.cluster import KMeans
X = np.array([[1, 1], [1, 2], [2, 1], [10, 10], [10, 11], [11, 10]])
km = KMeans(n_clusters=2, n_init=10, random_state=0).fit(X)
print(sorted(np.bincount(km.labels_).tolist()))""",
        ["[3, 3]", "[2, 4]", "[1, 5]", "[6]"], 0,
        "Look at where the points sit.",
        "Two tight groups of 3 points each, far apart. KMeans finds both; the sizes are 3 and 3.",
        topic="unsupervised", level=2),
    mcq("Which of these is a DIMENSIONALITY REDUCTION task?",
        ["Compressing 300 sensor readings into 10 features",
         "Grouping 300 customers into 10 similar segments",
         "Predicting next week's sales from 10 features",
         "Flagging 10 unusual logins out of 300 in a day"], 0,
        "Dimensions = number of features (columns).",
        "Dimensionality reduction (e.g. PCA) reduces the number of features while keeping most of the information.",
        topic="unsupervised", level=2),
    out("""tokens = "the cat sat on the mat".split()
pairs = list(zip(tokens[:-1], tokens[1:]))
print(len(pairs), pairs[0])""",
        ["5 ('the', 'cat')", "6 ('the', 'cat')", "5 ('cat', 'sat')", "6 ('the', 'the')"], 0,
        "Each word is paired with the word that follows it.",
        "6 tokens give 5 (input, next-word) pairs. This is exactly how next-token training data is made: the text labels itself.",
        topic="semi-self", level=2),
    mcq("A company has 1,000 labelled support tickets and 500,000 unlabelled ones. Using both together to train a classifier is called:",
        ["Semi-supervised learning", "Unsupervised learning", "Reinforcement learning", "Online learning"], 0,
        "Count how many of the rows have labels.",
        "Semi-supervised learning uses a few labels plus lots of unlabelled data (e.g. pseudo-labelling, label propagation).",
        topic="semi-self", level=2),
    mcq("In RL, 'exploration vs exploitation' means choosing between:",
        ["Trying uncertain actions vs using the best known one",
         "Training on old data vs testing on data kept aside",
         "Taking a small reward now vs waiting for a larger one",
         "Copying an expert's actions vs learning from mistakes"], 0,
        "Your favourite restaurant vs a new one.",
        "Exploitation uses the action that looks best now; exploration tries uncertain ones to gather information that may earn more later. Good agents balance both. Small reward now vs larger reward later is a different trade-off, set by the discount factor.",
        analogy="Always ordering your usual dish vs occasionally trying something new on the menu.",
        topic="rl", level=2),
    tf("An RL agent that always picks the action with the highest estimated value (never exploring) is guaranteed to find the best policy.", False,
       "What if its first estimates are wrong?",
       "Pure exploitation can lock onto a mediocre action early and never try the one that is actually better.",
       topic="rl", level=2),
    out("""import numpy as np
from sklearn.linear_model import SGDClassifier
rng = np.random.default_rng(0)
clf = SGDClassifier(random_state=0)
for day in range(3):
    X = rng.normal(size=(50, 4)); y = (X[:, 0] > 0).astype(int)
    clf.partial_fit(X, y, classes=[0, 1])
print(clf.coef_.shape, clf.classes_.tolist())""",
        ["(1, 4) [0, 1]", "(4,) [0, 1]", "(3, 4) [0, 1]", "(2, 4) [0, 1]"], 0,
        "Binary linear classifiers keep one row of weights.",
        "partial_fit updates the same model with each new batch (online learning). A binary linear model has one weight row: shape (1, 4).",
        topic="online-batch", level=2),
    mcq("When you fine-tune a pretrained image model for a new task with little data, a common first step is:",
        ["Freeze the pretrained layers and train a new head",
         "Freeze the head and retrain the pretrained layers",
         "Reset all the weights and train every layer again",
         "Remove the pretrained layers and keep only the head"], 0,
        "Which part holds general knowledge, and which part is about your task?",
        "The pretrained layers (the backbone) already extract useful features. Training only a small new final layer (the 'head') needs little data and is fast.",
        diagram="""
 [pretrained backbone: frozen] -> [new head: trained]
   edges, shapes, textures         your 5 classes
""",
        topic="transfer", level=2),
    mcq("Which pair is (generative, discriminative)?",
        ["(Naive Bayes, Logistic regression)",
         "(Logistic regression, Naive Bayes)",
         "(Logistic regression, Decision tree)",
         "(Linear SVM, Logistic regression)"], 0,
        "One models how the features are produced for each class.",
        "Naive Bayes models p(x | y) and p(y), i.e. how data is generated per class. Logistic regression models p(y | x) directly. Decision trees and SVMs are discriminative too.",
        topic="gen-disc", level=2),
    tf("Generative models are only useful for creating images or text; they can't classify.", False,
       "Naive Bayes is generative.",
       "Generative models can classify by using Bayes' rule: pick the class y that makes x most likely. Naive Bayes is a classic spam classifier.",
       topic="gen-disc", level=2),
    mcq("An app predicts a user's star rating (1 to 5) for a restaurant. Which statement is most accurate?",
        ["Regression fits well, because it respects the order of the ratings",
         "Multiclass fits well, because it respects the order of the ratings",
         "Binary classification fits well, because 1 to 5 is a yes/no answer",
         "Clustering fits well, because similar ratings form five groups"], 0,
        "Is mistaking a 5 for a 4 as bad as mistaking it for a 1?",
        "Ratings are ordered numbers: 4 is closer to 5 than 1 is. Regression (or an ordinal method) uses that order. Multiclass is possible as well, but it ignores the order: mistaking a 5 for a 1 counts the same as mistaking it for a 4.",
        topic="scenarios", level=2),
    mcq("A warehouse wants to predict how many minutes each order will take to pack, from past orders with recorded packing times. This is:",
        ["Supervised regression", "Supervised classification", "Clustering", "Reinforcement learning"], 0,
        "Labelled? And is the output a number?",
        "Past orders have the true time (label) and the output is a number, so supervised regression.",
        topic="scenarios", level=2),

    # ------------------------------------------------------------------ L3
    out("""from sklearn.utils.multiclass import type_of_target
print(type_of_target([1, 2, 3, 4, 5, 3]))
print(type_of_target([1.0, 2.0, 3.0]))""",
        ["multiclass\nmulticlass", "continuous\ncontinuous", "multiclass\ncontinuous", "binary\nmulticlass"], 0,
        "sklearn checks whether float values are whole numbers.",
        "Integer-valued targets look like class labels to sklearn, even as floats. A rating stored as 1..5 is treated as multiclass unless you choose a regressor yourself.",
        topic="supervised", level=3),
    mcq("For a multilabel problem with 20 tags, one simple approach is:",
        ["Train one yes/no classifier for each tag",
         "Train one softmax classifier over all 20 tags",
         "Run KMeans with 20 clusters, one for each tag",
         "Fit a linear regression that predicts the tag ID"], 0,
        "Can one item carry several tags, and which setup allows that?",
        "Multilabel = 20 yes/no decisions per item (one-vs-rest). Softmax makes the tags compete for a single winner, which is wrong here; a sigmoid per tag fits.",
        topic="supervised", level=3),
    mcq("You run KMeans twice with different random seeds on the same data. Run A calls the 'big spenders' cluster 0; run B calls them cluster 2. What does this mean?",
        ["Very little: cluster numbers are arbitrary names",
         "Run B found a worse grouping than run A did",
         "The big spenders moved to a different group",
         "KMeans needs more iterations to agree on the IDs"], 0,
        "Did anyone tell KMeans what 'cluster 0' means?",
        "Cluster IDs are just numbers given in whatever order the algorithm finds the groups. Compare which customers end up together, not the IDs.",
        topic="unsupervised", level=3),
    out("""import numpy as np
from sklearn.ensemble import IsolationForest
rng = np.random.default_rng(0)
X = np.vstack([rng.normal(0, 1, size=(200, 2)), [[8, 8], [-9, 7]]])
pred = IsolationForest(random_state=0).fit(X).predict(X)
print(np.unique(pred), pred[-2:])""",
        ["[-1  1] [-1 -1]", "[0 1] [1 1]", "[0 1] [0 0]", "[-1  1] [1 1]"], 0,
        "sklearn outlier detectors don't use 0/1.",
        "IsolationForest predicts 1 for inliers and -1 for outliers. The two far-away points are flagged -1, with no labels used.",
        topic="unsupervised", level=3),
    out("""import numpy as np
from sklearn.semi_supervised import LabelPropagation
X = np.array([[0.0], [0.2], [0.4], [5.0], [5.2], [5.4]])
y = np.array([0, -1, -1, 1, -1, -1])
m = LabelPropagation().fit(X, y)
print(m.transduction_)""",
        ["[0 0 0 1 1 1]", "[0 -1 -1 1 -1 -1]", "[0 1 0 1 0 1]", "[0 0 0 0 0 0]"], 0,
        "In sklearn, -1 marks an unlabelled row.",
        "Labels spread to nearby unlabelled points, so each cluster takes the label of its one labelled member. That's semi-supervised learning.",
        topic="semi-self", level=3),
    mcq("BERT is pre-trained by hiding some words and predicting them; GPT by predicting the next word. Both are:",
        ["Self-supervised: the text supplies the labels",
         "Supervised: people wrote the label for each word",
         "Reinforcement: correct words earn a reward",
         "Unsupervised: similar words are put into clusters"], 0,
        "Who provides the 'correct' word?",
        "Masked-language modelling (BERT) and next-token prediction (GPT) both make labels from raw text, so no human labelling is needed.",
        topic="semi-self", level=3),
    mcq("In contrastive self-supervised learning (e.g. SimCLR, CLIP), what is the training signal?",
        ["Pull views of one item together, push other items apart",
         "Pull items of one labelled class together, push others apart",
         "Predict which of the human-given classes each item is in",
         "Rebuild each item's pixels from a compressed version of it"], 0,
        "The loss compares embeddings of pairs. Where do the pairs come from?",
        "Two crops of one photo (or a photo and its caption) are a positive pair, so their embeddings are pulled together; other items in the batch are negatives. No class labels are needed. Rebuilding pixels is what an autoencoder does.",
        diagram="""
 view A of cat --\\  pull together
 view B of cat --/
 photo of car  <---- push apart ----> cat
""",
        topic="semi-self", level=3),
    out("""rewards = [1, 1, 1]
gamma = 0.9
G = sum(r * gamma ** t for t, r in enumerate(rewards))
print(round(G, 2))""",
        ["2.71", "3.0", "2.7", "0.73"], 0,
        "Each later reward is multiplied by one more factor of gamma.",
        "Discounted return G = 1 + 0.9*1 + 0.81*1 = 2.71. Discounting makes near rewards count more than far ones.",
        topic="rl", level=3),
    out("""import numpy as np
q = np.array([0.2, 0.5, 0.1])
rng = np.random.default_rng(0)
eps = 0.1
picks = [int(rng.integers(3)) if rng.random() < eps else int(np.argmax(q)) for _ in range(1000)]
print(np.bincount(picks).argmax(), picks.count(1) > 900)""",
        ["1 True", "0 True", "1 False", "2 False"], 0,
        "With probability 0.9 it takes the best-known action.",
        "Epsilon-greedy exploits argmax(q) = 1 about 90% of the time, plus 1/3 of the random 10%, so ~93% of picks are action 1.",
        topic="rl", level=3),
    out("""import numpy as np
from sklearn.linear_model import SGDClassifier
X = np.array([[0.0], [1.0]]); y = np.array([0, 1])
clf = SGDClassifier()
clf.partial_fit(X, y)""",
        ["ValueError", "NotFittedError", "TypeError", "Nothing is printed"], 0,
        "On the very first call, how would it know which classes might appear later?",
        "The first partial_fit call must get classes=[...] because future batches may contain classes not seen yet. Without it sklearn raises ValueError.",
        topic="online-batch", level=3),
    mcq("Which situation most favours online learning over nightly batch retraining?",
        ["Ad clicks, where behaviour shifts within hours",
         "Tax categories, where the rules change once a year",
         "A one-off study of last year's sales records",
         "An image classifier trained on a fixed photo set"], 0,
        "How fast does the pattern change?",
        "Online learning shines when data arrives as a stream and the pattern drifts quickly. Stable data is easier to manage with batch retraining.",
        topic="online-batch", level=3),
    out("""import torch.nn as nn
backbone = nn.Linear(100, 50)
head = nn.Linear(50, 3)
for p in backbone.parameters():
    p.requires_grad = False
model = nn.Sequential(backbone, head)
print(sum(p.numel() for p in model.parameters() if p.requires_grad))""",
        ["153", "5203", "5050", "150"], 0,
        "Only the head is trainable: weights plus biases.",
        "The head has 50*3 weights + 3 biases = 153 trainable numbers; the frozen backbone's 5050 are not updated.",
        topic="transfer", level=3),
    mcq("You have 200 labelled X-rays and a model pretrained on ImageNet. What's the usual best plan?",
        ["Train a new head first, then maybe unfreeze top layers",
         "Unfreeze all layers and train with a large learning rate",
         "Train a new network of the same size on the 200 X-rays",
         "Use the model as it is, with its ImageNet class labels"], 0,
        "With little data, how many weights should you let move?",
        "Small data + many trainable weights = overfitting. Keep most of the backbone frozen and train few weights first, then carefully unfreeze more, with a small learning rate, if it helps.",
        topic="transfer", level=3),
    mcq("A discriminative model learns ____, while a generative model learns ____.",
        ["p(y | x); p(x, y)",
         "p(x, y); p(y | x)",
         "p(x | y); p(y | x)",
         "p(x); p(y | x)"], 0,
        "Which of the two must be able to produce an x?",
        "Discriminative models learn p(y | x), the class given the input. Generative models learn how the data is produced, p(x, y), often as p(x | y) with p(y), so they can also sample x.",
        topic="gen-disc", level=3),
    out("""import numpy as np
from sklearn.naive_bayes import GaussianNB
X = np.array([[1.0], [1.2], [0.8], [5.0], [5.2], [4.8], [5.1], [4.9]])
y = np.array([0, 0, 0, 1, 1, 1, 1, 1])
nb = GaussianNB().fit(X, y)
print(nb.class_prior_, nb.predict([[3.5]]))""",
        ["[0.375 0.625] [1]", "[0.5 0.5] [0]", "[0.375 0.625] [0]", "[3 5] [1]"], 0,
        "A generative classifier learns p(y) and p(x | y) for each class.",
        "GaussianNB stores class priors (3/8, 5/8) and a Gaussian per class. 3.5 is closer to class 1's mean (5.0) than class 0's (1.0), so it predicts 1.",
        topic="gen-disc", level=3),
    mcq("A bank wants to (1) group customers into segments, then (2) predict, for each segment, who will take a loan offer using past offer outcomes. Which types are used?",
        ["(1) clustering, (2) supervised classification",
         "(1) supervised classification, (2) clustering",
         "(1) clustering, (2) dimensionality reduction",
         "(1) supervised regression, (2) clustering"], 0,
        "Which step has labels?",
        "Segments have no labels (clustering). Past offers have yes/no outcomes, so predicting acceptance is supervised classification.",
        topic="scenarios", level=3),

    # ------------------------------------------------------------------ L4
    mcq("A team bins house prices into 'low/medium/high' and trains a classifier instead of a regressor. What is the main cost?",
        ["Information is lost: detail within a bin, and the bins' order",
         "Training gets harder: a classifier needs far more features",
         "Accuracy can't be measured: the bins have no true labels",
         "Predictions get too precise: each bin acts as an exact price"], 0,
        "Compare what the model is told about two houses in the same bin.",
        "A price just above a bin edge and one far above it are treated the same. With standard cross-entropy, 'low vs high' is also no worse than 'low vs medium'. Do it only if the decision really is categorical.",
        topic="supervised", level=4),
    tf("If you run KMeans with n_clusters=5 on purely random uniform noise, it will still return 5 clusters.", True,
       "Does KMeans check whether real groups exist?",
       "KMeans always partitions data into exactly k groups, even if no structure exists. Use silhouette scores, stability checks or domain sense before trusting clusters.",
       code="""import numpy as np
from sklearn.cluster import KMeans
X = np.random.default_rng(0).uniform(size=(300, 2))
print(len(set(KMeans(n_clusters=5, n_init=10, random_state=0).fit_predict(X).tolist())))""",
       topic="unsupervised", level=4),
    mcq("You have no labels but must report whether a clustering is 'good'. Which is the most defensible approach?",
        ["Check silhouette, stability across seeds and business use",
         "Check accuracy, using the cluster IDs as the true labels",
         "Check inertia, and pick the k that makes it the lowest",
         "Check cluster sizes, and pick the k that makes them equal"], 0,
        "Inertia always decreases as k grows.",
        "Without labels there's no accuracy. Inertia keeps falling with k, so it can't pick k alone. Combine silhouette/elbow, stability and usefulness.",
        topic="unsupervised", level=4),
    mcq("Why did self-supervised pre-training make large language models possible?",
        ["Raw text supplies its own labels, so data is plentiful",
         "Raw text needs less compute than labelled text does",
         "Raw text is mostly correct, so the model stays truthful",
         "Raw text is shorter, so the models can be much smaller"], 0,
        "What is slow and expensive in supervised learning?",
        "Human labels are slow and expensive. Next-token prediction turns every position in any text into a labelled example, so models can train on trillions of tokens, which is what lets them scale.",
        topic="semi-self", level=4),
    mcq("In self-training (pseudo-labelling), a model labels unlabelled data with its own confident predictions and retrains on them. What is the main risk?",
        ["Early mistakes are treated as truth and get reinforced",
         "Old labelled examples are forgotten and must be relabelled",
         "Unsure predictions are kept and swamp the confident ones",
         "Unlabelled rows leak the test labels into the training set"], 0,
        "Confident and correct are not the same thing.",
        "This is confirmation bias: wrong but confident pseudo-labels are fed back as training data, so errors compound. Use high confidence thresholds and keep a clean labelled validation set.",
        topic="semi-self", level=4),
    mcq("Why is RL not just 'supervised learning with the reward as the label'?",
        ["The agent isn't told the right action, and rewards can come late",
         "The agent needs a neural network, and supervised models don't",
         "The agent gets rewards as numbers, and labels must be classes",
         "The agent sees all the data at once, and in a random order"], 0,
        "Think about a chess move that only pays off 30 moves later.",
        "RL has no target action, rewards that can come many steps later (delayed credit), and non-i.i.d. data that depends on the agent's own actions. Supervised learning assumes all three away.",
        topic="rl", level=4),
    mcq("An RL agent in a boat-racing game learns to spin in circles hitting the same reward targets forever instead of finishing the race. This is:",
        ["Reward hacking",
         "Delayed reward",
         "Catastrophic forgetting",
         "Random exploration"], 0,
        "Compare what the designers wrote down with what they wanted.",
        "The agent maximised the reward as written, not the intended goal. Agents exploit any gap between the two. Reward design and human checks matter; RLHF faces the same risk with learned reward models.",
        topic="rl", level=4),
    mcq("In the usual LLM training recipe, which order is correct?",
        ["Pre-training on raw text -> instruction tuning -> preference tuning",
         "Instruction tuning -> pre-training on raw text -> preference tuning",
         "Preference tuning -> instruction tuning -> pre-training on raw text",
         "Pre-training on raw text -> preference tuning -> instruction tuning"], 0,
        "What must a model be able to do before people can compare its answers?",
        "Self-supervised pre-training on raw text builds general knowledge; supervised fine-tuning teaches it to follow instructions; RLHF (or DPO-style methods) then aligns answers with human preferences.",
        topic="scenarios", level=4),
    mcq("An online-learning fraud model updates from every flagged transaction. Attackers send many small, harmless-looking transactions labelled 'legit' to shift it. What is this risk called?",
        ["Data poisoning", "Underfitting", "Training-serving skew", "Exploration"], 0,
        "Which part of the system does the attacker manage to change?",
        "Online learners trust incoming data immediately, so adversaries can steer them. Mitigate with rate limits, delayed/validated updates and monitoring.",
        topic="online-batch", level=4),
    tf("Continually updating a neural network only on the newest data can make it lose skills learned from older data.", True,
       "What happens to old knowledge when every update targets new data?",
       "This is catastrophic forgetting. Replay buffers, regularisation towards old weights, or periodic full retrains are common fixes.",
       topic="online-batch", level=4),
    mcq("Fine-tuning a model pretrained on everyday photos makes it WORSE than a small model trained from scratch on satellite radar images. The most likely reason is:",
        ["Negative transfer: the source domain is too different",
         "Data leakage: radar images were in the source photos",
         "Catastrophic forgetting: it lost its everyday photo skills",
         "Underfitting: a pretrained model has too few weights"], 0,
        "What does a model learn from everyday photos, and does radar look like that?",
        "If the domains differ a lot, pretrained features can mislead the model on the new task. Check a from-scratch baseline and consider domain-specific pretraining. Forgetting the old photo skills would not hurt a radar task.",
        topic="transfer", level=4),
    mcq("Which statement about generative vs discriminative classifiers is most accurate?",
        ["Generative ones often do better on little data, discriminative on lots",
         "Discriminative ones often do better on little data, generative on lots",
         "Generative ones give class probabilities; discriminative ones can't",
         "Generative ones need no class labels; discriminative ones need them"], 0,
        "Which kind makes stronger assumptions, and when do assumptions help?",
        "Naive Bayes vs logistic regression is the classic comparison. Generative classifiers make strong assumptions that help with small data; discriminative ones target p(y | x) directly and usually have lower error as data grows. Both need class labels, and both can give probabilities.",
        topic="gen-disc", level=4),
    mcq("You use an LLM (a generative model) to label support tickets by prompting 'Answer with one of: billing, bug, other'. How should you think about this?",
        ["As a classifier: test it on tickets with known labels",
         "As a generator: judge how fluent its answers sound",
         "As a clusterer: check that similar tickets sit together",
         "As an RL agent: track the reward it gets per ticket"], 0,
        "Judge it by the job it does, not by how it works inside.",
        "A generative model is being used as a discriminative classifier. Measure precision and recall per class on labelled examples, exactly as for any classifier.",
        topic="gen-disc", level=4),
    fill("In reinforcement learning, the factor (usually written as gamma, between 0 and 1) that makes future rewards count less is called the ____ factor.",
         "discount",
         "It discounts the future.",
         "The discount factor gamma weights a reward t steps away by gamma^t. gamma near 0 = short-sighted; near 1 = far-sighted.",
         topic="rl", level=3),
    fill("In scikit-learn, the method that updates a model with one new batch of data, without retraining from scratch, is ____.",
         "partial_fit",
         "It fits partially.",
         "partial_fit is sklearn's online-learning API (SGDClassifier, MultinomialNB, MiniBatchKMeans...). fit retrains from scratch.",
         topic="online-batch", level=2),
]


TOPICS += [
    ("rlhf", "RLHF and preference tuning (RL for LLMs)"),
    ("label-strategy", "Getting labels: weak supervision and active learning"),
]

QUESTIONS += [
    # ============================================================ more L1
    mcq("A photo app predicts the exact price (in rupees) a used phone will sell for. This is:",
        ["Regression",
         "Classification",
         "Clustering",
         "Anomaly detection"], 0,
        "Is the answer a category or an amount?",
        "Prices are continuous numbers, so it's regression. If you only predicted 'cheap / mid / premium', it would become classification.",
        diagram="""
classification:  input --> [cat | dog | bird]
regression:      input --> 18,450.75  (any number)
""",
        topic="supervised", level=1),
    mcq("A shop wants to split its customers into groups with similar shopping habits, but nobody has defined the groups. Which technique fits?",
        ["Clustering", "Regression", "Binary classification", "Reinforcement learning"], 0,
        "Does anyone tell the model the right group for a customer?",
        "Clustering (e.g. KMeans) finds groups of similar items without labels. The business then looks at each group and gives it a name like 'weekend bargain hunters'.",
        diagram="""
 spend
   |  o o          x x
   |   o o        x x x     o, x, + = groups found
   |        + + +              without any labels
   +--------------------- visits
""",
        topic="unsupervised", level=1),
    tf("Semi-supervised learning trains one model using a small set of labelled examples together with a much larger set of unlabelled ones.", True,
       "'Semi' = partly labelled.",
       "Labels are expensive, raw data is cheap. Semi-supervised methods use the unlabelled data's structure (which points sit close together) to spread the few labels further.",
       diagram="""
labelled:    A  B            (few, expensive)
unlabelled:  . . . . . . . . . . . . (many, cheap)
model uses both: labels spread to nearby dots
""",
       topic="semi-self", level=1),
    mcq("In reinforcement learning, the 'environment' is:",
        ["The world that responds to the agent's actions",
         "The rule the agent uses to pick its next action",
         "The dataset of correct actions it learns from",
         "The neural network that stores what it has learned"], 0,
        "Think of a video game: what is outside the player?",
        "The agent picks an action, the environment (a game, a robot's room, a market) responds with a new state and a reward. The agent learns from that loop.",
        diagram="""
      action
agent ------> environment
  ^               |
  +-- state, -----+
      reward
""",
        topic="rl", level=1),
    mcq("A model that is retrained from scratch every Sunday night on all the data collected so far is doing:",
        ["Batch learning",
         "Online learning",
         "Transfer learning",
         "Reinforcement learning"], 0,
        "Does it learn continuously, or in one big job?",
        "Batch (offline) learning trains on a full dataset in one job and then serves that fixed model until the next job. Online learning would update it as each new example arrives.",
        analogy="Batch learning is a weekly release; online learning is continuous deployment.",
        topic="online-batch", level=1),
    mcq("A startup has only 300 labelled photos of its products. What is usually the fastest way to get a good image classifier?",
        ["Fine-tune a model already trained on millions of images",
         "Train a large new model from scratch on the 300 photos",
         "Cluster the 300 photos and use the clusters as classes",
         "Copy the 300 photos many times, then train from scratch"], 0,
        "Which plan needs the least to be learned from the 300 photos?",
        "A pretrained model already knows edges, shapes and textures. Fine-tuning it on 300 photos only has to learn your specific classes, which is transfer learning.",
        analogy="Like hiring an experienced developer and teaching them your codebase, instead of teaching someone to code from zero.",
        topic="transfer", level=1),
    mcq("A model that only learns to tell spam from not-spam, without being able to write emails, is called:",
        ["Discriminative", "Generative", "Unsupervised", "Reinforcement"], 0,
        "Name it by what it learns: whole emails, or the gap between two groups?",
        "Discriminative models learn the boundary between classes. A generative model would learn what emails look like and could produce new ones.",
        diagram="""
generative:      learns what each class looks like
discriminative:  learns only the line between them
   spam x x x  |  o o o ham
""",
        topic="gen-disc", level=1),
    mcq("After an LLM is pre-trained, people compare pairs of its answers and pick the better one, and the model is tuned to give answers people prefer. This step is often called:",
        ["Reinforcement learning from human feedback",
         "Supervised learning from written answers",
         "Self-supervised learning from raw text",
         "Active learning from the least sure examples"], 0,
        "Where does the signal that tunes the model come from?",
        "RLHF (reinforcement learning from human feedback) turns human preferences into a reward signal and uses RL to make the model's answers more helpful and safe. It comes after pre-training and supervised fine-tuning.",
        topic="rlhf", level=1),
    tf("Labelling data by hand is often the slowest and most expensive part of building a supervised model.", True,
       "Think about paying experts to read 100,000 medical notes.",
       "That is why teams use tricks like labelling only the most useful examples (active learning) or writing rough rules that label data automatically (weak supervision).",
       analogy="Labels are the hand-written test fixtures of ML: valuable, slow to write, and always in short supply.",
       topic="label-strategy", level=1),
    mcq("A phone keyboard suggests the next word as you type, learned from lots of text. Which learning type mostly powers it?",
        ["Self-supervised learning",
         "Reinforcement learning",
         "Unsupervised clustering",
         "Semi-supervised learning"], 0,
        "Where do the training answers come from?",
        "The text itself supplies the answers: next-word prediction is trained by hiding the next word in real sentences. It's the same idea as LLM pre-training, at a smaller scale.",
        topic="scenarios", level=1),

    # ============================================================ more L2
    out("from sklearn.utils.multiclass import type_of_target\nprint(type_of_target([\"cat\", \"dog\", \"cat\"]), type_of_target([\"a\", \"b\", \"c\"]))",
        ["binary multiclass", "multiclass multiclass", "unknown unknown", "binary binary"], 0,
        "Count the distinct values in each list.",
        "String labels are fine: two distinct values make it binary, three make it multiclass. type_of_target looks at the number and kind of distinct values, not their type.",
        topic="supervised", level=2),
    out("from sklearn.linear_model import LogisticRegression\nLogisticRegression().fit([[1], [2], [3]], [1.5, 2.7, 3.1])",
        ["ValueError", "TypeError", "NotFittedError", "Nothing; it fits fine"], 0,
        "What kind of target is [1.5, 2.7, 3.1]?",
        "A classifier needs discrete classes; sklearn detects a 'continuous' target and raises ValueError ('Unknown label type'). Use a regressor such as LinearRegression for numeric targets.",
        question="What happens when this runs?",
        topic="supervised", level=2),
    out("import numpy as np\nfrom sklearn.decomposition import PCA\na = np.arange(10.0)\nX = np.column_stack([a, 2 * a])\nprint(round(PCA().fit(X).explained_variance_ratio_[0], 2))",
        ["1.0", "0.5", "0.67", "2.0"], 0,
        "The second column is just twice the first.",
        "Both columns move together exactly, so all the variation lies along one direction. The first component explains 100% of the variance; the second explains nothing. Redundant features compress perfectly.",
        topic="unsupervised", level=2),
    out("tokens = \"the cat sat on the mat\".split()\ni = 2\ninputs = tokens[:i] + [\"[MASK]\"] + tokens[i + 1:]\nprint(\" \".join(inputs), \"->\", tokens[i])",
        ["the cat [MASK] on the mat -> sat", "the [MASK] sat on the mat -> cat", "the cat sat [MASK] the mat -> on", "the cat [MASK] on the mat -> [MASK]"], 0,
        "Index 2 is the third token.",
        "This is one masked-language-model training example (BERT style): hide a token and use the original as the label. The data labels itself, so this is self-supervised.",
        topic="semi-self", level=2),
    out("import numpy as np\nQ = [0.0, 0.0]\ncounts = [0, 0]\ntrue_reward = [1.0, 2.0]   # arm 1 is better\nfor t in range(100):\n    a = int(np.argmax(Q))       # always greedy\n    counts[a] += 1\n    Q[a] += (true_reward[a] - Q[a]) / counts[a]\nprint(counts)",
        ["[100, 0]", "[0, 100]", "[50, 50]", "[1, 99]"], 0,
        "On a tie, argmax picks index 0. Then what is Q[0]?",
        "The greedy agent tries arm 0 first (tie), sees reward 1, and now Q[0] = 1 > Q[1] = 0 forever. It never tries the better arm. A little exploration (epsilon-greedy) would find it.",
        question="A greedy agent with two slot-machine arms. What does this print?",
        topic="rl", level=2),
    out("from sklearn.linear_model import LinearRegression, SGDRegressor\nprint(hasattr(LinearRegression(), \"partial_fit\"), hasattr(SGDRegressor(), \"partial_fit\"))",
        ["False True", "True True", "True False", "False False"], 0,
        "Which one is trained step by step with gradient descent?",
        "LinearRegression solves the whole problem at once from all the data, so it has only fit. SGD-based models update in small steps and support partial_fit for online learning.",
        topic="online-batch", level=2),
    tf("In transfer learning, 'freezing' the backbone means its weights are not updated during fine-tuning; only the new head learns.", True,
       "Frozen = doesn't change.",
       "Freezing keeps the general features the backbone learned and trains only the small task-specific head. It's faster, needs less data and reduces overfitting.",
       topic="transfer", level=2),
    mcq("Naive Bayes classifies spam by learning, for each class, how likely each word is. Why is it called a generative model?",
        ["It models how the words arise in each class",
         "It can write fluent new emails for each class",
         "It learns the classes without needing labels",
         "It models the boundary between the classes"], 0,
        "Which direction does it learn: from words to class, or the other way?",
        "Generative = learns how examples of each class are generated, p(x | y) p(y). Classification then comes from Bayes' rule. Logistic regression skips that and learns p(y | x) directly. Naive Bayes ignores word order, so sampling from it gives a bag of words, not a fluent email.",
        topic="gen-disc", level=2),
    mcq("In RLHF, why do people compare two answers ('A is better than B') instead of writing the perfect answer for each prompt?",
        ["Judging two answers is faster than writing an ideal one",
         "Judging two answers needs no people, only a script",
         "Judging two answers gives the exact text to copy",
         "Judging two answers gives each an exact quality score"], 0,
        "Think about grading essays and writing them.",
        "People are quicker and more consistent at ranking answers than at producing perfect ones. A comparison gives only an order, not a score: the pairs are used to train a reward model, which then scores many more answers than humans could ever label.",
        analogy="Like code review: it is much easier to say 'version B is better' than to write the perfect version yourself.",
        topic="rlhf", level=2),
    out("import numpy as np\nprobs = np.array([0.98, 0.51, 0.75, 0.03])   # model's P(spam) on unlabelled emails\nprint(int(np.argmin(np.abs(probs - 0.5))))",
        ["1", "0", "3", "2"], 0,
        "Which email is the model least sure about?",
        "Uncertainty sampling, the simplest active-learning rule: send the example closest to 0.5 to a human. Labelling confident cases (0.98, 0.03) teaches the model little.",
        question="Active learning picks which email to send to a human labeller. What does this print?",
        analogy="Like spending QA time on the flaky tests, not the ones that always pass.",
        topic="label-strategy", level=2),

    # ============================================================ more L3
    out("import numpy as np\nfrom sklearn.datasets import load_iris\nfrom sklearn.linear_model import LogisticRegression\nX, y = load_iris(return_X_y=True)\np = LogisticRegression(max_iter=500).fit(X, y).predict_proba(X[:4])\nprint(p.shape, round(p.sum(axis=1)[0], 2))",
        ["(4, 3) 1.0", "(4,) 1.0", "(4, 3) 3.0", "(3, 4) 1.0"], 0,
        "One row per flower, one column per class.",
        "Multiclass: each row is a probability distribution over 3 classes that sums to 1, and predict picks the largest. In multilabel problems, rows do NOT have to sum to 1.",
        topic="supervised", level=3),
    out("import numpy as np\nfrom sklearn.multiclass import OneVsRestClassifier\nfrom sklearn.linear_model import LogisticRegression\nX = np.array([[0, 0], [1, 1], [2, 2], [3, 3], [0, 3], [3, 0]])\nY = np.array([[1, 0, 1], [0, 1, 1], [1, 1, 0], [0, 0, 1], [1, 0, 0], [0, 1, 0]])\nclf = OneVsRestClassifier(LogisticRegression()).fit(X, Y)\nprint(len(clf.estimators_), clf.predict(X).shape)",
        ["3 (6, 3)", "1 (6,)", "6 (6, 3)", "3 (6,)"], 0,
        "One yes/no model per tag.",
        "For a multilabel target, one-vs-rest trains a separate binary classifier per label (3 here) and predicts a 0/1 matrix with one column per label.",
        diagram="""
x --> clf_tag0 --> 1
  \\-> clf_tag1 --> 0      -> [1, 0, 1]
   \\> clf_tag2 --> 1
""",
        topic="supervised", level=3),
    out("from sklearn.cluster import KMeans\nfrom sklearn.datasets import make_blobs\nX, _ = make_blobs(n_samples=300, centers=3, cluster_std=0.6, random_state=0)\nine = [KMeans(n_clusters=k, n_init=10, random_state=0).fit(X).inertia_ for k in (1, 2, 3, 4, 5)]\nprint([round(a / ine[0], 2) for a in ine])",
        ["[1.0, 0.43, 0.14, 0.12, 0.1]", "[1.0, 1.0, 1.0, 1.0, 1.0]", "[0.1, 0.12, 0.14, 0.43, 1.0]", "[1.0, 0.5, 0.33, 0.25, 0.2]"], 0,
        "Inertia (total distance to centres) always drops as k grows. Where does it stop dropping fast?",
        "Inertia keeps falling with more clusters, so 'lowest inertia' would always pick the largest k. The 'elbow' where the big drops stop (k = 3 here) is a hint, not proof, of the natural number of groups.",
        diagram="""
inertia
1.0 |*
    |  *
    |     *____*____*   <- elbow at k=3
    +----------------- k
     1  2  3    4    5
""",
        topic="unsupervised", level=3),
    out("from sklearn.metrics import adjusted_rand_score\nprint(adjusted_rand_score([0, 0, 1, 1], [1, 1, 0, 0]))",
        ["1.0", "0.0", "-1.0", "0.5"], 0,
        "Are the same items grouped together, whatever the names?",
        "Both labelings put items {0,1} together and {2,3} together; only the cluster names are swapped. Adjusted Rand index ignores names, so it is a perfect 1.0. Compare clusterings with ARI, never with plain accuracy.",
        topic="unsupervised", level=3),
    out("import numpy as np\nfrom sklearn.semi_supervised import SelfTrainingClassifier\nfrom sklearn.linear_model import LogisticRegression\nX = np.array([[0.0], [0.5], [1.0], [1.5], [8.0], [8.5], [9.0], [9.5]])\ny = np.array([0, -1, -1, -1, 1, -1, -1, -1])\nst = SelfTrainingClassifier(LogisticRegression(), threshold=0.6).fit(X, y)\nprint(st.transduction_.tolist())",
        ["[0, 0, 0, 0, 1, 1, 1, 1]", "[0, -1, -1, -1, 1, -1, -1, -1]", "[0, 1, 0, 1, 0, 1, 0, 1]", "[0, 0, 0, 0, 0, 0, 0, 0]"], 0,
        "-1 means 'no label yet'. Which points are near the 0 and near the 1?",
        "Self-training fits on the 2 labelled points, labels the unlabelled ones it is confident about (above 0.6), and refits. Here the clusters are clear, so every -1 gets a sensible pseudo-label.",
        topic="semi-self", level=3),
    mcq("Why are masked-language models (BERT) usually used for understanding tasks like classification, while next-token models (GPT) are used for generating text?",
        ["BERT sees both sides of a gap; GPT sees only the past",
         "BERT sees only the past; GPT sees both sides of a gap",
         "BERT learns from labelled text; GPT learns from raw text",
         "BERT reads whole words; GPT reads one letter at a time"], 0,
        "What context does each model get to look at during training?",
        "Masked prediction uses both left and right context, giving strong representations for a whole input. Next-token prediction matches generation exactly: produce one token, append, repeat.",
        diagram="""
BERT: the cat [MASK] on the mat   (sees both sides)
GPT : the cat sat on  ->  ?       (sees only the past)
""",
        analogy="BERT reads the whole sentence like an editor filling a gap; GPT writes like someone typing, one word at a time.",
        topic="semi-self", level=3),
    out("q, alpha, gamma = 0.0, 0.5, 0.9\nreward, best_next_q = 1.0, 2.0\nq = q + alpha * (reward + gamma * best_next_q - q)\nprint(round(q, 2))",
        ["1.4", "2.8", "1.0", "0.5"], 0,
        "Target = reward + gamma * best next value; move halfway there.",
        "Q-learning target = 1 + 0.9 * 2 = 2.8. With learning rate 0.5, q moves halfway from 0 to 2.8, so 1.4. The agent learns from its own estimate of the future (bootstrapping), not from a given correct answer.",
        question="One Q-learning update. What does this print?",
        diagram="""
target = r + gamma * max Q(next)
       = 1 + 0.9 * 2 = 2.8
q: 0.0 ------- 1.4 ------- 2.8
         (moves alpha=0.5 of the way)
""",
        topic="rl", level=3),
    out("rewards = [0, 0, 0, 10]   # reward only at the end\nfor gamma in (0.5, 0.99):\n    G = sum(r * gamma ** t for t, r in enumerate(rewards))\n    print(gamma, round(G, 2))",
        ["0.5 1.25\n0.99 9.7", "0.5 10\n0.99 10", "0.5 5.0\n0.99 9.9", "0.5 1.25\n0.99 10.0"], 0,
        "The 10 arrives 3 steps later: multiply by gamma three times.",
        "With gamma 0.5 the delayed 10 is worth only 10 * 0.5^3 = 1.25 now; with 0.99 it keeps 10 * 0.99^3 = 9.7. A short-sighted agent may ignore a big delayed payoff, so long tasks (games, dialogues) use gamma close to 1.",
        topic="rl", level=3),
    out("eps, n_actions = 0.1, 4\np_best = (1 - eps) + eps / n_actions\nprint(round(p_best, 3))",
        ["0.925", "0.9", "0.1", "0.975"], 0,
        "A random action can also land on the best one.",
        "With probability 0.9 it exploits (picks the best); with probability 0.1 it picks uniformly at random, which hits the best action 1 time in 4. Total 0.9 + 0.025 = 0.925.",
        question="Under epsilon-greedy, how often is the current best action chosen?",
        analogy="Most nights you order from your favourite restaurant; one night in ten you try a random one, and sometimes that random pick is your favourite anyway.",
        topic="rl", level=3),
    out("import numpy as np\nfrom sklearn.linear_model import SGDClassifier\nrng = np.random.default_rng(0)\nXA = rng.normal(size=(500, 2)); yA = (XA[:, 0] > 0).astype(int)\nclf = SGDClassifier(random_state=0)\nclf.partial_fit(XA, yA, classes=[0, 1])\nbefore = clf.score(XA, yA)\nfor _ in range(20):\n    XB = rng.normal(size=(500, 2)); yB = (XB[:, 0] < 0).astype(int)  # rule flipped\n    clf.partial_fit(XB, yB)\nprint(before > 0.9, clf.score(XA, yA) < 0.2)",
        ["True True", "True False", "False True", "False False"], 0,
        "After 20 updates on the flipped rule, how does it do on the old data?",
        "The online model adapts to the new pattern and forgets the old one: accuracy on old data falls from >0.9 to <0.2. Good for real drift, bad if the old pattern still matters (catastrophic forgetting).",
        topic="online-batch", level=3),
    mcq("A news site's 'trending' model must react within minutes to a sudden event. Which design fits best?",
        ["Frequent small updates, with safeguards",
         "A nightly retrain on the last ten years",
         "A weekly retrain on the last seven days",
         "A fixed model with a very large training set"], 0,
        "How fast does the world change here?",
        "When the data shifts in minutes, a nightly batch is always stale. Online learning (or very frequent small retrains) adapts quickly; add rate limits, monitoring and a fallback because it also adapts to noise and attacks.",
        analogy="Nightly batch is a daily cron job; online learning is an event-driven consumer reacting to each message.",
        topic="online-batch", level=3),
    out("import torch, torch.nn as nn\ntorch.manual_seed(0)\nbackbone, head = nn.Linear(4, 3), nn.Linear(3, 2)\nfor p in backbone.parameters():\n    p.requires_grad = False\nmodel = nn.Sequential(backbone, head)\nopt = torch.optim.SGD([p for p in model.parameters() if p.requires_grad], lr=0.1)\nb0, h0 = backbone.weight.clone(), head.weight.clone()\nmodel(torch.randn(8, 4)).pow(2).mean().backward()\nopt.step()\nprint(torch.equal(b0, backbone.weight), torch.equal(h0, head.weight))",
        ["True False", "False False", "True True", "False True"], 0,
        "Which weights got gradients and were given to the optimizer?",
        "The frozen backbone gets no gradient and isn't in the optimizer, so it stays identical (True). The head is updated (False: it changed). That's the 'freeze backbone, train head' recipe.",
        topic="transfer", level=3),
    mcq("You have 50,000 labelled examples in your domain and a pretrained model from a similar domain. Compared with having 500 examples, what changes in the fine-tuning plan?",
        ["You can unfreeze more layers, at a small learning rate",
         "You should freeze more layers and train only the head",
         "You can unfreeze more layers, at a large learning rate",
         "You should drop the pretrained weights and start again"], 0,
        "How does the risk of overfitting change with 100 times more rows?",
        "Rule of thumb: little data (500 rows) -> freeze most of the backbone and train the head; lots of data -> fine-tune deeper layers too. A small learning rate keeps the useful pretrained features from being wiped out, and since the domains are similar, throwing those features away wastes them.",
        diagram="""
  500 examples:  [frozen][frozen][frozen][train head]
50000 examples:  [frozen][ tune ][ tune ][train head]
                 small learning rate for tuned layers
""",
        topic="transfer", level=3),
    out("counts = {(\"free\", \"spam\"): 30, (\"free\", \"ham\"): 10, (\"hi\", \"spam\"): 5, (\"hi\", \"ham\"): 55}\nfree_total = counts[(\"free\", \"spam\")] + counts[(\"free\", \"ham\")]\nprint(counts[(\"free\", \"spam\")] / free_total)",
        ["0.75", "0.3", "0.857", "0.4"], 0,
        "Among emails containing 'free', what fraction is spam?",
        "A generative model stores the joint counts p(word, class). The classifier you need, p(spam | 'free') = 30 / 40 = 0.75, falls out by dividing. A discriminative model would learn that 0.75 directly.",
        question="From a generative model's joint counts to a classifier. What does this print?",
        topic="gen-disc", level=3),
    out("import math\nr_chosen, r_rejected = 2.0, 0.5   # reward-model scores\np = 1 / (1 + math.exp(-(r_chosen - r_rejected)))\nprint(round(p, 3))",
        ["0.818", "0.5", "0.8", "1.5"], 0,
        "It's a sigmoid of the score difference.",
        "The reward model is trained so that sigmoid(r_chosen - r_rejected) is high for the answer humans preferred (the Bradley-Terry model). Only the difference matters: adding 10 to both scores changes nothing.",
        question="How a reward model turns two scores into a preference probability. What does this print?",
        topic="rlhf", level=3),
    mcq("What are the three main stages of RLHF, in order?",
        ["Supervised fine-tuning -> reward model -> RL against that reward",
         "Reward model -> RL against that reward -> supervised fine-tuning",
         "Supervised fine-tuning -> RL against that reward -> reward model",
         "RL against that reward -> supervised fine-tuning -> reward model"], 0,
        "Ask what each stage needs from the one before it.",
        "Supervised fine-tuning on demonstrations teaches the format; the reward model learns from human preference pairs to predict which answer people prefer; RL (e.g. PPO) then nudges the LLM towards high-reward answers. All of this happens after self-supervised pre-training.",
        diagram="""
pretrained LLM -> SFT -> sample answers -> humans rank
                                              |
          RL (PPO) <---- reward model <-------+
""",
        topic="rlhf", level=3),
    tf("DPO (Direct Preference Optimization) trains on the same human preference pairs as RLHF but skips the separate reward model and the RL loop, using a classification-style loss instead.", True,
       "Same data, simpler training loop?",
       "DPO shows the RLHF objective can be optimised directly on preference pairs. It's simpler and more stable to run, which is why many open models use it or its variants.",
       topic="rlhf", level=3),
    out("import numpy as np\n# 3 labelling functions vote per row: 1=spam, 0=ham, -1=abstain\nvotes = np.array([[1, 1, -1], [0, 1, 0], [-1, -1, 1], [-1, -1, -1]])\nlabels = []\nfor row in votes:\n    v = row[row != -1]\n    labels.append(int(np.bincount(v).argmax()) if v.size else -1)\nprint(labels)",
        ["[1, 0, 1, -1]", "[1, 1, 1, -1]", "[1, 0, -1, -1]", "[1, 0, 1, 0]"], 0,
        "Ignore abstentions; a row where everyone abstains stays unlabelled.",
        "Weak supervision: cheap, noisy rules ('contains a payment link' -> spam) vote, and a combiner (here majority vote) produces training labels. Rows with no votes stay unlabelled (-1).",
        analogy="Like several flaky but independent health checks: one alone is unreliable, a vote across them is much better.",
        topic="label-strategy", level=3),
    mcq("A medical startup can afford expert labels for only 2,000 of its 200,000 scans. Which plan gets the most out of the budget?",
        ["Label a seed set, then the scans the model is least sure of",
         "Label a seed set, then the scans the model is most sure of",
         "Label 2,000 random scans in one go, then train the model",
         "Label the 2,000 newest scans in one go, then train the model"], 0,
        "Which labels teach the model the most?",
        "This is active learning. Uncertain examples sit near the decision boundary, where labels change the model most, so they usually teach more than random ones; labels for scans it is already sure of add little. Keep a random labelled test set too: actively chosen examples are not representative for evaluation.",
        analogy="Like a code reviewer spending time on the risky diffs, not the typo fixes.",
        topic="label-strategy", level=3),
    mcq("An app wants to (1) detect unusual login attempts with no labelled attacks, then (2) once analysts have reviewed a few thousand alerts, improve detection. Which sequence of learning types fits?",
        ["Anomaly detection first, then a supervised classifier",
         "A supervised classifier first, then anomaly detection",
         "Clustering first, then dimensionality reduction",
         "Reinforcement learning first, then clustering"], 0,
        "What do you have on day 1, and what do you have later?",
        "Start without labels (unsupervised anomaly scores), and use the analysts' reviews as labels for a supervised model later. Real systems often move from unsupervised to supervised as labels pile up.",
        topic="scenarios", level=3),
    mcq("A code-completion tool logs whether developers accept a suggestion (press Tab) or keep typing. The team wants to use these logs to improve suggestions. What kind of learning signal is this?",
        ["Implicit feedback on the suggestions it chose to show",
         "Supervised labels that hold the correct code each time",
         "Self-supervised labels taken from the code that follows",
         "Unlabelled data with no hint about what users prefer"], 0,
        "What does a missing Tab press tell you, and what doesn't it tell you?",
        "Accept/ignore says how users reacted to one shown option, not what the right answer was. It is noisy and biased by what was shown, so teams treat it like bandit/preference data (rewards, pairwise wins) rather than ground-truth labels.",
        topic="scenarios", level=3),

    # ============================================================ more L4
    mcq("A team predicts customer satisfaction on a 1-5 scale. Plain multiclass classification treats 'predicted 1, actual 5' as just as wrong as 'predicted 4, actual 5'. What is the better framing?",
        ["Ordinal: use regression, and measure with MAE",
         "Multilabel: use five yes/no outputs, and measure with F1",
         "Clustering: use five groups, and measure with silhouette",
         "Binary: predict 5 or not 5, and measure with accuracy"], 0,
        "Which framing knows that 4 lies between 3 and 5?",
        "Ordinal targets carry order that multiclass loss ignores. Regression (then rounding) or an ordinal model uses it, and MAE punishes far misses more than near ones. Report both MAE and per-class results.",
        diagram="""
actual = 5
 predict 4:  |----|          error 1 (close)
 predict 1:  |----------------|  error 4 (far)
 multiclass loss treats both as just 'wrong'
""",
        topic="supervised", level=4),
    mcq("A multilabel tagger uses one independent yes/no classifier per tag. Tags 'python' and 'pandas' almost always appear together. What does this design miss, and what helps?",
        ["It misses links between tags; classifier chains can use them",
         "It misses rare tags; one softmax over all tags can find them",
         "It misses items with two tags; a multiclass model allows them",
         "It misses the tags' order; an ordinal model can respect it"], 0,
        "Each classifier looks at the item alone. What can't it see?",
        "Binary relevance (one model per label) is simple and strong, but it can't use label co-occurrence. Classifier chains (earlier predictions feed later models) or one network with a shared body and one output per label capture it.",
        topic="supervised", level=4),
    out("import numpy as np\nfrom sklearn.cluster import KMeans\nfrom sklearn.metrics import silhouette_score\nfrom sklearn.datasets import make_blobs\nXb, _ = make_blobs(n_samples=300, centers=3, cluster_std=0.5, random_state=0)\nXn = np.random.default_rng(0).uniform(size=(300, 2))\nfor Z in (Xb, Xn):\n    lab = KMeans(n_clusters=3, n_init=10, random_state=0).fit_predict(Z)\n    print(round(silhouette_score(Z, lab), 1))",
        ["0.7\n0.4", "0.4\n0.7", "1.0\n0.0", "0.7\n0.7"], 0,
        "Silhouette is near 1 for tight, well-separated clusters.",
        "Real blobs score about 0.7; uniform noise still gets 3 clusters and a non-zero score (about 0.4). A silhouette is a relative hint, not a yes/no test that groups exist. Check stability across seeds and whether the groups mean something to the business.",
        topic="unsupervised", level=4),
    mcq("You run PCA on raw customer features: 'annual income in rupees' (values in lakhs) and 'number of logins per week' (0-50). The first component is almost exactly 'income'. Why?",
        ["Income has the largest variance, and PCA follows variance",
         "Income is the first column, and PCA starts from that one",
         "Income predicts logins best, and PCA ranks by prediction",
         "Income has the fewest outliers, and PCA avoids outliers"], 0,
        "Change rupees to lakhs: would the first component change?",
        "PCA finds directions of maximum variance. Unscaled, the feature with the biggest numbers wins regardless of meaning. Standardising before PCA puts features on equal footing. Unsupervised methods depend heavily on these choices.",
        topic="unsupervised", level=4),
    mcq("Contrastive models like CLIP learn by pulling matching (image, caption) pairs together. Why do they need many negatives (non-matching pairs) in each batch?",
        ["They stop it from giving every item the same vector",
         "They supply the class labels that people wrote",
         "They let it generate new images from a caption",
         "They keep the batch balanced between the classes"], 0,
        "What's the laziest way to make every pair 'similar'?",
        "If the loss only rewarded similarity, outputting a constant vector would win (collapse). Negatives force the model to separate things. That's why contrastive training uses big batches (or tricks like momentum encoders).",
        diagram="""
 img_dog  <-pull->  'a dog'
    |
  push apart
    |
 'a car', 'a pizza', ... (negatives)
""",
        topic="semi-self", level=4),
    mcq("Self-supervised pre-training on web text gives an LLM broad skills. Which limitation comes directly from where the labels came from?",
        ["It learns to continue text the way the web does, errors included",
         "It learns only the facts that people have checked and labelled",
         "It learns grammar from the text, but no facts about the world",
         "It learns to refuse any prompt that isn't found on the web"], 0,
        "What counts as a 'correct' next token in this objective?",
        "The objective rewards plausible continuation, not being correct or helpful, so falsehoods, biases and toxic patterns are learned too. That gap is what instruction tuning and preference tuning (RLHF/DPO) try to close.",
        topic="semi-self", level=4),
    mcq("Chess rewards only arrive at the end: win, lose or draw. What is the core difficulty this creates for an RL agent?",
        ["Credit assignment: which of the moves caused the result?",
         "Reward hacking: how can it win without playing well?",
         "Distribution shift: will the next opponent play like this?",
         "Overfitting: has it memorised the games it trained on?"], 0,
        "Only one number arrives, after 40 moves. What do you do with it?",
        "With delayed rewards the agent must spread credit backwards over many actions. Value functions, discounting and bootstrapped updates (like TD learning) exist to solve exactly this.",
        diagram="""
move 1 -> move 2 -> ... -> move 40 -> WIN (+1)
   ?        ?                 ?
which moves deserve the credit?
""",
        topic="rl", level=4),
    mcq("A recommender is trained only on logs of what it previously showed and what got clicked. Why is this closer to an RL/bandit problem than plain supervised learning?",
        ["It gets feedback only on the items it chose to show",
         "It gets feedback as clicks, which are not real labels",
         "It gets feedback on all items, but only a day later",
         "It gets feedback from users who never saw the items"], 0,
        "What would you need to know about the items left out of the logs?",
        "Its own past choices decide which data it sees (partial feedback): items never shown have no clicks to learn from. Without exploration the system keeps confirming its own choices. Bandit methods and off-policy evaluation handle this.",
        topic="rl", level=4),
    mcq("In RLHF, the LLM is optimised to get high scores from a learned reward model. Why is a KL penalty (staying close to the original model) added?",
        ["To stop it exploiting flaws in the reward model",
         "To stop it memorising the human preference pairs",
         "To make each RL update cheaper to compute",
         "To make its answers longer and more detailed"], 0,
        "The reward model is only a proxy for human judgement.",
        "Push hard on a learned proxy and the policy finds its blind spots (reward hacking): verbose, flattering or odd text that scores high, while general ability is lost. The KL term keeps the policy near the SFT model, where the reward model is reliable.",
        analogy="Like optimising only for a linter score: push hard enough and you get code that passes the linter but is worse.",
        topic="rlhf", level=4),
    out("reward, beta = 2.0, 0.1\nlog_ratio = 5.0   # log p_policy(answer) - log p_reference(answer)\nprint(reward - beta * log_ratio)",
        ["1.5", "2.0", "2.5", "-3.0"], 0,
        "The further the policy drifts, the more is subtracted.",
        "The RLHF objective is roughly reward - beta * KL. A high reward from an answer the reference model finds unlikely gets penalised: 2.0 - 0.1 * 5 = 1.5. Larger beta = stay closer to the original model.",
        question="The KL-penalised reward used in RLHF. What does this print?",
        topic="rlhf", level=4),
    tf("Because RLHF optimises for what human raters prefer, it can make a model more sycophantic, agreeing with the user or sounding confident even when that isn't correct.", True,
       "Do raters always prefer the correct answer, or sometimes the pleasing one?",
       "The reward reflects rater preferences, which can favour agreeable, confident or long answers. That's a known side effect; mitigations include better rater guidelines, targeted evals and mixing in correctness checks.",
       topic="rlhf", level=4),
    mcq("A team trains a model on labels produced by an active-learning loop and then reports accuracy on the actively selected examples it labelled. Why is that number misleading?",
        ["They were picked for being hard, so they aren't typical",
         "They were picked at random, so they contain easy cases",
         "They were labelled by experts, so the labels are too clean",
         "They were labelled last, so the model hasn't seen them"], 0,
        "How were those examples picked?",
        "Active selection biases the labelled pool toward the decision boundary, so it doesn't look like real traffic. The model was also trained on these rows. The pool is great for training and terrible as a test set: always label an independent random sample for evaluation.",
        analogy="Like measuring app speed only on the slowest endpoints you picked to optimise: the number says nothing about typical traffic.",
        topic="label-strategy", level=4),
    mcq("Weak supervision combines several noisy rules that each label part of the data. Why not simply train on the output of the single most accurate rule?",
        ["Together the rules cover more cases and cancel some errors",
         "Together the rules cover fewer cases but make no errors",
         "Together the rules remove the need for a labelled test set",
         "Together the rules train faster than a single rule would"], 0,
        "What does the best rule say about rows it doesn't fire on?",
        "Each rule is precise on a slice; together they cover more, and they make different mistakes. A label model estimates each rule's accuracy (and how rules correlate) and weights the votes. The end model then generalises beyond the rules, but you still need a small hand-labelled test set.",
        topic="label-strategy", level=4),
    mcq("A team fine-tunes all layers of a large pretrained model on 300 examples with a high learning rate. Training accuracy hits 100% but the model is now worse on general inputs than before. What happened?",
        ["Overfitting, plus forgetting of its pretrained knowledge",
         "Underfitting, plus a learning rate too low to change it",
         "Negative transfer, as the 300 examples were off-topic",
         "Data leakage, as general inputs were in the 300 examples"], 0,
        "What do big steps on 300 examples do to billions of weights?",
        "Large updates on tiny data memorised the 300 examples and overwrote general knowledge (catastrophic forgetting). With tiny data, freeze most layers or use parameter-efficient methods (LoRA, adapters) with a small learning rate. Keep a general-ability eval to catch forgetting.",
        analogy="Like force-pushing a quick hotfix over main: it passes your one test and wipes out work that was already there.",
        topic="transfer", level=4),
    mcq("You need to decide for a payments product: what is the most important reason a generative LLM classifier (prompted with labels) might lose to a small discriminative model trained on 100,000 labelled payments?",
        ["The small model was trained on this exact task and data",
         "The small model needs no labels, so it learns from more data",
         "The LLM can write text, but it can't output a class label",
         "The LLM has more weights, so it overfits the short prompt"], 0,
        "What did each model see before it met its first live payment?",
        "With abundant in-domain labels, a discriminative model that targets p(label given input) directly usually wins on accuracy, calibration, latency and cost. LLM prompting wins when labels are scarce, classes change often, or inputs need world knowledge.",
        topic="gen-disc", level=4),
    mcq("A product for detecting fraudulent sellers combines: embeddings pre-trained with self-supervision, clustering to find seller rings, a supervised classifier on investigated cases, and a bandit that decides which flagged sellers to investigate. What is the main reason to include the bandit?",
        ["To get labels for borderline sellers as well as top-scored ones",
         "To group the sellers into rings before they are investigated",
         "To replace the classifier once enough cases are investigated",
         "To learn the seller embeddings without using any labels"], 0,
        "What will the classifier learn from next month?",
        "Investigations create the classifier's training labels. Looking only at the top-scored sellers (pure exploitation) creates a blind spot; a bandit trades a few 'less likely' investigations for information, which keeps the classifier learning. Combining learning types is normal in real products.",
        diagram="""
self-sup embeddings -> clustering (rings)
         |
         v
  supervised scorer -> bandit picks cases -> investigators
         ^                                       |
         +--------------- new labels ------------+
""",
        topic="scenarios", level=4),
]
