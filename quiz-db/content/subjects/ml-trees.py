from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-trees"

TOPICS = [
    ("impurity", "How a tree scores a split"),
    ("reg-trees", "Regression trees"),
    ("pruning", "Stopping and pruning"),
    ("instability", "Why a single tree is unstable"),
    ("bagging", "Bagging and out-of-bag error"),
    ("random-forest", "Random forests"),
    ("boosting", "Boosting: AdaBoost and gradient boosting"),
    ("boost-knobs", "The knobs of boosted trees"),
    ("importance", "Feature importance and its traps"),
    ("vs-linear", "Trees vs linear models"),
]

LESSONS = {
    "impurity": lesson(
        "A tree grows by asking one yes/no question at a time. To pick the question it needs a score for "
        "\"how mixed are the labels in this group?\". That score is called impurity, and you can compute it by hand.",
        ["A node is a group of training rows. It is pure when every row has the same label, and impure when the labels are mixed.",
         "Gini impurity is 1 minus the sum of the squared class shares. With shares 0.5 and 0.5 it is 0.5 (the worst for two classes); for a pure node it is 0.",
         "Entropy measures the same thing in bits: minus the sum of share x log2(share). A 50/50 node has entropy 1, a pure node 0.",
         "A split is scored by the weighted average impurity of its two children, where each child's weight is its share of the rows.",
         "Gain = parent impurity - weighted child impurity. The tree tries every feature and threshold and keeps the largest gain."],
        example="""
def gini(yes, no):
    n = yes + no
    return 1 - (yes / n) ** 2 - (no / n) ** 2

print(gini(10, 10))            # 0.5   an even mix
print(gini(20, 0))             # 0.0   pure
print(round(gini(7, 3), 2))    # 0.42
# split 20 rows into (7 yes, 3 no) and (3 yes, 7 no)
after = 0.5 * gini(7, 3) + 0.5 * gini(3, 7)
print(round(gini(10, 10) - after, 2))   # 0.08  the gain
""",
        trap="Picking a split because one child is perfectly pure. The score is a weighted average: a pure child "
             "holding 1 row out of 100 hardly counts if the other 99 rows stay as mixed as before."),
    "reg-trees": lesson(
        "A regression tree predicts a number, such as a rent or a delivery time. It works like a "
        "classification tree, but \"mixed\" now means \"the target values in this group are far apart\".",
        ["The spread of the targets in a node is measured by their variance: the average squared distance from the node's mean.",
         "The tree keeps the split whose two children have the smallest weighted variance, so rows with similar targets end up together.",
         "A leaf predicts one number for every row that lands in it: the mean of the training targets in that leaf.",
         "So the predictions form steps, not a slope: two rows that land in the same leaf always get the same number.",
         "A leaf mean always lies between the smallest and largest training target, so a tree never predicts beyond what it has seen."],
        example="""
import numpy as np
y = np.array([10, 12, 50, 52])   # rents, small flats first
print(y.var())                      # 401.0
left, right = y[:2], y[2:]          # split: small | big
print(left.mean(), right.mean())    # 11.0 51.0
print(left.var(), right.var())      # 1.0 1.0
# variance fell from 401 to 1: a very good split
# every small flat is predicted 11, every big one 51
""",
        trap="Expecting the tree to follow a trend past the data. Ask about a flat bigger than any it has seen and "
             "it answers with the mean of the last leaf, the same as for the biggest flat in training."),
    "pruning": lesson(
        "Left alone, a tree keeps splitting until every leaf is pure, which usually means it has memorised the "
        "training rows, noise included. Stopping rules and pruning keep it small enough to generalise.",
        ["Depth is the number of questions on the longest path from the root to a leaf. A tree of depth d has at most 2 to the power d leaves.",
         "Pre-pruning stops growth early: a maximum depth, a minimum number of rows needed to split a node, or a minimum number of rows in each leaf.",
         "Post-pruning grows the full tree first and then cuts back the branches that do not pay for themselves.",
         "Cost-complexity pruning scores a tree as training error + alpha x number of leaves. A bigger alpha makes leaves costlier, so the best tree is smaller.",
         "Training error always prefers the biggest tree, so depth, leaf size and alpha are chosen on validation data or by cross-validation."],
        example="""
cost = training error + alpha * number of leaves

tree     error  leaves   alpha=0.01   alpha=0.05
big      0.05     12       0.17         0.65
medium   0.09      5       0.14         0.34
tiny     0.20      2       0.22         0.30

alpha=0.01 picks medium; alpha=0.05 picks tiny
""",
        lang="text",
        trap="Reading 100% training accuracy as a good sign. An unpruned tree reaches it on almost any data, even "
             "random labels, by giving odd rows a leaf of their own. Judge the tree on rows it has not seen."),
    "instability": lesson(
        "Train a tree, change a few rows, train again: you may get a very different tree. Knowing why explains "
        "both why single trees are risky to trust and why forests exist.",
        ["High variance means the fitted model changes a lot when the training data changes a little.",
         "A tree picks each split by a narrow contest. When two features score almost the same, a handful of rows decides the winner.",
         "Splits are stacked: once the top question changes, every group below it holds different rows, so every later split changes too.",
         "A deep tree has many small leaves, each an average over a few rows, so its predictions swing most. A shallow tree is steadier but cruder.",
         "Two different-looking trees can be about equally accurate, so the structure of one tree is weak evidence about the real world."],
        example="""
1000 rows                    the same rows minus 10

    income < 40k ?               age < 30 ?
     /         \\                 /        \\
 age < 30 ?   city ?        income ?    debt ?

Both score about the same on new data,
but they tell two different stories.
""",
        lang="text",
        trap="Presenting one tree's top split as \"the most important factor\". On a slightly different sample another "
             "feature may win the root. Check whether the split survives resampling before telling the story."),
    "bagging": lesson(
        "Bagging turns one shaky model into a steady one: train many copies on slightly different data and "
        "combine their answers. It also gives a free estimate of test error, the out-of-bag error.",
        ["A bootstrap sample draws n rows from an n-row table with replacement: a row can be picked twice, and some rows are not picked at all.",
         "Each tree is trained on its own bootstrap sample. For classification the trees vote; for regression their predictions are averaged.",
         "Averaging keeps the trees' typical answer and shrinks their scatter: n independent models with variance s2 average to variance s2 / n.",
         "On average about 63% of the distinct rows land in a bootstrap sample. The rest, about 37%, are out-of-bag (OOB) for that tree.",
         "OOB error predicts each row using only the trees that never trained on it, so it behaves like a validation score without a separate split."],
        example="""
import numpy as np
rng = np.random.default_rng(0)
rows = np.arange(8)
bag = rng.choice(rows, size=8, replace=True)
print(sorted(bag.tolist()))   # [0, 0, 0, 2, 2, 4, 5, 6]
oob = sorted(set(rows.tolist()) - set(bag.tolist()))
print(oob)                    # [1, 3, 7]
# this tree trains on the bag and can be tested on 1, 3, 7
""",
        trap="Thinking a bootstrap sample is a smaller subset. It has as many rows as the original table; what "
             "changes is that some rows repeat and others are missing."),
    "random-forest": lesson(
        "A random forest is bagging with one extra trick that makes the trees disagree more. That disagreement "
        "is what lets their mistakes cancel when you average them.",
        ["Bagged trees trained on the same table look alike: if one feature is very strong, almost every tree splits on it first.",
         "Look-alike trees make the same mistakes, and a mistake that every tree shares does not average away.",
         "A random forest lets each split choose only from a small random subset of the features, drawn afresh at every split.",
         "Each tree becomes a little weaker, but the trees become less correlated, and the average improves.",
         "With correlation rho between trees, the variance of the average cannot go below rho x (variance of one tree), however many trees you add."],
        example="""
9 features, one very strong ("income")

bagging:        every split may use all 9
                -> nearly every tree starts with income
random forest:  each split sees 3 random features
                -> income is on offer in 1 split out of 3
                -> other features get a turn, trees differ
""",
        lang="text",
        trap="Believing the features are drawn once per tree. They are drawn again at every split, so a tree can "
             "still use every feature somewhere; it just cannot use the strongest one everywhere."),
    "boosting": lesson(
        "Boosting builds a strong model from many weak ones, added one after another. Each new small tree is "
        "trained on what the model so far still gets wrong.",
        ["A weak learner is a model only a little better than guessing, such as a stump: a tree with a single split.",
         "Gradient boosting starts from a constant (the mean). A residual is actual minus predicted: the error still left for each row.",
         "Each round fits a small tree to the residuals and adds a fraction of its output, the learning rate, to the running prediction.",
         "The final prediction is the starting value plus the scaled outputs of all the trees, not the answer of the last tree.",
         "AdaBoost does it with row weights: rows the current model gets wrong gain weight, and a more accurate learner gets a bigger say."],
        example="""
y    = [3, 5, 10]
pred = [6.0, 6.0, 6.0]          # start: the mean of y
res  = [a - p for a, p in zip(y, pred)]
print(res)                      # [-3.0, -1.0, 4.0]
tree = [-2.0, -2.0, 4.0]        # a small tree's guess
pred = [p + 0.5 * t for p, t in zip(pred, tree)]
print(pred)                     # [5.0, 5.0, 8.0]
# closer to y; the next tree fits the new residuals
""",
        trap="Boosting with big, fully grown trees. The first tree already fits the training rows exactly, the "
             "residuals become zero and the later trees have nothing to learn. Boosting wants small trees."),
    "boost-knobs": lesson(
        "A boosted model has a few settings that pull against each other. Knowing what each one trades lets "
        "you tune with a plan instead of a grid of guesses.",
        ["The learning rate scales how much of each new tree is added. Small values take careful steps and usually generalise better.",
         "A round adds one more tree. A smaller learning rate needs more rounds to reach the same training fit.",
         "Tree depth sets how many features one tree can combine: depth 1 looks at one feature at a time, depth 3 can combine up to three.",
         "Early stopping watches the loss on validation data and stops once it has not improved for a set number of rounds.",
         "Subsampling trains each tree on a random part of the rows (or columns), which adds variety, speeds up training and reduces overfitting."],
        example="""
round   train loss   validation loss
  50      0.40          0.45
 100      0.30          0.38
 150      0.22          0.36   <- best: keep 150 trees
 200      0.15          0.37
 250      0.10          0.40   <- overfitting

training loss keeps falling; validation loss turns
""",
        lang="text",
        trap="Lowering the learning rate and leaving the number of rounds unchanged. Each step is now smaller, the "
             "model stops before it has learned the pattern, and the \"safer\" setting simply underfits."),
    "importance": lesson(
        "Feature importance answers \"what did the model lean on?\". It is the first chart people ask for, and "
        "also one of the easiest to misread.",
        ["Impurity importance adds up, for each feature, the impurity reduction of every split that used it, weighted by the rows reaching that split.",
         "The values are scaled to add up to 1, so they are shares. A feature that no split used gets 0.",
         "Impurity importance is measured on training rows and favours features with many distinct values, which offer many places to split.",
         "Permutation importance shuffles one column in held-out data and records how much the score drops. No drop means the model did not need it.",
         "Importance says how much the model used a feature. It gives neither the direction of the effect nor proof of cause."],
        example="""
impurity importance       permutation importance
(from training splits)    (on held-out rows)
  user_id   0.55            user_id   0.00
  income    0.30            income    0.21
  age       0.15            age       0.08

user_id helped the trees memorise training rows;
on new rows it is worth nothing.
""",
        lang="text",
        trap="Two features that carry the same information (a price in rupees and the same price in dollars). Shuffle one and the model "
             "reads the other, so both can look unimportant even though the information is vital."),
    "vs-linear": lesson(
        "Trees and linear models fail in opposite places. Knowing where each one is strong tells you which to "
        "try first and what to check before trusting it.",
        ["A tree split only asks whether a value is above or below a threshold, so only the order of the values matters. Scaling a feature changes nothing.",
         "For the same reason one extreme value in a feature does not drag a tree the way it tilts a fitted line.",
         "A tree finds interactions without help: a split lower down applies only inside one branch, which is an \"if A and B\" rule.",
         "A linear model draws one straight boundary or slope; a tree builds box-shaped regions and needs many steps to imitate a slope.",
         "A linear model continues its slope outside the training range. A tree cannot: it repeats the value of its last leaf."],
        example="""
train on x = 1, 2, 3, 4   with   y = 10, 20, 30, 40
then ask for x = 8

linear model:  y = 10 * x            -> 80
tree:          last leaf (x = 4)     -> 40

inside 1..4 both are right; outside it,
only the line continues the trend
""",
        lang="text",
        trap="Using a tree model to forecast something that keeps growing, such as monthly users. Every future "
             "month gets a value near the highest level seen in training, so the forecast goes flat."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ impurity
    mcq("A decision tree talks about the \"impurity\" of a node (a node is a group of training rows). What does impurity measure?",
        ["How mixed the class labels are among the rows in that node",
         "How many of the node's rows have a missing value in some feature",
         "How far the node sits from the root, counted in questions asked",
         "How many features the tree has not yet used above that node"], 0,
        "Think of a jar of red and blue marbles: when is it \"impure\"?",
        "Impurity is about the labels: 0 when every row in the node has the same class, highest when the classes are evenly mixed. A tree splits to make it fall.",
        analogy="A jar holding only red marbles is pure. A jar that is half red, half blue is as impure as two colours can get.",
        topic="impurity", level=1),
    out("def gini(counts):\n    n = sum(counts)\n    return 1 - sum((c / n) ** 2 for c in counts)\n\nprint(gini([4, 0]), gini([3, 1]))   # [yes, no] counts",
        ["0.0 0.375", "1.0 0.375", "0.0 0.25", "0.0 0.75"], 0,
        "Shares for the second node are 3/4 and 1/4. Square each, add, subtract from 1.",
        "All four rows alike: 1 - 1 = 0.0. For [3, 1]: 1 - (0.5625 + 0.0625) = 0.375. 0.25 is just the minority share, and 0.75 the majority share.",
        topic="impurity", level=1),
    fill("A node in which every training row has the same label has impurity 0. Such a node is called ____.",
         "pure",
         "The opposite of mixed.",
         "A pure node needs no further questions: every row in it already has one label, so Gini and entropy are both 0.",
         topic="impurity", level=1),
    mcq("A node has 5 'yes' and 5 'no' rows. Which split does a Gini-based tree prefer?",
        ["Split Y, because its weighted impurity is lower",
         "Split X, because one of its children is fully pure",
         "Neither, because both leave some rows misclassified",
         "Split X, because its two children differ most in size"], 0,
        "A child's impurity counts in proportion to how many rows it holds.",
        "X: 0.1 x 0 + 0.9 x 0.494 = 0.444. Y: 0.5 x 0.32 + 0.5 x 0.32 = 0.32. Y is lower, so Y wins. The pure child of X holds 1 row out of 10 and barely moves the average.",
        diagram="""
Split X                     Split Y
left : 1 yes, 0 no          left : 4 yes, 1 no
right: 4 yes, 5 no          right: 1 yes, 4 no
Gini : 0.0 and 0.494        Gini : 0.32 and 0.32
""",
        analogy="One student scoring 100 does not lift a school's average much when the other 99 students score 50.",
        topic="impurity", level=2),
    out("from math import log2\n\ndef entropy(counts):\n    n = sum(counts)\n    return -sum(c / n * log2(c / n) for c in counts if c)\n\nparent = entropy([4, 4])\nchildren = 0.5 * entropy([3, 1]) + 0.5 * entropy([1, 3])\nprint(parent, round(parent - children, 3))",
        ["1.0 0.189", "1.0 0.811", "0.5 0.189", "1.0 0.5"], 0,
        "A 50/50 node has entropy 1 bit. A 3-to-1 node has entropy about 0.811.",
        "Parent: 1.0 bit. Each child (3 to 1) has entropy 0.811, so the weighted child entropy is 0.811 and the information gain is 1.0 - 0.811 = 0.189. 0.811 is what is left, not what was gained.",
        topic="impurity", level=2),
    out("xs = [3, 1, 3, 7, 5]          # one feature, five rows\nu = sorted(set(xs))\nmids = [(a + b) / 2 for a, b in zip(u, u[1:])]\nprint(mids)",
        ["[2.0, 4.0, 6.0]", "[2.0, 3.0, 4.0, 6.0]", "[1, 3, 5, 7]", "[2.0, 2.0, 5.0, 6.0]"], 0,
        "Only places where the sorted value actually changes can separate rows.",
        "The distinct values are 1, 3, 5, 7, so there are three places to cut: 2.0, 4.0, 6.0. The repeated 3 adds no new threshold: no cut can separate two equal values.",
        question="A tree tries a threshold halfway between each pair of neighbouring distinct values. Which thresholds does this print?",
        topic="impurity", level=2),
    fill("Entropy is highest when all classes are equally likely. For a node with 4 classes, each holding a quarter of the rows, the entropy is ____ bits.",
         "2",
         "Each term is 0.25 x log2(0.25), and there are four of them.",
         "log2(1/4) = -2, so each term contributes 0.25 x 2 = 0.5 and four terms give 2 bits. With k equally likely classes the entropy is log2(k).",
         topic="impurity", level=2),
    tf("For a node with two classes, Gini impurity can never be larger than 0.5.", True,
       "Try the most mixed node you can think of.",
       "With shares p and 1 - p, Gini = 2p(1 - p), which peaks at p = 0.5 with the value 0.5. With more classes the ceiling is higher (1 - 1/k).",
       topic="impurity", level=2),
    out("def gini(c):\n    n = sum(c)\n    return 1 - sum((k / n) ** 2 for k in c)\ndef error(c):\n    return 1 - max(c) / sum(c)\ndef after(f, left, right):\n    n = sum(left) + sum(right)\n    return round((sum(left) * f(left) + sum(right) * f(right)) / n, 3)\n\nA, B = ([3, 1], [1, 3]), ([2, 4], [2, 0])   # parent: 4 yes, 4 no\nprint(after(error, *A), after(error, *B))\nprint(after(gini, *A), after(gini, *B))",
        ["0.25 0.25\n0.375 0.333", "0.25 0.25\n0.375 0.375", "0.25 0.333\n0.375 0.333", "0.25 0.25\n0.333 0.375"], 0,
        "error = share of rows a majority vote in the node gets wrong. Count the wrong rows for A and for B.",
        "Both splits leave 2 of 8 rows wrong, so misclassification error cannot tell them apart. Gini prefers B (0.333 < 0.375) because B creates a pure child. This is why trees grow with Gini or entropy, not with error rate.",
        diagram="""
              parent: 4 yes, 4 no

 split A                      split B
 left : 3 yes, 1 no           left : 2 yes, 4 no
 right: 1 yes, 3 no           right: 2 yes, 0 no
""",
        topic="impurity", level=3),
    mcq("You switch a classification tree's split criterion from Gini to entropy. What usually happens?",
        ["Most splits stay the same and accuracy barely moves",
         "The tree becomes much deeper, since entropy is in bits",
         "Accuracy improves clearly, since entropy is more exact",
         "The tree stops overfitting, since logs damp the noise"], 0,
        "Plot both against the share of class 1: how different are the two curves?",
        "Gini and entropy are both zero for pure nodes and peak at an even mix, with very similar shapes, so they rank most candidate splits alike. Depth and leaf-size settings matter far more than this choice.",
        topic="impurity", level=3),
    mcq("A table of 1,000 loan rows includes `application_id`, unique for every row. An ID3-style tree makes a multiway split: one branch for each value of a categorical column (unlike the two-way splits of CART and scikit-learn). It scores this column by information gain. What happens, and what is the right reading?",
        ["It gets the maximum gain, yet predicts nothing for new rows",
         "It gets zero gain, because an ID is unrelated to the label",
         "It gets the maximum gain, so IDs should be kept as features",
         "It gets a small gain, in proportion to the label imbalance"], 0,
        "What does each of the 1,000 branches contain?",
        "Each branch holds one row, so every child is pure and the gain equals the whole parent entropy: the best possible score. But a new application has an unseen ID, so the split is pure memorisation. Gain ratio (C4.5), two-way splits and held-out checks exist to counter this bias towards many-valued features.",
        diagram="""
                 application_id ?
     /        /        |         \\          \\
  id=1      id=2     id=3   ...  id=999    id=1000
  1 row     1 row    1 row       1 row     1 row
  pure      pure     pure        pure      pure
""",
        topic="impurity", level=4),

    # ------------------------------------------------------------------ reg-trees
    mcq("A regression tree predicts a number, such as the rent of a flat. When it looks for a split, what is it trying to achieve?",
        ["Children whose target values are close to each other",
         "Children that contain exactly the same number of rows",
         "Children whose feature values are as far apart as possible",
         "Children in which every row has an identical feature value"], 0,
        "If a leaf will answer with one number for all its rows, which rows should share a leaf?",
        "A leaf gives one answer for all its rows, so the tree groups rows with similar targets. It measures this with the variance of the targets in each child and picks the split that lowers it most.",
        analogy="Sorting flats into price bands: a band is useful when the flats inside it cost about the same.",
        topic="reg-trees", level=1),
    out("from sklearn.tree import DecisionTreeRegressor\nX = [[1], [2], [3], [10], [11], [12]]\ny = [5, 6, 7, 20, 21, 22]\nt = DecisionTreeRegressor(max_depth=1, random_state=0).fit(X, y)\nprint(t.predict([[2], [11]]).tolist())",
        ["[6.0, 21.0]", "[6.0, 20.0]", "[6, 21]", "[13.5, 13.5]"], 0,
        "max_depth=1 means one split and two leaves. What does each leaf answer with?",
        "The one split separates the small x values from the large ones. Each leaf predicts the mean of its training targets: (5 + 6 + 7) / 3 = 6.0 and (20 + 21 + 22) / 3 = 21.0.",
        diagram="""
              one split on x
             /              \\
   y: 5, 6, 7            y: 20, 21, 22
   leaf answers ?        leaf answers ?
""",
        topic="reg-trees", level=1),
    tf("A regression tree with 4 leaves can output at most 4 different numbers, whatever input you give it.", True,
       "What does a leaf store?",
       "Each leaf stores one value, the mean of its training targets, and every input ends in exactly one leaf. Four leaves, four possible answers.",
       analogy="A courier rate card with 4 weight slabs: whatever the parcel, the charge is one of 4 amounts.",
       topic="reg-trees", level=1),
    out("import numpy as np\ny = np.array([2, 4, 6, 20, 22, 24])     # targets, sorted by the feature\nleft, right = y[:3], y[3:]\nparent = y.var()\nchildren = 0.5 * left.var() + 0.5 * right.var()\nprint(round(float(parent - children), 3))",
        ["81.0", "83.667", "2.667", "78.333"], 0,
        "The mean of all six is 13. The two halves have means 4 and 22.",
        "Parent variance: (121 + 81 + 49) x 2 / 6 = 83.667. Each half has variance 8/3 = 2.667. The reduction is 83.667 - 2.667 = 81.0: this split removes almost all of the spread.",
        question="A regression tree scores a split by how much it reduces the variance of the targets. What does this print?",
        topic="reg-trees", level=2),
    out("import numpy as np\nfrom sklearn.tree import DecisionTreeRegressor\nX = np.arange(8).reshape(-1, 1)        # 0, 1, ..., 7\ny = np.arange(8)                       # y = x exactly\nt = DecisionTreeRegressor(max_depth=2, random_state=0).fit(X, y)\nprint(sorted(set(t.predict(X).tolist())))",
        ["[0.5, 2.5, 4.5, 6.5]", "[0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]", "[1.5, 5.5]", "[0.0, 2.0, 4.0, 6.0]"], 0,
        "Depth 2 allows at most four leaves. Which rows share a leaf, and what does the leaf answer?",
        "Depth 2 gives four leaves holding the pairs (0,1), (2,3), (4,5), (6,7), and each predicts its pair's mean. Even for a perfect straight line the tree can only answer in steps.",
        topic="reg-trees", level=2),
    fill("Plot the predictions of a one-feature regression tree against that feature. The curve is flat inside each leaf and jumps at each threshold, so its shape is a ____ function.",
         "step",
         "Think of a staircase.",
         "One constant per leaf gives flat pieces joined by jumps: a step (piecewise-constant) function. More leaves make smaller steps, but never a slope.",
         diagram="""
 y |            ______
   |      _____|
   |  ___|
   |_|
   +--------------------- x
""",
         topic="reg-trees", level=2),
    out("y = [1, 1, 1, 9, 9, 20]          # targets, sorted by the feature\n\ndef sse(v):                      # squared error around the mean\n    m = sum(v) / len(v)\n    return sum((a - m) ** 2 for a in v)\n\nfor k in (3, 5):                 # cut after the first k rows\n    print(k, round(sse(y[:k]) + sse(y[k:]), 1))",
        ["3 80.7\n5 76.8", "3 76.8\n5 80.7", "3 0.0\n5 76.8", "3 80.7\n5 0.0"], 0,
        "After a cut at 3 the left side is perfect, but what is left on the right? And the other way round at 5?",
        "Cut at 3: left [1, 1, 1] costs 0, right [9, 9, 20] costs 80.7. Cut at 5: right [20] costs 0, left costs 76.8. The tree prefers 5: it spends its split fencing off the single extreme value, because squared error punishes big misses hardest.",
        topic="reg-trees", level=3),
    out("from sklearn.tree import DecisionTreeRegressor\nX = [[0], [0], [0], [0]]        # no split is possible: one leaf\ny = [1, 2, 3, 100]\na = DecisionTreeRegressor().fit(X, y)\nb = DecisionTreeRegressor(criterion=\"absolute_error\").fit(X, y)\nprint(a.predict([[0]]).tolist(), b.predict([[0]]).tolist())",
        ["[26.5] [2.5]", "[26.5] [26.5]", "[2.5] [26.5]", "[2.5] [2.5]"], 0,
        "Which single number minimises squared error? Which minimises absolute error?",
        "Squared error is minimised by the mean (106 / 4 = 26.5), absolute error by the median (2.5). One extreme target drags a mean-based leaf a long way; a median-based leaf hardly notices it.",
        topic="reg-trees", level=3),
    mcq("A regression tree was trained on last year's flat prices, which ranged from 20 to 90 lakh. This year every flat costs 15% more, and the tree is used unchanged. What will its predictions for this year's flats look like?",
        ["Too low for nearly every flat, and never above 90 lakh",
         "About 15% higher, because the tree follows the trend",
         "Too low only for flats that now cost above 90 lakh",
         "Wrong in both directions, with no systematic bias"], 0,
        "Each leaf stores a mean of last year's prices. What happened to the leaves when the market moved?",
        "Nothing in the tree moved: each leaf still holds last year's mean, so a flat is predicted at the old level, about 13% under its new price, and no prediction can exceed the largest training target, 90 lakh. A tree cannot follow a level it has not seen. Retrain on recent sales, or predict the price relative to a current price index.",
        topic="reg-trees", level=3),
    mcq("A tree predicts annual income, where a few rows are 100 times larger than the typical one. A colleague trains on log(income) and converts back with exp. What should you watch for?",
        ["exp of the mean log is below the mean income, so totals come out low",
         "exp of the mean log is above the mean income, so totals come out high",
         "The splits are identical either way, so the transform changes nothing",
         "Trees cannot be trained on a log target, since the leaves need raw units"], 0,
        "A leaf now stores the mean of the logs. Compare exp(mean of logs) with the mean itself for 1 and 100.",
        "Training on the log stops a few huge incomes from dominating the squared error, which usually gives better splits. But a leaf then holds the mean of log values, and exp of that is the geometric mean, which is below the arithmetic mean (for 1 and 100: 10 versus 50.5). Predicted totals are biased low unless corrected.",
        topic="reg-trees", level=4),

    # ------------------------------------------------------------------ pruning
    mcq("A decision tree is allowed to grow until every leaf is pure. Why is that usually a problem?",
        ["It ends up with tiny leaves that fit noise in the training rows",
         "It ends up too shallow to separate the classes from each other",
         "It refuses to give a prediction for rows it has not seen before",
         "It uses each feature only once and ignores the remaining ones"], 0,
        "What must a leaf look like for an odd, mislabelled row to be classified \"correctly\"?",
        "To make every leaf pure the tree gives unusual rows their own small leaves, so it learns the accidents of the training set as if they were rules. Training accuracy is perfect, accuracy on new rows is worse.",
        analogy="A student who memorises last year's answer key scores 100% on last year's paper and struggles with new questions.",
        topic="pruning", level=1),
    fill("Depth counts the questions on the longest path from the root to a leaf. Each question splits a group in two, so a tree of depth 3 has at most ____ leaves.",
         "8",
         "One question gives 2 groups, two questions give 4.",
         "Every level can double the number of groups: 2, 4, 8. A depth-d tree has at most 2 to the power d leaves, which is why a depth limit caps the tree's size so firmly.",
         diagram="""
            [root]              depth 0
           /      \\
        [ ]        [ ]          depth 1
       /   \\      /   \\
     [ ]   [ ]  [ ]   [ ]       depth 2
""",
         topic="pruning", level=1),
    tf("Pre-pruning stops a tree from growing past some limit, while post-pruning grows the full tree first and then removes branches.", True,
       "\"Pre\" and \"post\" refer to when the cutting happens relative to growing.",
       "Pre-pruning uses stopping rules such as a maximum depth or a minimum leaf size. Post-pruning (for example cost-complexity pruning) looks at the finished tree and cuts branches that add size without enough gain.",
       topic="pruning", level=1),
    out("from sklearn.tree import DecisionTreeClassifier\nX = [[1], [2], [3], [4], [5], [6]]\ny = [0, 1, 1, 0, 0, 0]\nt = DecisionTreeClassifier(random_state=0).fit(X, y)\nprint(t.get_n_leaves(), t.get_depth())",
        ["3 2", "2 1", "6 3", "4 2"], 0,
        "Draw the labels in a row: 0 | 1 1 | 0 0 0. How many cuts make every group pure?",
        "With no limits the tree splits until every leaf is pure. Two cuts do it: first at 3.5 (the right side becomes all 0), then at 1.5 on the left. Two cuts give 3 leaves, and the longest path asks 2 questions.",
        diagram="""
 x:       1    2    3    4    5    6
 label:   0    1    1    0    0    0
""",
        topic="pruning", level=2),
    out("from sklearn.tree import DecisionTreeClassifier\nX = [[1], [2], [3], [4], [5], [6]]\ny = [0, 0, 0, 0, 0, 1]\nfree = DecisionTreeClassifier(random_state=0).fit(X, y)\nsafe = DecisionTreeClassifier(min_samples_leaf=2, random_state=0).fit(X, y)\nprint(round(free.score(X, y), 3), round(safe.score(X, y), 3))",
        ["1.0 0.833", "1.0 1.0", "0.833 1.0", "0.833 0.833"], 0,
        "`min_samples_leaf=2` forbids any leaf that would hold a single row. Where does the lone 1 have to go?",
        "The free tree puts the last row in a leaf of its own and scores 6/6. With at least 2 rows per leaf the lone 1 must share a leaf with a 0. That leaf is a 1-1 tie, which goes to the first class, 0, so the training score is 5/6 = 0.833. That is the point: one odd row no longer gets its own rule.",
        diagram="""
 x:       1    2    3    4    5    6
 label:   0    0    0    0    0    1
""",
        topic="pruning", level=2),
    mcq("A tree trained on 1,000 rows has 420 leaves. Training accuracy is 100%, test accuracy is 71%. What is the most sensible first step?",
        ["Limit the depth or the leaf size, tuned by cross-validation",
         "Let the tree grow deeper, so that it can learn the harder rows",
         "Standardise every feature, so that the splits become comparable",
         "Move test rows into training until the two accuracies agree"], 0,
        "420 leaves for 1,000 rows: how many rows does a typical leaf hold?",
        "Leaves of two or three rows and a 29-point gap say the tree memorised the training set. Make it simpler (smaller depth, larger minimum leaf, or pruning) and pick the setting on validation folds. Scaling does nothing to a tree, and moving test rows destroys the only honest measurement.",
        topic="pruning", level=2),
    out("def cost(error, leaves, alpha):\n    return error + alpha * leaves\n\nfor alpha in (0.005, 0.02):\n    big = cost(0.10, 8, alpha)       # 8 leaves, 10% training error\n    small = cost(0.16, 2, alpha)     # 2 leaves, 16% training error\n    print(alpha, \"big\" if big < small else \"small\")",
        ["0.005 big\n0.02 small", "0.005 small\n0.02 big", "0.005 big\n0.02 big", "0.005 small\n0.02 small"], 0,
        "Work out both costs at each alpha: each leaf adds alpha to the bill.",
        "alpha = 0.005: big 0.10 + 0.04 = 0.14, small 0.16 + 0.01 = 0.17, so big wins. alpha = 0.02: big 0.26, small 0.20, so small wins. Raising alpha makes every leaf dearer until the extra accuracy no longer pays for them.",
        question="Cost-complexity pruning keeps the tree with the lowest (training error + alpha x leaves). What does this print?",
        analogy="A phone plan where each add-on costs a fixed fee: you keep an add-on only if it saves you more than the fee.",
        topic="pruning", level=3),
    fill("A branch with 5 leaves has training error 0.10. Collapsing it into a single leaf raises the error to 0.18. With cost = error + alpha x leaves, the two cost the same when alpha = ____ (a decimal).",
         "0.02",
         "Set 0.10 + 5 x alpha equal to 0.18 + 1 x alpha.",
         "4 x alpha = 0.08, so alpha = 0.02: the extra error per leaf removed. Below 0.02 the branch is worth keeping, above it the branch is cut. Pruning removes the branches with the smallest such alpha first.",
         topic="pruning", level=3),
    mcq("You want to choose the pruning strength alpha for a tree. Why can the training error not make that choice?",
        ["It is lowest for the unpruned tree, whatever the data",
         "It is identical for every alpha, pruned or unpruned",
         "It is lowest for the smallest tree, whatever the data",
         "It changes at random each time the tree is refitted"], 0,
        "What does removing a branch do to the fit on the rows the branch was built from?",
        "Pruning can only keep or worsen the fit on the training rows, so training error always votes for alpha = 0. The useful question is which alpha does best on unseen rows, and cross-validation answers it.",
        topic="pruning", level=3),
    mcq("A tree with `max_depth=6` was tuned on 10,000 rows. The table grows to 10 million rows and the settings are reused. What is the likely problem, and a better way to limit the tree?",
        ["It now underfits; limit by a minimum row count per leaf instead",
         "It now overfits; lower the depth in proportion to the extra rows",
         "Nothing changes; the best depth does not depend on the row count",
         "It now overfits; switch off all limits so that the leaves get purer"], 0,
        "At depth 6 there are at most 64 leaves. How many rows sit in each one now?",
        "With 64 leaves and 10 million rows each leaf averages over 150,000 rows: far more data than needed for a stable estimate, so real structure is being ignored. More data supports a bigger tree. A minimum row count per leaf (an absolute number, not a share of the rows, which would freeze the tree's size again) lets the tree keep splitting while every leaf stays well populated, so its size follows the data. Either way, re-tune on the new table.",
        topic="pruning", level=4),

    # ------------------------------------------------------------------ instability
    mcq("People say a single decision tree has \"high variance\". What does that mean in plain words?",
        ["A small change in the training rows can give a very different tree",
         "The tree's predictions are spread over a very wide range of values",
         "The tree is too simple to capture the pattern in the training rows",
         "The features given to the tree are measured on very different scales"], 0,
        "Here \"variance\" is about what happens when you train again on slightly different data.",
        "Variance here means sensitivity to the particular sample: retrain on slightly different rows and the tree, and its predictions, change a lot. Being too simple is the opposite problem, called bias.",
        analogy="A witness whose story changes each time you ask is hard to rely on, even if each version sounds confident.",
        topic="instability", level=1),
    tf("If two features are almost equally good for the first split, a handful of training rows can decide which one the tree picks.", True,
       "The tree takes the best score, however small the margin.",
       "The tree keeps whichever split scores best, even if it wins by 0.001. Adding or removing a few rows can flip such a narrow contest, and the tree then starts from a different question.",
       topic="instability", level=1),
    mcq("Each call gives the weighted Gini of a split (lower is better) from the (yes, no) counts of its two children. The code prints `0.32 0.286` and then `0.178 0.296`. What does that show?",
        ["Removing one row changed the root from feature B to feature A",
         "Removing one row made both features worse than they were before",
         "Feature A is the better root both before and after the removal",
         "Feature B is the better root both before and after the removal"], 0,
        "In each printed line the first number is feature A and the second is feature B.",
        "Before: B wins (0.286 < 0.32). After one 'yes' row is removed: A wins clearly (0.178 < 0.296). One row out of ten changed the very first question, and with it everything below.",
        code="def gini(y, n):\n    t = y + n\n    return 1 - (y / t) ** 2 - (n / t) ** 2\ndef split(l, r):\n    nl, nr = sum(l), sum(r)\n    return round((nl * gini(*l) + nr * gini(*r)) / (nl + nr), 3)\n\n# 10 rows (5 yes, 5 no):   feature A        feature B\nprint(split((4, 1), (1, 4)), split((5, 2), (0, 3)))\n# one 'yes' row removed (it sat in A's right child, B's left child)\nprint(split((4, 1), (0, 4)), split((4, 2), (0, 3)))",
        topic="instability", level=2),
    mcq("Two trees are trained on almost the same rows, but they choose different root questions. Why do they then differ everywhere below the root as well?",
        ["Each child now holds different rows, so later splits are chosen on different data",
         "The second tree deliberately avoids repeating any question that the first tree asked",
         "The random seed is redrawn at every level, so lower splits are picked by chance alone",
         "A feature used at the root is no longer available to any of the nodes underneath it"], 0,
        "Which rows reach the left child depends on the question asked above it.",
        "A tree is a chain of dependent choices. Change the root question and the groups reaching the next level are different sets of rows, so the best split for each is different too. An early change spreads to the whole tree.",
        diagram="""
tree 1:   salary < 6L ?          tree 2:   tenure < 2y ?
           /        \\                      /       \\
   rows with      rows with        rows with     rows with
   low salary     high salary      short tenure  long tenure
   (split these   (split these     (different groups, so
    next)          next)            different next splits)
""",
        analogy="Take a different first turn on a road trip and every later turn is made on a different road.",
        topic="instability", level=2),
    tf("Training the same kind of tree on far more rows tends to make its top splits more stable from one sample to the next.", True,
       "How noisy is an impurity estimate from 100 rows compared with one from 100,000?",
       "The impurity of each candidate split is estimated from the rows. More rows mean less sampling noise in those estimates, so near-ties at the top are settled the same way more often. The small leaves deep down stay noisy.",
       topic="instability", level=2),
    mcq("The code refits two trees on 30 resamples of the same 200 rows: a fully grown tree, and a tree that must keep at least 30 rows in every leaf. For each it measures how much the prediction at 10 fixed inputs varies across the refits, and averages over the inputs. It prints `0.242 0.079`. What do the two numbers say?",
        ["The fully grown tree's predictions swing about three times as much",
         "The fully grown tree's predictions are about three times as accurate",
         "The tree with large leaves is the less stable of the two models here",
         "The two trees give predictions that are about 0.16 apart on average"], 0,
        "`np.std` over the 30 refits measures spread, not error.",
        "Each number is the standard deviation of a model's prediction at a fixed input across resamples, averaged over 10 inputs: 0.242 for the fully grown tree, 0.079 for the one with large leaves. That spread is variance in action: a leaf holding one or two rows changes with every resample, a leaf of 30 hardly does. It says nothing yet about accuracy: the steadier tree is also the cruder one.",
        code="import numpy as np\nfrom sklearn.tree import DecisionTreeRegressor\nrng = np.random.default_rng(0)\nx = rng.uniform(0, 1, 200); y = x + rng.normal(0, 0.3, 200); X = x.reshape(-1, 1)\ngrid = np.linspace(0.05, 0.95, 10).reshape(-1, 1)     # 10 inputs to predict\nfull, big = [], []\nfor _ in range(30):\n    i = rng.integers(0, 200, 200)               # resample the rows\n    for leaf, store in ((1, full), (30, big)):\n        t = DecisionTreeRegressor(min_samples_leaf=leaf, random_state=0)\n        store.append(t.fit(X[i], y[i]).predict(grid))\nprint(round(float(np.std(full, axis=0).mean()), 3), round(float(np.std(big, axis=0).mean()), 3))",
        topic="instability", level=3),
    tf("Limiting the depth of a tree lowers its variance, and the price is usually a higher bias.", True,
       "Fewer, larger leaves: what gets steadier and what gets cruder?",
       "A shallow tree has large leaves, each an average over many rows, so it changes little between samples (lower variance). But it can represent only a coarse pattern (higher bias). Tuning depth is choosing a point on that trade-off.",
       topic="instability", level=3),
    mcq("Two trees built on two resamples of one dataset have clearly different structure, yet almost the same test accuracy. What should you conclude?",
        ["One tree's structure is not a reliable story about the data",
         "One of the two trees must contain a bug in the way it was trained",
         "The test set is too small to separate a good tree from a bad one",
         "The features are all irrelevant, so any split works equally well"], 0,
        "Many different sets of questions can carve the data into similar regions.",
        "Different trees can describe nearly the same prediction function, especially when features are correlated and can stand in for one another. Accuracy is stable here; the explanation is not. Before presenting \"the rules\", check which splits survive resampling.",
        topic="instability", level=3),
    mcq("A lender retrains one decision tree every week on a rolling window and uses it to approve loans. Accuracy is steady, but about 8% of repeat applicants get a different decision each week although nothing about them changed. What is the best explanation and response?",
        ["Tree variance: measure the decision churn and switch to an averaged model",
         "Data drift: the applicants did change, so retrain daily to follow them faster",
         "Random seeds: fix the seed, and the weekly trees will agree with each other",
         "Underfitting: remove the depth limit so that each applicant is fitted exactly"], 0,
        "The training rows differ a little every week even if the seed is the same.",
        "Each week's window differs by a few percent of rows, and a single tree can change its splits on that alone, so people near a threshold flip. A fixed seed does not help because the data, not the seed, changed. Averaging many trees or using larger leaves reduces the churn, and churn itself should be measured alongside accuracy.",
        topic="instability", level=4),
    mcq("A scoring tree splits on `credit_score < 700`. Two applicants are identical except that one has 699 and the other 700, and they get very different risk scores. A reviewer calls it a bug. What is the accurate reply?",
        ["It is how a tree works: its output jumps at thresholds, and averaging many trees softens that",
         "It is a real bug: a correctly trained tree changes its output smoothly as a feature changes",
         "It is caused by unscaled features: standardising the credit score would remove the jump",
         "It is a sign of too little depth: a deeper tree has no jumps between neighbouring values"], 0,
        "What does a tree's prediction look like as one feature slides upwards?",
        "A tree's output is constant inside a leaf and jumps at each threshold, so two nearly identical inputs on opposite sides get different answers. A deeper tree only adds more jumps. An ensemble places thresholds at many slightly different values, so its average changes in many small steps. If smooth behaviour is required by policy, say so when choosing the model.",
        diagram="""
 risk score
   |___________
   |           |
   |           |
   |           |______________
   +-----------+-------------- credit score
              700
""",
        topic="instability", level=4),

    # ------------------------------------------------------------------ bagging
    mcq("A table has 1,000 rows. You draw a bootstrap sample from it: 1,000 draws, each time putting the row back before the next draw. What does the sample look like?",
        ["1,000 rows, with some rows repeated and some missing",
         "1,000 rows, each original row appearing exactly once",
         "About 630 rows, each original row at most one time",
         "500 rows, picked at random without any repeats"], 0,
        "Because the row goes back, it can be drawn again.",
        "Drawing with replacement keeps the sample the same size as the table, but some rows are picked two or three times and others not at all. Each tree in a bagged model gets its own such sample.",
        analogy="Pick a card, note it, put it back and shuffle; after 52 picks your list has 52 entries, with some cards twice and some never.",
        topic="bagging", level=1),
    out("votes = [1, 0, 1, 1, 0]            # five trees classify one email\nprint(max(set(votes), key=votes.count))\nprices = [10, 14, 12]              # three trees price one flat\nprint(sum(prices) / len(prices))",
        ["1\n12.0", "0\n12.0", "1\n14", "3\n36"], 0,
        "Classification: the most common answer. Regression: the average.",
        "Three of five trees say 1, so the vote is 1. For a number, the bagged prediction is the average: (10 + 14 + 12) / 3 = 12.0.",
        topic="bagging", level=1),
    fill("Any one row is left out of about 37% of the bootstrap samples. In a bagged model of 200 trees, a row's out-of-bag prediction is therefore made by about ____ trees.",
         "74",
         "Only the trees that did not train on the row take part.",
         "0.37 x 200 = 74. Each row is judged by its own subset of roughly a third of the trees, which is why OOB estimates need a reasonable number of trees before they settle down.",
         topic="bagging", level=2),
    out("print(round((1 - 1 / 10) ** 10, 3), round((1 - 1 / 1000) ** 1000, 3))",
        ["0.349 0.368", "0.9 0.999", "0.651 0.632", "0.1 0.001"], 0,
        "One draw misses a given row with chance 1 - 1/n. There are n draws.",
        "Missing the row on every one of n draws has chance (1 - 1/n) to the power n: 0.349 for 10 rows, 0.368 for 1,000, close to 1/e. So about 37% of rows are left out of each bootstrap sample and about 63% get in.",
        question="A bootstrap sample makes n draws from n rows. The chance that one particular row is never drawn is (1 - 1/n) to the power n. What does this print?",
        topic="bagging", level=2),
    out("bags = [[0, 1, 1], [2, 2, 0], [1, 2, 2]]   # rows drawn by tree 0, 1, 2\nfor row in range(3):\n    print(row, [t for t, bag in enumerate(bags) if row not in bag])",
        ["0 [2]\n1 [1]\n2 [0]", "0 [0, 1]\n1 [0, 2]\n2 [1, 2]", "0 [0]\n1 [1]\n2 [2]", "0 [1]\n1 [0]\n2 [2]"], 0,
        "For each row, list the trees whose bag does not contain it.",
        "Row 0 is missing only from tree 2's bag, row 1 only from tree 1's, row 2 only from tree 0's. The out-of-bag prediction for a row uses just those trees, because they never saw it during training.",
        question="Three trees, three rows. For each row this prints the trees that are out-of-bag for it (they did not train on it). What does it print?",
        topic="bagging", level=2),
    fill("The average of n independent predictions, each with variance s2, has variance s2 / n. If 25 independent trees each have prediction variance 100, their average has variance ____.",
         "4",
         "Divide by the number of trees.",
         "100 / 25 = 4. Averaging keeps the trees' typical answer and shrinks the scatter around it. Real trees are not fully independent, so the true gain is smaller than this ideal.",
         analogy="One thermometer reading wobbles; the average of 25 readings wobbles much less.",
         topic="bagging", level=2),
    tf("Each tree in a bagged model trains on as many rows as the original table, but on fewer distinct rows.", True,
       "Same number of draws; what do repeats do to the number of different rows?",
       "A bootstrap sample has n rows, but repeats take the place of rows that were never drawn: only about 63% of the distinct rows appear. Each tree sees a slightly thinner, differently weighted version of the data.",
       topic="bagging", level=2),
    mcq("A random forest of fully grown trees scores 1.00 on its own training rows and 0.84 out-of-bag (OOB). A colleague says the 16-point gap proves the forest is badly overfitted and wants to shrink the trees until the two scores agree. What is the right reading?",
        ["The 1.00 is expected from fully grown trees; the OOB score is the one to judge by",
         "The gap is the amount of overfitting; shrink the trees until both scores agree",
         "The OOB score is too low to trust, since each row is scored by too few trees",
         "The 1.00 is the honest score, since it uses every row and every single tree"], 0,
        "Which of the two scores is measured on rows the scoring trees never trained on?",
        "Fully grown trees reproduce the rows they were trained on, so a forest's training score sits near 1.0 on almost any data, noisy labels included, and says nothing about new rows. The OOB score uses, for each row, only the trees that never saw it, so it behaves like a validation score. Choose the tree size by what raises the OOB or validation score, not by closing the gap.",
        topic="bagging", level=3),
    mcq("You bag 200 ordinary linear regressions on a large, clean table. Test error is almost the same as for one linear regression. Why?",
        ["A linear fit barely changes between resamples, so there is little variance to average away",
         "A linear fit cannot be trained on a bootstrap sample, because repeated rows break the maths",
         "Bagging only works for classification, where the models can vote instead of being averaged",
         "200 models are too few; the gain from bagging appears only after several thousand of them"], 0,
        "Bagging averages away the differences between the fitted models. How different are they here?",
        "Bagging reduces variance. A linear regression on plenty of data is a stable learner: every bootstrap sample gives nearly the same coefficients, so the average is the same line. Bagging pays off for unstable learners such as deep trees.",
        topic="bagging", level=3),
    mcq("A table has about 20 rows per customer, and rows of one customer are near-copies of each other. A random forest reports an OOB accuracy of 96%, but accuracy on brand-new customers is 81%. What went wrong?",
        ["A row's near-copies were in the bag, so OOB tested memory of known customers",
         "OOB always overstates accuracy by about 15 points, whatever the data looks like",
         "The forest had too few trees, so most rows never received an OOB prediction",
         "OOB rows are drawn with replacement, so the same row was scored several times"], 0,
        "A row is out-of-bag for a tree. Were the same customer's other rows out too?",
        "Bootstrap sampling draws rows, not customers. When a row is out-of-bag, its 19 near-twins are mostly in the bag, so the tree has in effect seen it. OOB then measures recall of known customers. With grouped data, validate by holding out whole groups.",
        diagram="""
 customer 7:    row a    row b    row c    row d
 tree 12:       in bag   in bag   OOB      in bag
""",
        analogy="Being tested on a question after practising three almost identical ones at home: a high mark shows memory, not skill.",
        topic="bagging", level=4),

    # ------------------------------------------------------------------ random-forest
    mcq("A random forest is bagging with one extra ingredient. What is it?",
        ["Each split may choose only from a random subset of the features",
         "Each tree is trained on the errors left by the tree built before it",
         "Each tree is pruned back to a single split after it has been grown",
         "Each feature is rescaled at random before every tree is trained"], 0,
        "The extra randomness is about which columns a split is allowed to look at.",
        "Like bagging, every tree gets a bootstrap sample of rows. In addition, each split may pick only among a few randomly chosen features, which makes the trees differ more. Training on the previous tree's errors is boosting, a different method.",
        diagram="""
 all features:   age   income   city   debt   tenure
 split 1 sees:         income          debt
 split 2 sees:   age            city
 split 3 sees:                  city          tenure
""",
        topic="random-forest", level=1),
    mcq("Why do 100 trees that all look alike help less than 100 trees that differ?",
        ["Look-alike trees make the same mistakes, which then do not cancel out",
         "Look-alike trees take far longer to train than trees that differ a lot",
         "Look-alike trees cannot vote, since they never disagree on any class",
         "Look-alike trees each use a different scale for the same feature"], 0,
        "Averaging removes errors that point in different directions.",
        "Averaging cancels errors that differ from tree to tree. If every tree is wrong in the same way on the same rows, the average is wrong too. A forest therefore works at making its trees different.",
        analogy="Asking 100 people who all read the same wrong news story gives you one opinion 100 times, not 100 opinions.",
        topic="random-forest", level=1),
    out("p, m = 16, 4      # features in total, features offered to each split\nprint(m / p)",
        ["0.25", "4.0", "0.75", "0.0625"], 0,
        "Each split is offered m of the p features, picked at random.",
        "A given feature is among the 4 offered with chance 4/16 = 0.25. In the other three quarters of the splits the strongest feature is not even a candidate, so other features get used and the trees come out different.",
        question="One feature is far stronger than the other 15. In a random forest, in what fraction of splits is it even on offer?",
        topic="random-forest", level=1),
    tf("In a random forest, the random subset of features is drawn once for each tree, and all splits of that tree must use that subset.", False,
       "When exactly is the subset redrawn?",
       "The subset is drawn afresh at every split. A tree can therefore still use any feature somewhere; it just cannot rely on the strongest one at every node. Fixing one subset per tree is a different, cruder method.",
       topic="random-forest", level=2),
    fill("If every split of a random forest is allowed to consider all the features, the only randomness left is the bootstrap sample of rows. The method is then plain ____.",
         "bagging",
         "It is the method the forest was built on top of.",
         "Random forest = bagging + a random feature subset per split. Remove the feature subsampling and bagged trees are what remain: more alike, more correlated, usually a little worse.",
         topic="random-forest", level=2),
    mcq("A random forest of 100 trees is already stable on validation data. You grow it to 1,000 trees. What is the main effect?",
        ["Prediction cost grows about 10 times, for little extra accuracy",
         "Validation accuracy keeps rising in proportion to the number of trees",
         "The forest starts to overfit, because it now has 10 times the capacity",
         "Training gets faster, because each tree has less work left to do"], 0,
        "Every prediction has to walk down every tree.",
        "The average of more trees converges: once it has settled, extra trees change little. Cost does not converge: each prediction visits all trees and each tree must be stored, so latency and memory scale with the count.",
        analogy="Adding more tasters to a panel that already agrees raises the bill, not the quality of the verdict.",
        topic="random-forest", level=2),
    mcq("Each tree in a forest has prediction variance 8, and any two trees have correlation 0.5. The variance of the average of n such trees is 0.5 x 8 + 0.5 x 8 / n. The team needs it below 3. What gets them there?",
        ["Making the trees less alike: no number of trees can go below 4",
         "Growing about 1,000 trees: the variance then falls to near 0.004",
         "Growing 16 trees: the variance then falls to 8 / 16, which is 0.5",
         "Nothing can: the variance of an average never falls below 8"], 0,
        "Which of the two terms is still there when n becomes huge?",
        "Only the second term shrinks with n. With 1,000 trees the variance is 4 + 0.004 = 4.004, and the floor is rho x s2 = 0.5 x 8 = 4. To get under 3 the correlation itself must come down (at 0.2 the floor is 1.6), which is what offering fewer features per split is for. 8 / n would hold only for independent trees.",
        diagram="""
 variance of the average
   |\\
   | \\
   |  \\___
   |      \\_______________________
   |  - - - - - - - - - - - - - - -   floor
   +-------------------------------- number of trees
""",
        topic="random-forest", level=3),
    out("from sklearn.datasets import make_regression\nfrom sklearn.ensemble import RandomForestRegressor\nX, y = make_regression(n_samples=50, n_features=4, noise=5, random_state=0)\nrf = RandomForestRegressor(n_estimators=5, max_depth=3, bootstrap=False,\n                           max_features=None, random_state=0).fit(X, y)   # all rows, all features\nprint(len({tuple(t.predict(X).round(6)) for t in rf.estimators_}))",
        ["1", "5", "50", "4"], 0,
        "With no row sampling and no feature sampling, what is left to make one tree differ from another?",
        "Every tree gets the same 50 rows and may use every feature at every split, so all five grow into the same depth-3 tree and give one set of predictions. Five copies of one model average to that model. Both kinds of randomness exist to prevent exactly this.",
        question="This forest switches off both sources of randomness. How many DIFFERENT sets of predictions do its 5 trees produce?",
        topic="random-forest", level=3),
    out("p = [0.9, 0.4, 0.4]      # three trees: probability of class 1\nvotes = sum(v > 0.5 for v in p)\nhard = int(votes > len(p) / 2)\nsoft = int(sum(p) / len(p) > 0.5)\nprint(hard, soft)",
        ["0 1", "1 1", "0 0", "1 0"], 0,
        "Count the trees above 0.5, then compute the mean of the three probabilities.",
        "Only one tree of three says class 1, so a count of votes gives 0. The mean probability is 1.7 / 3 = 0.567, so averaging gives 1: one confident tree outweighs two lukewarm ones. scikit-learn's forest classifier averages the trees' probabilities and does not count hard votes.",
        question="`hard` counts each tree's vote; `soft` averages the trees' probabilities. What does this print?",
        topic="random-forest", level=3),
    mcq("A table has 400 features, of which about 5 carry signal and the rest are noise. A random forest that offers 20 random features to each split does poorly. What is the most likely reason, and the fix?",
        ["Most splits see no useful feature, so offer more features per split",
         "Most splits see too many features, so offer fewer features per split",
         "The trees are too different, so switch off the bootstrap sampling",
         "The trees are too few, so the number of trees must be raised a lot"], 0,
        "With 5 useful features among 400, how often does a draw of 20 contain at least one?",
        "A draw of 20 from 400 contains none of the 5 useful features about three times in four, so most splits are forced to cut on noise and each tree is weak. Decorrelation is bought with tree strength; when signal is sparse, raise the features per split (or remove noise features first). More trees average weak trees but do not make them strong.",
        topic="random-forest", level=4),
    mcq("A forest of 10 fully grown trees outputs a probability of default. The risk team notices that every score is one of 0.0, 0.1, 0.2 and so on up to 1.0. Why, and what makes the scores finer?",
        ["Each pure leaf says 0 or 1, so 10 trees give 11 values; add trees or enlarge leaves",
         "Forests round each probability to one decimal place; ask for more decimal places",
         "The bootstrap repeats rows, so the trees agree too often; switch off row sampling",
         "The labels are 0 and 1, so no forest can give fractions; use a regression forest"], 0,
        "What can a leaf holding one training row say about the chance of default?",
        "A forest's probability is the average of what its trees say. A fully grown tree ends in pure leaves, which can only say 0 or 1, so 10 trees can produce just the 11 values 0/10 to 10/10. More trees give finer steps; a larger minimum leaf size lets each leaf report the share of defaults among its rows, a fraction, instead of a hard 0 or 1.",
        topic="random-forest", level=3),

    # ------------------------------------------------------------------ boosting
    mcq("Boosting is built from \"weak learners\". What is a weak learner?",
        ["A model only slightly better than guessing, like a one-split tree",
         "A model trained on too few rows to give any prediction at all",
         "A model that is perfect on the training rows but poor on new ones",
         "A model whose features were not scaled before it was trained"], 0,
        "\"Weak\" describes how well it predicts on its own.",
        "A weak learner is simple and only slightly better than chance: the usual example is a stump, a tree with one split. Boosting adds many of them, each fixing part of what the others got wrong.",
        analogy="One hint in a quiz rarely gives the answer, but twenty small hints, each ruling something out, usually do.",
        topic="boosting", level=1),
    out("y = [10, 20, 30]\npred = [20, 20, 20]        # first guess: the mean of y\nprint([a - p for a, p in zip(y, pred)])",
        ["[-10, 0, 10]", "[10, 0, -10]", "[10, 0, 10]", "[30, 40, 50]"], 0,
        "Residual = actual minus predicted, row by row.",
        "10 - 20 = -10, 20 - 20 = 0, 30 - 20 = 10. A negative residual means the guess was too high. These residuals are what the next small tree in gradient boosting is trained to predict.",
        question="A residual is the actual value minus the predicted value. What does this print?",
        topic="boosting", level=1),
    tf("After 100 rounds of gradient boosting, a prediction is made by the 100th tree alone, because it is the most refined one.", False,
       "Each tree only predicts a correction.",
       "Each tree predicts a small correction to what came before, not the target itself. The prediction is the starting value plus the scaled outputs of all 100 trees. The last tree on its own is just the final small correction.",
       analogy="Think of an essay that went through several rounds of corrections: what does the reader finally receive?",
       topic="boosting", level=1),
    out("y = [10, 20, 30]\npred = [20.0, 20.0, 20.0]            # start: the mean\ntree = [-10, 0, 10]                  # a tree that predicts the residuals\nrate = 0.5                           # learning rate\npred = [p + rate * t for p, t in zip(pred, tree)]\nprint(pred)",
        ["[15.0, 20.0, 25.0]", "[10.0, 20.0, 30.0]", "[-5.0, 0.0, 5.0]", "[25.0, 20.0, 15.0]"], 0,
        "Only half of each correction is added.",
        "New prediction = old prediction + 0.5 x the tree's output: 20 - 5, 20 + 0, 20 + 5. The model moves half-way towards the targets instead of jumping onto them; the next round works on the residuals that remain.",
        question="One round of gradient boosting adds a fraction (the learning rate) of the new tree's output. What does this print?",
        diagram="""
 prediction so far --> residuals --> small tree fits them
        ^                                    |
        +---- add rate x tree output <-------+
""",
        topic="boosting", level=2),
    out("from math import log\n\ndef say(err):                    # err = weighted share of rows it gets wrong\n    return round(0.5 * log((1 - err) / err), 3)\n\nprint(say(0.5), say(0.1))",
        ["0.0 1.099", "0.5 0.9", "1.099 0.0", "0.0 2.197"], 0,
        "At err = 0.5 the fraction inside the log is 1. At err = 0.1 it is 9, and ln 9 is about 2.197.",
        "A learner that is right half the time is a coin flip and gets a say of 0.5 x ln(1) = 0.0. One that errs on only 10% gets 0.5 x ln(9) = 1.099. In AdaBoost the more accurate a learner is, the louder its vote in the final sum.",
        question="AdaBoost gives each weak learner a \"say\" in the final vote, computed from its error. What does this print?",
        topic="boosting", level=2),
    fill("In AdaBoost every training row carries a number that says how much it counts when the next learner's error is added up. After each round this number is raised for the rows just misclassified. The number is called the row's ____.",
         "weight",
         "Rows that count more are said to be heavier.",
         "Misclassified rows get a larger weight and correctly classified rows a smaller one. The next weak learner minimises weighted error, so it is pushed towards the rows the model still gets wrong.",
         topic="boosting", level=2),
    out("from math import log, exp\nw = [0.2] * 5                        # five rows, equal weights\nwrong = [False, False, False, False, True]\nerr = sum(wi for wi, bad in zip(w, wrong) if bad)\nsay = 0.5 * log((1 - err) / err)\nw = [wi * exp(say if bad else -say) for wi, bad in zip(w, wrong)]\nw = [round(wi / sum(w), 3) for wi in w]   # rescale to add up to 1\nprint(w)",
        ["[0.125, 0.125, 0.125, 0.125, 0.5]", "[0.1, 0.1, 0.1, 0.1, 0.4]", "[0.2, 0.2, 0.2, 0.2, 0.2]", "[0.167, 0.167, 0.167, 0.167, 0.333]"], 0,
        "err = 0.2, so exp(say) = 2. Double the wrong row's weight, halve the others, then rescale.",
        "say = 0.5 x ln(4), so exp(say) = 2. The wrong row goes 0.2 -> 0.4 and each right row 0.2 -> 0.1; the total is 0.8, and dividing by it gives 0.5 and 0.125. After every AdaBoost update the misclassified rows hold exactly half of the total weight.",
        question="One AdaBoost round: the weak learner got only the last of five rows wrong. What are the new row weights?",
        diagram="""
 row:             1     2     3     4     5
 weight before:   0.2   0.2   0.2   0.2   0.2
 learner was:     right right right right WRONG
 weight after:    ?     ?     ?     ?     ?
""",
        topic="boosting", level=3),
    out("y = [1, 1, 0]                 # true classes\np = [0.9, 0.2, 0.2]           # current predicted chance of class 1\nprint([round(a - b, 1) for a, b in zip(y, p)])",
        ["[0.1, 0.8, -0.2]", "[0.1, 0.8, 0.2]", "[-0.1, -0.8, 0.2]", "[0.9, 0.2, 0.8]"], 0,
        "Subtract the predicted probability from the label, row by row.",
        "y - p gives 0.1, 0.8 and -0.2. The second row (a 1 predicted at only 0.2) has the largest value, so the next tree works hardest on it. For log loss these \"pseudo-residuals\" are the negative gradient, which is what makes boosting work for classification as well as regression.",
        question="For classification with log loss, gradient boosting fits each new tree to y - p. What does this print?",
        topic="boosting", level=3),
    out("import numpy as np\nfrom sklearn.tree import DecisionTreeRegressor\nX = np.arange(8).reshape(-1, 1)\ny = np.array([3.0, 1, 4, 1, 5, 9, 2, 6])\nfirst = DecisionTreeRegressor(random_state=0).fit(X, y)    # no depth limit\nresidual = y - first.predict(X)\nprint(float(abs(residual).max()))",
        ["0.0", "9.0", "8.0", "3.875"], 0,
        "With no limit and eight distinct x values, how many rows end up in each leaf?",
        "An unlimited tree gives each of the eight rows its own leaf and reproduces every target, so the largest residual is 0.0. A second tree would be trained on zeros. This is why boosting uses small trees: each must leave something for the next to correct.",
        question="Boosting fits each new tree to the residuals of the model so far. Here the FIRST tree is fully grown. What is left for the second tree?",
        topic="boosting", level=3),
    mcq("About 5% of the labels in a dataset are simply wrong. Why does AdaBoost tend to suffer more from this than a random forest?",
        ["It keeps raising the weight of rows it cannot fit, such as wrong labels",
         "It samples rows with replacement, so the wrong labels are drawn many times over",
         "It grows every tree to full depth, so each wrong label ends up in a pure leaf",
         "It averages its trees with equal weight, so one noisy tree can spoil the result"], 0,
        "Which rows stay misclassified round after round?",
        "A mislabelled row disagrees with its neighbours, so each sensible weak learner gets it \"wrong\" and its weight is multiplied up again and again. Later learners are then trained mostly on the noise. A forest gives every row the same chance in every tree and averages, so a few wrong labels are outvoted.",
        topic="boosting", level=4),
    mcq("Gradient boosting with squared-error loss predicts delivery times. A few rows are logged as 900 minutes because of a tracking fault, and the model's error on ordinary deliveries is poor. What is the likely cause and a standard fix?",
        ["Huge residuals dominate each new tree; use a robust loss such as Huber",
         "Huge residuals are ignored by the trees; use a higher learning rate",
         "The trees are too shallow to reach the faulty rows; use deeper trees",
         "The faulty rows have low weight; repeat them in the training table"], 0,
        "Each tree is fitted to the residuals with squared error. Which residuals matter most?",
        "With squared error the residual of a 900-minute row is enormous, so every new tree spends its splits reducing those few errors and bends the model for ordinary rows. A robust loss (absolute error or Huber) caps the pull of extreme residuals; fixing or removing the faulty rows is better still.",
        topic="boosting", level=4),

    # ------------------------------------------------------------------ boost-knobs
    mcq("In boosted trees, what does the learning rate control?",
        ["How much of each new tree's output is added to the model",
         "How many of the rows each new tree is allowed to be trained on",
         "How many splits each new tree is allowed to contain",
         "How many rounds are run before the training comes to an end"], 0,
        "It is a multiplier, usually between 0 and 1.",
        "Each new tree proposes a correction, and the learning rate scales it before it is added. With 0.1, only a tenth of each correction is applied, so the model improves in many small steps.",
        analogy="Adjusting a shower tap in small turns takes longer but does not overshoot between freezing and scalding.",
        topic="boost-knobs", level=1),
    fill("A boosted regression model adds one tree per round, and scoring a row means evaluating every tree. If one tree takes 2 microseconds, scoring one row with a 300-round model takes about ____ microseconds.",
         "600",
         "How many trees does the model hold after 300 rounds?",
         "300 rounds give 300 trees, and 300 x 2 = 600 microseconds. The number of rounds is not only a training setting: it is also what every prediction costs.",
         topic="boost-knobs", level=1),
    tf("In gradient boosting, the loss on the training rows normally keeps falling as more rounds are added, even after the model has started to overfit.", True,
       "Each round is built to reduce the error on the training rows.",
       "Every tree is fitted to what is still wrong on the training rows, so training loss goes on falling. Overfitting shows only on rows the model has not trained on, which is why the number of rounds is chosen on validation data.",
       topic="boost-knobs", level=1),
    out("residual = 10.0\nrate = 0.5\nfor _ in range(3):                 # three rounds\n    residual = residual - rate * residual\nprint(residual)",
        ["1.25", "0.0", "-5.0", "2.5"], 0,
        "Each round removes half of what is left, not half of the original.",
        "10 -> 5 -> 2.5 -> 1.25. Even with trees that predict the residual perfectly, a learning rate of 0.5 leaves (1 - 0.5) to the power 3 = 1/8 of the error after three rounds. Shrinkage trades speed for caution.",
        question="Suppose each new tree predicts the current residual perfectly, but only a fraction `rate` of it is added. How much of a residual of 10 is left after three rounds?",
        topic="boost-knobs", level=2),
    mcq("The chart shows a boosted model's loss as rounds are added. Where should training stop, and which curve tells you?",
        ["Near round 300, where the validation loss is lowest",
         "At round 500, where the training loss is lowest",
         "Near round 100, where the two curves are closest",
         "At round 500, where the two curves are furthest apart"], 0,
        "Which curve measures rows the model has not been fitted to?",
        "Training loss falls for ever, so it cannot say when to stop. Validation loss falls, bottoms out near round 300 and then rises as the model starts fitting noise. Early stopping keeps the model from the round where validation loss was best.",
        lang="text", code="""
loss
 |\\
 | \\  .                          . validation
 |  \\   .                    .
 |   \\     .   .    .    .
 |    \\___
 |        \\_____________________ training
 +----+-----+-----+-----+-----+-- rounds
     100   200   300   400   500
""",
        analogy="Revising for a test: practice-paper scores keep rising, but a fresh mock test shows when extra cramming stops helping.",
        topic="boost-knobs", level=2),
    tf("If you lower the learning rate from 0.3 to 0.03 and keep the number of rounds the same, the model may now underfit.", True,
       "Each step is ten times smaller. Does the model still get as far?",
       "Smaller steps need more of them. With the same number of rounds the model covers far less ground and may stop before it has learned the pattern. A lower learning rate goes together with more rounds, with early stopping deciding how many.",
       topic="boost-knobs", level=2),
    out("for rate in (0.5, 0.1):\n    left, rounds = 1.0, 0\n    while left >= 0.01:            # until under 1% remains\n        left *= 1 - rate\n        rounds += 1\n    print(rate, rounds)",
        ["0.5 7\n0.1 44", "0.5 7\n0.1 35", "0.5 2\n0.1 10", "0.5 44\n0.1 7"], 0,
        "After k rounds the share left is (1 - rate) to the power k. Halving is quick; losing a tenth at a time is not.",
        "With rate 0.5 the remaining error halves each round: 7 rounds reach 0.0078. With rate 0.1 it shrinks by only 10% a round, and 44 rounds are needed (0.9 to the power 44 = 0.0097). A five times smaller rate needs about six times as many rounds here, not five: the cost grows faster than the rate falls.",
        question="Each round removes a fraction `rate` of the remaining error. How many rounds until less than 1% remains?",
        topic="boost-knobs", level=3),
    out("val = [0.90, 0.70, 0.60, 0.62, 0.61, 0.65, 0.70]   # loss after round 1, 2, ...\nbest, waited = 0, 0\nfor i, v in enumerate(val):\n    if v < val[best]:\n        best, waited = i, 0\n    else:\n        waited += 1\n    if waited == 2:                # patience: 2 rounds\n        break\nprint(best + 1, i + 1)",
        ["3 5", "3 7", "3 4", "5 7"], 0,
        "After the best round, count the rounds that fail to beat it. Training stops at the second one.",
        "Round 3 (0.60) is the best. Round 4 (0.62) and round 5 (0.61) both fail to beat it, so patience runs out at round 5 and training stops. The model kept is the one from round 3: two extra rounds were the price of checking that the dip was real.",
        question="Early stopping with a patience of 2: stop once the validation loss has failed to improve for 2 rounds in a row. This prints the best round and the round where training stopped. What does it print?",
        topic="boost-knobs", level=3),
    mcq("A boosted model is set to train each tree on a random 70% of the rows instead of all of them. What is the usual effect?",
        ["Trees differ more, which often reduces overfitting and speeds up training",
         "Trees become identical, which removes the need for a learning rate",
         "Trees can no longer correct each other, so boosting turns into bagging",
         "Trees see fewer rows, so the model can no longer fit the training set"], 0,
        "It borrows an idea from bagging and adds it to boosting.",
        "Row subsampling (stochastic gradient boosting) injects randomness: each tree fits the residuals of a different sample, so the trees are less alike, the model is less tuned to particular rows and each round is cheaper. The trees are still added one after another, so it remains boosting.",
        topic="boost-knobs", level=3),
    mcq("You train with learning rate 0.01 and 200 rounds. Validation loss is still falling steadily at round 200, and early stopping never triggered. What does this tell you?",
        ["The model is still underfitted: allow it many more rounds",
         "The model is overfitted: cut the rounds to well under 200",
         "The model is at its best: validation loss can fall no further",
         "The validation set is leaking: a falling loss is suspicious"], 0,
        "Where on the validation curve are you: before the bottom or after it?",
        "A validation loss that is still going down means the bottom has not been reached. The budget of rounds ran out first. Give it more rounds (and let early stopping choose) or use a larger learning rate so that the same number of rounds goes further.",
        topic="boost-knobs", level=3),
    out("import numpy as np\nfrom sklearn.ensemble import GradientBoostingClassifier\nX = np.array([[0, 0], [0, 1], [1, 0], [1, 1]] * 10)\ny = X[:, 0] ^ X[:, 1]                  # 1 when exactly one feature is 1\nfor depth in (1, 2):\n    gb = GradientBoostingClassifier(max_depth=depth, n_estimators=50,\n                                    random_state=0).fit(X, y)\n    print(depth, gb.score(X, y))",
        ["1 0.5\n2 1.0", "1 1.0\n2 1.0", "1 0.75\n2 1.0", "1 0.5\n2 0.5"], 0,
        "A depth-1 tree looks at one feature. Does either feature on its own say anything about y?",
        "With depth-1 trees the model is a sum of one-feature pieces. Here neither feature alone tells you anything about y, so every stump is useless and 50 rounds stay at chance: 0.5. Depth 2 lets one tree ask about both features together, and the pattern is learned: 1.0. Tree depth sets how many features can interact.",
        diagram="""
 x2
  1 |   y=1     y=0
  0 |   y=0     y=1
    +----------------- x1
         0       1
""",
        topic="boost-knobs", level=4),
    mcq("Two boosted models reach the same validation loss: A uses learning rate 0.3 and 150 trees, B uses 0.01 and 6,000 trees. The model must answer each request within a few milliseconds. What is the main trade-off?",
        ["B costs about 40 times more per prediction for the same loss, so A fits the budget",
         "B is certain to be more accurate in production, so latency should be ignored here",
         "A is certain to overfit in production, because a high rate memorises the rows",
         "A and B cost the same per prediction, since both use trees of equal depth"], 0,
        "How many trees does one prediction have to walk through in each model?",
        "Every prediction evaluates every tree: 6,000 against 150 is 40 times the work and memory. Small learning rates often buy a little accuracy, but here the validation loss is equal, so the extra cost buys nothing. Choose the rate with the serving budget in mind, not only the leaderboard.",
        topic="boost-knobs", level=4),
    mcq("You tune learning rate and depth, use early stopping on a validation set, and report that set's best loss as the expected production performance. Why is that number too optimistic?",
        ["The validation set chose the settings and the round, so it is no longer unseen",
         "The validation set is smaller than the training set, so its loss is always low",
         "Early stopping removes the hardest rows from the validation set as it runs",
         "The loss is computed with the learning rate applied, which scales it down"], 0,
        "How many decisions were made by looking at that set?",
        "The stopping round and every tuned setting were picked because they did well on that validation set, so some of its noise has been fitted. Keep a third, untouched test set (or use nested cross-validation) for the number you report.",
        topic="boost-knobs", level=4),

    # ------------------------------------------------------------------ importance
    mcq("A model's feature importance for `income` is 0.40, the largest of all features. What can you conclude from that alone?",
        ["The model relied on income more than on any other feature",
         "A higher income makes the predicted outcome more likely to occur",
         "Income is what causes the outcome in the real world",
         "Removing income would lower accuracy by 40 points"], 0,
        "Importance is about use, not about direction or cause.",
        "Importance says how much the model leaned on a feature. It does not say whether more income pushes the prediction up or down, it is not proof of cause, and it is not a forecast of the accuracy lost if the feature were dropped.",
        topic="importance", level=1),
    out("gain = {\"age\": 0.3, \"city\": 0.1}     # total impurity reduction from each feature's splits\ntotal = sum(gain.values())\nprint({name: round(g / total, 2) for name, g in gain.items()})",
        ["{'age': 0.75, 'city': 0.25}", "{'age': 0.3, 'city': 0.1}", "{'age': 0.25, 'city': 0.75}", "{'age': 0.7, 'city': 0.3}"], 0,
        "Importances are shares of the total, so they add up to 1.",
        "The total reduction is 0.4. Age's share is 0.3 / 0.4 = 0.75 and city's is 0.25. Impurity importances are scaled to add up to 1, so they are relative: 0.75 means three quarters of the tree's total impurity reduction came from splits on age.",
        topic="importance", level=1),
    tf("A feature that no split of the tree uses gets an impurity importance of exactly 0.", True,
       "Importance is added up over the splits that use the feature.",
       "Impurity importance is the sum of the impurity reductions from a feature's splits. No splits, nothing to add: 0. That does not prove the feature is useless; another feature carrying the same information may have been chosen instead.",
       topic="importance", level=1),
    out("import numpy as np\nX = np.array([[1, 7], [2, 3], [8, 5], [9, 1]])\ny = np.array([0, 0, 1, 1])\npredict = lambda X: (X[:, 0] > 5).astype(int)    # the \"model\"\nbase = (predict(X) == y).mean()\nfor j in (0, 1):\n    Xp = X.copy()\n    Xp[:, j] = Xp[::-1, j]                       # scramble column j\n    print(float(base - (predict(Xp) == y).mean()))",
        ["1.0\n0.0", "0.0\n1.0", "0.5\n0.0", "0.5\n0.5"], 0,
        "The model reads only column 0. After reversing that column, which rows does it still get right?",
        "Reversing column 0 hands the large values to the rows labelled 0 and the small ones to the rows labelled 1: every prediction becomes wrong, and accuracy drops from 1.0 to 0.0, an importance of 1.0. Column 1 is never read, so scrambling it costs nothing: 0.0.",
        question="Permutation importance = score before minus score after one column is scrambled. Here the scramble simply reverses the column. What does this print?",
        diagram="""
 column 0 as given:    1   2   8   9
 column 0 scrambled:   9   8   2   1
 label y:              0   0   1   1
""",
        topic="importance", level=2),
    fill("Permutation importance measures how much a model's score on held-out rows drops after you randomly ____ the values of one column, leaving every other column as it was.",
         "shuffle",
         "The column keeps the same values, but they land on the wrong rows.",
         "Shuffling breaks the link between that column and the target while keeping its values realistic. If the score barely moves, the model did not depend on the column; a large drop means it did.",
         analogy="Swap the name tags at a meeting: if nobody is confused, nobody was reading the tags.",
         topic="importance", level=2),
    tf("Impurity importance is computed from the training rows alone, so a feature that only helped the tree memorise them can still score highly.", True,
       "On which rows were the splits, and their impurity reductions, measured?",
       "Every impurity reduction is measured on the training rows that reached the split. A split that merely fences off noise still reduces training impurity and is credited. Checking importance on held-out rows is what exposes it.",
       topic="importance", level=2),
    out("import numpy as np\nfrom sklearn.tree import DecisionTreeClassifier\nfrom sklearn.inspection import permutation_importance\nrng = np.random.default_rng(0)\nreal = rng.integers(0, 2, 600)                  # column 0: a yes/no feature\nnoise = rng.normal(size=600)                    # column 1: random numbers\ny = np.where(rng.random(600) < 0.75, real, 1 - real)   # y follows `real` 75% of the time\nX = np.c_[real, noise]\nt = DecisionTreeClassifier(random_state=0).fit(X[:300], y[:300])\npi = permutation_importance(t, X[300:], y[300:], n_repeats=20, random_state=0)\nprint(t.feature_importances_.argmax(), pi.importances_mean.argmax())",
        ["1 0", "0 0", "0 1", "1 1"], 0,
        "A yes/no column offers one place to split. A column of 300 different numbers offers 299.",
        "The unlimited tree splits once on the real feature and then dozens of times on the noise column to fit the 25% of rows that disagree, so impurity importance ranks the noise column (1) first. Permutation importance on the 300 held-out rows ranks the real feature (0) first: scrambling noise does not hurt on new rows.",
        question="The first number is the column ranked top by impurity importance, the second the column ranked top by permutation importance on held-out rows. What does this print?",
        topic="importance", level=3),
    out("import numpy as np\nfrom sklearn.ensemble import RandomForestClassifier\nrng = np.random.default_rng(0)\nx = rng.normal(size=300)\ny = (x > 0).astype(int)\nX = np.c_[x, x]                        # the same column, twice\nrf = RandomForestClassifier(n_estimators=1000, max_features=1, random_state=0).fit(X, y)\nprint(rf.feature_importances_.round(1).tolist())",
        ["[0.5, 0.5]", "[1.0, 1.0]", "[1.0, 0.0]", "[0.0, 0.0]"], 0,
        "Each split is offered one of the two columns at random, and they are equally good.",
        "The two columns are identical, so each split uses whichever it is offered, and over 1,000 trees the credit is shared almost exactly equally: 0.5 each. Importances add up to 1, so a signal spread over several correlated columns looks weaker per column than it really is. Add the twins' values together before ranking.",
        topic="importance", level=3),
    mcq("`height_cm` and `height_in` are in the same model. Permutation importance on held-out data gives both a value near zero, yet removing both columns ruins the model. What explains this?",
        ["With one column shuffled, the model still reads the height from its twin",
         "Permutation importance is unable to measure numeric columns of any kind",
         "Height is irrelevant, and removing two columns always ruins a model",
         "The held-out set was too small for any column to show a drop in score"], 0,
        "What information is lost when only one of the two columns is shuffled?",
        "Shuffling one column leaves the same information intact in the other, so the score hardly drops and each twin looks unimportant on its own. Shuffle correlated columns together as a group, or retrain without them, to see their joint value.",
        analogy="Two keys to one door: remove either one and the door still opens, so each key looks unnecessary.",
        topic="importance", level=4),
    mcq("A fully grown tree scores 100% on training rows and 67% on test rows. You compute permutation importance on the TRAINING rows and a pure-noise column comes out as important as the real feature. Why?",
        ["The tree memorised training rows through that column, so shuffling it breaks the memory",
         "Permutation importance is always wrong for trees and is only valid for linear models",
         "The noise column is in fact predictive, and the 67% test score is simply bad luck",
         "Shuffling was done with too few repeats, so the importance values are random noise"], 0,
        "What did the tree use to reach 100% on rows whose labels were partly noise?",
        "To fit every training row the tree carved the noise column into tiny intervals. On the training rows those splits really do decide the predictions, so shuffling the column wrecks the training score. On test rows the same splits are worthless, and the importance falls to about zero. Measure importance on held-out rows when the question is what generalises.",
        topic="importance", level=4),

    # ------------------------------------------------------------------ vs-linear
    mcq("Why does a decision tree give the same predictions whether `income` is in rupees or in lakhs of rupees?",
        ["A split only checks whether a value is above or below a threshold",
         "A tree standardises each feature internally before it looks for any split",
         "A tree ignores numeric features and splits only on the categorical ones",
         "A split uses distances between rows, and those are the same in any unit"], 0,
        "Change the unit: does the list of rows sorted by income change?",
        "A split sends rows left or right by comparing one feature with a threshold. Changing the unit rescales the threshold too, and the same rows go left. Models built on distances or on weighted sums of features are the ones that need scaling.",
        topic="vs-linear", level=1),
    mcq("Two models separate circles from crosses using two features. Which description of their decision boundaries is right?",
        ["Linear model: one straight line. Tree: box-shaped regions with edges along the axes",
         "Linear model: box-shaped regions. Tree: one straight line at any angle it needs",
         "Linear model: a smooth closed curve. Tree: one straight line along one axis",
         "Both draw one straight line, but the tree is allowed to tilt it more freely"], 0,
        "Each tree split is \"feature < value\": what line does that draw on the plot?",
        "A logistic regression separates the plane with a single straight line at any angle. Every tree split is a horizontal or vertical cut, so a tree builds rectangles. Boxes can wrap around odd shapes; a slanted edge has to be imitated with a staircase.",
        diagram="""
 linear model            decision tree
 x2 |  o  o  /  x        x2 |  o  o | x  x
    |  o   /  x  x          |  o  o | x  x
    |    /  x  x            |-------+
    |  /  x   x             |  x  x   x  x
    +------------ x1        +-------------- x1
""",
        topic="vs-linear", level=1),
    out("from sklearn.tree import DecisionTreeClassifier\nX1 = [[1], [2], [3], [4], [5], [6]]\nX2 = [[1], [2], [3], [4], [5], [6000]]     # one extreme value\ny = [0, 0, 0, 1, 1, 1]\nfor X in (X1, X2):\n    t = DecisionTreeClassifier(random_state=0).fit(X, y)\n    print(float(t.tree_.threshold[0]))      # where the root splits",
        ["3.5\n3.5", "3.5\n1002.5", "3.5\n3002.5", "3.5\n5.5"], 0,
        "The split goes between the last 0 and the first 1. Did those two rows move?",
        "The classes change between x = 3 and x = 4, so the threshold is their midpoint, 3.5, in both cases. Turning 6 into 6000 does not change the order of the rows, so the split stays put. The same outlier would tilt a fitted straight line badly.",
        topic="vs-linear", level=2),
    mcq("In which situation is a linear model the better first choice than a tree model?",
        ["Few rows, and a target that rises steadily with the features",
         "Many rows, and a target that depends on feature combinations",
         "Features on very different scales, some with extreme values",
         "A target that jumps suddenly once a feature passes a cut-off"], 0,
        "Which model can describe a steady slope with two numbers?",
        "A straight-line effect costs a linear model one coefficient per feature, so it learns it from little data and continues it sensibly. A tree must imitate the slope with many steps, each needing rows. Combinations, scale differences, outliers and sudden jumps are where trees are comfortable.",
        topic="vs-linear", level=2),
    tf("For a tree to learn that a discount helps only when the customer is new, you must first add the product `discount x is_new` as a feature.", False,
       "What does a split inside the \"is_new = yes\" branch apply to?",
       "A split made inside one branch applies only to the rows in that branch, so \"new customer AND discount\" appears as two stacked splits. A plain linear model is the one that needs the product term to be added by hand.",
       topic="vs-linear", level=2),
    fill("A regression tree is trained on flats priced between 10 and 90 lakh. However large or luxurious a new flat is, the tree's prediction cannot be above ____ lakh.",
         "90",
         "A leaf answers with an average of training prices.",
         "Every prediction is the mean of some training targets, and a mean cannot exceed the largest of them. The tree has no way to say \"more than anything I have seen\".",
         topic="vs-linear", level=2),
    out("import numpy as np\nfrom sklearn.tree import DecisionTreeRegressor\nfrom sklearn.linear_model import LinearRegression\nX = np.arange(10).reshape(-1, 1)          # x = 0, 1, ..., 9\ny = 2 * np.arange(10)                     # y = 2x\ntree = DecisionTreeRegressor(random_state=0).fit(X, y)\nline = LinearRegression().fit(X, y)\nprint(tree.predict([[20]]).tolist(), line.predict([[20]]).round(1).tolist())",
        ["[18.0] [40.0]", "[40.0] [40.0]", "[18.0] [18.0]", "[9.0] [40.0]"], 0,
        "x = 20 is far outside the training range. Which leaf does it fall into?",
        "The line learned y = 2x and continues it: 40.0. For the tree, x = 20 lands in the right-most leaf, the one holding x = 9, and gets that leaf's value: 18.0. Inside the training range both models are exact; outside it only the line follows the trend.",
        topic="vs-linear", level=3),
    out("from sklearn.tree import DecisionTreeRegressor\nfrom sklearn.linear_model import LinearRegression\nX = [[0, 0], [0, 1], [1, 0], [1, 1]]\ny = [0, 1, 1, 0]                 # 1 when exactly one feature is 1\nline = LinearRegression().fit(X, y)\ntree = DecisionTreeRegressor(random_state=0).fit(X, y)\nprint(abs(round(line.score(X, y), 3)), tree.score(X, y))   # R-squared on these rows",
        ["0.0 1.0", "1.0 1.0", "0.5 1.0", "0.0 0.5"], 0,
        "For the line: when feature 0 goes from 0 to 1, does y go up or down on average?",
        "On average y does not move with either feature alone, so the best line is flat at 0.5 and explains nothing: R-squared 0.0. The tree splits on one feature and then on the other inside each branch, giving each of the four rows its own leaf: 1.0. A pattern that lives only in the combination is invisible to a plain linear model.",
        topic="vs-linear", level=3),
    tf("Replacing a feature `income` (always positive) by `log(income)` changes which training rows the best split sends left and which it sends right.", False,
       "Does taking the log change the order of the incomes?",
       "log keeps the order of positive values, so every way of cutting the sorted rows in two is still available and scores exactly as before. The same split is chosen; only the threshold is written in log units. A linear model, in contrast, can change a lot under such a transform.",
       topic="vs-linear", level=3),
    mcq("A gradient-boosted tree model forecasts monthly active users for a product that has grown about 5% every month for three years. The forecast for the next 12 months is almost flat. What is the cause and a sound fix?",
        ["Trees cannot exceed the training range; forecast the monthly change",
         "Too few boosting rounds were used; train for longer on the same target",
         "The learning rate was too low; raise it so the trend can be followed",
         "Trees need scaled inputs; standardise the month number and retrain"], 0,
        "What is the largest value any leaf can hold?",
        "Every leaf value is built from training targets, so the model cannot output a level above what it has seen, and future months land in the leaves of the latest months. More rounds or a different rate do not change that. Make the target stable, for example the month-on-month change or growth rate, or fit the trend with a linear model and let the trees model what is left.",
        topic="vs-linear", level=4),
    mcq("A spam filter uses 50,000 word-count features; each message contains only a few dozen of the words. A linear model matches a random forest in accuracy and is far cheaper. Why do linear models do so well here?",
        ["Each word adds a little evidence, and a weighted sum combines thousands of them",
         "Each word must be scaled first, and only linear models are able to scale inputs",
         "Text has no interactions at all, so trees have nothing they are able to learn",
         "Forests cannot be trained on more than a few thousand features in total"], 0,
        "How many splits would a tree need to take account of 2,000 weakly useful words?",
        "In wide, sparse data the signal is spread thinly over thousands of features, each mildly informative. A linear model gives every word a weight and adds them up in one pass. A tree uses one feature per split, and most splits on a rare word separate a handful of rows from everything else, so it needs great depth and many trees to use the same evidence.",
        topic="vs-linear", level=4),
]
