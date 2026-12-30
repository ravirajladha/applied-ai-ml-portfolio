from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-svm"

TOPICS = [
    ("max-margin", "The maximum-margin idea"),
    ("support-vectors", "Support vectors"),
    ("soft-margin", "Soft margin and C"),
    ("hinge-loss", "Hinge loss"),
    ("kernel-trick", "The kernel trick"),
    ("rbf-gamma", "The RBF kernel and gamma"),
    ("kernel-choice", "Linear and polynomial kernels, choosing a kernel"),
    ("scaling", "Scaling and preprocessing"),
    ("svr-multiclass", "SVM for regression and for multiclass"),
    ("cost-choice", "Cost on large data and when to pick an SVM"),
]

LESSONS = {
    "max-margin": lesson(
        "Many different lines can separate two groups of points. A support vector machine (SVM) has a rule for "
        "picking one: leave the widest possible empty street between the groups.",
        ["The margin of a boundary is the distance from it to the nearest training point. The empty street is twice the margin.",
         "The SVM chooses the boundary with the largest margin, which puts it in the middle of the gap between the two closest points of opposite classes.",
         "A wide street is safer: a new point that differs a little from the training points still lands on the correct side.",
         "The boundary is written `w . x + b = 0`. The number `w . x + b` is the score of a point: its sign gives the class.",
         "`w` and `b` are scaled so the street's two edges score -1 and +1. The street is then `2 / ||w||` wide, so a wide street means a short `w`."],
        example="""
 class A                          class B
  o    o                           x    x
  2    3            6              9   10
       |<--- 3 ---->|<---- 3 ----->|
      edge       boundary        edge
 nearest points 3 and 9 -> boundary at 6
 margin = 3, street = 6 wide
 a line at 4 also separates, but its margin is only 1
""",
        lang="text",
        trap="Thinking the separating line is unique. Any line through the gap separates the training data; "
             "they differ in how they treat new points, and the SVM picks the one furthest from both classes."),
    "support-vectors": lesson(
        "An SVM is decided by very few training points. Knowing which ones tells you what the model stores, "
        "why far-away points are harmless and what a high count warns about.",
        ["Support vectors are the training points that lie on the edge of the street, inside it, or on the wrong side of the boundary.",
         "Every other point sits safely behind its edge. Delete it or move it further back and the boundary does not change.",
         "Move or delete a support vector and the boundary can move, because it is one of the points holding the street in place.",
         "The fitted model keeps only the support vectors, so prediction time grows with their number.",
         "When most of the training set ends up as support vectors, the classes overlap heavily or the model is memorising single points."],
        example="""
from sklearn.svm import SVC
X = [[1], [4], [5], [11], [13], [20]]
y = [0, 0, 0, 1, 1, 1]
s = SVC(kernel='linear', C=1000).fit(X, y)
print(s.support_vectors_.ravel().tolist())  # [5.0, 11.0]
print(len(X), "points,", len(s.support_), "kept")
# 6 points, 2 kept
""",
        trap="Believing support vectors are only the points exactly on the edge. With overlapping classes, every "
             "point inside the street and every misclassified training point is a support vector too."),
    "soft-margin": lesson(
        "Real data overlaps and contains wrong labels, so a street with no points inside may not exist. The soft "
        "margin lets points break the rule at a price, and `C` is that price.",
        ["A hard margin allows no point inside the street. One mislabelled point can make that impossible or squeeze the street to almost nothing.",
         "A soft margin lets a point sit inside the street or on the wrong side. How far it intrudes is its slack, and each unit of slack costs `C`.",
         "Large `C`: violations are expensive, so the street narrows to fit every training point, including outliers.",
         "Small `C`: violations are cheap, so the street stays wide and some training points are left on the wrong side.",
         "Training accuracy tends to rise as `C` grows, so it cannot choose `C`. Cross-validation over powers of ten does."],
        example="""
cost = (1/2) * ||w||^2   +   C * (sum of slacks)
        wide street           few violations

slack of one point = how far it is past its own edge
  behind its edge              : 0
  inside the street, right side: between 0 and 1
  wrong side of the boundary   : more than 1
""",
        lang="text",
        trap="Reading a large `C` as the safe choice because it makes fewer training mistakes. It lets one odd "
             "point drag the boundary, which is overfitting. Small `C` is the more regularised setting."),
    "hinge-loss": lesson(
        "Hinge loss is the SVM's way of scoring one prediction. It asks for more than being right: it wants "
        "the point to be right with room to spare.",
        ["Labels are written as -1 and +1. Then `y * score` is positive when the point is on the correct side and grows as it moves away from the boundary.",
         "Hinge loss is `max(0, 1 - y * score)`: zero once `y * score` reaches 1, and rising in a straight line below that.",
         "A correctly classified point with `y * score` between 0 and 1 is inside the street and still pays a loss.",
         "Points with zero loss do not pull on the boundary at all, which is why only support vectors matter.",
         "Log loss, used by logistic regression, is never exactly zero, so there every point keeps a small pull."],
        example="""
def hinge(y, score):
    return max(0, 1 - y * score)

print(hinge(+1, 4))     # 0    right side, far away
print(hinge(+1, 0.2))   # 0.8  right side, inside street
print(hinge(-1, 2))     # 3    wrong side
""",
        trap="Assuming a correct prediction costs nothing. Hinge loss is zero only from `y * score = 1` upwards; "
             "a correct point with `y * score = 0.2` still has a loss of 0.8."),
    "kernel-trick": lesson(
        "Some data cannot be split by any straight line. The kernel trick lets the same SVM draw curved "
        "boundaries by swapping one small piece of its arithmetic.",
        ["Adding features such as `x**2` or `x1 * x2` can make tangled data separable by a straight line in the bigger space.",
         "A kernel `K(x, z)` is a function that takes two points and returns one number saying how similar they are.",
         "A valid kernel equals a dot product of some hidden features of the two points, computed without ever building those features.",
         "The SVM's training and prediction use the data only through dot products of pairs of points, so each one can be replaced by `K`.",
         "A kernel SVM predicts with a weighted sum of similarities between the new point and the support vectors. It has no weight per input feature."],
        example="""
import numpy as np
x, z = np.array([1, 1]), np.array([2, 1])
k = (x @ z) ** 2            # kernel: one dot product

def phi(v):                 # the hidden features
    a, b = v
    return np.array([a*a, a*b, b*a, b*b])

print(k, phi(x) @ phi(z))   # 9 9
""",
        trap="Picturing the SVM building a huge table of new features. It never does: it only computes one "
             "similarity number per pair of points, which is why even infinitely many hidden features are affordable."),
    "rbf-gamma": lesson(
        "The RBF (radial basis function) kernel is the usual choice for curved boundaries. Its one setting, "
        "`gamma`, decides how far the influence of each training point reaches.",
        ["RBF similarity is `exp(-gamma * d**2)`, where `d` is the distance between two points. It is 1 at distance 0 and falls towards 0.",
         "A large `gamma` makes the similarity drop quickly, so each training point affects only its close neighbourhood.",
         "Too large a `gamma` gives a small island around every training point: perfect on training data, poor on new data.",
         "Too small a `gamma` makes all points look alike, so the boundary can hardly bend and the model underfits.",
         "`gamma` and `C` work together, so they are tuned as a pair over powers of ten with cross-validation."],
        example="""
import numpy as np

def rbf(d, gamma):
    return round(float(np.exp(-gamma * d**2)), 2)

print(rbf(0, 0.1))    # 1.0   same point
print(rbf(2, 0.1))    # 0.67  near
print(rbf(6, 0.1))    # 0.03  far: hardly counts
print(rbf(6, 0.01))   # 0.7   smaller gamma: longer reach
""",
        trap="Mixing up the direction of `gamma`. Large `gamma` means short reach and a wiggly boundary; "
             "small `gamma` means long reach and a smooth one. It is the opposite of a radius."),
    "kernel-choice": lesson(
        "Choosing a kernel is choosing what \"similar\" means for your data. Three kernels cover most work, "
        "and there is a sensible order to try them in.",
        ["The linear kernel is the plain dot product. It gives a straight boundary, is the fastest, and is usually enough when there are many features.",
         "The polynomial kernel raises a dot product to a power, the degree. Degree 2 can use products of two features, degree 3 products of three.",
         "The RBF kernel can fit any smooth shape and has a single kernel setting, which makes it the usual non-linear default.",
         "Try linear first. Move to RBF when linear underfits and the data has few features and a modest number of rows.",
         "Compare kernels by cross-validated score, never by training accuracy, which favours the most flexible one."],
        example="""
linear   K = x . z                  straight boundary
poly     K = (g * x . z + r) ** d   curves of degree d
rbf      K = exp(-g * dist ** 2)    any smooth shape

order to try: linear -> rbf -> compare by validation
many features (text): linear is often enough
""",
        lang="text",
        trap="Reaching for the most flexible kernel first. On data with thousands of features a linear kernel "
             "often scores as well as RBF, trains far faster and has one setting less to tune."),
    "scaling": lesson(
        "Kernels measure dot products and distances, and those are ruled by whichever feature has the biggest "
        "numbers. Scaling the features is the step that most often decides whether an SVM works.",
        ["A feature in rupees with values in the lakhs swamps a feature in years when distances are computed.",
         "Standardising subtracts the column's mean and divides by its standard deviation, so every feature ends with mean 0 and spread 1.",
         "The scaler's mean and spread are learned from the training rows only and then applied unchanged to validation and test rows.",
         "Putting the scaler and the SVM in one pipeline makes cross-validation refit the scaler inside every fold.",
         "A category such as a city must be one-hot encoded; codes 1, 2, 3 would claim that some cities are closer than others."],
        example="""
import numpy as np
age = np.array([20., 30., 40.])
pay = np.array([20000., 50000., 80000.])

def z(col):
    out = (col - col.mean()) / col.std()
    return out.round(2).tolist()

print(z(age))   # [-1.22, 0.0, 1.22]
print(z(pay))   # [-1.22, 0.0, 1.22]
""",
        trap="Skipping scaling because the model \"ran fine\". An unscaled SVM gives no error: it quietly "
             "ignores the small-number features and returns a weak model."),
    "svr-multiclass": lesson(
        "The same margin idea stretches to two other jobs: predicting a number (support vector regression, "
        "SVR) and choosing among more than two classes.",
        ["SVR fits a line with a tube around it of half-width epsilon. A point inside the tube costs nothing, however it sits.",
         "A point outside the tube costs its distance beyond the tube's edge, and only those points and the ones on the edge are support vectors.",
         "A wider tube ignores more points and gives a simpler model; a tube wider than the spread of the targets predicts one constant.",
         "One-vs-rest builds one classifier per class (that class against all others), so `k` classes need `k` classifiers.",
         "One-vs-one builds one classifier per pair of classes, `k * (k - 1) / 2` in all, and the class with the most pairwise wins is predicted."],
        example="""
SVR with epsilon = 2
  true 50, predicted 51  -> inside the tube, cost 0
  true 50, predicted 55  -> 3 beyond the tube, cost 3

5 classes
  one-vs-rest: 5 classifiers
  one-vs-one : 5 * 4 / 2 = 10 classifiers
""",
        lang="text",
        trap="Expecting SVR to chase every point like least squares does. Errors smaller than epsilon are "
             "ignored on purpose, so a small residual on every training point is the intended result."),
    "cost-choice": lesson(
        "An SVM is a strong choice in a particular zone and a poor one outside it. Knowing the costs lets you "
        "pick it, or pass it over, for a reason.",
        ["A kernel SVM compares training points in pairs, so training time grows roughly with the square to the cube of the number of rows.",
         "The table of all pairwise similarities has `n * n` entries, which stops fitting in memory long before a million rows.",
         "SVMs suit small and medium data with scaled numeric features, and a linear SVM suits wide, sparse data such as text.",
         "An SVM returns a score that says which side and how far. It is not a probability; that needs an extra calibration step.",
         "Logistic regression gives probabilities and scales to huge data; tree ensembles handle mixed, unscaled tabular data with little preparation."],
        example="""
n = 50_000
print(n * n * 8 / 1e9)          # 20.0  GB, full matrix
print((3 * n) ** 2 // n ** 2)   # 9  3x rows, 9x the pairs
""",
        trap="Treating the SVM's decision score as a probability. A score of 2.5 only says the point is well "
             "inside its side; scores have no upper limit and are not calibrated."),
}

QUESTIONS = [
    # ------------------------------------------------------------ max-margin
    tf("If two classes of points can be separated by a straight line, then exactly one straight line separates them.", False,
       "Picture a gap between two groups and tilt or slide a ruler inside it.",
       "Any line that stays inside the gap separates the training points, so there are infinitely many. "
       "That is why an SVM needs an extra rule, the widest margin, to choose one of them.",
       topic="max-margin", level=1),
    fill("The margin of a boundary is its distance to the nearest training point. A boundary is drawn at x = 4. "
         "The closest point of class A is at x = 2 and the closest point of class B is at x = 7. "
         "The margin of this boundary is _____.", "2",
         "Measure from the boundary to each class, then ask which point is nearest.",
         "The boundary is 2 away from class A and 3 away from class B. The margin is the smaller distance, 2. "
         "Sliding the boundary to 4.5 would make both distances 2.5 and so give a bigger margin.",
         diagram="""
   A   A        |              B   B
   1   2        4              7   8
""",
         topic="max-margin", level=1),
    out("from sklearn.svm import SVC\nX = [[0], [1], [2], [6]]\ny = [0, 0, 0, 1]\ns = SVC(kernel='linear', C=1000).fit(X, y)\n"
        "w, b = s.coef_[0][0], s.intercept_[0]\nprint(round(float(-b / w), 2))   # where the score is 0",
        ["4.0", "3.5", "2.25", "2.0"], 0,
        "Which two points of opposite classes face each other across the gap?",
        "The nearest points of the two classes are 2 and 6, and the widest street puts the boundary halfway between "
        "them, at 4.0. The three points of class 0 do not pull it towards their average (3.5 is halfway between the class means).",
        topic="max-margin", level=2),
    mcq("Two boundaries both classify every training point correctly. One has a narrow street around it, the other a wide one. "
        "Why does an SVM prefer the wide one?",
        ["New points near the training points still land on the right side",
         "It gives a higher accuracy on the training points than the narrow one",
         "It needs fewer features, so the model is quicker to train",
         "It passes closer to the points, so it fits them more tightly"], 0,
        "Real inputs are never exact copies of the training rows.",
        "Both boundaries are perfect on the training data. The difference is the room for error: with a wide street a new "
        "point can differ from the training points by up to the margin and still be classified correctly.",
        diagram="""
 narrow street:   o o o |x x x

 wide street:     o o o      |      x x x
""",
        analogy="Driving in the middle of the lane: you and the cars beside you can all drift a little without touching.",
        topic="max-margin", level=1),
    out("from sklearn.svm import SVC\nX = [[1], [2], [6], [7]]\ny = [0, 0, 1, 1]\ns = SVC(kernel='linear', C=1000).fit(X, y)\n"
        "print(s.decision_function([[2], [6], [7]]).round(2).tolist())",
        ["[-1.0, 1.0, 1.5]", "[-2.0, 2.0, 3.0]", "[0.0, 0.0, 1.0]", "[-1.0, 1.0, 1.0]"], 0,
        "The points 2 and 6 are the ones touching the street.",
        "An SVM scales its scores so that the two edges of the street are exactly -1 and +1. The boundary is at 4, the edges "
        "at 2 and 6, so one unit of score is 2 units of x. The point 7 is 3 past the boundary: score 1.5.",
        diagram="""
 class 0           |           class 1
   1     2         4         6     7
        edge    boundary    edge
""",
        topic="max-margin", level=2),
    fill("A boundary has w = (3, 4) and b = -5, so the length of w is 5. The point (3, 4) has score w . x + b = 20. "
         "Its distance from the boundary is _____.", "4",
         "A score is not yet a distance: it still contains the length of w.",
         "Distance = |score| / ||w|| = 20 / 5 = 4. The score alone depends on how w happens to be scaled; dividing by the "
         "length of w turns it into a real distance.",
         topic="max-margin", level=2),
    mcq("A boundary is the set of points where w . x + b = 0. What happens if both w and b are multiplied by 10?",
        ["Every score is 10 times larger; the boundary does not move",
         "The boundary moves 10 times further away from the origin",
         "The boundary tilts, because the weights are now much larger",
         "Nothing at all changes: neither the scores nor the boundary"], 0,
        "Where is 10 * (w . x + b) equal to zero?",
        "Ten times zero is still zero, so the same points lie on the boundary, but every score is multiplied by 10. "
        "One boundary therefore has endless (w, b) pairs. The SVM removes that freedom by fixing the nearest points' "
        "scores at -1 and +1.",
        analogy="Writing a price in paise instead of rupees makes the number 100 times bigger, but what you pay is the same.",
        topic="max-margin", level=3),
    tf("For separable data, \"find the widest street\" and \"find the shortest w for which every training point scores "
       "at least 1 on its own side\" are the same problem.", True,
       "With the edges fixed at scores -1 and +1, how does the street's width depend on w?",
       "Once the nearest points are pinned at scores of -1 and +1, the street is 2 / ||w|| wide. Making the street as wide "
       "as possible is then exactly making ||w|| as small as possible. That is the form solvers work with.",
       topic="max-margin", level=3),
    mcq("A linear SVM gives the same boundary whatever starting values its solver uses, while a neural network can end "
        "in different places. What property of the SVM's training problem explains this?",
        ["It is convex, so it has a single best solution",
         "It is small, so every boundary can be tried in turn",
         "It is linear, so no optimisation is needed at all",
         "It is seeded, so the random steps always repeat"], 0,
        "Think of the shape of the cost surface: one bowl, or many valleys?",
        "The SVM minimises a bowl-shaped (quadratic) cost under straight-line constraints. Such a convex problem has no "
        "local minima to get stuck in, so any correct solver reaches the same optimum.",
        analogy="A single valley: wherever you start walking downhill, you end at the same lowest point.",
        topic="max-margin", level=3),
    mcq("A linear SVM is trained on 300 documents described by 50,000 word counts: far more features than rows. "
        "It still generalises well. Which explanation is the sound one?",
        ["A wide margin limits which boundaries it may pick, in any dimension",
         "The kernel trick deletes the unused features before the training starts",
         "Hinge loss gives a zero weight to every feature of an easy document",
         "With more features than rows the classes cannot be separated at all"], 0,
        "What does the SVM restrict: the number of weights, or something about the solution?",
        "Counting weights suggests 50,000 free parameters, but the SVM only accepts boundaries that keep a wide street. "
        "The known limits on how much such boundaries can memorise depend on the margin relative to the spread of the "
        "data and do not grow with the number of features. This is a guarantee about capacity, not a promise of a good "
        "score. With more features than rows the data is in fact almost always separable.",
        topic="max-margin", level=4),
    # ------------------------------------------------------- support-vectors
    mcq("A linear SVM is trained on 1,000 points whose two classes are well apart. How many of the points decide "
        "where the boundary goes?",
        ["Only the few that face the other class across the gap",
         "All 1,000 of them, each with the same small influence",
         "The two points that are furthest away from each other",
         "Only the two class averages, one for each of the classes"], 0,
        "Which points would the street bump into first if it grew wider?",
        "The street is held in place by the points it touches. These are the support vectors, often a handful. "
        "Points deeper inside their own class never touch the street, so they have no say.",
        analogy="A tent keeps its shape because of a few pegs. The rest of the ground under it could be anything.",
        diagram="""
  o  o   o                        x   x  x
 o   o  o   o    |    |    |    x   x   x
  o  o   o                        x  x   x
               the widest street
""",
        topic="support-vectors", level=1),
    tf("A training point that lies far behind its own edge of the street is a support vector.", False,
       "Support vectors are the points the street leans on.",
       "Support vectors are on the edge of the street, inside it, or on the wrong side. A point far behind its edge "
       "is none of these: it could be removed and the boundary would stay exactly where it is.",
       topic="support-vectors", level=1),
    fill("Class A has points at x = 1, 2 and 4. Class B has points at x = 8, 9 and 11. A linear SVM that allows no "
         "point inside its street is fitted. The number of support vectors is _____.", "2",
         "Which points are the last ones before the gap, on each side?",
         "The gap runs from 4 to 8, so the street's edges rest on the point 4 and the point 8. Those two are the support "
         "vectors; 1, 2, 9 and 11 are behind the edges.",
         diagram="""
  A   A        A                 B   B        B
  1   2        4                 8   9       11
""",
         topic="support-vectors", level=1),
    out("from sklearn.svm import SVC\n\ndef boundary(X, y):\n    s = SVC(kernel='linear', C=1000).fit(X, y)\n"
        "    return round(float(-s.intercept_[0] / s.coef_[0][0]), 2)\n\n"
        "print(boundary([[0], [1], [3], [7], [12], [20]], [0, 0, 0, 1, 1, 1]),\n      boundary([[3], [7]], [0, 1]))",
        ["5.0 5.0", "7.17 5.0", "5.0 7.17", "7.17 7.17"], 0,
        "The second call keeps only the two points that face each other.",
        "With all six points the support vectors are 3 and 7, so the boundary is at 5.0. Throwing the other four points "
        "away leaves the same two support vectors and the same boundary. (7.17 is halfway between the class averages, "
        "which an SVM does not use.)",
        topic="support-vectors", level=2),
    out("from sklearn.svm import SVC\n\ndef boundary(X):\n    s = SVC(kernel='linear', C=1000).fit(X, [0, 0, 0, 1, 1, 1])\n"
        "    return round(float(-s.intercept_[0] / s.coef_[0][0]), 2)\n\n"
        "# start: [[0], [1], [3], [7], [12], [20]] -> boundary 5.0\n"
        "print(boundary([[0], [1], [3], [7], [12], [100]]),   # 20 -> 100\n"
        "      boundary([[0], [1], [3], [5], [12], [20]]))    # 7 -> 5",
        ["5.0 4.0", "5.0 5.0", "20.5 4.0", "20.5 6.83"], 0,
        "One of the moved points was touching the street, the other was not.",
        "20 is far behind its edge, so moving it to 100 changes nothing: 5.0. The point 7 is a support vector; moving "
        "it to 5 shrinks the gap to 3..5 and the boundary follows to 4.0.",
        diagram="""
 start:  o  o     o     |     x           x         x
         0  1     3     5     7          12        20
 move 1:                                 20 -> 100
 move 2:                7 -> 5
""",
        topic="support-vectors", level=2),
    tf("A kernel SVM was trained on 100,000 rows and ended with 800 support vectors. To make predictions, the saved "
       "model must still contain all 100,000 training rows.", False,
       "A prediction compares the new point with stored points. Which of them have any weight?",
       "A kernel SVM scores a new point by comparing it with each support vector. The other 99,200 rows have zero "
       "weight, so the saved model holds only the 800 support vectors and their weights.",
       topic="support-vectors", level=2),
    out("from sklearn.svm import SVC\nX = [[1], [2], [3], [5], [4], [6], [7], [8]]\ny = [0, 0, 0, 0, 1, 1, 1, 1]\n"
        "s = SVC(kernel='linear', C=1).fit(X, y)   # boundary: 4.5\nprint(sorted(s.support_vectors_.ravel().tolist()))",
        ["[3.0, 4.0, 5.0, 6.0]", "[4.0, 5.0]", "[3.0, 6.0]", "[5.0, 6.0]"], 0,
        "The classes overlap: 5 belongs to class 0 and 4 to class 1.",
        "The boundary is at 4.5 and the street runs from 3 to 6. The points 3 and 6 sit on its edges. The points 5 and 4 "
        "are on the wrong side of the boundary, and such points are support vectors too. All four are stored.",
        diagram="""
 x:      1   2   3   4   5   6   7   8
 class:  0   0   0   1   0   1   1   1
                 |<- street ->|
              edge    4.5    edge
""",
        topic="support-vectors", level=3),
    tf("In a soft-margin SVM, a training point that the fitted model itself misclassifies is one of its support vectors.", True,
       "Which points keep pulling on the boundary: the comfortable ones or the unhappy ones?",
       "A misclassified training point lies beyond the boundary on the wrong side, so it violates the margin as badly as "
       "a point can. Every margin violator has a non-zero weight in the solution, which is the definition of a support vector.",
       topic="support-vectors", level=3),
    mcq("A linear soft-margin SVM is trained on 2,000 rows and reports 1,400 support vectors. What does that number say?",
        ["Most rows lie inside the street or on its wrong side",
         "The street is very narrow, so the fit must be tight",
         "The model has found 1,400 features that are useful",
         "The solver stopped early and should be run for longer"], 0,
        "Recall which three places a support vector can be in.",
        "Only a few points can sit exactly on the two edges, so 1,400 support vectors means most of the data is inside "
        "the street or misclassified: the classes overlap heavily in these features, or C is very small. Expect "
        "slow predictions and check whether better features exist.",
        topic="support-vectors", level=3),
    out("from sklearn.svm import SVC\nX = [[1], [2], [3], [5], [4], [6], [7], [8]]\ny = [0, 0, 0, 0, 1, 1, 1, 1]\n"
        "s = SVC(kernel='linear', C=1).fit(X, y)\nprint(s.support_vectors_.ravel().tolist())\n"
        "print(abs(s.dual_coef_[0]).round(2).tolist())   # weight of each",
        ["[3.0, 5.0, 4.0, 6.0]\n[0.56, 1.0, 1.0, 0.56]", "[3.0, 5.0, 4.0, 6.0]\n[1.0, 0.56, 0.56, 1.0]",
         "[3.0, 5.0, 4.0, 6.0]\n[1.0, 1.0, 1.0, 1.0]", "[3.0, 5.0, 4.0, 6.0]\n[0.25, 0.25, 0.25, 0.25]"], 0,
        "The street's edges are at 3 and 6. No weight may exceed C.",
        "Each support vector has a weight (alpha) between 0 and C. The points 5 and 4 are on the wrong side, and a point "
        "that violates the margin is pushed up to the limit, C = 1.0. The points 3 and 6 sit exactly on the edges and "
        "keep a weight below C. The two classes' weights also balance: 0.56 + 1.0 on each side.",
        topic="support-vectors", level=4),
    mcq("An SVM trained on 1,000 points has 40 support vectors. In leave-one-out testing, each point in turn is held "
        "out, the model is retrained on the other 999 and the held-out point is predicted. What follows for the "
        "leave-one-out error?",
        ["At most 4%: only holding out a support vector can change the model",
         "Exactly 4%: each support vector is misclassified once it is held out",
         "At least 4%: the support vectors are the points the model gets wrong",
         "Nothing: the error depends on the 960 points that carry no weight"], 0,
        "What happens to the boundary when a point that is not a support vector is removed?",
        "Removing a non-support point leaves the solution unchanged, and that point was already classified correctly, so "
        "it is still correct when held out. Only the 40 support vectors can turn into errors, and not all of them "
        "will: the error is at most 40 / 1,000.",
        topic="support-vectors", level=4),
    # ----------------------------------------------------------- soft-margin
    mcq("A hard-margin SVM allows no training point inside its street. In a spam dataset one spam email was labelled "
        "\"not spam\" by mistake and sits in the middle of the spam. What happens when a hard-margin SVM with a "
        "straight-line boundary is trained?",
        ["No boundary meets the rule, so there is no solution",
         "It finds a wide street and accepts that one mistake",
         "It drops the odd email and separates all of the rest",
         "It changes the email's label to match its neighbours"], 0,
        "Can any straight line put that one email on the other side from the emails around it?",
        "A hard margin demands that every training point is on its own side. One point surrounded by the other class makes "
        "that impossible. Accepting a mistake in return for a wide street is what the soft margin adds.",
        diagram="""
   not spam                    spam
  n  n  n  n            s  s  s (n) s  s  s
                                 ^
                    labelled "not spam" by mistake
""",
        topic="soft-margin", level=1),
    tf("A soft-margin SVM may leave a few training points inside its street, or even on the wrong side of the boundary, "
       "when that allows a wider street for the rest.", True,
       "\"Soft\" means the rule can bend, at a price.",
       "The soft margin trades two things: the width of the street and the total amount by which points break it. "
       "A few violations are accepted when the wider street is worth more than they cost.",
       analogy="A no-parking zone with a fine instead of a wall: you may break the rule, and each time costs you C rupees.",
       topic="soft-margin", level=1),
    mcq("Class o has points at 0, 1 and 2 and one stray point at 7. Class x has points at 8, 9 and 10. Boundary P gets "
        "the stray point wrong but has a wide street. Boundary Q gets every point right with a very narrow street. "
        "Each unit of margin violation costs C. Which boundary does a small C favour?",
        ["P, because breaking the margin is cheap", "Q, because breaking the margin is cheap",
         "Q, because a small C means few mistakes", "Neither, because C needs a kernel to act"], 0,
        "If fines are tiny, would you squeeze the street to avoid one?",
        "With a small C the violation by the stray point costs little, so the SVM keeps the wide street (P). A large C "
        "makes that one violation expensive and the SVM switches to the narrow street (Q), chasing the stray point.",
        diagram="""
 o  o  o        P            o Q x  x  x
 0  1  2       5.5           7 | 8  9  10
                |              7.5
 P: wide street, the stray o is on the wrong side
 Q: every point right, street only 1 wide
""",
        topic="soft-margin", level=1),
    out("from sklearn.svm import SVC\nX = [[0], [1], [2], [7], [8], [9], [10]]\ny = [0, 0, 0, 0, 1, 1, 1]\n"
        "for C in (0.1, 10):\n    s = SVC(kernel='linear', C=C).fit(X, y)\n"
        "    print(C, round(float(-s.intercept_[0] / s.coef_[0][0]), 1))   # boundary",
        ["0.1 5.5\n10 7.5", "0.1 7.5\n10 5.5", "0.1 7.5\n10 7.5", "0.1 5.5\n10 5.5"], 0,
        "The point 7 belongs to class 0 but sits next to class 1. How much does each C care?",
        "With C = 0.1 a violation is cheap: the street widens until its edges rest on 2 and 9, the boundary sits halfway, "
        "at 5.5, and the stray 7 is left on the wrong side. With C = 10 that violation is too expensive, so the boundary "
        "is squeezed between 7 and 8, at 7.5.",
        topic="soft-margin", level=2),
    mcq("The slack of a training point measures how far it is past its own edge of the street, in score units: "
        "slack = max(0, 1 - y * score). A point has slack 1.5. Where is it?",
        ["On the wrong side of the boundary", "Inside the street, on its own side",
         "Exactly on the edge of the street", "Behind its edge, outside the street"], 0,
        "Work out y * score from the slack, then look at its sign.",
        "Slack 1.5 means 1 - y * score = 1.5, so y * score = -0.5. A negative y * score is a misclassified point. "
        "Slack 0 is behind or on the edge, between 0 and 1 is inside the street on the correct side, above 1 is the wrong side.",
        diagram="""
 own side                     other side
 ------|-----------|-----------|------
     edge      boundary      edge
 slack 0   0..1    1   1..2    2
""",
        topic="soft-margin", level=2),
    tf("You try C = 0.01, 1, 100 and 10,000 on the same data, and training accuracy rises with every step. "
       "That makes C = 10,000 the best of the four choices.", False,
       "Which number tells you about data the model has not seen?",
       "A larger C fits the training points more and more closely, so training accuracy nearly always picks the largest C, "
       "the one that chases noise. C is chosen by the score on held-out folds: cross-validation over powers of ten "
       "shows where that score peaks.",
       topic="soft-margin", level=2),
    out("def cost(w_sq, slack, C):          # the SVM's objective\n    return 0.5 * w_sq + C * slack\n\n"
        "# A: narrow street (||w||^2 = 4), no violations\n# B: wide street   (||w||^2 = 1), total slack 1\n"
        "for C in (1, 10):\n    a, b = cost(4, 0, C), cost(1, 1, C)\n    print(C, \"A\" if a < b else \"B\")",
        ["1 B\n10 A", "1 A\n10 B", "1 A\n10 A", "1 B\n10 B"], 0,
        "Compute both costs for C = 1 first: 0.5 * 4 against 0.5 * 1 + 1.",
        "The SVM picks the lower total. At C = 1: A costs 2.0 and B costs 1.5, so the wide street with one violation wins. "
        "At C = 10: A still costs 2.0 but B costs 10.5, so the narrow, violation-free street wins.",
        topic="soft-margin", level=3),
    out("from sklearn.svm import SVC\nX = [[1], [2], [3], [5], [4], [6], [7], [8]]\ny = [0, 0, 0, 0, 1, 1, 1, 1]\n"
        "for C in (0.01, 1):\n    s = SVC(kernel='linear', C=C).fit(X, y)\n    print(C, len(s.support_))   # support vectors",
        ["0.01 8\n1 4", "0.01 4\n1 8", "0.01 2\n1 4", "0.01 4\n1 4"], 0,
        "A cheap violation lets the street grow. What happens to the points it grows over?",
        "With C = 0.01 the street becomes so wide that all 8 points are inside it, and every point inside the street is "
        "a support vector. With C = 1 the street runs from 3 to 6 and holds 4 points. A smaller C means more support vectors.",
        topic="soft-margin", level=3),
    mcq("A team tunes C = 1 on 1,000 rows. Later the same kind of data grows to 100,000 rows and they keep C = 1. "
        "The cost being minimised is (1/2)||w||^2 + C * (sum of the slacks of all rows). What is the effect?",
        ["The slack term is about 100 times larger, so the fit is less regularised",
         "The margin term is about 100 times larger, so the fit is more regularised",
         "The slack term is averaged over the rows, so the fit is regularised as before",
         "Neither term changes, because C is a price per row and not a price in total"], 0,
        "One of the two terms adds something for every row. The other does not know how many rows there are.",
        "The slack is summed, not averaged, so 100 times more rows give roughly 100 times more total slack while "
        "(1/2)||w||^2 stays the same size. The same C now weighs the data term far more: less regularisation. "
        "Retune C when the dataset size changes a lot. (A library that averages the loss over the rows would not "
        "show this effect, so check which form yours uses; scikit-learn's SVC sums.)",
        topic="soft-margin", level=4),
    mcq("A dataset has 990 legitimate and 10 fraudulent transactions. A linear SVM with C = 1 labels every row "
        "legitimate. Which change is aimed at the cause?",
        ["A higher C for the fraud rows than for the others",
         "A lower C for all the rows, to widen the street",
         "A larger gamma, so that each fraud row counts more",
         "Probability outputs, so that rare rows score higher"], 0,
        "Compare what it costs the SVM to get all 10 fraud rows wrong with what it costs to disturb 990 others.",
        "Ten violations at price C are cheap next to shifting a boundary through 990 points, so giving up on the rare "
        "class is the lowest-cost answer. Charging more per violation for the rare class (a per-class C, for example "
        "weights inversely proportional to class size) changes that balance. A linear kernel has no gamma.",
        topic="soft-margin", level=4),
    # ------------------------------------------------------------ hinge-loss
    out("y = 1                       # the true label\nscores = [3, 1, 0.5, -1]    # four different model scores\n"
        "print([max(0, 1 - y * s) for s in scores])",
        ["[0, 0, 0.5, 2]", "[0, 0, 0, 2]", "[-2, 0, 0.5, 2]", "[0, 0, 0.5, 1]"], 0,
        "Work out 1 - score for each, then let max(0, ...) clip the negative ones.",
        "1 - 3 = -2 is clipped to 0; 1 - 1 = 0; 1 - 0.5 = 0.5; 1 - (-1) = 2. The score 0.5 is on the correct side but "
        "inside the street, so it still costs 0.5. The score -1 is on the wrong side and costs the most.",
        topic="hinge-loss", level=1),
    mcq("Labels are written -1 and +1, and the sign of the score is the predicted class. A point with label +1 gets "
        "the score 0.4. With hinge loss = max(0, 1 - y * score), which description is right?",
        ["Correct class, with a loss of 0.6", "Correct class, with a loss of 0",
         "Wrong class, with a loss of 0.6", "Wrong class, with a loss of 1.4"], 0,
        "Answer two separate questions: is the sign right, and is 1 - y * score above zero?",
        "The score is positive and the label is +1, so the class is correct. But y * score = 0.4 is short of 1, so the "
        "loss is 1 - 0.4 = 0.6. Hinge loss asks for a correct answer with room to spare.",
        topic="hinge-loss", level=1),
    fill("With labels -1 and +1, the hinge loss max(0, 1 - y * score) of a point becomes exactly zero once "
         "y * score is at least _____.", "1",
         "For which values of y * score is 1 - y * score no longer positive?",
         "1 - y * score is zero or negative when y * score >= 1, and max(0, ...) then returns 0. That value, 1, is the "
         "edge of the street: points on it or beyond it cost nothing.",
         topic="hinge-loss", level=1),
    out("import numpy as np\ny = np.array([1, 1, -1, -1])\ns = np.array([2.0, 0.5, -3.0, 0.5])    # scores\n"
        "hinge = np.maximum(0, 1 - y * s)\nprint(int((y * s < 0).sum()), float(hinge.sum()))",
        ["1 2.0", "1 1.5", "2 2.0", "2 1.5"], 0,
        "The first number counts wrong signs. The second adds up a loss for each point.",
        "y * s = [2, 0.5, 3, -0.5]. Only the last is negative: 1 mistake. The hinge losses are [0, 0.5, 0, 1.5], total 2.0. "
        "The second point is classified correctly yet adds 0.5, so hinge loss says more than a count of mistakes does.",
        topic="hinge-loss", level=2),
    mcq("Counting mistakes would be satisfied as soon as y * score is above 0. Hinge loss keeps charging until "
        "y * score reaches 1. What does that extra demand achieve?",
        ["It pushes points away from the boundary, not just across it",
         "It turns the scores into probabilities between 0 and 1",
         "It keeps the loss of every point a little above zero",
         "It makes the loss cheaper to compute than a count of mistakes"], 0,
        "What is a point with y * score between 0 and 1 called, in street terms?",
        "A point that is only just on the right side would flip with a little noise. Charging until y * score = 1 makes "
        "the model move such points out of the street, which is exactly how the margin gets created.",
        diagram="""
          wrong side   |   right side
 y * score:  -1        0        1        2
                       |<------>|
            correct, yet still charged by hinge loss
""",
        analogy="A pass mark of 40 with a rule that you must score 50 to be safe: just scraping through is still penalised.",
        topic="hinge-loss", level=2),
    out("import numpy as np\nfor m in (3, 0):                      # m = y * score\n    hinge = max(0, 1 - m)\n"
        "    logloss = float(np.log(1 + np.exp(-m)))\n    print(m, hinge, round(logloss, 2))",
        ["3 0 0.05\n0 1 0.69", "3 0 0.0\n0 1 0.69", "3 0 0.05\n0 0 0.69", "3 0 0.05\n0 1 0.5"], 0,
        "One of these losses is flat at zero for easy points. The other only gets close to zero.",
        "At m = 3 the point is well beyond the margin: hinge loss is exactly 0, while log loss is log(1 + e^-3) = 0.05, "
        "small but not zero. At m = 0, on the boundary, hinge is 1 and log loss is log 2 = 0.69.",
        topic="hinge-loss", level=3),
    tf("A linear model is trained by gradient steps on hinge loss. A training point with y * score = 2.7 gives the "
       "weights no push at all, although with log loss the same point would still give a small one.", True,
       "Look at the slope of max(0, 1 - m) for m above 1.",
       "For y * score above 1 the hinge loss is constantly 0, so its slope is 0 and the point drops out of the update. "
       "Only points with y * score below 1 move the weights. With log loss the same point would still give a small push.",
       analogy="A tutor who stops correcting the students comfortably above the pass mark and spends the time on the rest.",
       diagram="""
 hinge loss
  2 |\\
  1 |   \\
  0 |       \\__________
    +---+---+---+---+--  y * score
   -1   0   1   2   3
""",
        topic="hinge-loss", level=3),
    fill("A badly mislabelled point has y * score = -4. Plain hinge loss is max(0, 1 - y * score), and a variant "
         "called squared hinge loss squares that value. Under squared hinge loss this point costs _____.", "25",
         "Find the plain hinge loss of the point first.",
         "Plain hinge loss is 1 - (-4) = 5, and 5 squared is 25. Squaring makes points far on the wrong side dominate the total loss, so the boundary bends "
         "further towards them. Plain hinge grows only in a straight line, which makes it the more robust of the two "
         "when some labels are wrong.",
         topic="hinge-loss", level=3),
    mcq("On perfectly separable data, logistic regression with no regularisation keeps increasing its weights for as long "
        "as it trains, while a hinge-loss model can stop. What is the reason?",
        ["Hinge loss reaches exactly zero; log loss only approaches it",
         "Hinge loss is bounded above; log loss can grow without limit",
         "Hinge loss has no slope anywhere; log loss has one everywhere",
         "Hinge loss needs labels -1 and +1; log loss needs 0 and 1"], 0,
        "Can log(1 + e^-m) ever be 0? What does making m larger do to it?",
        "Once every point has y * score >= 1, the total hinge loss is 0 and nothing is gained by larger weights. Log loss "
        "is positive for every finite score, so doubling the weights always lowers it a little more: the weights drift "
        "towards infinity unless a penalty stops them.",
        topic="hinge-loss", level=4),
    mcq("Logistic regression's scores can be turned straight into probabilities; an SVM's cannot. What in the hinge loss "
        "is behind that?",
        ["It never asks the size of a score to match how often the class occurs",
         "It forces all the scores to lie between -1 and +1, which is too narrow",
         "It is zero for most points, so most of the scores come out as zero",
         "It can only be minimised when the classes do not overlap at all"], 0,
        "Does hinge loss see any difference between y * score = 1.2 and y * score = 12?",
        "Log loss is lowest only when the predicted probability matches the true frequency of the class, so it trains "
        "calibrated scores. Hinge loss only asks for y * score >= 1 and is indifferent beyond that, so a score's size "
        "tells you about distance from the boundary, not about probability.",
        topic="hinge-loss", level=4),
    # ---------------------------------------------------------- kernel-trick
    mcq("In a kernel SVM, what is the kernel?",
        ["A function that scores how alike two points are",
         "A function that rescales each feature to one range",
         "A function that turns a score into a probability",
         "A function that picks which features are kept"], 0,
        "It takes two points and gives back one number.",
        "A kernel K(x, z) takes two points and returns a single number that is large when they are alike. The SVM "
        "is built entirely from such pairwise numbers, so changing the kernel changes what \"alike\" means.",
        analogy="A \"people you may know\" score: it looks at two profiles and returns one number for how much they have in common.",
        topic="kernel-trick", level=1),
    mcq("Four points lie on a number line: class o at -2 and 2, class x at -1 and 1. No single cut-off separates o from x. "
        "Which new feature, added next to x, lets one straight cut do the job?",
        ["x * x", "x + 5", "2 * x", "-x"], 0,
        "You need a feature that gives -2 and 2 the same value, and a different one to -1 and 1.",
        "x * x turns the points into 4, 1, 1, 4. Now a cut at 2.5 on the new feature puts both o points above and both "
        "x points below. Shifting, stretching or flipping the line keeps the points in the same tangled order.",
        diagram="""
     o       x           x       o
 ----+-------+-----+-----+-------+----
    -2      -1     0     1       2
 any single cut leaves an o and an x together
""",
        topic="kernel-trick", level=1),
    out("from sklearn.svm import SVC\nX = [[0, 0], [1, 1], [0, 1], [1, 0]]\ny = [0, 0, 1, 1]         # 1 when the two inputs differ\n"
        "for k in ('linear', 'rbf'):\n    s = SVC(kernel=k, C=100).fit(X, y)\n    print(k, s.score(X, y) == 1.0)",
        ["linear False\nrbf True", "linear True\nrbf True", "linear False\nrbf False", "linear True\nrbf False"], 0,
        "Draw the four corners of a square and try to split the two diagonals with one ruler line.",
        "This is the XOR pattern: each class sits on one diagonal of a square, and no straight line gets all four right. "
        "The RBF kernel compares points by distance, which in effect adds features in which the diagonals come apart, "
        "so it fits all four.",
        diagram="""
 x2
  1 |  1        0
    |
  0 |  0        1
    +--------------- x1
       0        1
""",
        topic="kernel-trick", level=2),
    out("import numpy as np\nX = np.array([[1, 0],\n              [0, 1],\n              [1, 1]])      # 3 points, 2 features\n"
        "K = X @ X.T                   # linear kernel for every pair\nprint(K.tolist())",
        ["[[1, 0, 1], [0, 1, 1], [1, 1, 2]]", "[[2, 1], [1, 2]]", "[[1, 0, 1], [0, 1, 1], [1, 1, 1]]",
         "[[1, 0, 0], [0, 1, 0], [0, 0, 1]]"], 0,
        "Entry (i, j) is the dot product of point i with point j. How many points are there?",
        "The kernel matrix has one row and one column per point, so it is 3 x 3 whatever the number of features. "
        "Point 3 with itself gives 1 + 1 = 2; with points 1 and 2 it gives 1. The matrix is symmetric because "
        "K(a, b) = K(b, a). ([[2, 1], [1, 2]] is X.T @ X, which compares features, not points.)",
        topic="kernel-trick", level=2),
    tf("To use a kernel, an SVM first computes the new high-dimensional features of every training point and stores them.", False,
       "What does a kernel function hand back: a long list of features, or one number?",
       "The whole point of the trick is that the features are never built. The SVM asks only for K(x, z), one number "
       "per pair of points, and that number equals the dot product the hidden features would have given.",
       analogy="Like asking a maps service for the travel time between two addresses without ever seeing the roads it used.",
       topic="kernel-trick", level=2),
    mcq("Each point has 1,000 features. Listing every product of two features would give about 500,000 new features "
        "per point. The kernel K(x, z) = (x . z)^2 gives the same number as the dot product of those features "
        "(suitably weighted). What does one kernel value cost?",
        ["One dot product over 1,000 numbers, then one squaring",
         "One dot product over about 500,000 numbers per pair",
         "About 500,000 dot products over 1,000 numbers each",
         "One dot product for each of the 500,000 feature pairs"], 0,
        "Read the formula of K literally. What is computed first?",
        "(x . z)^2 is an ordinary dot product of the two original points followed by squaring one number. The 500,000 "
        "product features are never formed, yet the result is exactly what their dot product would be. The saving grows "
        "with the degree.",
        topic="kernel-trick", level=3),
    out("from sklearn.svm import SVC\nX = [[0], [1], [5], [6]]\ny = [0, 0, 1, 1]\ns = SVC(kernel='rbf').fit(X, y)\n"
        "print(s.predict([[4]]).tolist())\nprint(s.coef_)        # one weight per input feature?",
        ["[1]\nAttributeError", "[1]\n[[1.0]]", "AttributeError", "[0]\nAttributeError"], 0,
        "Where does a kernel SVM's boundary live: in the input features or in the hidden ones?",
        "The point 4 is nearer to class 1, so predict works and prints [1]. But with an RBF kernel the weight vector lives "
        "in the hidden feature space, which is never built, so there is no coef_ to show. Only a linear kernel has "
        "one weight per input feature.",
        topic="kernel-trick", level=3),
    mcq("What is the number called mine in this code?",
        ["The decision score of the point 3.0", "The predicted class of the point 3.0",
         "The RBF similarity of 3.0 to class 1", "The distance from 3.0 to the margin"], 0,
        "Compare the last line with the way a kernel SVM judges a new point.",
        "A kernel SVM scores a new point as sum(weight_i * K(support_vector_i, x)) + b. dual_coef_ holds the weights "
        "(each already multiplied by its label), so mine equals s.decision_function([[3.0]])[0]. Its sign gives the class.",
        code="import numpy as np\nfrom sklearn.svm import SVC\nX = np.array([[0.], [1.], [2.], [6.], [7.], [8.]])\n"
             "s = SVC(kernel='rbf', gamma=0.5, C=10).fit(X, [0, 0, 0, 1, 1, 1])\nsv = s.support_vectors_.ravel()\n"
             "k = np.exp(-0.5 * (sv - 3.0) ** 2)     # similarity of 3.0 to each one\n"
             "mine = s.dual_coef_[0] @ k + s.intercept_[0]",
        topic="kernel-trick", level=3),
    mcq("Why can a kernel be swapped into an SVM without rewriting the algorithm?",
        ["The data enters training and prediction only as dot products of two points",
         "The data is reduced to its support vectors before any feature values are read",
         "The data is mapped into the new space once and the result is cached for reuse",
         "The data enters training only through the labels, never through the features"], 0,
        "Think of the form of the SVM in which there is one unknown per training point instead of one per feature.",
        "The SVM can be rewritten in its dual form, with one weight (alpha) per training point. In that form the "
        "features appear only inside x_i . x_j during training and x_i . x during prediction. Replace each dot product "
        "by K and the algorithm now works in the hidden feature space without knowing it.",
        analogy="Code that only ever calls compare(a, b): pass in a different compare function and the calling code "
                "does not change.",
        topic="kernel-trick", level=4),
    mcq("Someone proposes a home-made kernel: K(x, z) = 1 when the two points are within distance 1 of each other, "
        "otherwise 0. Mercer's condition asks that a kernel's matrix of values is positive semi-definite for every set "
        "of points. What goes wrong when a function fails it?",
        ["It is no dot product in any feature space, so training can lose its one optimum",
         "It gives values above 1, and such values cannot be read as a degree of similarity",
         "It is not symmetric, and the order in which two points are given starts to matter",
         "It is too slow to evaluate, and the matrix of values no longer fits into memory"], 0,
        "The dot product of any combination of vectors with itself can never be negative. What does that force on the matrix?",
        "Every real dot product gives a positive semi-definite matrix. Mercer's condition is the reverse guarantee: pass "
        "it, and some feature space exists in which K is the dot product. Fail it, and the training problem is no longer "
        "guaranteed to be bowl-shaped, so the promise of one best solution that every solver reaches is gone. The "
        "example kernel is symmetric and never above 1, yet it fails: looking like a similarity is not enough.",
        topic="kernel-trick", level=4),
    out("import numpy as np\np = np.array([0., 1., 2.])              # three points on a line\n"
        "d = abs(p[:, None] - p[None, :])        # distance of every pair\n"
        "rbf = np.exp(-0.5 * d ** 2)\nnear = (d <= 1) * 1.0                   # 1 if within distance 1\n"
        "for K in (rbf, near):\n    print(bool(np.linalg.eigvalsh(K).min() >= 0))",
        ["True\nFalse", "True\nTrue", "False\nTrue", "False\nFalse"], 0,
        "In near, 0 is fully alike to 1, and 1 is fully alike to 2, yet 0 and 2 are not alike at all. Can a dot product do that?",
        "A valid kernel matrix has no negative eigenvalue. The RBF matrix passes. The near matrix is "
        "[[1, 1, 0], [1, 1, 1], [0, 1, 1]] and has the eigenvalue 1 - sqrt(2) = -0.41, so it fails Mercer's condition. "
        "The reason: with K(x, x) = 1, a similarity of 1 would mean identical hidden vectors, so 0, 1 and 2 would all "
        "have to be identical.",
        topic="kernel-trick", level=4),
    # ------------------------------------------------------------- rbf-gamma
    out("import numpy as np\ngamma = 1\nfor d in (0, 10):                 # distance between two points\n"
        "    print(round(float(np.exp(-gamma * d ** 2)), 2))",
        ["1.0\n0.0", "0.0\n1.0", "1.0\n10.0", "0.0\n0.0"], 0,
        "exp(0) is 1, and exp of a large negative number is close to 0.",
        "The RBF kernel is a similarity. At distance 0 (the same point) it is exp(0) = 1.0, the highest it can be. "
        "At distance 10 it is exp(-100), which rounds to 0.0: far-apart points count as having nothing in common.",
        topic="rbf-gamma", level=1),
    mcq("The RBF similarity exp(-gamma * distance^2) falls off faster when gamma is larger. What does a larger gamma do "
        "to the area that one training point influences?",
        ["It shrinks, so only close neighbours are affected",
         "It grows, so far-away points are affected as well",
         "It stays the same, as gamma only prices the errors",
         "It shifts towards the middle of the point's class"], 0,
        "If similarity dies out quickly, how far away can a point still be felt?",
        "A point influences the places where its similarity is clearly above 0. A larger gamma makes the similarity "
        "drop to 0 after a shorter distance, so the influence becomes local. A smaller gamma lets it reach far.",
        analogy="Each training point is a street lamp. A large gamma is a dim bulb that lights only the ground under it; "
                "a small gamma is a floodlight.",
        diagram="""
 similarity of each place to the training point P
  1 |          P                         P
    |       .     .                     . .
    |    .           .                  . .
  0 | .                 .       . . . .     . . . .
      one value of gamma         another value of gamma
""",
        topic="rbf-gamma", level=1),
    out("import numpy as np\nd = 2                             # distance between two points\nfor gamma in (0.5, 2):\n"
        "    print(gamma, round(float(np.exp(-gamma * d ** 2)), 2))",
        ["0.5 0.14\n2 0.0", "0.5 0.0\n2 0.14", "0.5 0.37\n2 0.02", "0.5 0.14\n2 0.02"], 0,
        "The distance is squared first: 2 squared is 4. Then multiply by gamma.",
        "gamma = 0.5 gives exp(-0.5 * 4) = exp(-2) = 0.14. gamma = 2 gives exp(-8) = 0.0003, printed as 0.0. The two "
        "points are the same distance apart both times; only gamma decided whether they still count as similar.",
        topic="rbf-gamma", level=2),
    tf("An RBF SVM with a very small gamma tends to memorise the training data: a high training score and a much "
       "lower validation score.", False,
       "With a tiny gamma, what is exp(-gamma * d^2) for ordinary distances?",
       "A tiny gamma makes exp(-gamma * d^2) close to 1 for every pair, near or far. If everything is similar to "
       "everything, the kernel carries almost no information about position, the boundary can hardly bend and the "
       "model underfits: low scores on training and validation alike. Memorising is what a very large gamma does.",
       analogy="A photo so blurred that every face looks the same: nothing is left to tell people apart.",
       topic="rbf-gamma", level=2),
    out("from sklearn.svm import SVC\nX = [[0], [1], [2], [6], [7], [8]]\ny = [0, 0, 0, 1, 1, 1]      # mirror-image classes: intercept 0\n"
        "s = SVC(kernel='rbf', gamma=50, C=10).fit(X, y)\nprint(len(s.support_))       # number of support vectors\n"
        "score = s.decision_function([[1], [1.5], [100]])\nprint(abs(score).round(2).tolist())   # size of each score",
        ["6\n[1.0, 0.0, 0.0]", "2\n[1.0, 1.0, 0.0]", "6\n[1.0, 1.0, 0.0]", "2\n[1.0, 0.0, 0.0]"], 0,
        "With gamma = 50, how similar are two points that are only 0.5 apart: exp(-50 * 0.25)?",
        "With gamma = 50 even neighbours one unit apart have similarity exp(-50), which is 0. No point can lean on another, "
        "so all 6 become support vectors, each with its own island. On a training point (1) the score has size 1.0. "
        "Halfway between two points of the same class (1.5) every similarity is already about 0, so the score falls back "
        "to the intercept, 0 here, exactly as it does far away at 100. The model knows nothing outside its islands.",
        diagram="""
 class:  0   0   0           1   1   1
 x:      0   1   2           6   7   8     ...    100
               ^
              1.5
""",
        topic="rbf-gamma", level=3),
    mcq("A grid search over an RBF SVM tries every pair of C and gamma instead of tuning C first and gamma afterwards. Why?",
        ["The best C shifts when gamma changes, so pairs must be tried",
         "C acts only on linear kernels, so only gamma needs to be searched",
         "gamma acts only once C is fixed, so C has to be searched first",
         "Both do one job, so searching the pairs checks that they agree"], 0,
        "Both settings control how closely the boundary follows the training points, in different ways.",
        "gamma sets how local the kernel is and C sets how much a violation costs. A smoother kernel can be made to fit "
        "tighter with a larger C, and a more local one needs a smaller C, so good values lie along a diagonal band of the "
        "grid. Tuning one with the other fixed can miss that band.",
        diagram="""
 validation score        gamma
              0.01   0.1    1     10
   C = 0.1     .      .     .     .
   C = 1       .      .     #     .
   C = 10      .      #     #     .
   C = 100     #      #     .     .
          # = good validation score
""",
        topic="rbf-gamma", level=3),
    out("import numpy as np\np = np.array([0., 1., 2.])              # three training points\n"
        "d2 = (p[:, None] - p[None, :]) ** 2     # squared distances\nprint(np.exp(-50 * d2).round(2).tolist())   # gamma = 50",
        ["[[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]", "[[1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]",
         "[[0.0, 1.0, 1.0], [1.0, 0.0, 1.0], [1.0, 1.0, 0.0]]", "[[1.0, 0.61, 0.14], [0.61, 1.0, 0.61], [0.14, 0.61, 1.0]]"], 0,
        "What is each point's similarity to itself, and to a point one unit away when gamma is 50?",
        "With a huge gamma each point is similar only to itself, so the kernel matrix becomes the identity. The model "
        "then knows nothing about how points relate and can only memorise. The other extreme, a tiny gamma, gives a "
        "matrix of all ones: every point looks the same. Useful gammas lie between the two.",
        topic="rbf-gamma", level=3),
    mcq("An RBF SVM on 3,000 standardised rows with two balanced classes scores 100% on training data and 54% on "
        "validation data. It has 2,950 support vectors, and changing C makes little difference. What should be tried first?",
        ["A smaller gamma, since every point has become its own island",
         "A larger gamma, since the boundary is not flexible enough yet",
         "A longer solver run, since the fit has clearly not converged",
         "A different scaler, since the features are still dominating"], 0,
        "Nearly every row is a support vector and the model is at chance on new rows. What does the kernel matrix look like?",
        "Perfect training accuracy, chance-level validation and almost every row a support vector is the signature of a "
        "gamma that is far too large: no point is similar to any other, so the model memorises and predicts its "
        "intercept elsewhere. C cannot repair a kernel that carries no information, and a fit that already scores 100% "
        "on its training rows has nothing left to converge to. Lower gamma by powers of ten.",
        topic="rbf-gamma", level=4),
    mcq("The degree-2 polynomial kernel equals a dot product of a fixed, finite list of hidden features. How many "
        "hidden features does the RBF kernel correspond to?",
        ["Infinitely many: polynomial terms of all degrees",
         "Exactly n: one for each of the n training points",
         "Twice the inputs: each feature and its square",
         "None: it works on distances, not on features"], 0,
        "exp(t) can be written as 1 + t + t^2/2 + t^3/6 + ...",
        "Expanding the exponential as a power series gives terms of every polynomial degree, each with a shrinking "
        "weight, so the hidden feature space is infinite-dimensional. Nothing has to be stored, because only kernel "
        "values are computed. It also means any set of distinct points can be separated, so C and gamma must hold the "
        "model back.",
        topic="rbf-gamma", level=4),
    # --------------------------------------------------------- kernel-choice
    out("import numpy as np\nx, z = np.array([1, 1]), np.array([2, 3])\nlinear = x @ z                 # linear kernel\n"
        "poly = (x @ z + 1) ** 2        # polynomial kernel, degree 2\nprint(int(linear), int(poly))",
        ["5 36", "5 26", "5 12", "6 36"], 0,
        "The dot product multiplies matching entries and adds them up. Add 1 before squaring.",
        "x . z = 1*2 + 1*3 = 5: that is the linear kernel. The degree-2 polynomial kernel adds 1 and squares: "
        "(5 + 1)^2 = 36. Both start from the same dot product; the polynomial kernel only bends it.",
        topic="kernel-choice", level=1),
    mcq("The degree of a polynomial kernel is raised from 2 to 6 on the same data. What is the main effect?",
        ["The boundary can bend more, so overfitting gets likelier",
         "The boundary gets straighter, so underfitting gets likelier",
         "The street gets wider, so fewer points end up inside it",
         "The reach of each point shrinks, so islands start to form"], 0,
        "Compare the curves y = x^2 and y = x^6: which can wiggle more?",
        "The degree sets how high the powers and products of features can go. A higher degree allows a more twisted "
        "boundary, which fits the training points better and is more likely to follow their noise.",
        topic="kernel-choice", level=1),
    fill("XOR-like data needs the product of two features, x1 * x2, to become separable. The lowest degree of a "
         "polynomial kernel that contains such a product is _____.", "2",
         "Degree 1 only has the features themselves.",
         "A degree-1 polynomial kernel is a linear kernel: no products. Degree 2 adds squares and products of two "
         "features, including x1 * x2, which is exactly the feature that pulls the two diagonals of XOR apart.",
         topic="kernel-choice", level=2),
    mcq("A spam filter has 5,000 emails, each turned into 50,000 word-count features that are mostly zero. "
        "Which kernel is the sensible first choice?",
        ["Linear: with so many features a flat boundary is often enough",
         "RBF: text is curved data and needs the most flexible kernel",
         "Polynomial of degree 5: words act together in groups of five",
         "RBF with a large gamma: sparse rows lie far from each other"], 0,
        "There are ten times more features than rows. How hard is it to find a separating plane?",
        "With far more features than rows, the classes are almost always separable by a flat boundary already, so a "
        "curved kernel adds risk and cost without adding accuracy. Linear SVMs are also much faster on sparse data.",
        topic="kernel-choice", level=2),
    mcq("Why is RBF, and not a polynomial kernel, the usual first non-linear kernel to try?",
        ["One kernel setting to tune, and values that stay between 0 and 1",
         "No kernel settings to tune, and no need for the features to be scaled",
         "A boundary that is always simpler than any polynomial one would be",
         "A training time that grows only in step with the number of rows"], 0,
        "Think about how many settings each kernel has, and how large its values can get.",
        "RBF has a single kernel setting, gamma, next to C. A polynomial kernel has a degree, a constant term and a "
        "scale factor, and with a high degree its values can become astronomically large or tiny, which upsets the "
        "solver. RBF values always lie between 0 and 1.",
        topic="kernel-choice", level=3),
    tf("A linear SVM and an RBF SVM reach the same cross-validated accuracy on a dataset. The RBF model is the better "
       "one to ship, because it could also handle a curved pattern.", False,
       "The validation score says the extra flexibility bought nothing. What does it cost?",
       "When the scores are equal, the simpler model wins: the linear SVM trains and predicts faster, has one setting "
       "less to tune, gives a readable weight per feature and is less likely to overfit when the data shifts. "
       "Flexibility that the validation data did not need is only a cost.",
       topic="kernel-choice", level=3),
    mcq("An SVM with the kernel K(x, z) = (x . z)^2, a degree-2 polynomial kernel with no constant term, cannot "
        "separate a point x from its mirror image -x. Why?",
        ["Every hidden feature is a product of two inputs, so x and -x look identical",
         "Every hidden feature is a square of one input, so only the sizes are kept",
         "The kernel value of x with -x is negative, so Mercer's condition is broken",
         "The intercept is forced to zero, so the boundary must pass through the origin"], 0,
        "What happens to x1 * x2 and to x1 * x1 when every input changes sign?",
        "With no constant term the hidden features are only the degree-2 terms x1*x1, x1*x2, x2*x2 and so on. Flipping "
        "the sign of every input leaves each of them unchanged, so x and -x are the same point in the hidden space. "
        "A constant, as in (x . z + 1)^2, adds the degree-1 terms that tell them apart.",
        diagram="""
            x2
             |     * x = (1, 2)
             |
   ----------+---------- x1
             |
  * -x = (-1, -2)
""",
        topic="kernel-choice", level=4),
    mcq("DNA sequences have different lengths and no obvious table of numeric features. Why can an SVM still "
        "classify them?",
        ["It needs only a valid similarity of two sequences, not a table",
         "It pads every sequence to one length and then applies the RBF kernel",
         "It reads a sequence one symbol at a time, as a recurrent network does",
         "It turns each sequence into a probability before it compares them"], 0,
        "Which single ingredient does the kernel form of an SVM ask of the data?",
        "In kernel form an SVM touches the data only through K(a, b). Any function that scores two sequences and "
        "satisfies Mercer's condition will do, for example one that counts the short substrings two sequences share. "
        "The objects never have to be turned into fixed-length vectors.",
        topic="kernel-choice", level=3),
    # ---------------------------------------------------------------- scaling
    out("import numpy as np\na = np.array([25, 50000])      # age in years, income in rupees\nb = np.array([60, 50500])\n"
        "print(round(float(np.linalg.norm(a - b)), 1))   # straight-line distance",
        ["501.2", "535.0", "465.0", "35.0"], 0,
        "Distance = square root of (35 squared + 500 squared). Which of the two terms is bigger?",
        "35^2 = 1,225 and 500^2 = 250,000, so the distance is sqrt(251,225) = 501.2, almost exactly the income gap. "
        "A 35-year age difference barely registers next to a 500-rupee income difference, only because of the units.",
        analogy="Comparing two flats by adding the price in rupees to the number of bedrooms: the price decides everything.",
        topic="scaling", level=1),
    tf("A decision tree needs its features scaled just as much as an RBF SVM does.", False,
       "A tree asks questions such as \"is income above 40,000?\". Does that depend on the unit of age?",
       "A tree splits one feature at a time by comparing it with a threshold, so the units of the other features do not "
       "matter. An SVM mixes all features into one distance or dot product, where the feature with the biggest numbers "
       "takes over.",
       topic="scaling", level=1),
    out("import numpy as np\ngamma = 0.5\nraw = 1000.0      # two salaries differ by 1,000 rupees\n"
        "scaled = 0.2      # the same gap after standardising\nfor d in (raw, scaled):\n"
        "    print(round(float(np.exp(-gamma * d ** 2)), 2))   # RBF similarity",
        ["0.0\n0.98", "0.98\n0.0", "0.0\n0.0", "1.0\n0.98"], 0,
        "exp(-0.5 * 1,000,000) against exp(-0.5 * 0.04).",
        "On raw rupees the squared distance is a million, so the RBF similarity is 0.0: two people with nearly equal "
        "salaries look like strangers, as does every other pair. After standardising, the same gap gives 0.98. "
        "An unscaled RBF SVM sees almost every pair of rows as totally different.",
        topic="scaling", level=2),
    fill("A pipeline of a scaler followed by an SVM is evaluated with 5-fold cross-validation. During that evaluation "
         "the scaler's mean and spread are fitted _____ times.", "5",
         "Is the scaler treated as a fixed preparation step or as part of the model being evaluated?",
         "Inside a pipeline the scaler is refitted on the training part of every fold, 5 times here, and only applied to "
         "the held-out part. Fitting it once on all rows beforehand would let the validation rows influence the "
         "scaling, which leaks information.",
         topic="scaling", level=2),
    mcq("A city column is coded Delhi = 1, Mumbai = 2, Chennai = 3 and fed to an RBF SVM as one number. "
        "What false claim does that put into the model?",
        ["That Delhi is closer to Mumbai than it is to Chennai",
         "That the city matters more than every other feature",
         "That the three cities occur equally often in the data",
         "That the city is the label which has to be predicted"], 0,
        "The kernel works on distances between numbers. What is |1 - 2| compared with |1 - 3|?",
        "A kernel reads numbers as positions, so codes 1, 2, 3 say Mumbai lies between Delhi and Chennai and that Delhi "
        "and Chennai are twice as far apart. One-hot encoding (one 0/1 column per city) makes every pair of cities "
        "equally different.",
        topic="scaling", level=2),
    mcq("scikit-learn's default gamma for an RBF SVM is 1 / (number of features * variance of all values in X). "
        "Does this make scaling the features unnecessary?",
        ["No: one number is shared by all features, so big units still dominate",
         "Yes: it divides every feature by its own variance before training",
         "Yes: it makes the RBF kernel ignore the unit of every single feature",
         "No: it is used only by the linear kernel, which does not have a gamma"], 0,
        "Is the default a separate number for each feature, or a single number?",
        "The default adapts gamma to the overall size of the numbers, which stops the kernel collapsing to all zeros. "
        "But it is one gamma for the whole table: inside the distance, a feature measured in lakhs still drowns one "
        "measured in single digits. Only per-feature scaling fixes that.",
        topic="scaling", level=3),
    tf("A linear SVM uses no distances between points, so it performs the same with or without feature scaling.", False,
       "The penalty is on the length of w. What weight does a feature with tiny numbers need to have any effect?",
       "A feature with small values needs a large weight to matter, and the SVM's penalty on ||w|| charges for exactly "
       "that, so small-unit features are suppressed and large-unit ones come cheap. The fitted boundary therefore "
       "changes with the units. Scaling also helps the solver converge.",
       topic="scaling", level=3),
    mcq("A linear SVM is trained on a word-count matrix of 200,000 documents by 100,000 words in which 99.9% of the "
        "entries are zero. Why must the column means not be subtracted, as ordinary standardising does?",
        ["Centring turns nearly every zero into a non-zero, so memory explodes",
         "Centring deletes the rare words, so the best features are thrown away",
         "Centring makes all documents equal, so the classes cannot be split",
         "Centring flips the sign of the labels, so the two classes are swapped"], 0,
        "A sparse matrix stores only its non-zero entries. What is 0 minus a column mean?",
        "Sparse storage keeps only the non-zero entries: here about 20 million instead of 20 billion. Subtracting a "
        "non-zero mean makes every zero non-zero and the matrix dense. For sparse data, scale without centring "
        "(divide by the spread or the maximum only) or rely on TF-IDF with length normalisation.",
        topic="scaling", level=3),
    # --------------------------------------------------------- svr-multiclass
    out("eps = 1                  # half-width of the tube\nactual = 10\nfor pred in (10.5, 12, 7):\n"
        "    print(max(0, abs(actual - pred) - eps))   # SVR's loss",
        ["0\n1\n2", "0.5\n2\n3", "0\n2\n3", "-0.5\n1\n2"], 0,
        "An error smaller than eps is free. A bigger error pays only for the part beyond eps.",
        "The errors are 0.5, 2 and 3. Support vector regression forgives anything inside the tube of half-width 1: "
        "0.5 costs 0. Outside the tube only the excess is charged: 2 - 1 = 1 and 3 - 1 = 2.",
        diagram="""
   y
   |        . . . . . . .  upper edge (+eps)
   |      ---------------  fitted line
   |        . . . . . . .  lower edge (-eps)
   +---------------------- x
   inside the tube: no cost
""",
        analogy="A courier who promises delivery \"within an hour of the stated time\": small delays are not counted, "
                "only the part beyond the hour.",
        topic="svr-multiclass", level=1),
    fill("An SVM separates two classes. One-vs-rest handles more classes by training one SVM per class: that class "
         "against all the others. For the four classes cat, dog, cow and goat it trains _____ SVMs.", "4",
         "One model asks \"cat or not cat?\". How many such questions are there?",
         "One-vs-rest asks one yes/no question per class: cat or not, dog or not, cow or not, goat or not. That is 4 "
         "binary SVMs, and the class whose SVM gives the highest score is predicted.",
         topic="svr-multiclass", level=1),
    fill("One-vs-one trains one binary SVM for every pair of classes. For the 10 digits 0 to 9 that makes _____ SVMs.", "45",
         "Each of the 10 digits pairs with 9 others, but \"3 against 7\" and \"7 against 3\" are one SVM.",
         "The number of pairs of k classes is k * (k - 1) / 2 = 10 * 9 / 2 = 45. That is many more models than "
         "one-vs-rest would train (10), but each one sees only the rows of its two classes, so each is small.",
         topic="svr-multiclass", level=2),
    mcq("A one-vs-one SVM for the fruits mango, banana and guava has three pairwise models. For one fruit they say: "
        "mango-vs-banana: banana; mango-vs-guava: guava; banana-vs-guava: banana. What is predicted?",
        ["Banana", "Guava", "Mango", "No class, as the votes are tied"], 0,
        "Each pairwise model casts one vote. Count them.",
        "One-vs-one predicts by voting. Banana collects 2 votes, guava 1 and mango 0, so the answer is banana. "
        "When every class gets one vote, the implementation needs an extra rule to break the tie.",
        topic="svr-multiclass", level=2),
    out("from sklearn.svm import SVR\nX = [[0], [1], [2], [3], [4], [5]]\ny = [0, 2, 4, 6, 8, 10]            # exactly y = 2x\n"
        "s = SVR(kernel='linear', C=100, epsilon=6).fit(X, y)\n"
        "print(len(s.support_), round(float(s.coef_[0][0]), 1))   # support vectors, slope",
        ["0 0.0", "2 2.0", "6 2.0", "0 2.0"], 0,
        "The targets run from 0 to 10. Can one flat line stay within 6 of all of them?",
        "A flat line at 5 is within 5 of every target, which is inside a tube of half-width 6. No point is outside "
        "or on the tube, so there are 0 support vectors, nothing pushes the line to tilt, and the slope is 0.0: SVR "
        "predicts one constant everywhere. A tube wider than the data teaches the model nothing.",
        topic="svr-multiclass", level=2),
    out("from sklearn.svm import SVR\nX = [[0], [1], [2], [3], [4], [5]]\ny = [0, 2, 4, 6, 8, 10]            # exactly y = 2x\n"
        "s = SVR(kernel='linear', C=100, epsilon=0.5).fit(X, y)\n"
        "print(round(float(s.coef_[0][0]), 1), round(float(s.intercept_[0]), 1))   # slope, intercept",
        ["1.8 0.5", "2.0 0.0", "2.0 0.5", "1.8 0.0"], 0,
        "SVR wants the flattest line whose errors all stay within epsilon. How flat can it get here?",
        "Errors up to 0.5 are free, and SVR also minimises the slope. So it predicts 0.5 too high at x = 0 and 0.5 too "
        "low at x = 5: from 0.5 up to 9.5 over 5 steps is a slope of 1.8. The data lies on y = 2x, yet SVR "
        "deliberately returns a flatter line that stays inside the tube.",
        topic="svr-multiclass", level=3),
    out("from sklearn.svm import SVR\nfrom sklearn.linear_model import LinearRegression\n"
        "X = [[0], [1], [2], [3], [4], [5]]\ny = [0, 2, 4, 6, 8, 30]          # the last reading is faulty\n"
        "a = SVR(kernel='linear', C=1, epsilon=0.5).fit(X, y).coef_[0][0]\nb = LinearRegression().fit(X, y).coef_[0]\n"
        "print(round(float(a), 2), round(float(b), 2))   # the two slopes",
        ["2.0 4.86", "4.86 2.0", "2.0 2.0", "4.86 4.86"], 0,
        "Least squares squares each error. SVR charges an error beyond the tube in a straight line, with a capped weight.",
        "Five points lie on y = 2x and one is far off. Least squares squares the big error, so that one point drags the "
        "slope to 4.86. In SVR the cost of a point grows only linearly and its weight cannot exceed C, so one far point "
        "cannot outvote five good ones: the slope stays at 2.0. (A much larger C lets the line tilt a little inside "
        "the tube, to about 2.3, still nowhere near 4.86.)",
        diagram="""
  30 |                         o   <- faulty reading
     |
   8 |                    o
   6 |               o
   4 |          o
   2 |     o
   0 | o
     +--------------------------- x
       0    1    2    3    4    5
""",
        topic="svr-multiclass", level=3),
    mcq("One-vs-rest trains k separate SVMs and predicts the class whose SVM gives the highest decision score. "
        "What is the weak point of comparing those scores?",
        ["Scores of separately trained models need not share a scale",
         "Scores of the k models always add up to 1, which hides ties",
         "Scores can only be -1 or +1, so most inputs end in a tie",
         "Scores are computed from different features for each class"], 0,
        "Each SVM chose its own w and its own street width. What does a score of 1.3 mean in each?",
        "A decision score is measured in units of that model's own margin. One class's SVM may have a wide street and "
        "small scores, another a narrow street and large ones, so the largest raw score is not always the most "
        "confident answer. Each one-vs-rest problem is also unbalanced: one class against k - 1.",
        topic="svr-multiclass", level=4),
    # ------------------------------------------------------------ cost-choice
    fill("Suppose the training time of a kernel SVM grows with the square of the number of rows. With 10 times as "
         "many rows, training takes about _____ times as long.", "100",
         "Square the factor by which the rows grew.",
         "Time proportional to n^2 means 10 times the rows cost 10^2 = 100 times the time. In practice kernel SVMs "
         "fall between n^2 and n^3, so a job that takes a minute on 10,000 rows can take hours on 100,000.",
         analogy="A league in which every team plays every other team: twice the teams means about four times the matches.",
         topic="cost-choice", level=1),
    mcq("Which of these jobs is the best match for a kernel SVM?",
        ["3,000 rows of scaled numeric features with a curved boundary",
         "50 million rows of click logs that must be retrained every hour",
         "A table full of missing values and unencoded text categories",
         "A risk model that must output a trustworthy percentage per row"], 0,
        "Think about row count, the kind of features, and what the output has to be.",
        "Kernel SVMs shine on small to medium, clean, scaled numeric data with a non-linear pattern. They train too "
        "slowly for tens of millions of rows, need complete numeric inputs, and give scores, not probabilities.",
        topic="cost-choice", level=1),
    out("n = 20_000                 # training rows\nentries = n * n            # one similarity per pair of rows\n"
        "print(entries * 8 / 1e9)   # 8 bytes each, in GB",
        ["3.2", "1.6", "0.16", "0.00016"], 0,
        "Count the entries first: every row is compared with every row.",
        "The full kernel matrix has n * n = 400 million entries; at 8 bytes each that is 3.2 GB for only 20,000 rows. "
        "Ten times the rows needs 100 times the memory. Solvers keep just a part of the matrix in a cache, which is "
        "why training slows down sharply as n grows.",
        topic="cost-choice", level=2),
    mcq("A bank needs a default probability for every applicant (\"0.83 chance of default\") and has 2 million "
        "past loans to learn from. Logistic regression or a kernel SVM?",
        ["Logistic regression: it gives probabilities and handles the rows",
         "Kernel SVM: its decision scores already are default probabilities",
         "Kernel SVM: its training time grows only in step with the rows",
         "Either one: after scaling, the two models give the same numbers"], 0,
        "Check both requirements: what the output must be, and how many rows there are.",
        "Logistic regression is trained to output probabilities and its training time grows about linearly with the rows. "
        "A kernel SVM gives uncalibrated scores and would be far too slow on 2 million rows.",
        topic="cost-choice", level=2),
    mcq("A table of 200,000 customers has numeric columns in very different units, several text categories and many "
        "missing values. Why is a gradient-boosted tree model usually tried here before an SVM?",
        ["Trees split on one column at a time, so mixed units need no scaling",
         "Trees compare all the columns at once, so they find more interactions",
         "Trees draw a wider margin than an SVM can on data that is tabular",
         "Trees need far fewer rows than an SVM to reach the same accuracy"], 0,
        "List what would have to be done to this table before an SVM could even be fitted.",
        "A tree asks threshold questions about single columns, so units do not matter, and modern boosted trees also "
        "cope with categories and missing values. An SVM would need imputing, one-hot encoding and scaling first, "
        "and a kernel SVM would be slow on 200,000 rows. On small, clean, numeric data the choice is much closer.",
        topic="cost-choice", level=2),
    tf("An SVM's decision scores are turned into probabilities by fitting a rising S-shaped curve to them. "
       "The rows keep the same order, from most to least likely, that the raw scores gave them.", True,
       "If one score is higher than another before going through a rising curve, which one is higher after?",
       "A rising curve keeps the order: a higher score always maps to a higher probability. So ranking measures such "
       "as ROC AUC are unchanged; only the numbers attached to the rows become probabilities. This method is called "
       "Platt scaling, and the curve should be fitted on scores of rows the SVM was not trained on.",
       diagram="""
 probability
   1 |                  ________
     |               /
 0.5 |             /
     |  ________ /
   0 +---------------------------- decision score
             negative  0  positive
""",
       topic="cost-choice", level=3),
    fill("Two kernel SVMs were trained on the same 40,000 rows. Model A kept 500 support vectors and model B kept 25,000. "
         "Scoring one new point with B needs about _____ times as many kernel computations as with A.", "50",
         "How many kernel values does one prediction need? Then divide.",
         "A prediction computes one kernel value per support vector: 500 for A and 25,000 for B, a factor of 50. "
         "The number of training rows does not matter once the model is fitted. A model with many support vectors is "
         "slow to serve, which is one reason to prefer a linear SVM (one dot product) when it is accurate enough.",
         topic="cost-choice", level=3),
    mcq("A scikit-learn SVC is created with probability=True. For some rows predict() returns class 1 while predict_proba() gives "
        "class 1 a probability of 0.48. What explains the disagreement?",
        ["The probabilities come from a separate curve fitted to held-out scores",
         "The probabilities are averaged over the support vectors of the two classes",
         "The predict method breaks ties at random when a score is close to zero",
         "The predict method ignores C, while the probabilities take it into account"], 0,
        "predict() looks at the sign of the decision score. Where do the probabilities come from?",
        "predict() uses the sign of the decision score. The probabilities are produced afterwards by a sigmoid fitted "
        "to scores from an internal cross-validation, and that curve need not cross 0.5 exactly where the score is 0. "
        "Near the boundary the two can disagree. The extra fits (5-fold in scikit-learn) also make training slower. "
        "The lesson for any library: calibrated probabilities are a second model on top of the scores.",
        topic="cost-choice", level=4),
    # --END--
]
