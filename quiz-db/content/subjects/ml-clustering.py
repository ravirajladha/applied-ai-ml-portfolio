from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-clustering"

TOPICS = [
    ("purpose", "What clustering is for and what it cannot tell you"),
    ("distance-scaling", "Distance and scaling for clustering"),
    ("kmeans-steps", "k-means step by step and its objective"),
    ("choosing-k", "Choosing k"),
    ("init-failures", "Initialisation and failure shapes"),
    ("hierarchical", "Hierarchical clustering and linkage"),
    ("dbscan", "DBSCAN and density"),
    ("gmm-em", "Gaussian mixtures and EM"),
    ("evaluation", "Evaluating clusters without and with labels"),
    ("anomaly", "Anomaly detection"),
]

LESSONS = {
    "purpose": lesson(
        "Clustering puts similar rows into groups when nobody has told you what the groups are. It is a way "
        "to look at data, and you will use it well only if you know what its output does not prove.",
        ["A clustering algorithm returns one group number per row. The numbers have no meaning and no order until a person reads the rows in each group and names it.",
         "There is no answer key. The same rows can be grouped in several sensible ways, and which one you get depends on the features you feed in.",
         "To understand a cluster, profile it: compare the average of each feature inside the group with the other groups.",
         "A cluster describes similarity in the features you chose. It says nothing about a target (churn, fraud) that was never given to it.",
         "If you already have labelled groups and want to place new rows into them, that is classification, not clustering."],
        example="""
6 customers, two honest groupings:

by spend : {A, B, C} low      {D, E, F} high
by city  : {A, D} Pune  {B, E} Kochi  {C, F} Delhi

Neither is "the" answer. Use the features that
match the decision you want to make.
""",
        lang="text",
        trap="Reading \"the algorithm found 4 clusters\" as \"there are 4 kinds of customer\". Most algorithms return "
             "the number of groups you asked for, and different features or settings would give a different, equally "
             "tidy answer."),
    "distance-scaling": lesson(
        "Clustering groups rows that are \"close\", so everything depends on how distance is measured. A "
        "change of unit can change which rows count as neighbours.",
        ["Euclidean distance is the straight-line distance: square the difference in each feature, add them up and take the square root.",
         "Manhattan distance adds the absolute differences instead, like walking along city blocks.",
         "A feature with big numbers (rupees) outweighs one with small numbers (years), only because of its unit.",
         "Standardising gives each feature mean 0 and standard deviation 1 (a z-score), so features in different units count about equally.",
         "Do not standardise features that already share a unit, such as x and y on a map. Cosine distance compares direction and ignores length, which suits text counts."],
        example="""
import math
# [age, salary in lakh]
a, b, c = [30, 5.0], [30, 9.0], [45, 5.2]
print(round(math.dist(a, b), 2))   # 4.0    b is nearer
print(round(math.dist(a, c), 2))   # 15.0
# same people, salary in thousands of rupees
a, b, c = [30, 500], [30, 900], [45, 520]
print(math.dist(a, b))             # 400.0
print(math.dist(a, c))             # 25.0   now c is nearer
""",
        trap="Min-max scaling a feature that has one extreme value. The outlier becomes 1 and every normal value is "
             "squeezed close to 0, so that feature almost stops counting. Deal with the outlier first, or use z-scores "
             "or a robust scaler."),
    "kmeans-steps": lesson(
        "k-means is two small steps repeated. If you can do both by hand on five numbers, you can predict "
        "what it does on any data and see why it sometimes stops at a poor answer.",
        ["Start with k centres. Assignment step: each point joins the centre nearest to it.",
         "Update step: each centre moves to the mean of the points that joined it. Then assign again.",
         "Inertia is the total of the squared distances from every point to its own centre. It is the number k-means tries to make small.",
         "Neither step can raise inertia, so the loop always stops. It stops when no point changes centre.",
         "Stopping means stuck, not best: a different start can end at a lower inertia. This is called a local optimum."],
        example="""
import numpy as np
X = np.array([0, 2, 4, 20, 24.])
c = np.array([1., 5.])              # starting centres
for step in range(3):
    d = np.abs(X[:, None] - c)      # point-to-centre
    near = d.argmin(axis=1)         # assign
    c = np.array([X[near == j].mean() for j in (0, 1)])
    print(c.tolist())
# [1.0, 16.0]
# [2.0, 22.0]
# [2.0, 22.0]   nothing moved: converged
print(((X - c[near]) ** 2).sum())   # 16.0  inertia
""",
        trap="Believing that \"converged\" means \"correct\". k-means stops as soon as one more round changes nothing. "
             "That can happen with two centres sharing one real group while another centre covers two groups."),
    "choosing-k": lesson(
        "k-means cannot tell you how many groups there are: you pass k in. These are the tools for picking "
        "it, and the reason the obvious one does not work.",
        ["More centres always fit the points more closely, so inertia falls every time k grows and reaches 0 when every point is its own cluster.",
         "The elbow method plots inertia against k and looks for the k after which the drops become small.",
         "The silhouette of a point is (b - a) / max(a, b), where a is its mean distance to its own cluster and b its mean distance to the nearest other cluster.",
         "A silhouette near 1 means the point sits well inside its cluster, near 0 means it is on a border, and below 0 means another cluster is closer.",
         "The mean silhouette over all points does not keep improving with k, so its peak is a useful hint. It needs at least 2 clusters."],
        example="""
a = 1.0   # mean distance to my own cluster
b = 4.0   # mean distance to the nearest other cluster
print((b - a) / max(a, b))            # 0.75

inertia = {1: 900, 2: 300, 3: 60, 4: 50, 5: 44}
drops = [inertia[k] - inertia[k + 1] for k in (1, 2, 3, 4)]
print(drops)        # [600, 240, 10, 6]
# big drops stop after k = 3: that is the elbow
""",
        trap="Choosing the k with the lowest inertia. That is always the largest k you tried. Elbow and silhouette are "
             "hints as well, not proof: real data often has no sharp elbow, and then the purpose decides k."),
    "init-failures": lesson(
        "k-means gives a different answer from different starting centres, and it has a fixed idea of what "
        "a cluster looks like. Knowing both tells you when to distrust its output.",
        ["k-means++ picks the first centre at random and each next one with a higher chance the farther a point is from the centres already chosen, so starts are spread out.",
         "Restarts run the whole algorithm several times from different starts and keep the run with the lowest inertia. Runs with the same k can be compared this way.",
         "k-means draws a straight border halfway between two centres, so it expects round clusters of similar size and spread.",
         "It cuts a long thin group across its length, and it takes points from a big wide group to give to a small one nearby.",
         "A centre is a mean, so one far-away outlier pulls it, or takes a whole cluster for itself."],
        example="""
import numpy as np
print(np.mean([4, 5, 6]))        # 5.0
print(np.mean([4, 5, 6, 105]))   # 30.0  one outlier

# k-means with k = 2 on two long stripes:
#   . . . . .|. . . . .      it cuts left | right,
#   . . . . .|. . . . .      not top / bottom
""",
        trap="Raising the number of restarts to fix a wrong shape. Restarts only find a lower inertia. If the lowest-"
             "inertia answer is itself wrong (stripes, moons, unequal sizes), you need a different method, not more runs."),
    "hierarchical": lesson(
        "Hierarchical clustering builds a tree of merges instead of one fixed grouping. You can read the "
        "tree at any level, so you choose the number of clusters after the run, not before.",
        ["Agglomerative clustering starts with every point as its own cluster and repeatedly merges the two closest clusters. n points need n - 1 merges to become one.",
         "Linkage says how far apart two clusters are. Single uses their closest pair of points, complete their farthest pair, average the mean over all pairs.",
         "Ward linkage merges the pair that raises the total within-cluster squared distance the least, so it gives compact groups much like k-means.",
         "A dendrogram draws the merges as a tree. The height of a join is the distance at which those two clusters merged.",
         "Cutting the tree with a horizontal line gives a clustering: the number of vertical lines the cut crosses is the number of clusters."],
        example="""
height
  6 |      +----------+
    |      |          |
  2 |   +--+--+       |     cut at 4   -> 2 clusters
  1 |  +-+    |     +-+-+   cut at 1.5 -> 3 clusters
    |  A B    C     D   E
""",
        lang="text",
        trap="Using single linkage on groups joined by a few stray points. It follows the chain of near neighbours and "
             "merges the two groups early. It also needs every pairwise distance, so it does not scale to large data."),
    "dbscan": lesson(
        "DBSCAN finds clusters as crowded regions separated by empty space. It needs no k, follows any "
        "shape and leaves isolated points unassigned as noise.",
        ["`eps` is a radius. `min_samples` is how many points must lie within that radius of a point, counting itself, for the spot to count as crowded.",
         "A core point has at least `min_samples` points within `eps`. Core points within `eps` of each other belong to the same cluster.",
         "A border point is not core but lies within `eps` of a core point, so it joins that cluster. Anything else is noise and gets the label -1.",
         "The number of clusters is a result, not an input: it is however many separate crowded regions exist at that `eps`.",
         "One `eps` means one idea of crowded. If one group is tight and another is spread out, a single `eps` cannot suit both."],
        example="""
from sklearn.cluster import DBSCAN
X = [[0], [1], [2], [8], [9], [30]]
lab = DBSCAN(eps=1.5, min_samples=2).fit(X).labels_
found = set(lab.tolist()) - {-1}        # -1 means noise
print(len(found))                       # 2
print(lab.tolist().count(-1))           # 1
""",
        trap="Picking `eps` by guesswork. Too small and almost everything is noise; too large and everything merges "
             "into one cluster. Scale the features first, then look at how far each point is from its k-th nearest "
             "neighbour."),
    "gmm-em": lesson(
        "A Gaussian mixture model (GMM) describes the data as a few overlapping bell-shaped groups. It gives "
        "each point a probability of belonging to each group, not just one hard label.",
        ["Each component has a weight (its share of the points), a mean (its centre) and a covariance (its spread and tilt).",
         "The model gives each point a responsibility per component: the probability the point came from it. A point's responsibilities add up to 1.",
         "E-step: with the current components fixed, compute every point's responsibilities.",
         "M-step: recompute each component's weight, mean and covariance from all points, each point counted by its responsibility.",
         "EM repeats the two steps. The fit never gets worse from one round to the next, but like k-means it can stop at a local optimum."],
        example="""
import numpy as np
from sklearn.mixture import GaussianMixture
X = np.array([[0], [1], [2], [10], [11], [12.]])
gm = GaussianMixture(2, random_state=0).fit(X)
print(sorted(gm.means_.ravel().round(1).tolist()))
# [1.0, 11.0]
for x in (6, 3):        # one row of probabilities each
    p = gm.predict_proba([[x]])[0]
    print(sorted(p.round(2).tolist()))
# [0.5, 0.5]   6 is halfway between the two groups
# [0.0, 1.0]   3 clearly belongs to the left group
""",
        trap="Treating a 0.5 / 0.5 answer as a failure. It is the model telling you the point lies between two "
             "groups. Forcing a hard label there hides the uncertainty you asked the mixture model to report."),
    "evaluation": lesson(
        "With no answer key you cannot score a clustering the way you score a classifier. You collect "
        "evidence from several directions, and you learn which numbers can mislead.",
        ["Internal measures use only the data and the grouping. The silhouette is one: high when points are near their own cluster and far from the next.",
         "External measures compare the grouping with true labels, when you have some. Cluster names are arbitrary, so accuracy does not work.",
         "The Rand index counts pairs of points: a pair agrees if both groupings put it together, or both keep it apart.",
         "The adjusted Rand index (ARI) corrects for luck: about 0 for a random grouping, 1 for a perfect match, and it ignores cluster names.",
         "Stability is a third check: a grouping that changes a lot with a new seed or a subsample of the rows is not telling you about the data."],
        example="""
from sklearn.metrics import adjusted_rand_score as ari
truth = [0, 0, 0, 1, 1, 1]
print(ari(truth, [7, 7, 7, 3, 3, 3]))    # 1.0  new names
print(round(ari(truth, [0, 0, 1, 1, 1, 1]), 2))   # 0.32
# one row moved to the wrong group costs a lot here,
# because that row is paired with 5 others
""",
        trap="Taking a high silhouette as proof that the groups are real. Silhouette rewards round, well-separated "
             "blobs. It can score a wrong k-means split above a correct grouping of curved clusters."),
    "anomaly": lesson(
        "Anomaly detection looks for the few rows that do not behave like the rest: fraud, a failing "
        "machine, a broken sensor. Usually there are no labels, and the rare class changes how you measure.",
        ["A detector gives every row an anomaly score. A row becomes a flag only when you choose a threshold on that score.",
         "Distance-based scores call a row odd when it is far from its nearest neighbours. Density-based scores compare how crowded its area is with its neighbours' areas.",
         "An isolation forest cuts the data with random splits. An odd row gets separated from the rest in very few cuts, so a short path means a high score.",
         "Contamination is the share of rows you tell the detector to flag. It is your setting, not something learned from the data.",
         "Anomalies are rare, so accuracy is useless. Use precision (share of flags that are real) and recall (share of real anomalies that were flagged)."],
        example="""
import numpy as np
x = np.array([52, 49, 50, 51, 48, 90.])   # orders per day
score = np.abs(x - np.median(x))    # far from typical
print(score.tolist())
# [1.5, 1.5, 0.5, 0.5, 2.5, 39.5]
print(x[score > 10].tolist())       # [90.0]
print(x[score > 1].tolist())
# [52.0, 49.0, 48.0, 90.0]
# lower threshold: more flags, more false alarms
""",
        trap="Reporting accuracy. A detector that never flags anything is 99.5% accurate when 0.5% of rows are "
             "anomalies, and it has caught nothing. Ask how many real cases were found and how many flags were wasted."),
}

QUESTIONS = [
    # ---------------- purpose ----------------
    mcq("A shop runs a clustering algorithm on its customers and asks for 3 groups. What does the algorithm hand back?",
        ["A group number for each customer, with no meaning attached",
         "A name for each group, such as 'bargain hunters' or 'big spenders'",
         "The three customers who are most typical of the whole shop",
         "A score for each customer saying how valuable they are"], 0,
        "The algorithm only ever saw a table of numbers.",
        "Clustering returns one group number per row. It cannot know what a group means: a person looks at the rows "
        "inside each group and gives it a name.",
        topic="purpose", level=1),
    tf("The same customers can be clustered once by spending habits and once by location, and both groupings can be "
       "sensible even though they put different people together.", True,
       "Think of sorting one pack of playing cards in two ways.",
       "Clustering has no answer key. The features you choose decide what 'similar' means, so different features give "
       "different, equally honest groupings. Pick the one that serves the decision you have to make.",
       analogy="A pack of cards can be sorted by suit or by number. Neither sorting is wrong; they answer different questions.",
       topic="purpose", level=1),
    out("""import pandas as pd
df = pd.DataFrame({"cluster": [0, 0, 1, 1, 1],
                   "orders": [2, 4, 20, 22, 24],
                   "age": [30, 50, 39, 40, 41]})
profile = df.groupby("cluster").mean()
print(profile["orders"].tolist(), profile["age"].tolist())""",
        ["[3.0, 22.0] [40.0, 40.0]", "[3.0, 22.0] [30.0, 39.0]", "[6.0, 66.0] [80.0, 120.0]", "[2.0, 20.0] [40.0, 40.0]"], 0,
        "groupby + mean gives one average per cluster for each column.",
        "Cluster 0 averages 3 orders and cluster 1 averages 22, while both average age 40. Profiling like this shows "
        "what a cluster is about: here the groups differ in orders, not in age. That is how clusters get their names.",
        topic="purpose", level=2),
    mcq("Customers were clustered on purchase features. A manager asks: \"Which cluster is the one that will churn?\" "
        "What is the honest reply?",
        ["Clustering cannot say, because churn was never one of its inputs",
         "The smallest cluster, because rare groups are the risky ones",
         "The cluster with the highest number, since numbers rank risk",
         "The cluster farthest from the others, because it is unusual"], 0,
        "Which columns did the algorithm see, and which did it not see?",
        "A cluster describes similarity in the features you supplied. It knows nothing about churn. If you have churn "
        "data you can compare churn rates across clusters afterwards, but that is a separate check, and a group being "
        "small, far away or numbered last says nothing about it.",
        analogy='Arranging a bookshelf by the colour of the covers gives tidy groups, and tells you nothing about which books are worth reading.',
        topic="purpose", level=2),
    tf("k-means gives every row exactly one cluster, so a customer who sits halfway between two groups gets a single "
       "label with no sign that the choice was a close one.", True,
       "What does the output look like for a row on the border?",
       "A hard assignment hides uncertainty: the border row and the most typical row of a cluster carry the same "
       "label. If you need to know how sure the grouping is, look at distances to the centres or use a method that "
       "gives probabilities, such as a Gaussian mixture.",
       diagram="""
  group A          ?          group B
  . . . .                     . . . .
  . . . .          x          . . . .
  . . . .                     . . . .

  x gets one label, like every other row
""",
       topic="purpose", level=2),
    mcq("A bank already has 5 named customer segments and 10,000 customers labelled with them. It wants to place each "
        "new customer into one of the 5. A colleague suggests k-means with k = 5. What is the problem?",
        ["k-means ignores the labels, so its 5 groups need not be those 5",
         "k-means cannot handle as many as 10,000 rows in reasonable time",
         "k-means needs k to be at least twice the number of real segments",
         "k-means can only place rows it was fitted on, never a new customer"], 0,
        "What would you call a problem where every training row already has the right answer?",
        "With labelled examples this is classification: train a classifier on the 10,000 labelled customers. k-means "
        "never looks at the labels, so it finds its own 5 groups, which may cut across the bank's segments. (It "
        "handles far more than 10,000 rows, and it can place new rows by nearest centre.)",
        analogy='If the post office has already drawn the pincode areas, you sort a new letter by its pincode. You do not ask the letters to form new areas.',
        topic="purpose", level=3),
    mcq("A team clusters patients with k-means on 10 lab measurements. It then runs a statistical test on those same "
        "10 measurements and reports that the clusters differ with p < 0.001. Why is this weak evidence that the "
        "groups are real?",
        ["The clusters were built to differ on those measurements",
         "A p-value cannot be computed when groups have unequal sizes",
         "k-means needs more than 10 features before such a test is valid",
         "The test should compare cluster numbers, not the measurements"], 0,
        "What was k-means trying to achieve with exactly those 10 columns?",
        "k-means splits the rows so that the groups are as far apart as possible on the features it was given. "
        "Testing the same features afterwards will pass even on data with no groups at all. Check the clusters on "
        "something they were not built from: other variables, an outcome, or fresh data.",
        topic="purpose", level=4),
    out("""import numpy as np
from scipy.stats import ttest_ind
from sklearn.cluster import KMeans
X = np.random.default_rng(0).normal(size=(200, 1))   # one bell-shaped group
lab = KMeans(n_clusters=2, n_init=10, random_state=0).fit_predict(X)
p = ttest_ind(X[lab == 0, 0], X[lab == 1, 0]).pvalue
print(len(set(lab.tolist())), bool(p < 0.001))""",
        ["2 True", "2 False", "1 False", "1 True"], 0,
        "k-means returns the k you ask for. Then ask how the two halves of one bell curve compare.",
        "The data is a single group, yet k-means returns 2 clusters: roughly the lower half and the upper half. A "
        "t-test between the halves is hugely significant, because the split was made on that very feature. A "
        "significant test on the clustering features does not show that groups exist.",
        question="X is 200 random numbers from ONE bell curve. What does this print?",
        topic="purpose", level=4),
    # ---------------- distance-scaling ----------------
    out("""import math
print(math.dist([1, 2], [4, 6]))""",
        ["5.0", "7.0", "25.0", "3.5"], 0,
        "Straight-line distance: square each difference, add, take the square root.",
        "The differences are 3 and 4. 3*3 + 4*4 = 25, and the square root of 25 is 5.0. This is Euclidean distance, "
        "the default idea of 'close' in most clustering methods. (7 would be the Manhattan distance, 3 + 4.)",
        question="math.dist gives the Euclidean (straight-line) distance between two points. What does this print?",
        topic="distance-scaling", level=1),
    fill("Manhattan distance adds up the absolute difference in each feature. Between the points (1, 2) and (4, 6) "
         "it is ____.", "7",
         "No squares and no square root: just add the two gaps.",
         "|4 - 1| + |6 - 2| = 3 + 4 = 7. It is the distance you would walk on a grid of streets, and it is less "
         "dominated by one large difference than Euclidean distance is.",
         diagram="""
 (1,2) ---- 3 ---->+
                   |
                   4
                   |
                   v
                 (4,6)      3 + 4 = 7
""",
         topic="distance-scaling", level=1),
    out("""import numpy as np
x = np.array([10, 20, 30.])
z = (x - x.mean()) / x.std()
print(z.round(2).tolist())""",
        ["[-1.22, 0.0, 1.22]", "[-1.0, 0.0, 1.0]", "[0.0, 0.5, 1.0]", "[-10.0, 0.0, 10.0]"], 0,
        "Subtract the mean, then divide by the standard deviation (here about 8.16).",
        "The mean is 20 and the standard deviation is sqrt((100 + 0 + 100) / 3) = 8.16, so the z-scores are -10/8.16, "
        "0 and 10/8.16. After standardising, every feature has mean 0 and spread 1, whatever its unit was. "
        "([0, 0.5, 1] would be min-max scaling.)",
        topic="distance-scaling", level=2),
    tf("Two product reviews use the same words in the same proportions, but one is twice as long (every word count "
       "doubled). The cosine distance between them is 0, while their Euclidean distance is not.", True,
       "Cosine looks at the direction of the count vector. What does doubling do to the direction?",
       "Doubling every count keeps the vector pointing the same way, so the angle between the two is 0 and cosine "
       "distance is 0. Euclidean distance sees the longer review as far away. That is why text and embeddings are "
       "usually clustered with cosine distance or after length-normalising.",
       topic="distance-scaling", level=2),
    mcq("You cluster delivery addresses by their x and y position, both in kilometres. The city is 40 km wide "
        "east-west and 10 km north-south. Should you standardise x and y first?",
        ["No: both are already in km, and scaling would stretch the map",
         "Yes: every feature must have standard deviation 1 before clustering",
         "Yes: otherwise the north-south feature is ignored completely",
         "No: k-means rescales its inputs internally before it starts"], 0,
        "After standardising, would 1 km north still count the same as 1 km east?",
        "Standardising exists to make different units comparable. Here the units already match and real distance is "
        "what you care about. With addresses spread evenly over the city, giving both axes spread 1 would make a "
        "kilometre north-south count about four times as much as a kilometre east-west. (k-means does not rescale "
        "anything by itself.)",
        diagram="""
   <------------- 40 km -------------->
   +----------------------------------+  ^
   |  .    .      .    .       .   .  |  10 km
   |     .     .     .    .  .        |  v
   +----------------------------------+
""",
        topic="distance-scaling", level=3),
    out("""import numpy as np
x = np.array([1, 2, 3, 4, 1000.])
s = (x - x.min()) / (x.max() - x.min())
print(s.round(3).tolist())""",
        ["[0.0, 0.001, 0.002, 0.003, 1.0]", "[0.0, 0.25, 0.5, 0.75, 1.0]",
         "[0.001, 0.002, 0.003, 0.004, 1.0]", "[0.0, 0.333, 0.667, 1.0, 1.0]"], 0,
        "The range is 999. Where does a gap of 1 land on a 0-to-1 scale?",
        "Min-max scaling maps the smallest value to 0 and the largest to 1. The single value 1000 uses up the whole "
        "range, so 1, 2, 3 and 4 are squeezed into 0 to 0.003 and this feature barely affects distances between "
        "normal rows. Handle the outlier first, or scale with something less sensitive to it.",
        topic="distance-scaling", level=3),
    out("""import numpy as np
rng = np.random.default_rng(0)
for d in (2, 1000):
    X = rng.random((200, d))
    dist = np.linalg.norm(X[1:] - X[0], axis=1)
    print(d, round(float(dist.min() / dist.max()), 2))""",
        ["2 0.07\n1000 0.92", "2 0.92\n1000 0.07", "2 0.07\n1000 0.07", "2 0.5\n1000 0.5"], 0,
        "With many features, can one point still be much nearer than another?",
        "In 2 dimensions the nearest point is about 14 times closer than the farthest (ratio 0.07). In 1,000 "
        "dimensions the nearest and farthest are almost equally far (0.92). When all distances look alike, 'nearest "
        "centre' and 'dense region' lose meaning, so reduce the number of dimensions before clustering wide data.",
        question="200 random points with d features. Each line prints d, then (distance from point 0 to its nearest "
                 "point) / (distance to its farthest point). What does it print?",
        topic="distance-scaling", level=3),
    mcq("A customer table has 2 features that separate the segments well and 50 unrelated ones. All 52 are "
        "standardised and given to k-means, which finds nothing useful. What is the main cause?",
        ["Each feature counts equally, so 50 noisy ones swamp the 2 useful ones",
         "Standardising erased the segment differences in the 2 useful features",
         "k-means stops working once a table has more than about 20 features",
         "With 52 features the centres can no longer be computed as means"], 0,
        "Write the squared distance as a sum of 52 terms. How many of them carry signal?",
        "After standardising, each feature adds a similar amount to every squared distance. Two terms carry the "
        "segments and fifty carry noise, so the noise decides who is near whom. Scaling makes features equal; it "
        "does not make them relevant. Choose or weight features, or reduce dimensions, before clustering.",
        analogy='Choosing a flat by 52 things that all count equally, when only rent and the commute matter: the other 50 opinions outvote the two that count.',
        topic="distance-scaling", level=4),
    # ---------------- kmeans-steps ----------------
    out("""points = [1, 4, 6, 10, 11]
centres = [2, 9]
print([min(centres, key=lambda c: abs(p - c)) for p in points])""",
        ["[2, 2, 9, 9, 9]", "[2, 2, 2, 9, 9]", "[2, 9, 9, 9, 9]", "[9, 9, 2, 2, 2]"], 0,
        "For each point, compare its gap to 2 with its gap to 9.",
        "This is the assignment step: each point joins its nearest centre. 4 is 2 away from centre 2 and 5 away from "
        "centre 9, so it joins 2. 6 is 4 away from 2 and 3 away from 9, so it joins 9.",
        question="For each point this prints the centre nearest to it. What does it print?",
        diagram="""
  centre 2                 centre 9
     v                        v
  1     4     6          10 11
  .     .     .           .  .
""",
        topic="kmeans-steps", level=1),
    fill("In the update step of k-means, each centre moves to the mean of the points assigned to it. A cluster holds "
         "the points 2, 4 and 9. Its new centre is ____.", "5",
         "Add the three values and divide by how many there are.",
         "(2 + 4 + 9) / 3 = 5. The centre need not be one of the points: it is their average position.",
         analogy='The fairest place for one tea stall serving three hostels is the average of their positions.',
         topic="kmeans-steps", level=1),
    fill("Inertia is the sum of the squared distances from each point to its own centre. A cluster holds the points "
         "1 and 5, and its centre is 3. Its inertia is ____.", "8",
         "Each point is 2 away from the centre. Square before you add.",
         "(1 - 3)^2 + (5 - 3)^2 = 4 + 4 = 8. Squaring means a point twice as far away costs four times as much, which "
         "is why far-off points have so much pull in k-means.",
         topic="kmeans-steps", level=1),
    out("""X = [1, 2, 3, 10, 11, 12]
c = [1, 2]                  # a poor start: both centres on the left
for step in range(2):
    groups = [[], []]
    for x in X:
        nearer_second = abs(x - c[0]) > abs(x - c[1])
        groups[nearer_second].append(x)      # False -> 0, True -> 1
    c = [sum(g) / len(g) for g in groups]
    print(c)""",
        ["[1.0, 7.6]\n[2.0, 11.0]", "[1.0, 7.6]\n[1.0, 7.6]", "[2.0, 11.0]\n[2.0, 11.0]", "[1.5, 9.0]\n[2.0, 11.0]"], 0,
        "Round 1: only the point 1 is nearer to the first centre. Then recompute both means.",
        "Round 1: point 1 stays with the first centre; 2, 3, 10, 11 and 12 join the second, whose mean is 38 / 5 = "
        "7.6. Round 2: with centres 1 and 7.6, the points 2 and 3 are now nearer the first, giving means 2.0 and "
        "11.0. Assign and update, repeated, pulled a bad start to the two real groups.",
        question="Two rounds of k-means by hand on six numbers. What does it print?",
        diagram="""
 start     C C
           1 2 3              10 11 12
           . . .               .  .  .
 the right-hand group has no centre near it yet
""",
        topic="kmeans-steps", level=2),
    tf("If one full round of k-means (assign every point, then update every centre) leaves all centres exactly where "
       "they were, running more rounds will not change the result.", True,
       "What does the next assignment step depend on?",
       "The assignment depends only on where the centres are. Unchanged centres give the same assignment, which "
       "gives the same means, for ever. That is why 'no centre moved' is the stopping test. It says the loop is "
       "stuck, not that a better grouping does not exist.",
       topic="kmeans-steps", level=2),
    out("""pts = [1, 2, 9]

def cost(c):                       # sum of squared distances to c
    return sum((p - c) ** 2 for p in pts)

print(cost(4), cost(2))            # the mean is 4, the median is 2""",
        ["38 50", "50 38", "38 38", "10 8"], 0,
        "Work out (1-4)^2 + (2-4)^2 + (9-4)^2, then the same around 2.",
        "Around the mean: 9 + 4 + 25 = 38. Around the median: 1 + 0 + 49 = 50. The mean is the single position that "
        "makes the sum of SQUARED distances smallest, which is why the update step uses it and why that step can "
        "never raise inertia.",
        topic="kmeans-steps", level=3),
    mcq("k-means moves each centre to the mean because the mean minimises the sum of squared distances. If the cost "
        "were the sum of absolute (Manhattan) distances, which centre would minimise it?",
        ["The median of each feature, taken separately",
         "The mean of each feature, as before",
         "The midpoint of the smallest and largest value",
         "The point farthest from the other centres"], 0,
        "For the points 1, 2 and 9, try a centre at 2 and at 4 and add the absolute gaps.",
        "For 1, 2, 9 the absolute gaps total 8 around the median (2) and 10 around the mean (4). The median minimises "
        "absolute distance, and it is far less moved by an outlier. That variant is called k-medians. The centre "
        "rule and the distance have to match, or the update step can make the cost worse.",
        topic="kmeans-steps", level=3),
    mcq("Why is k-means certain to stop after a finite number of rounds?",
        ["Inertia never rises, and the points can be grouped in only finitely many ways",
         "The centres move a shorter distance each round, so the movement must reach zero",
         "The library caps the number of rounds, which is the only reason it ever stops",
         "Each point may change cluster only once, so the changes eventually run out"], 0,
        "Could the algorithm ever come back to a grouping it has already left?",
        "Both steps lower inertia or leave it unchanged, and a round that changes the grouping lowers it strictly. So "
        "no grouping can be visited twice, and n points can be split into k groups in only finitely many ways. Steps "
        "that shrink do not by themselves guarantee stopping, and points may switch cluster many times.",
        topic="kmeans-steps", level=4),

    # ---------------- choosing-k ----------------
    tf("During a run, k-means works out the best number of clusters for the data by itself.", False,
       "Look at what you have to pass in before the run can start.",
       "k is an input. k-means finds the best positions for exactly k centres and returns k clusters whether or not "
       "the data has k groups. Choosing k is your job, with the help of tools such as the elbow and the silhouette.",
       analogy='You tell the caterer how many tables to lay. They seat the guests around that many tables, whatever the guest list looks like.',
       topic="choosing-k", level=1),
    fill("k-means is run for k = 1 to 5 and the inertia comes out as 500, 120, 100, 90 and 85. The elbow method looks "
         "for the k after which the drops become small. Here it suggests k = ____.", "2",
         "Write down the drop from each k to the next.",
         "The drops are 380, 20, 10 and 5. Going from 1 to 2 clusters removes most of the inertia; after that each "
         "extra cluster buys very little. The bend at k = 2 is the elbow.",
         diagram="""
inertia
 500 |*
     | \\
     |  \\
 120 |   *___
  85 |       *---*---*
     +---+---+---+---+---
     1   2   3   4   5   k
""",
         topic="choosing-k", level=1),
    fill("A data set has 6 different points. With k = 6, the lowest inertia k-means can reach is ____.", "0",
         "Where would each of the six centres sit?",
         "Each point can have a centre of its own, at distance 0. So the inertia is 0, and the 'clustering' says "
         "nothing: every row is its own group. This is why the lowest inertia cannot be used to choose k.",
         topic="choosing-k", level=1),
    mcq("Why can adding one more centre never make the best achievable inertia worse?",
        ["The old centres can stay, and the new one sits on a point",
         "A new centre always splits the largest cluster exactly in half",
         "The squared distances are divided by k, so a larger k shrinks them",
         "More centres mean more rounds, and each round lowers inertia"], 0,
        "Build a solution with k + 1 centres out of the best solution with k centres.",
        "Take the best k centres and place the extra centre on any point that is not already on a centre. That "
        "point's distance drops to 0 and nobody else gets farther from their nearest centre. So the best inertia "
        "with k + 1 centres is at most the best with k, for any data, whether or not it has groups.",
        topic="choosing-k", level=2),
    out("""own = [1, 2]        # the other points of my cluster; I am the point 3
other = [7, 9]      # the nearest other cluster
a = sum(abs(3 - p) for p in own) / len(own)
b = sum(abs(3 - p) for p in other) / len(other)
print(a, b, round((b - a) / max(a, b), 2))""",
        ["1.5 5.0 0.7", "1.5 5.0 3.5", "5.0 1.5 0.7", "1.5 5.0 -0.7"], 0,
        "a is the mean gap to my own cluster, b the mean gap to the other one.",
        "a = (2 + 1) / 2 = 1.5 and b = (4 + 6) / 2 = 5.0. The silhouette is (5.0 - 1.5) / 5.0 = 0.7: the point is much "
        "nearer to its own cluster than to the next one. Dividing by the larger of a and b keeps the value between "
        "-1 and 1.",
        question="The silhouette of one point is (b - a) / max(a, b). What does this print?",
        diagram="""
  my cluster              nearest other cluster
  1    2   [3]               7         9
  .    .    x                .         .
  a = mean gap to 1 and 2    b = mean gap to 7 and 9
""",
        topic="choosing-k", level=2),
    mcq("One point has a silhouette of -0.4. What does that tell you about it?",
        ["It is nearer, on average, to another cluster than to its own",
         "It is an outlier that lies far away from every cluster",
         "It lies exactly on the centre of the cluster it belongs to",
         "It belongs to the cluster that holds the fewest points"], 0,
        "In (b - a) / max(a, b), which of a and b must be the larger for the result to be negative?",
        "A negative silhouette needs a > b: the mean distance to its own cluster is larger than to the nearest other "
        "cluster, so the point is probably in the wrong group. A point far from everything has a and b both large "
        "and similar, which gives a value near 0, not a negative one.",
        topic="choosing-k", level=2),
    out("""import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
X = np.array([0, 1, 2, 6, 7, 8, 40, 41, 42.]).reshape(-1, 1)
for k in (2, 3):
    lab = KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(X)
    print(k, round(float(silhouette_score(X, lab)), 2))""",
        ["2 0.91\n3 0.84", "2 0.84\n3 0.91", "2 0.5\n3 1.0", "2 0.91\n3 0.91"], 0,
        "Compared with the gap up to 40, how far apart are the groups at 0-2 and 6-8?",
        "There are three visible groups, yet k = 2 scores higher. Seen from the far group at 40, the two left groups "
        "are close together, so treating them as one keeps every point far from the 'other' cluster. The silhouette "
        "peak is a hint about separation, not the true number of groups.",
        question="Nine points in three groups: 0-2, 6-8 and 40-42. What does this print?",
        diagram="""
  ...   ...                               ...
  0-2   6-8                              40-42
  |_______|
  near each other, compared with the gap to 40
""",
        topic="choosing-k", level=3),
    mcq("The inertia curve for k = 1 to 15 bends smoothly, with no clear elbow anywhere. What is the most reasonable "
        "reading?",
        ["The data may simply have no sharply separated groups to find",
         "The largest k tried is right, as it has the lowest inertia",
         "k-means did not converge, so the curve cannot be trusted",
         "The features were standardised, which always hides the elbow"], 0,
        "What produces a sharp elbow in the first place?",
        "An elbow appears when splitting real, well-separated groups removes a lot of inertia and further splits "
        "remove little. A smooth curve means no k stands out, which is common in real customer data. Then choose k "
        "from the purpose (how many segments can the team act on?) and from stability checks.",
        topic="choosing-k", level=3),
    tf("The mean silhouette score can tell you that the data is best left as one single group.", False,
       "For one point, what is b when there is only one cluster?",
       "The silhouette needs a nearest OTHER cluster, so it is undefined for k = 1 and you can only compare k = 2 and "
       "up. If the data is really one blob, the best silhouette among k >= 2 still names some k. Low scores at every "
       "k are the only warning you get.",
       topic="choosing-k", level=3),
    mcq("To avoid 'overfitting k', a colleague fits k-means on a training half for each k and picks the k with the "
        "lowest inertia on the held-out half. What usually happens?",
        ["Held-out inertia mostly keeps falling with k, so a large k wins",
         "Held-out inertia rises sharply past the true k, as test loss does",
         "Held-out inertia is the same for every k, so no k can be chosen",
         "Held-out inertia cannot be computed, as new rows have no centre"], 0,
        "Scatter 40 centres over a region. How far is a brand-new point from its nearest one?",
        "More centres spread over the same region are closer to any point drawn from it, new or old. On three "
        "well-separated blobs the held-out inertia typically goes on falling well past k = 3, with at most small "
        "bumps, so the lowest value still sits at a large k. There is no target to overfit as in supervised "
        "learning, so a held-out split does not turn inertia into a way of choosing k.",
        topic="choosing-k", level=4),

    # ---------------- init-failures ----------------
    tf("A k-means centre is the mean of its points, so one point lying far away from the rest of its cluster pulls "
       "the centre toward itself.", True,
       "What is the mean of 1, 2, 3? And of 1, 2, 3, 50?",
       "The mean of 1, 2, 3 is 2; add one point at 50 and it jumps to 14, a place where no real point lives. A mean "
       "has no defence against extreme values, and k-means squares distances, which makes far points count even more.",
       topic="init-failures", level=1),
    fill("k-means++ has placed its first centre at 0. Two points remain, at 1 and at 3. It picks the next centre with "
         "probability proportional to the SQUARED distance from the nearest centre already chosen. The probability "
         "that it picks the point at 3 is ____.", "0.9",
         "The squared distances are 1 and 9. What share of the total is 9?",
         "The weights are 1^2 = 1 and 3^2 = 9, so the far point is chosen with probability 9 / (1 + 9) = 0.9. "
         "k-means++ still uses chance, but it strongly prefers starting centres that are far apart, which avoids "
         "many bad starts where two centres begin inside one group.",
         topic="init-failures", level=2),
    out("""import numpy as np
from sklearn.cluster import KMeans
# two rows of 10 points: y = 0 and y = 1, with x = 0, 1, ..., 9
X = np.array([[x, y] for y in (0, 1) for x in range(10)])
lab = KMeans(n_clusters=2, n_init=10, random_state=0).fit_predict(X)
# X[0] = (0, 0)   X[10] = (0, 1)   X[9] = (9, 0)
print(lab[0] == lab[10], lab[0] == lab[9])""",
        ["True False", "False True", "True True", "False False"], 0,
        "Which split leaves points closer to their centre: top/bottom or left/right?",
        "To the eye there are two stripes, but k-means cuts them left/right. A left/right split puts each point at "
        "most about 2 from its centre along x; a top/bottom split would leave points up to 4.5 away. Inertia prefers "
        "round, compact groups, so (0, 0) and (0, 1) share a cluster while (0, 0) and (9, 0) do not.",
        question="Two long horizontal stripes of points. The first value asks whether (0, 0) and (0, 1) share a "
                 "cluster, the second whether (0, 0) and (9, 0) do. What does this print?",
        diagram="""
 y=1  . . . . . . . . . .
 y=0  . . . . . . . . . .
      0 1 2 3 4 5 6 7 8 9   x

 top stripe / bottom stripe,
 or left half / right half?
""",
        topic="init-failures", level=2),
    mcq("k-means is run 10 times with k = 4 from different starts, and the run with the lowest inertia is kept. Why "
        "is this a fair rule here, when lowest inertia is not a fair way to choose between k = 4 and k = 8?",
        ["With the same k, lower inertia can only mean a tighter fit",
         "With the same k, every run ends at the same inertia anyway",
         "With the same k, inertia no longer depends on the data",
         "With a different k, inertia is measured in different units"], 0,
        "What else, besides a better fit, lowers inertia?",
        "Inertia falls for two reasons: a better placement of the centres, or simply more centres. Across restarts "
        "with one k only the first reason is in play, so the lowest inertia is the best of those runs. Between k = 4 "
        "and k = 8 the larger k wins automatically. The units are the same in both cases.",
        topic="init-failures", level=2),
    out("""import numpy as np
from sklearn.cluster import KMeans
X = np.array([[0], [1], [10], [11], [20], [21.]])
start = np.array([[0], [1], [15.5]])     # two centres on the left pair
stuck = KMeans(n_clusters=3, init=start, n_init=1).fit(X)
best = KMeans(n_clusters=3, n_init=10, random_state=0).fit(X)
print(round(stuck.inertia_, 1), round(best.inertia_, 1))""",
        ["101.0 1.5", "1.5 1.5", "1.5 101.0", "101.0 101.0"], 0,
        "From that start, does any point change centre in the first round?",
        "From the given start, 0 and 1 each keep a centre of their own and the third centre at 15.5 owns 10, 11, 20 "
        "and 21. Nothing changes in the first round, so k-means stops with inertia 2 * (5.5^2 + 4.5^2) = 101. The "
        "three real pairs give 6 * 0.25 = 1.5. The run converged to a local optimum 67 times worse than the best.",
        question="Three pairs of points. `stuck` starts from the centres given; `best` uses 10 spread-out starts. "
                 "What does this print?",
        diagram="""
 start:   C  C                C
          0  1      10 11     20 21
          |__|      |____________|
        one each     one centre for two pairs
""",
        topic="init-failures", level=3),
    out("""import numpy as np
from sklearn.cluster import KMeans
# a wide group at 0..10 and a tight group near 12
X = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 12.2, 12.4])
km = KMeans(n_clusters=2, n_init=10, random_state=0)
lab = km.fit_predict(X.reshape(-1, 1))
print(sorted(np.bincount(lab).tolist()))""",
        ["[7, 7]", "[3, 11]", "[1, 13]", "[4, 10]"], 0,
        "The border between two centres lies halfway between them. Where would the centres settle?",
        "The natural reading is 11 wide points and 3 tight ones, but k-means returns 7 and 7. With centres at 3 and "
        "about 10.1 the border is near 6.5, so the points 7 to 10 are handed to the small group. Cutting the wide "
        "group lowers inertia more than respecting it. k-means assumes clusters of similar spread.",
        question="np.bincount counts the rows in each cluster. What does this print?",
        diagram="""
 wide group (11 points)            tight group (3)
 .  .  .  .  .  .  .  .  .  .  .       :.
 0  1  2  3  4  5  6  7  8  9  10      12
                     ^
           where does k-means cut?
""",
        topic="init-failures", level=3),
    out("""import numpy as np
from sklearn.cluster import KMeans
X = np.array([1, 2, 3, 11, 12, 13, 100.]).reshape(-1, 1)
lab = KMeans(n_clusters=2, n_init=10, random_state=0).fit_predict(X)
print(sorted(np.bincount(lab).tolist()), lab[0] == lab[3])""",
        ["[1, 6] True", "[3, 4] False", "[3, 4] True", "[1, 6] False"], 0,
        "Squared distance: how much would the point at 100 cost if it had to share a centre?",
        "The outlier takes a whole cluster for itself, and the two real groups (1-3 and 11-13) are forced to share "
        "the other one. Giving 100 its own centre removes thousands from the inertia, far more than separating the "
        "two real groups would. One extreme row can use up a cluster you wanted for a real segment.",
        question="Two groups (1-3 and 11-13) and one far point at 100, with k = 2. The code prints the sorted cluster "
                 "sizes, then whether the points 1 and 11 share a cluster. What does it print?",
        diagram="""
  ...        ...                                    .
  1-3       11-13                                  100

  k = 2: where do the two centres go?
""",
        topic="init-failures", level=3),
    out("""import math
for k in (3, 10):
    print(k, round(math.factorial(k) / k ** k, 4))""",
        ["3 0.2222\n10 0.0004", "3 0.2222\n10 0.2222", "3 0.6667\n10 0.1", "3 0.3333\n10 0.1"], 0,
        "For k = 3: 3 * 2 * 1 good orderings out of 3 * 3 * 3 possible picks.",
        "With 3 groups a purely random start covers every group only 22% of the time; with 10 groups, about 4 times "
        "in 10,000. As k grows, a random start almost always leaves some group without a centre and gives another "
        "group two. That is why spread-out starts (k-means++) and restarts matter more the larger k is.",
        question="k equal-sized, well-separated groups. The k starting centres are picked at random, each equally "
                 "likely to land in any group. The chance that every group gets exactly one centre is k! / k^k. "
                 "What does this print?",
        topic="init-failures", level=3),
    mcq("A k-means segmentation with k = 4 returns one cluster holding a single customer, who spent 500 times the "
        "average. The business wants 4 usable segments. Which fix addresses the cause?",
        ["Cap or remove the extreme value, then cluster again",
         "Raise the number of restarts until that cluster disappears",
         "Standardise the spend feature so the value becomes ordinary",
         "Switch to k-means++ so that no centre can start on that customer"], 0,
        "Is the single-customer cluster a bad start, or is it what the lowest inertia really looks like?",
        "Giving the extreme row its own centre is the lowest-inertia answer, so more restarts or a better start "
        "only find it more reliably. Standardising rescales the feature but the row is still many standard "
        "deviations out. Treat the outlier (cap, log-transform, remove and handle separately) or use a method built "
        "on medians or medoids, which extreme values pull far less.",
        topic="init-failures", level=4),
    mcq("k-means with k-means++ and 20 restarts keeps cutting two long parallel groups across their length. Every "
        "restart ends at almost the same inertia. What does that tell you?",
        ["The cut is the true lowest inertia; the objective is the problem",
         "All restarts are stuck in one local optimum; more are needed",
         "The seed is fixed, so all 20 restarts began from the same centres",
         "The data has no structure, since inertia is equal on every run"], 0,
        "If twenty different starts agree, what kind of optimum have they probably found?",
        "Twenty spread-out starts that agree have most likely found the global minimum of inertia. The trouble is "
        "that the minimum-inertia split of two long stripes really is the cut across them. No amount of "
        "initialisation fixes a wrong objective: change the method (a mixture model, DBSCAN, single linkage) or "
        "the features. Restarts use different starts even when the seed is fixed.",
        analogy='Driving faster, or setting off from a different street, does not help when the map is taking you to the wrong town.',
        topic="init-failures", level=4),

    # ---------------- hierarchical ----------------
    mcq("Agglomerative (bottom-up) hierarchical clustering starts with every point as a cluster of its own. What does "
        "it do at each step?",
        ["Merges the two clusters that are closest to each other",
         "Splits the largest cluster into two equal halves",
         "Moves every point to the centre nearest to it",
         "Removes the point that is farthest from the others"], 0,
        "Bottom-up: small things are joined into bigger things.",
        "Each step joins the closest pair of clusters into one, so the number of clusters goes down by one per step "
        "until everything is a single cluster. The record of these merges is the tree (dendrogram). Moving points "
        "to the nearest centre is k-means, not this.",
        analogy="Like building a family tree upwards: first siblings are joined, then cousins, then whole branches.",
        topic="hierarchical", level=1),
    fill("Each merge in agglomerative clustering joins two clusters into one. Starting from 8 single points, it takes "
         "____ merges until only one cluster is left.", "7",
         "Each merge lowers the number of clusters by exactly one.",
         "8 clusters become 7, then 6, and so on down to 1: that is 7 merges, n - 1 in general. The dendrogram "
         "therefore has n - 1 joins, and stopping the merges early (or cutting the tree) gives any number of "
         "clusters from n down to 1.",
         topic="hierarchical", level=1),
    tf("Hierarchical clustering has been run once and the tree was cut into 2 clusters. To see 3 or 4 clusters "
       "instead, the algorithm has to be run again from the start.", False,
       "What does the tree record besides the final two clusters?",
       "The dendrogram holds the whole sequence of merges. Cutting it higher gives fewer clusters and cutting it "
       "lower gives more, all from one run. With k-means you would have to rerun for each k, and the results for "
       "k = 3 and k = 4 need not nest inside each other.",
       analogy='Like a folder tree: view it collapsed to 2 top-level folders or expanded to 4, without rebuilding anything.',
       topic="hierarchical", level=1),
    out("""A, B = [1, 2], [6, 9]
gaps = [abs(a - b) for a in A for b in B]
print(min(gaps), max(gaps), sum(gaps) / len(gaps))""",
        ["4 8 6.0", "8 4 6.0", "4 8 5.5", "5 7 6.0"], 0,
        "List the four gaps between a point of A and a point of B.",
        "The gaps are 5, 8, 4 and 7. Single linkage calls the clusters 4 apart (closest pair, 2 and 6), complete "
        "linkage 8 apart (farthest pair, 1 and 9), average linkage 6.0 (mean of all four). The same two clusters "
        "are 'near' or 'far' depending on the linkage, which is why linkages build different trees.",
        question="Linkage defines the distance between two clusters. Single uses the smallest gap between their "
                 "points, complete the largest, average the mean. What does this print for clusters A and B?",
        diagram="""
     A               B
   1   2         6       9
   .   .         .       .
       |---------|             single: closest pair
   |---------------------|     complete: farthest pair
""",
        topic="hierarchical", level=2),
    mcq("In this dendrogram the height of each join is the distance at which the two clusters merged. How many "
        "clusters does a horizontal cut at height 4 give?",
        ["3", "2", "4", "6"], 0,
        "Count the vertical lines that a horizontal line at height 4 would cross.",
        "Below height 4 these merges have already happened: P+Q (at 1), T+U (at 1) and PQ+R (at 3). S joins T+U only "
        "at height 5, above the cut. So the clusters are {P, Q, R}, {S} and {T, U}: three. A cut at 6 would give two.",
        lang="text", code="""
height
  9 |      +-----------+
    |      |           |
  5 |      |        +--+--+
  3 |   +--+--+     |     |
  1 |  +-+    |     |    +-+
    |  P Q    R     S    T U
""",
        topic="hierarchical", level=2),
    mcq("Two dense blobs are joined by a thin line of stray points, spaced as closely as the points inside the "
        "blobs. You cut the tree into 2 clusters, hoping to get the two blobs. Which linkage is sure to fail, "
        "because it has already joined the blobs through the bridge?",
        ["Single: it needs only one close pair to join two clusters",
         "Complete: it joins clusters whose farthest points are close",
         "Ward: it joins the pair that adds least squared distance",
         "Average: it joins clusters by the mean of all pairwise gaps"], 0,
        "Which rule can be satisfied by one stepping stone between the two blobs?",
        "Single linkage measures two clusters by their closest pair, so a chain of stray points lets it hop from "
        "one blob to the other, one short step at a time, at the same small distance at which it joins points "
        "inside a blob. This is called chaining. The other three look at the clusters as a whole, so a thin bridge "
        "does not make two big blobs count as close: they split the data near the middle of the bridge.",
        diagram="""
  o o o                        o o o
  o o o  .  .  .  .  .  .  .   o o o
  o o o                        o o o
  left blob    thin bridge    right blob
""",
        topic="hierarchical", level=3),
    out("""import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
X = np.array([0, 1, 2.2, 3.2, 4.6, 5.6, 7.4, 8.4]).reshape(-1, 1)
for method in ("single", "complete"):
    tree = linkage(X, method)
    lab = fcluster(tree, t=2, criterion="maxclust")   # cut into 2
    print(method, sorted(np.bincount(lab)[1:].tolist()))""",
        ["single [2, 6]\ncomplete [4, 4]", "single [4, 4]\ncomplete [2, 6]",
         "single [2, 6]\ncomplete [2, 6]", "single [4, 4]\ncomplete [4, 4]"], 0,
        "Single linkage cuts at the widest gap. Complete linkage dislikes wide clusters.",
        "Both linkages first join the four pairs. The gaps between the pairs are 1.2, 1.4 and 1.8. Single linkage "
        "keeps hopping across the small gaps and splits only at the widest one: 6 points and 2. Complete linkage "
        "measures two clusters by their farthest points, so it will not build one cluster 5.6 units wide and ends "
        "with two groups of 4. Neither is wrong; they encode different ideas of a cluster.",
        question="Four pairs of points on a line, with the gaps between the pairs growing: 1.2, 1.4, 1.8. The tree "
                 "is cut into 2 clusters with two linkages. Each line prints the sorted cluster sizes. What does it "
                 "print?",
        diagram="""
  . .    . .      . .        . .
  0 1   2.2 3.2  4.6 5.6    7.4 8.4
     1.2      1.4       1.8      <- gaps between pairs
""",
        topic="hierarchical", level=3),
    mcq("You want the full tree of merges, but with compact groups like those k-means gives. Which linkage works on "
        "the same quantity as k-means?",
        ["Ward: each merge adds the least within-cluster squared distance",
         "Single: each merge joins the two clusters with the nearest points",
         "Complete: each merge joins the two clusters with the most points",
         "Average: each merge joins the clusters with the nearest centres"], 0,
        "k-means tries to keep one particular total small. Which rule watches that same total?",
        "Ward linkage merges the pair of clusters whose union raises the total within-cluster squared distance "
        "(the k-means inertia) the least. It therefore favours compact, similar-sized groups. It is greedy, though: "
        "it never revisits a merge, so its result is not guaranteed to equal the best k-means solution.",
        topic="hierarchical", level=3),
    fill("Standard agglomerative clustering starts from the distance between every pair of points. For 1,000 points "
         "that is 1000 * 999 / 2 = ____ distances.", "499500",
         "Half of a thousand times 999.",
         "499,500 distances for a thousand points; for a million points it is about 5 * 10^11, which does not fit in "
         "memory. The cost grows with the square of the number of rows, while one k-means round grows only in "
         "proportion to it. Hierarchical clustering is for small data, or for a sample.",
         topic="hierarchical", level=3),
    mcq("Early in a hierarchical clustering run, two points are merged that, seen against the whole data, belong to "
        "different groups. What happens to this mistake later in the run?",
        ["Nothing: a merge is never undone, so every later cut contains it",
         "A later update step moves the point across to its nearest centre",
         "The next merge splits the two again if they are far from the rest",
         "The tree is rebuilt from the start once the error is detected"], 0,
        "Does the algorithm have any step that separates clusters?",
        "Agglomerative clustering is greedy: it takes the best merge available now and only ever merges. There is "
        "no reassignment step as in k-means, so an early wrong merge is carried into every higher level of the "
        "tree. It also optimises no single overall score, which is one reason its cuts can differ from k-means.",
        topic="hierarchical", level=4),
    out("""import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.cluster import DBSCAN
from sklearn.metrics import adjusted_rand_score
X = np.array([0, 1, 2, 5, 6, 10, 14, 15.]).reshape(-1, 1)
a = fcluster(linkage(X, "single"), t=1.5, criterion="distance")
b = DBSCAN(eps=1.5, min_samples=1).fit(X).labels_
print(len(set(a.tolist())), len(set(b.tolist())), adjusted_rand_score(a, b))""",
        ["4 4 1.0", "4 8 0.0", "3 3 1.0", "4 1 0.0"], 0,
        "Both rules connect any two points that are at most 1.5 apart. Where are the gaps bigger than that?",
        "Gaps wider than 1.5 separate {0, 1, 2}, {5, 6}, {10} and {14, 15}: four groups from both methods, and an "
        "adjusted Rand index of 1.0 means the groupings are identical. Cutting a single-linkage tree at height h "
        "links everything joined by steps of at most h, which is what DBSCAN does when every point counts as core. "
        "DBSCAN is single linkage plus a density test that stops thin bridges and sets noise aside.",
        question="`a` cuts a single-linkage tree at height 1.5. `b` is DBSCAN with eps = 1.5 and min_samples = 1 "
                 "(every point is dense). The code prints the number of clusters in each, then how well the two "
                 "groupings agree (1.0 = identical). What does it print?",
        topic="hierarchical", level=4),

    # ---------------- dbscan ----------------
    mcq("DBSCAN has two settings: eps, a radius, and min_samples, a count. When does it call a point a 'core' point?",
        ["When at least min_samples points lie within eps of it",
         "When it lies within eps of the centre of its cluster",
         "When it is more than eps away from every other point",
         "When it is one of the first min_samples rows of the data"], 0,
        "Core means 'in a crowded spot'. Which option describes a crowd around the point?",
        "A core point has enough company: at least min_samples points (counting itself) inside a circle of radius "
        "eps around it. Clusters are grown by linking core points that are within eps of each other. DBSCAN has no "
        "cluster centres at all.",
        analogy="At a mela, you are 'in the crowd' if at least a few people stand within arm's reach of you.",
        topic="dbscan", level=1),
    fill("DBSCAN counts how many points lie within eps of a point, including the point itself. For the 1-D points "
         "1, 2, 3 and 10 with eps = 1.5, the count for the point 2 is ____.", "3",
         "Which of the four values are at most 1.5 away from 2?",
         "1, 2 and 3 are within 1.5 of the point 2; 10 is not. So the count is 3. With min_samples = 3 the point 2 "
         "would be a core point. The point 10 has only itself within eps, so it could never be core.",
         topic="dbscan", level=1),
    tf("DBSCAN must be told how many clusters to find before it runs.", False,
       "Look at its two settings: a radius and a count of neighbours.",
       "You give DBSCAN a radius (eps) and a neighbour count (min_samples), which together define 'crowded'. The "
       "number of clusters is whatever number of separate crowded regions the data has at that setting. It can be "
       "1, 7 or even 0.",
       topic="dbscan", level=1),
    out("""import numpy as np
from sklearn.cluster import DBSCAN
X = np.array([1, 2, 3, 10, 11, 12.]).reshape(-1, 1)
for eps in (0.5, 1.5, 10):
    lab = DBSCAN(eps=eps, min_samples=2).fit(X).labels_
    print(len(set(lab.tolist()) - {-1}), int((lab == -1).sum()))""",
        ["0 6\n2 0\n1 0", "6 0\n2 0\n1 0", "0 6\n2 0\n2 0", "2 0\n2 0\n2 0"], 0,
        "Neighbours are 1 apart; the two groups are 7 apart. Compare each eps with those two numbers.",
        "eps = 0.5 is smaller than the gap between neighbours, so no point has company: 0 clusters, 6 noise points. "
        "eps = 1.5 links neighbours but not the two groups: 2 clusters. eps = 10 reaches across the gap of 7 and "
        "everything becomes 1 cluster. The data did not change; only your definition of 'crowded' did.",
        question="DBSCAN gives noise points the label -1. Each line prints the number of clusters, then the number "
                 "of noise points. What does this print?",
        analogy='eps is like the zoom level of a map. Zoomed far out, towns merge into one blob; zoomed far in, every house stands alone.',
        topic="dbscan", level=2),
    mcq("DBSCAN runs on the six points below with eps = 1 and min_samples = 4 (a point counts itself). What are "
        "P, Q and R?",
        ["P core, Q border, R noise", "P core, Q noise, R noise",
         "P core, Q core, R border", "P border, Q border, R noise"], 0,
        "Count the points within 1 of each. A point that is not core can still sit next to one that is.",
        "P has b, c, Q and itself within 1: four points, so it is core. Q has only P and itself (two), so it is not "
        "core, but it lies within eps of the core point P and joins P's cluster as a border point. R has nobody "
        "within 1 and is near no core point: noise.",
        lang="text", code="""
 position: 0.0  0.4  0.8  1.2       2.0              6.0
 point:     a    b    c    P         Q                R

 eps = 1, min_samples = 4
""",
        topic="dbscan", level=2),
    fill("DBSCAN with eps = 1 and min_samples = 2 runs on the 1-D points 1, 1.5, 2 and 9. The number of points it "
         "labels as noise is ____.", "1",
         "Which point has nobody else within a distance of 1?",
         "1, 1.5 and 2 each have a neighbour within 1, so they are core points and form one cluster. The point 9 has "
         "only itself within eps and is next to no core point, so it is left out as noise. k-means would have had "
         "to put 9 into a cluster, or give it a cluster of its own.",
         topic="dbscan", level=2),
    out("""import numpy as np
from sklearn.cluster import DBSCAN
X = np.array([1, 2, 3, 4.4, 9]).reshape(-1, 1)
db = DBSCAN(eps=1.5, min_samples=3).fit(X)
core = len(db.core_sample_indices_)          # how many core points
noise = int((db.labels_ == -1).sum())
print(core, len(X) - core - noise, noise)""",
        ["2 2 1", "4 0 1", "3 1 1", "2 0 3"], 0,
        "For each point, count the points within 1.5, itself included. Three or more makes it core.",
        "Counts within 1.5: the point 1 has 2, the point 2 has 3, the point 3 has 3, 4.4 has 2 and 9 has 1. So only "
        "2 and 3 are core. The points 1 and 4.4 are not core but each lies within 1.5 of a core point, so they are "
        "border points of the same cluster. 9 is noise. Being in a cluster does not require being core.",
        question="The code prints the number of core points, border points and noise points. What does it print?",
        diagram="""
  1     2     3       4.4                      9
  .     .     .        .                       .

  eps = 1.5, min_samples = 3
""",
        topic="dbscan", level=3),
    mcq("A common way to choose eps: for every point, compute the distance to its k-th nearest neighbour (k = "
        "min_samples), sort these distances and plot them. Where on the plot is a sensible eps?",
        ["At the knee, where the sorted distances start to rise steeply",
         "At the smallest distance, so that every cluster is very tight",
         "At the largest distance, so that no point is left as noise",
         "At the mean distance, so that half of the points are core"], 0,
        "Points inside clusters have a small k-th neighbour distance. Which points have a large one?",
        "Most points sit in crowded regions and have a small distance to their k-th neighbour; isolated points have "
        "a large one. The sorted curve is flat, then turns up sharply where the noise begins. An eps at that knee "
        "makes the crowded points core and leaves the isolated ones as noise. The largest value would merge everything.",
        diagram="""
 k-th neighbour
 distance                          *
                                  *
                               * *
        * * * * * * * * * * *        <- knee: eps here
        +------------------------------
          points, sorted by that distance
""",
        topic="dbscan", level=3),
    out("""import numpy as np
from sklearn.cluster import DBSCAN
X = np.array([0, .2, .4, 1.5, 1.7, 1.9, 10, 12, 14]).reshape(-1, 1)
for eps in (0.5, 2.5):
    lab = DBSCAN(eps=eps, min_samples=2).fit(X).labels_
    print(int((lab == -1).sum()), lab[0] == lab[3])""",
        ["3 False\n0 True", "0 False\n0 True", "3 False\n0 False", "3 True\n0 True"], 0,
        "The loose points are 2 apart. The two tight groups are 1.1 apart. Compare both with each eps.",
        "eps = 0.5 finds the two tight groups but the loose points, 2 apart, are all noise. eps = 2.5 is wide enough "
        "for the loose group, but it also bridges the 1.1 gap between the tight groups and merges them. No single "
        "eps gives all three groups: DBSCAN has one idea of 'crowded' and this data has two densities.",
        question="Two tight groups (near 0.2 and near 1.7) and one loose group (10, 12, 14). Each line prints the "
                 "number of noise points, then whether the two tight groups ended in the same cluster. What does "
                 "it print?",
        diagram="""
 tight   tight                 loose
  ...     ...              .      .      .
 0-0.4  1.5-1.9           10     12     14
 gaps 0.2 inside, 1.1 between;   gaps 2
""",
        topic="dbscan", level=4),
    mcq("DBSCAN is run on 300-dimensional text embeddings. At eps = 0.80 about 95% of the points are noise; at "
        "eps = 0.85 nearly everything is one cluster. What is the most likely cause?",
        ["In high dimensions the pairwise distances are nearly all alike",
         "min_samples is too low, so almost every point becomes a core point",
         "DBSCAN needs the number of clusters, and it was left unset",
         "The rows were not shuffled, so border points were mislabelled"], 0,
        "For eps to work, 'near' and 'far' must be clearly different numbers.",
        "With hundreds of features, distances between points bunch into a narrow band. Just below the band nobody "
        "has neighbours; just above it everybody is everybody's neighbour, so no eps separates crowded from empty. "
        "Reduce the dimensions first, or use a method that does not rely on one global radius. A low min_samples "
        "would not explain 95% noise.",
        topic="dbscan", level=4),
    tf("In DBSCAN, a border point lying within eps of core points from two different clusters is given to whichever "
       "cluster reaches it first, so its label can depend on the order of the rows.", True,
       "Core points are fixed by the data. Is the same true for a point that two clusters could both claim?",
       "Which points are core, and which core points are connected, depends only on the data, so the clusters' "
       "cores are the same in any row order. A border point is not core and can be within eps of two clusters; the "
       "algorithm gives it to the cluster that is expanded first. Shuffling rows can change a few such labels.",
       topic="dbscan", level=4),

    # ---------------- gmm-em ----------------
    mcq("A Gaussian mixture model reports for one customer: segment A 0.7, segment B 0.3. How should you read this?",
        ["The customer probably belongs to A, but B is quite possible",
         "The customer is 0.7 units from A's centre and 0.3 from B's",
         "The model failed, as a customer can be in only one segment",
         "The customer spends 70% of the budget in A and 30% in B"], 0,
        "The two numbers add up to 1.",
        "A mixture model gives a probability for each group (a soft assignment), not one hard label. 0.7 / 0.3 says "
        "A is the better guess and that the customer lies in the overlap between the groups. These are not "
        "distances: a larger number means more likely, not farther away.",
        analogy="A weather forecast of 70% rain does not say it is raining; it tells you how sure the forecaster is.",
        topic="gmm-em", level=1),
    fill("A mixture model with three components gives one point the probabilities 0.5 for the first and 0.2 for the "
         "second. The probability for the third must be ____.", "0.3",
         "The point came from one of the three components.",
         "The probabilities of belonging (called responsibilities) add up to 1 for every point: 1 - 0.5 - 0.2 = 0.3. "
         "k-means is the extreme case where one of them is 1 and all the others are 0.",
         topic="gmm-em", level=1),
    out("""import math

def bell(x, mean):                 # Gaussian curve with spread 1
    return math.exp(-0.5 * (x - mean) ** 2)

for x in (1, 2):                   # two equal components at 0 and 4
    share = bell(x, 0) / (bell(x, 0) + bell(x, 4))
    print(round(share, 2))""",
        ["0.98\n0.5", "0.75\n0.5", "0.98\n0.98", "0.5\n0.5"], 0,
        "x = 2 is exactly halfway between 0 and 4. x = 1 is three times nearer to 0 than to 4.",
        "This is the E-step for the component at 0: its bell height at x, divided by the total height of both "
        "components. At x = 2 both are equally high, so 0.5. At x = 1 the first is e^4 (about 55) times higher, "
        "giving 0.98. The probability falls off far faster than the distance ratio 3:1 suggests.",
        question="Two equally likely bell curves with centres 0 and 4. For each x the code prints the probability "
                 "that x came from the one at 0. What does it print?",
        diagram="""
      bell at 0           bell at 4
        _                   _
      /   \\               /   \\
  ___/     \\_____________/     \\___
        0    1    2    3    4
             ^    ^
""",
        topic="gmm-em", level=2),
    fill("In the M-step each component's new mean is the average of all points, each weighted by its responsibility. "
         "Component A has responsibilities 1, 1 and 0.5 for the points 1, 3 and 9. Its new mean is "
         "(1*1 + 1*3 + 0.5*9) / (1 + 1 + 0.5) = ____.", "3.4",
         "The top is 8.5 and the bottom is 2.5.",
         "8.5 / 2.5 = 3.4. The point 9 belongs only half to A, so it pulls A's mean half as hard as a full member "
         "would. With hard assignments (9 fully in or fully out) the mean would be 4.33 or 2.0: the soft version "
         "lands in between.",
         topic="gmm-em", level=2),
    mcq("A mixture component can be limited to a 'spherical' covariance (one spread, the same in every direction) "
        "or allowed a 'full' covariance. What does the full one add?",
        ["The cluster can be a stretched and tilted ellipse",
         "The cluster can bend into a banana or a ring shape",
         "The cluster can hold points of several other clusters",
         "The cluster can have more than one centre at a time"], 0,
        "A covariance holds one spread per feature, plus how pairs of features move together.",
        "A full covariance gives each direction its own spread and lets features vary together, so the bell can be "
        "long in one direction and tilted. It is still a single bell around one mean: an ellipse, never a curve or "
        "a ring. The price is many more numbers to estimate per component.",
        diagram="""
  spherical        full
    . . .             . .
   . . . .          . . .
    . . .         . . .
                 . .
  round only     stretched + tilted
""",
        topic="gmm-em", level=2),
    mcq("Which two changes turn EM for a Gaussian mixture into k-means?",
        ["Hard 0/1 assignments, and one shared round spread for all components",
         "Soft assignments, and a separate full covariance for every component",
         "Hard 0/1 assignments, and a separate full covariance per component",
         "Soft assignments, and one shared mean for all of the components"], 0,
        "What does k-means know about a cluster besides its centre?",
        "If every component has the same round spread, the most likely component for a point is simply the nearest "
        "mean. Replace the probabilities by 1 for that component and 0 for the rest, and the M-step becomes 'mean of "
        "the assigned points'. That is assign-and-update. So k-means inherits the mixture's hidden assumption: "
        "round clusters of equal spread.",
        topic="gmm-em", level=3),
    out("""import numpy as np
from sklearn.cluster import KMeans
from sklearn.mixture import GaussianMixture
from sklearn.metrics import adjusted_rand_score as ari
rng = np.random.default_rng(0)
big = rng.normal(0, 3, (300, 2))             # wide group, 300 rows
small = rng.normal([7, 0], 0.3, (60, 2))     # tight group beside it
X, truth = np.vstack([big, small]), np.repeat([0, 1], [300, 60])
km = KMeans(n_clusters=2, n_init=10, random_state=0).fit_predict(X)
gm = GaussianMixture(2, n_init=5, random_state=0).fit(X).predict(X)
print(bool(ari(truth, km) > 0.9), bool(ari(truth, gm) > 0.9))""",
        ["False True", "True False", "True True", "False False"], 0,
        "k-means puts its border halfway between two centres. A mixture also learns a size and a spread per group.",
        "k-means cuts the wide group and hands a large part of it to the small cluster, because a border halfway "
        "between two centres lowers inertia more than the real border does. The mixture learns that one component "
        "is wide and common and the other tight and rare, and recovers the two groups almost exactly. Weights and "
        "covariances are what k-means lacks.",
        question="A wide group of 300 rows and a tight group of 60 beside it. The adjusted Rand index (ARI) is 1.0 "
                 "when a grouping matches the true groups exactly. The code prints whether k-means scores above "
                 "0.9, then whether a Gaussian mixture does. What does it print?",
        diagram="""
        .   .    .
     .    .   .    .   .
   .   .    .   .    .    .   ::   <- tight group (60)
     .    .   .    .   .
        .   .    .
   wide group (300)
""",
        topic="gmm-em", level=3),
    fill("A full covariance matrix for d features is symmetric, so it holds d * (d + 1) / 2 separate numbers. For "
         "d = 50 features that is ____ numbers for each component.", "1275",
         "50 * 51 / 2.",
         "50 * 51 / 2 = 1275 per component, so a 10-component mixture estimates over 12,000 covariance numbers. With "
         "a few thousand rows that cannot be done reliably. On wide data, restrict the covariance (diagonal, or one "
         "shared by all components) or reduce the dimensions first.",
         topic="gmm-em", level=3),
    out("""import math
n = 300                                   # rows
# components: (total log-likelihood, number of parameters)
fits = {1: (-900.0, 2), 2: (-640.0, 5), 3: (-636.0, 8), 4: (-633.0, 11)}
bic = {k: -2 * ll + p * math.log(n) for k, (ll, p) in fits.items()}
print(max(fits, key=lambda k: fits[k][0]), min(bic, key=bic.get))""",
        ["4 2", "2 2", "4 4", "2 4"], 0,
        "ln(300) is about 5.7, so three more parameters cost about 17. How much does -2 * log-likelihood gain?",
        "The log-likelihood is highest with 4 components, as it nearly always is for the largest model: extra "
        "components can follow the training points more closely, just as inertia falls with k. BIC charges 3 * "
        "ln(300), about 17, for each extra component. Going from 2 to 3 improves -2 * log-likelihood by only 8, so "
        "BIC is lowest at 2. Compare mixtures with a penalised score, not with the raw likelihood.",
        question="Mixtures with 1 to 4 components were fitted to 300 rows of one feature. BIC = -2 * log-likelihood "
                 "+ parameters * ln(n), and lower is better. The code prints the number of components with the "
                 "highest log-likelihood, then the number with the lowest BIC. What does it print?",
        topic="gmm-em", level=3),
    mcq("While a mixture is being fitted, one component's mean lands exactly on a single data point and its "
        "variance shrinks toward 0. Why is this a failure and not a perfect fit?",
        ["Likelihood grows without limit while the component explains one point",
         "Likelihood falls to zero, so EM stops before the other components fit",
         "The component's weight turns negative, which breaks the next E-step",
         "The other components are forced to move onto that same data point"], 0,
        "How tall is a bell curve that has almost no width?",
        "A bell with variance near 0 is an enormously tall spike. Sitting on one point, it makes that point's "
        "likelihood as large as you like, so 'maximum likelihood' rewards a component that describes one row and "
        "nothing else. Libraries add a small constant to the variances to block this; restarts or fewer "
        "components also help.",
        topic="gmm-em", level=4),
    out("""import numpy as np
from sklearn.mixture import GaussianMixture
from sklearn.metrics import adjusted_rand_score as ari
rng = np.random.default_rng(0)
x = rng.uniform(0, 4, 200)                        # two thin stripes
y = np.repeat([0.0, 1.0], 100) + rng.normal(0, 0.05, 200)
X, stripe = np.column_stack([x, y]), np.repeat([0, 1], 100)
a = GaussianMixture(2, random_state=0).fit(X)     # default start
b = GaussianMixture(2, means_init=[[2, 0], [2, 1]],
                    random_state=0).fit(X)        # a centre per stripe
print(bool(ari(stripe, a.predict(X)) > 0.9),
      bool(ari(stripe, b.predict(X)) > 0.9), bool(b.score(X) > a.score(X)))""",
        ["False True True", "True True False", "False False False", "True False False"], 0,
        "By default the mixture starts from a k-means result. What does k-means do to long stripes?",
        "Full covariances can describe two thin stripes, but the default fit starts from k-means, which cuts the "
        "stripes left/right, and EM stays in that local optimum. Started with one centre in each stripe, EM finds "
        "the stripes, and its higher likelihood shows that this fit is the better one. A flexible model does not "
        "help if the optimiser never reaches the good solution: try several different starts and keep the fit "
        "with the highest likelihood.",
        question="Two thin horizontal stripes of 100 points each. `a` is a default 2-component mixture with full "
                 "covariances; `b` is the same model started with one centre in the middle of each stripe. The code "
                 "prints whether `a` recovers the stripes, whether `b` does, and whether `b` reached a higher "
                 "likelihood (`score`). What does it print?",
        topic="gmm-em", level=4),

    # ---------------- evaluation ----------------
    mcq("You have a clustering and no true labels at all. Which check is still possible?",
        ["The silhouette, which uses only the data and the grouping",
         "Accuracy, which counts rows with the right cluster number",
         "The adjusted Rand index, which compares with the true groups",
         "A confusion matrix of the true group against the found group"], 0,
        "Three of these need a column of correct answers.",
        "Internal measures such as the silhouette need only the points and their cluster assignments: they ask "
        "whether points are near their own cluster and far from the next. Accuracy, the adjusted Rand index and a "
        "confusion matrix all compare against true groups, which you do not have.",
        topic="evaluation", level=1),
    out("""truth = [0, 0, 1, 1]
found = [0, 0, 0, 1]
pairs = [(i, j) for i in range(4) for j in range(i + 1, 4)]
agree = sum((truth[i] == truth[j]) == (found[i] == found[j])
            for i, j in pairs)
print(agree, len(pairs), agree / len(pairs))""",
        ["3 6 0.5", "5 6 0.83", "3 4 0.75", "2 6 0.33"], 0,
        "Row 2 is the only one placed differently. Which pairs include row 2?",
        "Four rows make 6 pairs. A pair agrees when both groupings keep it together or both keep it apart. The "
        "three pairs without row 2 agree; the three pairs with row 2 disagree. So the Rand index is 3 / 6 = 0.5. "
        "Counting pairs never uses the cluster numbers themselves, so renaming clusters cannot change the score.",
        question="The Rand index is the share of pairs of rows on which two groupings agree. What does this print?",
        topic="evaluation", level=2),
    mcq("The plain Rand index of a random grouping against the truth is often well above 0. What does the "
        "'adjusted' Rand index change?",
        ["It removes chance agreement, so a random grouping scores about 0",
         "It renames the clusters so that their numbers match the truth",
         "It ignores the pairs of rows that lie in different true groups",
         "It divides by the number of clusters, so a large k scores less"], 0,
        "Many pairs are 'apart' in both groupings just by luck.",
        "Two unrelated groupings still agree on many pairs, mostly pairs that both happen to keep apart. The "
        "adjusted Rand index subtracts the agreement expected by chance and rescales, so unrelated groupings score "
        "about 0 (slightly negative is possible) and identical ones score 1. That makes scores comparable across "
        "different numbers of clusters.",
        analogy='Like negative marking on a multiple-choice test: it is set so that pure guessing averages zero marks.',
        topic="evaluation", level=2),
    out("""from sklearn.metrics import rand_score, adjusted_rand_score
truth = [0, 0, 0, 0, 1, 1, 1, 1]
found = [0, 1, 0, 1, 0, 1, 0, 1]      # alternates: unrelated to truth
print(round(rand_score(truth, found), 2),
      round(adjusted_rand_score(truth, found), 2))""",
        ["0.43 -0.17", "0.0 0.0", "0.43 0.43", "1.0 0.0"], 0,
        "One score counts lucky agreement, the other subtracts it.",
        "The alternating grouping has nothing to do with the truth, yet the plain Rand index is 0.43 because many "
        "pairs agree by luck. The adjusted version is -0.17: slightly worse than chance, which is its way of saying "
        "'no relation'. Report the adjusted score; a plain Rand index of 0.43 sounds like partial success.",
        topic="evaluation", level=2),
    out("""import numpy as np
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs
from sklearn.metrics import adjusted_rand_score as ari
blobs, _ = make_blobs(n_samples=300, centers=3, cluster_std=0.5, random_state=0)
noise = np.random.default_rng(0).random((300, 2))     # no groups at all
for X in (blobs, noise):
    runs = [KMeans(n_clusters=3, n_init=1, random_state=s).fit_predict(X)
            for s in (1, 2, 3, 4, 5)]
    lowest = min(ari(runs[0], r) for r in runs[1:])
    print(bool(lowest > 0.9))""",
        ["True\nFalse", "True\nTrue", "False\nTrue", "False\nFalse"], 0,
        "If the groups are really there, should a different starting seed change them?",
        "On three real blobs every seed returns the same grouping (agreement 1.0). On structureless points k-means "
        "still returns 3 clusters, but where it cuts depends on the start, so two runs can agree as little as about "
        "0.3. "
        "A grouping that does not survive a change of seed, or a resample of the rows, describes the algorithm's "
        "luck and not the data.",
        question="k-means is run with 5 different seeds on real blobs, then on uniform random points. For each data "
                 "set the code finds the LOWEST agreement (adjusted Rand index, 1.0 = identical groupings) "
                 "between the first run and the others, and prints whether it is above 0.9. What does it print?",
        analogy='If an opinion poll names a different winner each time you ask a fresh sample, you stop trusting the poll, not the voters.',
        topic="evaluation", level=3),
    tf("A silhouette score computed with Euclidean distance on unscaled features has the same blind spot as a "
       "k-means run on those unscaled features: the feature with the largest numbers dominates both.", True,
       "What does the silhouette use to decide that two points are near?",
       "The silhouette is built from distances between points, so it sees the data through the same distance as "
       "the clustering did. If rupees swamp years in the clustering, they swamp them in the score too, and the "
       "score will happily confirm a grouping made on one feature. An internal score cannot check the choices "
       "(features, scaling, distance) that it shares with the method.",
       topic="evaluation", level=3),
    out("""from sklearn.datasets import make_moons
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score as sil
from sklearn.metrics import adjusted_rand_score as ari
X, y = make_moons(n_samples=200, noise=0.05, random_state=0)
km = KMeans(n_clusters=2, n_init=10, random_state=0).fit_predict(X)
print(bool(sil(X, km) > sil(X, y)), bool(ari(y, km) > 0.9))""",
        ["True False", "False True", "True True", "False False"], 0,
        "The silhouette likes compact groups that are far apart. Is a crescent compact?",
        "k-means cuts both crescents in half (ARI about 0.26 against the true grouping), yet its silhouette is "
        "higher than that of the true grouping itself (about 0.49 against 0.33). Points at the two ends of one "
        "crescent are "
        "far apart, which the silhouette punishes. An internal score built on compactness can rank the wrong "
        "answer first when clusters are not round.",
        question="Two interlocking crescents; y says which crescent each point truly belongs to. The code prints "
                 "whether the k-means grouping has a higher silhouette than the true grouping y, then whether "
                 "k-means matches y (adjusted Rand index above 0.9). What does it print?",
        diagram="""
     . . . . .
   .           .        upper crescent
  .    . . .    .
      .       .         lower crescent
       . . . .
""",
        topic="evaluation", level=4),
    mcq("You cluster flowers on four petal and sepal measurements and get an adjusted Rand index of 0.2 against "
        "the species labels. A colleague concludes the clustering is 'wrong'. What is the sound view?",
        ["Species is one valid grouping; the data may group well another way",
         "An index below 0.5 proves that the algorithm did not converge",
         "The species labels must contain errors, as clusters show true structure",
         "The index is unreliable here, as it needs clusters of equal size"], 0,
        "Did the algorithm ever see the species column?",
        "A low index says only that the clusters do not match that one labelling. The measurements may separate "
        "the flowers by size or by growing site instead, which is a real structure too. It is a failure only if "
        "recovering species was the goal, and then a classifier trained on the labels is the right tool.",
        topic="evaluation", level=4),

    # ---------------- anomaly ----------------
    tf("Lowering the threshold on an anomaly score flags more rows: it usually catches more of the real anomalies "
       "and also raises more false alarms.", True,
       "Imagine sliding the cut-off down a sorted list of scores.",
       "A detector only ranks rows by how unusual they look. The threshold decides how far down that ranking you "
       "go. Going further down picks up more true anomalies and more ordinary rows together, so the threshold is a "
       "choice between missed cases and wasted reviews, not a property of the data.",
       analogy='Like the sensitivity of a car alarm: turn it up and it catches every thief, and also every passing lorry.',
       topic="anomaly", level=1),
    mcq("Out of 10,000 card payments, 10 are fraud. A 'detector' that never flags anything has what accuracy, and "
        "how many frauds has it caught?",
        ["99.9% accuracy, 0 frauds caught", "0% accuracy, 0 frauds caught",
         "99.9% accuracy, 10 frauds caught", "50% accuracy, 5 frauds caught"], 0,
        "Accuracy counts every correct answer, including every 'not fraud' on a normal payment.",
        "It is right on all 9,990 normal payments and wrong on the 10 frauds: 9,990 / 10,000 = 99.9% accuracy, with "
        "nothing caught. When the thing you look for is rare, accuracy mostly measures how many normal rows there "
        "are. Ask how many real cases were found and how many flags were false.",
        analogy="A smoke alarm with no battery is 'right' on almost every day of the year.",
        topic="anomaly", level=1),
    out("""scores = {"t1": 0.12, "t2": 0.91, "t3": 0.40, "t4": 0.08}
flags = [name for name, s in scores.items() if s > 0.5]
print(flags, len(scores) - len(flags))""",
        ["['t2'] 3", "['t2', 't3'] 2", "['t1', 't3', 't4'] 1", "[] 4"], 0,
        "Which scores are above the threshold of 0.5?",
        "Only t2 (0.91) is above 0.5, so it is the single flag and the other three pass. With a threshold of 0.3, "
        "t3 would be flagged as well. The scores stay the same; the threshold is the part you decide.",
        question="Four transactions with anomaly scores (higher = more unusual). The code prints the flagged ones, "
                 "then how many were not flagged. What does it print?",
        topic="anomaly", level=1),
    mcq("An isolation forest splits the data again and again at random values of random features. Why does an "
        "anomaly get a high score?",
        ["It ends up alone after only a few splits",
         "It needs the most splits before it is alone",
         "It lies closest to the mean of all the rows",
         "It turns up in the fewest of the trees"], 0,
        "Is it easier to cut off a point in a crowd or a point standing by itself?",
        "A random cut is likely to fall in the empty space between an isolated point and everything else, so an "
        "anomaly is separated after very few cuts. A point inside a crowd needs many cuts before it is alone. The "
        "score comes from the average number of cuts over many random trees: fewer cuts, more anomalous.",
        analogy="In twenty questions, 'the only person here wearing a red turban' is found in one question. One "
                "of fifty people in white shirts takes many more.",
        topic="anomaly", level=2),
    out("""x = [1, 2, 3, 4, 20]
# sorted gaps from a to every point; index 0 is a itself (gap 0)
scores = [sorted(abs(a - b) for b in x)[2] for a in x]
print(scores)""",
        ["[2, 1, 1, 2, 17]", "[1, 1, 1, 1, 16]", "[3, 2, 2, 3, 18]", "[0, 0, 0, 0, 0]"], 0,
        "The point itself sits at index 0 of its sorted gaps, so index 2 is the second neighbour.",
        "The scores are 2, 1, 1, 2 and 17. The point 20 has no close neighbours, so its second-nearest neighbour is "
        "17 away while everyone else's is 1 or 2. Distance to the k-th nearest neighbour is the simplest "
        "distance-based anomaly score: a row is unusual if even its nearest neighbours are far.",
        question="Each point's score is the distance to its 2nd nearest neighbour. What does this print?",
        topic="anomaly", level=2),
    fill("A detector flags 20 transactions and 8 of them turn out to be real fraud. Precision is the share of flags "
         "that are real, so its precision is ____.", "0.4",
         "Real ones among the flags, divided by all the flags.",
         "8 / 20 = 0.4: six flags in ten were false alarms. If there were 10 frauds in total, recall would be 8 / 10 "
         "= 0.8. Precision tells you how much reviewing effort is wasted; recall tells you how much fraud slips "
         "through. Report both, because either one alone is easy to make perfect.",
         topic="anomaly", level=2),
    out("""import numpy as np
from sklearn.ensemble import IsolationForest
X = np.random.default_rng(0).normal(size=(200, 2))   # nothing odd planted
for c in (0.05, 0.2):
    flags = IsolationForest(contamination=c, random_state=0).fit_predict(X)
    print(int((flags == -1).sum()))""",
        ["10\n40", "0\n0", "10\n10", "5\n20"], 0,
        "Does the detector need anything odd in the data to fill its quota?",
        "The detector flags 5% of 200 rows (10), then 20% (40), although the data is one ordinary cloud with nothing "
        "planted in it. Contamination only sets the threshold on the scores: it is your statement of how many "
        "anomalies to expect, not a finding. 'It found 5% anomalies' really means 'I asked for 5%'.",
        question="200 ordinary random points. `contamination` is the share of rows the detector is told to flag, "
                 "and fit_predict returns -1 for a flagged row. For two settings the code prints how many rows "
                 "were flagged. What does it print?",
        topic="anomaly", level=2),
    out("""import numpy as np
from sklearn.neighbors import LocalOutlierFactor
x = np.array([0, .1, .2, .3, .4, 1.2, 10, 12, 14, 16, 18])
lof = LocalOutlierFactor(n_neighbors=3).fit(x.reshape(-1, 1))
score = -lof.negative_outlier_factor_   # stored negated: flip it, so higher = more unusual
print(float(x[score.argmax()]), round(float(score[-1]), 1))""",
        ["1.2 1.0", "18.0 3.9", "1.2 3.9", "18.0 1.0"], 0,
        "The method compares how crowded a point's area is with how crowded its neighbours' areas are.",
        "The point 1.2 is only 0.8 from its nearest neighbour, closer than any two points of the loose group (2 "
        "apart). But its neighbours live in a very tight group, so by their standard it is isolated: it gets the "
        "top score (about 3.9). The point 18 is as spaced out as its own neighbours, so it scores 1.0, meaning "
        "normal. A single distance threshold would have got both of these wrong.",
        question="A tight group (0 to 0.4), a loose group (10 to 18) and one point at 1.2. The local outlier factor "
                 "is about 1 for a point whose area is as crowded as its neighbours' areas. The code prints the "
                 "most unusual point, then the score of the point 18. What does it print?",
        diagram="""
 tight        ?                 loose
 :::::        .         .    .    .    .    .
 0-0.4       1.2       10   12   14   16   18
""",
        topic="anomaly", level=3),
    out("""total, fraud_rate = 1_000_000, 0.001
recall, false_alarm_rate = 0.9, 0.01
fraud = total * fraud_rate
hits = recall * fraud
false_alarms = false_alarm_rate * (total - fraud)
print(round(hits), round(false_alarms),
      round(hits / (hits + false_alarms), 2))""",
        ["900 9990 0.08", "900 9990 0.9", "900 100 0.9", "1000 9990 0.09"], 0,
        "1% of the normal payments is a much bigger number than 90% of the frauds.",
        "There are 1,000 frauds and 999,000 normal payments. The detector catches 900 frauds but also flags 1% of "
        "the normal ones: 9,990 false alarms. So only 900 of 10,890 flags are real, a precision of 0.08. When "
        "anomalies are rare, even a small false-alarm rate buries the true cases. Always work out the flags per "
        "true case before promising anything.",
        question="A detector catches 90% of frauds and wrongly flags 1% of normal payments. One payment in a "
                 "thousand is fraud. The code prints the true hits, the false alarms and the precision of the "
                 "flags. What does it print?",
        analogy='At airport security nearly every bag pulled aside for a second look belongs to an ordinary traveller.',
        topic="anomaly", level=3),
    out("""import numpy as np
rng = np.random.default_rng(0)
def cuts_to_isolate(x, target):
    n = 0
    while len(x) > 1:                        # cut at a random value
        cut = rng.uniform(x.min(), x.max())
        x = x[x < cut] if target < cut else x[x >= cut]
        n += 1
    return n
x = np.array([1., 2, 3, 4, 5, 6, 50])
for t in (50, 3):
    print(round(float(np.mean([cuts_to_isolate(x, t) for _ in range(500)]))))""",
        ["1\n4", "4\n1", "1\n1", "6\n6"], 0,
        "A cut falls anywhere between 1 and 50 with equal chance. How much of that range is the empty gap?",
        "The first cut lands in the empty stretch between 6 and 50 with probability 44/49, which isolates 50 at "
        "once: about 1.1 cuts on average. The point 3 sits inside the group and needs about 4.3 cuts. An isolation "
        "forest scores each row by this average path length over many random trees, in any number of dimensions, "
        "without computing a single distance between rows.",
        question="The function keeps the side of a random cut that holds `target` and counts the cuts until "
                 "`target` is alone. The code prints the average count over 500 tries, rounded to a whole number, "
                 "for the point 50 and then for the point 3. What does it print?",
        diagram="""
  1 2 3 4 5 6                               50
  . . . . . .                               .
            |<-------- empty stretch ------>|
  a random cut lands somewhere between 1 and 50
""",
        topic="anomaly", level=3),
    mcq("An isolation forest is fitted on last month's server logs. During that month an ongoing attack produced "
        "15% of all rows. Why may the detector miss the same attack next month?",
        ["The attack rows were common and alike, so they look normal to it",
         "An isolation forest can only flag rows identical to training rows",
         "The detector needs labels, and the attack rows had not been labelled",
         "With 15% attack rows the trees grow too deep to score any row"], 0,
        "What does an unsupervised detector treat as 'normal'?",
        "Unsupervised detectors assume anomalies are few and different. A large, tightly grouped attack forms a "
        "dense region of its own, which takes many splits to isolate, so it scores as ordinary. Fit on a period "
        "known to be clean (novelty detection), or use the confirmed attack rows as labels for a supervised model.",
        topic="anomaly", level=4),
    mcq("Fraud analysts can review 50 alerts a day. You have 200 confirmed fraud cases from last year for comparing "
        "two detectors. Which comparison is the most useful?",
        ["How many of each detector's 50 top-scored rows per day were fraud",
         "Which detector has the higher accuracy over all the transactions",
         "Which detector gives the higher average score to all transactions",
         "Which detector flags the larger number of transactions per day"], 0,
        "Only the top 50 scores of each day will ever be looked at.",
        "The team acts on the 50 highest scores, so what matters is how much confirmed fraud sits in that top 50 "
        "(precision and recall at the review budget). Accuracy is near 100% for both and says nothing, an average "
        "score has no meaning across detectors, and flagging more rows than can be reviewed adds no value.",
        topic="anomaly", level=4),
]
