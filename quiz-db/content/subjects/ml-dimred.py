from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ml-dimred"

TOPICS = [
    ("why-reduce", "Why reduce dimensions"),
    ("pca-idea", "PCA: directions of greatest variance"),
    ("pca-maths", "PCA by eigenvectors and by SVD"),
    ("explained-variance", "Explained variance and choosing the number of components"),
    ("scaling", "Scaling before PCA"),
    ("reconstruction", "Reconstruction and what is lost"),
    ("lda", "LDA: a supervised projection"),
    ("tsne-umap", "t-SNE and UMAP for pictures"),
    ("selection", "Feature selection vs feature extraction"),
    ("other-methods", "Other methods and how to choose"),
]

LESSONS = {
    "why-reduce": lesson(
        "Every feature column is one dimension. More columns can bring more signal, but also emptier space, noisier "
        "distances and slower models. Knowing why to reduce tells you when it is worth doing.",
        ["The dimension of a dataset is its number of feature columns: a table with 30 features is 30-dimensional, however many rows it has.",
         "Space grows explosively: with 5 bins per feature, 2 features make 25 cells and 8 features make 390,625. A fixed number of rows covers less and less of it.",
         "In very high dimensions the nearest and the farthest point are almost equally far, so methods built on distance (kNN, k-means) lose their grip. This is the curse of dimensionality.",
         "Irrelevant features add noise to every distance and give a model more ways to fit patterns that are only chance.",
         "Reducing dimensions saves memory and time, can remove noise, and lets you draw the data in 2-D. It can also remove signal, so measure the effect."],
        example="""
for d in (2, 4, 8):
    print(d, 5 ** d)      # cells with 5 bins per feature
# 2 25
# 4 625
# 8 390625
""",
        trap="Thinking fewer dimensions is always better. Reduction removes information; it helps only when what is "
             "removed is mostly noise or repetition. Compare the model with and without it on held-out data."),
    "pca-idea": lesson(
        "PCA (principal component analysis) replaces the original axes with new ones that follow the shape of the "
        "data, so that the first few axes hold most of the spread.",
        ["PCA first centres the data: it subtracts each column's mean, so the cloud of points sits around the origin.",
         "The first principal component is the direction along which the centred points are most spread out, that is, have the greatest variance.",
         "Each next component is the direction of greatest remaining variance at a right angle to all the earlier ones.",
         "A row's new coordinates are its projections on these directions: the dot product of the centred row with each unit-length direction. The new columns are uncorrelated with each other.",
         "A component is a weighted mix of all the original columns, and PCA never looks at labels."],
        example="""
import numpy as np
X = np.array([[1.0, 0], [4, 4], [7, 8]])
Xc = X - X.mean(axis=0)          # centre: mean is (4, 4)
print(Xc.tolist())
# [[-3.0, -4.0], [0.0, 0.0], [3.0, 4.0]]
w = np.array([0.6, 0.8])         # unit-length direction
print((Xc @ w).tolist())         # [-5.0, 0.0, 5.0]
""",
        trap="Reading PCA's line as a regression line. Regression measures error up and down in y; PCA has no target "
             "and measures the shortest distance to the line. A single wild outlier can also swing the first "
             "component towards itself."),
    "pca-maths": lesson(
        "Finding the directions of greatest variance is a standard matrix problem. Seeing it solved once by hand "
        "removes the mystery from what a PCA library returns.",
        ["The covariance matrix has each feature's variance on its diagonal and, off the diagonal, how each pair of features varies together.",
         "An eigenvector of a matrix is a direction the matrix only stretches; the stretch factor is its eigenvalue. The eigenvectors of the covariance matrix are the principal components.",
         "Each eigenvalue is the variance of the data along its eigenvector, so the components are sorted by eigenvalue, largest first.",
         "Libraries take an SVD of the centred data, X = U S V^T, instead: the rows of V^T are the components and S^2 / (n - 1) are the variances. This avoids building X^T X, which loses precision.",
         "The sign of a component is arbitrary: v and -v describe the same axis, and a solver may return either."],
        example="""
import numpy as np
C = np.array([[5.0, 3.0], [3.0, 5.0]])   # a covariance
vals, vecs = np.linalg.eigh(C)           # smallest first
print(vals.round(2).tolist())            # [2.0, 8.0]
v = vecs[:, -1]                          # top direction
print(np.abs(v).round(2).tolist())       # [0.71, 0.71]
print(np.allclose(C @ v, 8 * v))         # True
""",
        trap="Doing PCA by hand and forgetting that `np.linalg.eigh` returns the smallest eigenvalue first. Taking "
             "the first column then gives the direction of LEAST variance. Reverse the order before keeping the top k."),
    "explained-variance": lesson(
        "PCA gives as many components as there are features. Explained variance says how much of the data's spread "
        "each one holds, which is how you decide how many to keep.",
        ["A component's explained variance ratio is its variance divided by the total variance. Over all components the ratios add up to 1.",
         "Components come in decreasing order of variance, so the running total of the first k ratios says how much spread k components keep.",
         "A common starting point is the smallest k whose running total passes a threshold such as 90% or 95%.",
         "A scree plot draws the variance of each component in order. The \"elbow\", where the curve flattens, marks where extra components stop adding much.",
         "When PCA feeds a model, the best k is the one with the best cross-validated score, which need not be the 95% one."],
        example="""
import numpy as np
var = np.array([8.0, 1.5, 0.5])      # per component
ratio = var / var.sum()
print(ratio.tolist())                # [0.8, 0.15, 0.05]
print(np.cumsum(ratio).round(2).tolist())
# [0.8, 0.95, 1.0]
""",
        trap="Treating explained variance as model quality. It measures spread in the features, not usefulness for "
             "the target, and with few rows and many features the figure on the training rows is inflated."),
    "scaling": lesson(
        "PCA follows variance, and variance depends on the unit a feature is written in. Scaling decides whether PCA "
        "finds real structure or just the column with the biggest numbers.",
        ["Multiplying a feature by 10 multiplies its variance by 100, so the same quantity written in a smaller unit looks far more important to PCA.",
         "Standardising gives each feature mean 0 and variance 1, so every feature starts with an equal share. Do it when features have different units.",
         "PCA on standardised features is PCA on the correlation matrix instead of the covariance matrix.",
         "Adding a constant to a feature changes nothing, because PCA centres the data anyway. Only stretching matters.",
         "When all features share one unit and their spread is meaningful (pixels, one type of sensor), centring alone can be better: standardising inflates nearly constant, noisy columns."],
        example="""
import numpy as np
age = np.array([20.0, 30.0, 40.0])
pay = np.array([20000.0, 50000.0, 80000.0])
for col in (age, pay):
    z = (col - col.mean()) / col.std()
    print(col.var(ddof=1), z.round(2).tolist())
# 100.0 [-1.22, 0.0, 1.22]
# 900000000.0 [-1.22, 0.0, 1.22]
""",
        trap="Standardising by reflex. A one-hot flag that is 1 in very few rows becomes a huge value after "
             "standardising and can take over a component. Look at what each column is before choosing how to scale it."),
    "reconstruction": lesson(
        "PCA can run backwards: from the few numbers it kept, it rebuilds an approximation of the original row. How "
        "far that rebuild is from the original tells you what was lost.",
        ["`transform` turns a row into k scores; `inverse_transform` turns the scores back into the original features, using the components and the mean.",
         "The rebuild is exact only if the dropped components held no variance. Otherwise the gap is the reconstruction error: the spread that lay in the dropped directions.",
         "Compression stores k scores per row plus, once, the components and the mean. Denoising rebuilds from the top components and so leaves out the noise that sat in the others.",
         "Rows that break the usual pattern rebuild badly, so a large reconstruction error can flag anomalies.",
         "Fit PCA on the training rows only. New rows are centred with the training mean and projected on the training components."],
        example="""
import numpy as np
from sklearn.decomposition import PCA
X = np.array([[0.0, 0], [1, 2], [2, 4], [3, 6]])
p = PCA(n_components=1).fit(X)       # points on y = 2x
new = np.array([[4.0, 8], [4, 3]])
back = p.inverse_transform(p.transform(new))
print(back.round(2).tolist())
# [[4.0, 8.0], [2.0, 4.0]]
# (4, 8) fits the line; (4, 3) is pulled onto it
""",
        trap="Trusting reconstruction error alone as an anomaly score. A point far out but on the learned line "
             "rebuilds perfectly, so its error is 0. Also check how extreme the scores themselves are."),
    "lda": lesson(
        "LDA (linear discriminant analysis) reduces dimensions with the labels in hand: it looks for the directions "
        "that best pull the classes apart, which is what a classifier needs.",
        ["LDA is supervised: it needs the class of every training row. PCA is unsupervised and ignores classes.",
         "A good LDA direction puts the class means far apart (between-class scatter) while keeping each class tight (within-class scatter). LDA maximises the ratio of the two.",
         "LDA gives at most (number of classes - 1) components, and never more than the number of features. Two classes give a single line.",
         "PCA keeps the direction of greatest overall spread, which may mix the classes. LDA keeps the direction that separates them, even if little variance lies along it.",
         "LDA assumes the classes differ in their means and have a similar spread. It struggles when the means coincide or when features outnumber rows."],
        example="""
class A on one axis:  4, 6       mean 5
class B on one axis:  14, 16     mean 15

between = (5 - 15)^2          = 100
within  = (1 + 1) + (1 + 1)   = 4
score   = between / within    = 25    higher is better
""",
        lang="text",
        trap="Believing a clean LDA picture of the training rows. LDA used those labels to choose its direction, so "
             "with few rows and many features it can separate noise. Project held-out rows before drawing conclusions."),
    "tsne-umap": lesson(
        "t-SNE and UMAP turn high-dimensional data into a 2-D map for the eye. They show which rows are neighbours "
        "very well, and almost everything else on the map is easy to over-read.",
        ["Both place rows on a 2-D map so that rows that were near neighbours in the original features stay near each other. They are non-linear and use no labels.",
         "Trust which points sit together. Do not trust the distance between separate clusters, the size of a cluster, or the axes, which have no meaning.",
         "t-SNE's perplexity is roughly how many neighbours each point attends to. It must be below the number of rows, and other values or seeds give other maps.",
         "t-SNE learns positions only for the rows it was given. It has no `transform` for new rows, so it is not a source of model features.",
         "UMAP is usually faster and can map new rows, but its distances are distorted too."],
        example="""
from sklearn.manifold import TSNE
Z = TSNE(n_components=2, perplexity=30,
         random_state=0).fit_transform(X)
# Z: one row per row of X, 2 columns.
# Plot Z and colour it by label. Then repeat with
# perplexity 5 and 50 and with another seed, and
# believe only what shows up every time.
""",
        lang="text",
        trap="Reading a t-SNE map like a map of a country. Two clusters drawn far apart need not be very different, a "
             "big cluster need not be more spread out, and at low perplexity pure noise can show clumps."),
    "selection": lesson(
        "There are two ways to end up with fewer features: keep some of the original columns (selection) or build "
        "new columns from all of them (extraction). The choice decides whether you can still explain the model.",
        ["Feature selection keeps a subset of the original columns unchanged. Feature extraction (PCA, LDA) creates new columns that mix the originals.",
         "Filter methods score each feature with a statistic (variance, correlation with the target) before any model is trained: fast, but blind to features that only work together.",
         "Wrapper methods train a model on candidate subsets and keep the best one: thorough but slow, since the model is fitted many times.",
         "Embedded methods select during training itself, as an L1 penalty does by driving some weights to exactly zero.",
         "Selected columns keep their names and units, and dropped ones need not be collected any more. Do the selecting inside cross-validation, never on all rows first."],
        example="""
import numpy as np
y = np.array([0, 0, 1, 1, 1, 0])
cols = {"hours": [1, 2, 8, 9, 7, 3],
        "shoe":  [7, 9, 8, 7, 9, 8]}
for name, c in cols.items():
    r = np.corrcoef(c, y)[0, 1]
    print(name, round(abs(float(r)), 2))
# hours 0.96
# shoe 0.0
# a filter keeps "hours" and drops "shoe"
""",
        trap="Choosing the features on all the rows and then cross-validating the model. The selection has already "
             "seen the validation rows, so even pure noise scores well. Put the selector inside the pipeline."),
    "other-methods": lesson(
        "PCA is the default, but it is linear, it centres the data and it knows nothing of labels. A few other "
        "tools cover the cases where one of those gets in the way.",
        ["PCA only finds straight directions. Points on a ring are equally spread in every direction, so PCA sees nothing to compress; curved data needs a non-linear method.",
         "Kernel PCA does PCA on the similarities between rows, so it can follow curves. It needs a rows x rows matrix, which limits it to small datasets.",
         "Truncated SVD is PCA without the centring step. Centring would fill a sparse word-count table with non-zeros, so truncated SVD is the usual choice for sparse text.",
         "An autoencoder is a neural network trained to rebuild its input through a narrow middle layer, whose values are the reduced form. It needs far more data and tuning than PCA."],
        example="""
need                               reach for
---------------------------------  -----------------
features for a model, dense data   PCA
sparse text counts                 truncated SVD
class separation, labels known     LDA
a 2-D picture to look at           t-SNE / UMAP
curved structure, small data       kernel PCA
explainable original columns       feature selection
""",
        lang="text",
        trap="Reaching for the most powerful method first. Kernel PCA and autoencoders have settings that can fail "
             "quietly and need more data. Start with PCA as the baseline and switch only when it clearly falls short."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ why-reduce
    mcq("Which of these is a real benefit of cutting 200 feature columns down to 10 before training a model?",
        ["Training and prediction get faster and use less memory",
         "The model gains information the 200 columns did not have",
         "The test accuracy is guaranteed to go up afterwards",
         "The model no longer needs a held-out test set at all"], 0,
        "Think about what gets smaller, not what gets smarter.",
        "Fewer columns mean less to store and less to compute. Reduction cannot add information, and accuracy may go "
        "up or down, so the result still has to be checked on held-out data.",
        topic="why-reduce", level=1),
    out("""
for d in (1, 2, 3):
    print(10 ** d)
""",
        ["10\n100\n1000", "10\n20\n30", "10\n100\n300", "1\n10\n100"], 0,
        "Each new feature multiplies the number of cells; it does not add to it.",
        "With 10 bins per feature the cells multiply: 10, 10 x 10, 10 x 10 x 10. At 20 features there are 10^20 cells, "
        "far more than any dataset has rows, so most of the space is empty. This is the curse of dimensionality.",
        question="Each feature is cut into 10 bins. The code prints how many cells the data would have to fill "
                 "with 1, 2 and 3 features. What does it print?",
        diagram="""
1 feature :  [][][][][][][][][][]        10 cells
2 features:  10 rows of 10              100 cells
3 features:  10 layers of 10 x 10      1000 cells
""",
        topic="why-reduce", level=1),
    tf("Squeezing 50 features into 2 so that the data can be drawn as a scatter plot usually throws some "
       "information away.", True,
       "Can 2 numbers per row carry everything that 50 numbers did?",
       "Unless the 50 features were built from only 2 underlying quantities, something is lost. A 2-D picture is a "
       "useful summary, not a full copy of the data.",
       topic="why-reduce", level=1),
    out("""
for d in (4, 100, 10000):
    size = d              # typical squared distance: grows like d
    wobble = d ** 0.5     # its random variation: grows like sqrt(d)
    print(wobble / size)
""",
        ["0.5\n0.1\n0.01", "2.0\n10.0\n100.0", "0.5\n0.5\n0.5", "0.25\n0.01\n0.0001"], 0,
        "The wobble grows too, but more slowly than the size. What happens to their ratio?",
        "The ratio is 1 / sqrt(d): 0.5, 0.1, 0.01. A squared distance adds one random term per feature, so its size "
        "grows with d but its variation only with sqrt(d). With many features every pair of points is almost the "
        "same distance apart, and \"nearest\" stops meaning much.",
        question="The squared distance between two random points adds one term per feature. Its typical size grows "
                 "in step with the number of features d, while its variation from one pair of points to another "
                 "grows only like the square root of d. The code prints variation / size for 4, 100 and 10,000 "
                 "features. What does it print?",
        analogy="Like asking for the nearest city when every city on the map is between 990 and 1,010 km away: there is an answer, but it tells you little.",
        topic="why-reduce", level=2),
    out("""
rows = 10_000_000
bytes_per_number = 4              # float32
for dims in (1536, 256):
    print(rows * dims * bytes_per_number / 1e9)
""",
        ["61.44\n10.24", "15.36\n2.56", "61.44\n61.44", "6.14\n1.02"], 0,
        "Memory is rows x dimensions x bytes per number.",
        "10 million x 1536 x 4 bytes is 61.44 GB; at 256 dimensions it is 10.24 GB, six times less. Reducing dimensions "
        "is often what lets a search index fit in memory at all.",
        question="A search index holds 10 million embedding vectors as float32. The code prints its size in GB at "
                 "1536 and at 256 dimensions. What does it print?",
        analogy="Like storing a 6-column address for every customer instead of a 36-column one: the same number "
                "of customers, a sixth of the disk.",
        topic="why-reduce", level=2),
    fill("Six features with 10 bins each give 1,000,000 cells. A dataset of 10,000 rows can put a row in at most "
         "_____ % of those cells.",
         "1",
         "Each row can occupy only one cell.",
         "10,000 rows fill at most 10,000 of 1,000,000 cells, which is 1%. The other 99% of the space has no example "
         "at all, so a model has to guess there. More features make this worse very fast.",
         topic="why-reduce", level=2),
    out("""
for d in (1, 2, 50):
    inner = 0.9 ** d      # share NOT near the border
    print(round(1 - inner, 2))
""",
        ["0.1\n0.19\n0.99", "0.1\n0.2\n5.0", "0.1\n0.1\n0.1", "0.9\n0.81\n0.01"], 0,
        "To be away from the border, a point must be in the middle 90% on every feature at once.",
        "The chance of being in the middle on all d features is 0.9^d: 0.9, 0.81, then 0.005. So with 50 features 99% "
        "of points are near a border. In high dimensions almost every row is an edge case for the model.",
        question="Each feature is scaled to the range 0 to 1 and the points are spread evenly. A point is \"near the "
                 "border\" if any feature falls in the outer 10% of its range. What share of points is near the "
                 "border with 1, 2 and 50 features?",
        diagram="""
1 feature:   |x|--------- middle 90% ---------|x|
2 features:  +-----------+
             |x x x x x x|   only the inner square
             |x  inner  x|   (0.9 x 0.9 = 81%) is
             |x x x x x x|   away from every border
             +-----------+
""",
        topic="why-reduce", level=3),
    out("""
import numpy as np
a = np.zeros(97)
b = np.zeros(97)
b[0] = 2.0            # the one useful feature differs by 2
b[1:] = 0.5           # 96 noise features differ by 0.5 each
sq = (a - b) ** 2
print(round(float(sq[0] / sq.sum()), 2))
""",
        ["0.14", "0.8", "0.5", "0.04"], 0,
        "Square each difference, then compare 4 with the total.",
        "The useful feature adds 2^2 = 4. The 96 noise features add 96 x 0.25 = 24. So only 4 / 28 = 0.14 of the "
        "squared distance comes from the feature that matters: kNN and k-means would mostly be comparing noise.",
        question="Two customers differ by 2 on the one feature that matters and by 0.5 on each of 96 irrelevant "
                 "features. What share of their squared Euclidean distance comes from the feature that matters?",
        analogy="Like comparing two flats on 97 details when only the rent matters: the small differences in paint and tiles add up and drown the rent.",
        topic="why-reduce", level=3),
    mcq("A dataset holds 64 x 64 photos (4,096 pixel features) of one cup on a turntable; the photos differ only in "
        "the rotation angle. Nearest-neighbour search works well in spite of the 4,096 dimensions. Why?",
        ["The photos lie near a one-parameter curve, so the intrinsic dimension is low",
         "Pixel features are immune to the curse because they share one unit and scale",
         "4,096 is below the count of features at which distances start to concentrate",
         "Nearest-neighbour search ignores all but the few highest-variance pixel columns"], 0,
        "How many numbers do you need to say which photo you are looking at?",
        "One angle describes each photo, so the data sits on a curve inside the 4,096-D space. The curse depends on "
        "this intrinsic dimension, not on the number of columns. That is also why reduction can work at all.",
        analogy="Like a train on its track: the city around it is wide, but one number, the distance along the track, says where the train is.",
        topic="why-reduce", level=4),
    # ------------------------------------------------------------------ pca-idea
    mcq("PCA is run on the points in the picture. Along which direction does the first principal component point?",
        ["Along the diagonal line the points follow",
         "Along the x axis, as it is the first column",
         "Along the y axis, the taller one",
         "Straight across the diagonal line"], 0,
        "The first component is the direction in which the points are most spread out.",
        "The points are stretched along the diagonal, so that is where their variance (spread) is greatest. The "
        "direction straight across it has almost no spread and would be the second component.",
        lang="text", code="""
 y
 |              *
 |          *
 |      *
 |  *
 +------------------ x
""",
        analogy="Like turning your phone to photograph a long train: you rotate it until the length of the train runs along the frame.",
        topic="pca-idea", level=1),
    out("""
import numpy as np
X = np.array([[1.0, 10.0], [3.0, 20.0], [5.0, 30.0]])
print((X - X.mean(axis=0)).tolist())
""",
        ["[[-2.0, -10.0], [0.0, 0.0], [2.0, 10.0]]",
         "[[1.0, 10.0], [3.0, 20.0], [5.0, 30.0]]",
         "[[-1.0, -1.0], [0.0, 0.0], [1.0, 1.0]]",
         "[[-4.5, 4.5], [-8.5, 8.5], [-12.5, 12.5]]"], 0,
        "axis=0 takes the mean of each column: 3 and 20.",
        "Centring subtracts each column's mean (3 and 20), so every column now averages 0. PCA always starts with "
        "this step. It does not divide by the spread, so the second column still has the bigger numbers.",
        question="PCA's first step is to centre the data. What does this print?",
        topic="pca-idea", level=1),
    tf("PCA works by picking the original column with the largest variance and keeping it unchanged as the first "
       "component.", False,
       "Think of points stretched along a diagonal: is the best direction one of the two axes?",
       "A principal component is a new axis: a weighted mix of all the original columns. It equals one original "
       "column only in the special case where that column alone is the direction of greatest spread.",
       topic="pca-idea", level=1),
    out("""
import numpy as np
X = np.array([[-2.0, -2.0], [0.0, 0.0], [2.0, 2.0]])
along_x = X @ np.array([1.0, 0.0])
along_diag = X @ (np.array([1.0, 1.0]) / np.sqrt(2))
print(round(float(along_x.var(ddof=1)), 2),
      round(float(along_diag.var(ddof=1)), 2))
""",
        ["4.0 8.0", "4.0 4.0", "8.0 4.0", "4.0 5.66"], 0,
        "Along the diagonal the three points sit at about -2.83, 0 and 2.83.",
        "Projected on the x axis the points are -2, 0, 2: variance 4. Projected on the diagonal they are -2.83, 0, "
        "2.83: variance 8, which is all the variance there is (4 from x plus 4 from y). PCA picks the diagonal.",
        question="Three points lie on the line y = x. The code measures their variance when projected on the x axis "
                 "and when projected on the diagonal direction. What does it print?",
        diagram="""
  y
  2 |          *
  0 |     *            the same 3 points, seen
 -2 | *                along x or along the diagonal
    +------------- x
     -2    0    2
""",
        topic="pca-idea", level=2),
    out("""
import numpy as np
from sklearn.decomposition import PCA
rng = np.random.default_rng(0)
a = rng.normal(size=500)
X = np.c_[a, a + rng.normal(size=500)]
Z = PCA().fit_transform(X)
before = np.corrcoef(X.T)[0, 1]
after = np.corrcoef(Z.T)[0, 1]
print(round(abs(float(before)), 1), round(abs(float(after)), 1))
""",
        ["0.7 0.0", "0.7 0.7", "0.0 0.7", "0.7 1.0"], 0,
        "The second column is the first plus noise. What does PCA promise about its new columns?",
        "The two original columns move together (correlation about 0.7). PCA rotates the axes so that the new columns "
        "have zero correlation with each other: each component carries information the others do not repeat.",
        question="The code prints the correlation between the two original columns, then between the two PCA "
                 "components. What does it print?",
        analogy="Like replacing \"maths marks\" and \"physics marks\" by \"overall score\" and \"maths minus physics\": the two new numbers no longer repeat each other.",
        topic="pca-idea", level=2),
    fill("PCA on a table with 6 feature columns and thousands of rows can produce at most _____ principal components.",
         "6",
         "PCA rotates the axes; it does not invent extra ones.",
         "There are as many components as original features (when rows are plentiful). Keeping all 6 loses nothing and "
         "saves nothing; the reduction comes from keeping only the first few.",
         topic="pca-idea", level=2),
    mcq("A regression line and the first principal component both look like \"a line through the points\". What "
        "does the first principal component minimise?",
        ["Squared perpendicular distances from the points to the line",
         "Squared vertical distances from the points to the line, in y",
         "The number of points lying on the wrong side of the line",
         "Squared horizontal distances from the points to the line"], 0,
        "PCA has no target column, so no axis is special.",
        "Regression predicts y, so it measures error straight up and down. PCA treats all features alike and measures "
        "the shortest (perpendicular) distance to the line. Maximising variance along the line is the same problem.",
        diagram="""
 regression (predict y)       PCA (first component)
        *                          *
        |  straight down            \\  shortest way
 -------+-------- line       --------+------- line
""",
        topic="pca-idea", level=3),
    out("""
import numpy as np
X = np.array([[10.0, 1], [10, -1], [10, 2], [10, -2]])
v_raw = np.linalg.svd(X)[2][0]
v_centred = np.linalg.svd(X - X.mean(axis=0))[2][0]
print(np.abs(v_raw).round(2).tolist(),
      np.abs(v_centred).round(2).tolist())
""",
        ["[1.0, 0.0] [0.0, 1.0]", "[0.0, 1.0] [0.0, 1.0]", "[1.0, 0.0] [1.0, 0.0]", "[0.0, 1.0] [1.0, 0.0]"], 0,
        "Without centring, the \"biggest\" direction is the one pointing from the origin to the cloud.",
        "Every point has x = 10, so all the spread is in y. Without centring, the top direction points at the mean, "
        "(10, 0), and reports x. After centring it correctly reports y. Forgetting to centre gives a wrong first axis.",
        question="All four points have x = 10; only y varies. The code finds the top direction with an SVD of the raw "
                 "data, then of the centred data. What does it print?",
        topic="pca-idea", level=3),
    out("""
import numpy as np
from sklearn.decomposition import PCA
x = np.arange(-10.0, 11.0)             # 21 points on the x axis
X = np.c_[x, np.zeros(21)]
print(np.abs(PCA(1).fit(X).components_[0]).round(2).tolist())
X[10] = [0.0, 100.0]                   # one wild point
print(np.abs(PCA(1).fit(X).components_[0]).round(2).tolist())
""",
        ["[1.0, 0.0]\n[0.0, 1.0]", "[1.0, 0.0]\n[1.0, 0.0]", "[1.0, 0.0]\n[0.71, 0.71]", "[0.0, 1.0]\n[0.0, 1.0]"], 0,
        "Variance uses squared distances. What does one value of 100 do to a column that was all zeros?",
        "At first all the spread is along x. One point at y = 100 gives the y column a variance of about 476, far more "
        "than x's 38.5, so the first component swings to y. PCA is not robust: check for outliers before trusting it.",
        question="21 points lie on the x axis. Then the middle one is replaced by a wild point at (0, 100). The code "
                 "prints the first component's direction (absolute values) before and after. What does it print?",
        topic="pca-idea", level=3),
    mcq("PCA on a roughly circular cloud of two features gives explained variance ratios 0.51 and 0.49. On a second "
        "sample of the same data the first component points in a very different direction. What is the right reading?",
        ["With near-equal variances the directions are not pinned down, so do not interpret them",
         "The second sample must have a different distribution, so the data has drifted over time",
         "PCA was run without centring, which is the only way the first direction can move so far",
         "The solver failed to converge, and a larger iteration limit would give one fixed answer"], 0,
        "In a perfect circle, which direction has the most spread?",
        "When two components have almost the same variance, any rotation of them is almost as good, so tiny sampling "
        "noise decides the answer. The plane they span is stable; the individual axes inside it are not.",
        diagram="""
   stretched cloud            round cloud
      . : * * : .               . * * .
   one clear long axis        *        *    every axis
   -> PC1 is stable            ' * * '      is as good
                              -> PC1 is arbitrary
""",
        topic="pca-idea", level=4),
    # ------------------------------------------------------------------ pca-maths
    mcq("Covariance measures how two features vary together. The covariance matrix of 3 features is a 3 x 3 "
        "table with one entry per pair. What do its diagonal entries hold?",
        ["The variance of each feature on its own",
         "The mean of each feature, one per row",
         "The correlation of each feature with the label",
         "The covariance of each pair of features"], 0,
        "The diagonal pairs each feature with itself.",
        "Entry (i, j) says how features i and j vary together. On the diagonal a feature is paired with itself, and "
        "the covariance of a feature with itself is its variance. The off-diagonal entries are the pairs.",
        diagram="""
            f1        f2        f3
 f1   [ var(f1)   cov(1,2)  cov(1,3) ]
 f2   [ cov(1,2)  var(f2)   cov(2,3) ]
 f3   [ cov(1,3)  cov(2,3)  var(f3)  ]
""",
        topic="pca-maths", level=1),
    out("""
import numpy as np
C = np.array([[2, 1], [1, 2]])
v = np.array([1, 1])
print((C @ v).tolist())
""",
        ["[3, 3]", "[2, 2]", "[1, 1]", "[3, 1]"], 0,
        "For each row of C, multiply its entries by the entries of v and add them up.",
        "C @ v is (3, 3), which is 3 times v. The matrix only stretched v and did not turn it, so v is an eigenvector "
        "and 3 is its eigenvalue. PCA's components are the eigenvectors of the covariance matrix.",
        question="An eigenvector of a matrix is a direction that the matrix only stretches, without turning it. "
                 "What does this print for v = (1, 1)?",
        topic="pca-maths", level=1),
    fill("PCA's components are the eigenvectors of the covariance matrix, and each has an eigenvalue (its stretch "
         "factor). The largest eigenvalue comes first. If the eigenvalues are 5, 3 and 0.5, the variance of the "
         "data along the first principal component is _____.",
         "5",
         "Each eigenvalue belongs to one component.",
         "Each eigenvalue is the variance of the data along its eigenvector. The first principal component is the "
         "eigenvector with the largest eigenvalue, so the variance along it is 5.",
         topic="pca-maths", level=1),
    out("""
import numpy as np
C = np.array([[2.0, 1.0], [1.0, 2.0]])
print(np.linalg.eigvalsh(C).round(2).tolist())
""",
        ["[1.0, 3.0]", "[3.0, 1.0]", "[2.0, 2.0]", "[1.0, 2.0]"], 0,
        "The two eigenvalues add up to the diagonal sum, 4. Then think about the order.",
        "The eigenvalues are 3 and 1, and NumPy's symmetric solver returns them smallest first. PCA wants the largest "
        "first, so code that does PCA by hand must reverse the order (and the eigenvector columns with it).",
        question="PCA needs the largest eigenvalue first. What does NumPy's solver for symmetric matrices print here?",
        topic="pca-maths", level=2),
    fill("A 2 x 2 covariance matrix has eigenvalues 3 and 1. The first principal component explains _____ % of the "
         "total variance.",
         "75",
         "Divide the first eigenvalue by the sum of all of them.",
         "The total variance is 3 + 1 = 4, and the first component holds 3 of it: 3 / 4 = 75%. The second holds the "
         "other 25%.",
         topic="pca-maths", level=2),
    tf("For a centred data matrix X, the principal directions can be read from an SVD of X itself, so PCA can be "
       "computed without ever building the covariance matrix.", True,
       "The covariance matrix is X^T X divided by (n - 1). What does an SVD of X tell you about X^T X?",
       "If X = U S V^T, then X^T X = V S^2 V^T. So the columns of V are the eigenvectors of the covariance matrix, and "
       "the squared singular values divided by (n - 1) are its eigenvalues. This is how libraries compute PCA.",
       topic="pca-maths", level=3),
    out("""
import numpy as np
Xc = np.array([[2.0, 0], [-2, 0], [0, 1], [0, -1]])   # already centred
n = len(Xc)
s = np.linalg.svd(Xc, compute_uv=False)
eig = np.linalg.eigvalsh(np.cov(Xc.T))[::-1]
print((s ** 2 / (n - 1)).round(2).tolist(), eig.round(2).tolist())
""",
        ["[2.67, 0.67] [2.67, 0.67]", "[8.0, 2.0] [2.67, 0.67]", "[2.83, 1.41] [2.67, 0.67]",
         "[2.0, 0.5] [2.67, 0.67]"], 0,
        "Here the squared singular values are the sums of squares of the two columns. Then divide by n - 1.",
        "The singular values are sqrt(8) and sqrt(2). Squared and divided by n - 1 = 3 they give 2.67 and 0.67, exactly "
        "the eigenvalues of the covariance matrix. The two routes to PCA agree.",
        question="The code gets the variances along the components in two ways: from the singular values of the "
                 "centred data, and from the eigenvalues of its covariance matrix. What does it print?",
        topic="pca-maths", level=3),
    mcq("Libraries compute PCA with an SVD of the centred data matrix X instead of an eigen-decomposition of X^T X. "
        "What is the main numerical reason?",
        ["Forming X^T X squares the condition number and loses small directions",
         "An SVD needs no centring, so the mean never has to be computed or stored",
         "Eigen-decomposition cannot return more than two components at a time",
         "The SVD gives components with fixed signs, and eigenvectors do not"], 0,
        "Multiplying a matrix by itself squares its singular values: 1e-9 becomes 1e-18.",
        "X^T X has the singular values of X squared, so a small one can fall below what a float can hold next to a "
        "large one, and that direction is lost. Working on X directly keeps the precision. Signs are arbitrary either way.",
        topic="pca-maths", level=3),
    out("""
import numpy as np
from sklearn.decomposition import PCA
rng = np.random.default_rng(0)
X = rng.normal(size=(5, 20))          # 5 rows, 20 features
p = PCA().fit(X)
print(p.n_components_, int((p.explained_variance_ > 1e-10).sum()))
""",
        ["5 4", "20 20", "5 5", "20 19"], 0,
        "Two points always lie on a line, three on a plane. What about 5 points, after centring?",
        "PCA can return at most min(rows, features) = 5 components. After centring, 5 points span at most 4 "
        "directions, so only 4 components carry variance. With n rows you can never get more than n - 1 real components.",
        question="The data has fewer rows than features. The code prints how many components PCA returns, then how "
                 "many of them have a variance above zero. What does it print?",
        topic="pca-maths", level=3),
    out("""
import numpy as np
e = 1e-9
X = np.array([[1, 1], [e, 0], [0, e]])
print(np.linalg.matrix_rank(X), np.linalg.matrix_rank(X.T @ X))
""",
        ["2 1", "2 2", "1 1", "3 2"], 0,
        "X.T @ X contains 1 + e*e. What is 1 + 1e-18 in float64?",
        "X has two different columns, so its rank is 2. In X.T @ X the difference shows up only as 1 + 1e-18, which a "
        "float rounds to 1: the matrix becomes all ones and its rank drops to 1. The covariance route lost a direction.",
        question="The two columns of X differ only by a tiny amount. The code prints the rank (number of independent "
                 "directions) NumPy finds in X and in X.T @ X. What does it print?",
        topic="pca-maths", level=4),
    mcq("After a library upgrade, the first PCA score has the opposite sign for every row, and a rule \"score > 0 "
        "means high risk\" now flags the opposite customers. PCA was refitted on identical data. What is the diagnosis?",
        ["Both v and -v are valid components; the rule relied on an arbitrary sign",
         "The upgrade changed how the data is centred, so the mean is now subtracted twice",
         "A sign flip shows the covariance matrix was no longer symmetric after the upgrade",
         "The new solver returned the second component first, because eigenvalues tied"], 0,
        "If C v = 3 v, what is C (-v)?",
        "An eigenvector multiplied by -1 is still an eigenvector with the same eigenvalue, so the sign of a component "
        "is a free choice of the solver. Save the fitted model instead of refitting, or fix a sign convention yourself.",
        analogy="Like a road on a map: it can be labelled north-to-south or south-to-north. It is the same road; only the arrow differs.",
        topic="pca-maths", level=4),
    # ------------------------------------------------------------------ explained-variance
    out("""
import numpy as np
ev = np.array([6.0, 3.0, 1.0])    # variance along each component
print((ev / ev.sum()).tolist())
""",
        ["[0.6, 0.3, 0.1]", "[6.0, 3.0, 1.0]", "[0.6, 0.9, 1.0]", "[1.0, 0.5, 0.17]"], 0,
        "A ratio is a share of the total, and the total here is 10.",
        "The explained variance ratio of a component is its variance divided by the total variance: 6/10, 3/10, 1/10. "
        "The first component alone carries 60% of the spread in the data.",
        question="Three components have variances 6, 3 and 1. The code prints each one's explained variance ratio. "
                 "What does it print?",
        analogy="Like a pie chart of where the spread of the data lives: the first slice is 60% of the pie.",
        topic="explained-variance", level=1),
    fill("When PCA keeps every component, the explained variance ratios add up to _____ (answer as a whole number).",
         "1",
         "Each ratio is a share of the same total.",
         "The ratios are shares of the total variance, and all components together hold all of it, so they add up to "
         "1 (that is, 100%). Keeping fewer components keeps less than 1.",
         topic="explained-variance", level=1),
    tf("PCA orders its components so that each one explains at least as much variance as the one after it.", True,
       "The first component is the direction of greatest variance. What is left for the second?",
       "The first component takes the direction of greatest variance, the second takes the greatest variance that is "
       "left, and so on. That ordering is what lets you keep \"the first k\" and drop the rest.",
       topic="explained-variance", level=1),
    fill("The components of a dataset have variances 4, 3, 2 and 1. The smallest number of components that keeps at "
         "least 80% of the variance is _____.",
         "3",
         "Add the variances one at a time and compare with 80% of 10.",
         "The total is 10. One component keeps 4 (40%), two keep 7 (70%), three keep 9 (90%). Two are not enough for "
         "80%, so the answer is 3.",
         topic="explained-variance", level=2),
    mcq("A scree plot shows the variance of each component in order. Reading the plot below, how many components "
        "would you keep, and why?",
        ["Keep 2: components 3 to 6 each add equally little",
         "Keep 1: only the tallest point carries information",
         "Keep 6: the curve never drops all the way to zero",
         "Keep 4: half of the components is the usual rule"], 0,
        "Look for the place where the curve stops falling and goes flat.",
        "The curve drops steeply over the first two components and is flat from the third on. That bend is the "
        "\"elbow\": the components after it look like the same small leftover noise, so keeping two is a sensible start.",
        lang="text", code="""
variance
 5 | *
 4 |
 3 |    *
 2 |
 1 |
 0 |       *  *  *  *
   +---------------------
     1  2  3  4  5  6    component
""",
        topic="explained-variance", level=2),
    out("""
import numpy as np
from sklearn.decomposition import PCA
X = np.array([[0.0, 0, 1], [2, 0, 3], [4, 6, 1], [6, 6, 3]])
print(round(float(X.var(axis=0, ddof=1).sum()), 2),
      round(float(PCA().fit(X).explained_variance_.sum()), 2))
""",
        ["20.0 20.0", "20.0 1.0", "20.0 12.0", "20.0 6.67"], 0,
        "PCA turns the axes. Does turning the axes create or destroy spread?",
        "The three columns have variances 6.67, 12 and 1.33, which add to 20. PCA only rotates the axes, so the "
        "component variances also add to 20. They are shared out differently: more in the first, less in the last.",
        question="The code prints the sum of the variances of the original columns, then the sum of the variances of "
                 "all the PCA components. What does it print?",
        topic="explained-variance", level=2),
    mcq("The data is standardised, so each of its 10 features has variance 1. One component has eigenvalue 0.4. "
        "What does that mean?",
        ["It carries less variance than one original feature",
         "It explains 40% of the total variance of the data",
         "It is correlated 0.4 with the first component",
         "It must be dropped, as its variance is below 0.5"], 0,
        "Total variance here is 10, one unit per feature.",
        "On standardised data every feature brings variance 1, so an eigenvalue of 0.4 means this component holds less "
        "than a single feature did (4% of the total). The \"keep eigenvalues above 1\" rule of thumb comes from this; "
        "it applies only to standardised data and is a rough guide, not a law.",
        topic="explained-variance", level=3),
    mcq("PCA feeds a classifier. Which is the most reliable way to pick the number of components k?",
        ["Treat k as a hyperparameter and cross-validate the whole pipeline",
         "Take the smallest k with 95% explained variance, which fits any task",
         "Take the k with the lowest reconstruction error on the training rows",
         "Take k equal to the number of classes, as PCA separates the classes"], 0,
        "What do you actually care about in the end: variance, or the classifier's score on new rows?",
        "The best k is the one that gives the best validated score for the task, so tune it like any other setting, "
        "with PCA inside the pipeline. Variance thresholds are a starting guess; training reconstruction error always "
        "favours the largest k.",
        topic="explained-variance", level=3),
    out("""
import numpy as np
from sklearn.decomposition import PCA
rng = np.random.default_rng(0)
train = rng.normal(size=(10, 50))      # pure noise
test = rng.normal(size=(1000, 50))     # more of the same noise
p = PCA(n_components=9).fit(train)
def kept(X):
    Xr = p.inverse_transform(p.transform(X))
    return 1 - ((X - Xr) ** 2).sum() / ((X - p.mean_) ** 2).sum()
print(round(float(kept(train)), 1), round(float(kept(test)), 1))
""",
        ["1.0 0.2", "1.0 1.0", "0.2 0.2", "0.2 1.0"], 0,
        "10 centred rows span at most 9 directions. New noise is spread over all 50.",
        "Nine components pass through all 10 training rows exactly, so they \"explain\" 100% of the training variance. "
        "On new rows they keep about 9/50 = 18%. With few rows and many features, explained variance on the training "
        "set is far too optimistic.",
        question="50 features of pure noise. PCA with 9 components is fitted on 10 rows. The code prints the share of "
                 "variance the components keep on those 10 rows, then on 1,000 new rows. What does it print?",
        topic="explained-variance", level=4),
    mcq("Two analysts run PCA with 10 components on the same table. One uses the raw features and reports 99% "
        "explained variance; the other standardises first and reports 62%. Who is right?",
        ["Both: each ratio is relative to its own scaled data, so they are not comparable",
         "The raw one: standardising destroys variance, so its ratio is an underestimate",
         "The standardised one: raw PCA double-counts the variance of large-unit columns",
         "Neither: explained variance is only defined once the data has been whitened"], 0,
        "\"Explained variance\" is a share. A share of which total?",
        "Each number is a share of the total variance of the data that PCA was given. Raw data's total is dominated by "
        "large-unit columns, so a few components cover it easily. The two ratios answer different questions.",
        topic="explained-variance", level=4),
    # ------------------------------------------------------------------ scaling
    out("""
import numpy as np
metres = np.array([1.5, 1.6, 1.7])
cm = metres * 100
print(round(float(cm.var() / metres.var())))
""",
        ["10000", "100", "1", "200"], 0,
        "Variance is built from squared differences.",
        "Multiplying every value by 100 multiplies each difference from the mean by 100 and each squared difference by "
        "100 x 100. So the same heights have 10,000 times more variance in centimetres. PCA sees only that number.",
        question="The same three heights are written in metres and in centimetres. The code prints how many times "
                 "larger the variance is in centimetres. What does it print?",
        analogy="Like a price written in rupees and in paise: the paise number looks 100 times bigger although the money is the same.",
        topic="scaling", level=1),
    fill("Four features are standardised, so each has mean 0 and variance 1. The total variance that PCA shares out "
         "among its components is _____.",
         "4",
         "Total variance is the sum over the features.",
         "Each standardised feature brings variance 1, so four of them bring 4. No feature starts with a bigger share "
         "than another, which is the point of standardising before PCA.",
         topic="scaling", level=1),
    out("""
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
a = np.array([1.0, -1, 1, -1])
b = np.array([1.0, 1, -1, -1])
X = np.c_[a, 100 * b]                 # same pattern, bigger unit
raw = PCA().fit(X).explained_variance_ratio_[0]
Xs = StandardScaler().fit_transform(X)
std = PCA().fit(Xs).explained_variance_ratio_[0]
print(round(float(raw), 2), round(float(std), 2))
""",
        ["1.0 0.5", "0.5 0.5", "1.0 1.0", "0.5 1.0"], 0,
        "The two columns are unrelated to each other. Unscaled, one has 10,000 times the variance.",
        "The columns are uncorrelated and equally informative. Unscaled, the big-unit column holds 10000/10001 of the "
        "variance, so the first component is just that column. After standardising, each column holds half.",
        question="Two unrelated columns carry the same +1/-1 pattern, but the second is written in a unit 100 times "
                 "larger. The code prints the first component's explained variance ratio on the raw data, then on "
                 "the standardised data. What does it print?",
        topic="scaling", level=2),
    tf("Recording a temperature feature in Kelvin instead of Celsius (adding 273.15 to every value) changes the "
       "principal components.", False,
       "PCA's first step is to subtract each column's mean.",
       "Adding a constant moves the column's mean by the same constant, and centring removes it again, so nothing "
       "changes. Multiplying is different: Fahrenheit stretches the values by 1.8 and would change the components.",
       topic="scaling", level=2),
    fill("Running PCA on standardised features is the same as finding the eigenvectors of the _____ matrix of the "
         "original features.",
         "correlation",
         "It is the covariance matrix after every feature has been given variance 1.",
         "The covariance of standardised features is their correlation. So \"standardise, then PCA\" works on the "
         "correlation matrix, where every feature has a 1 on the diagonal and units no longer matter.",
         topic="scaling", level=3),
    mcq("All 784 features are pixel brightness values on the same 0 to 255 scale. Border pixels are almost always 0, "
        "with a rare faint speck. What does standardising every pixel before PCA do?",
        ["It blows up the faint border specks to the same weight as real strokes",
         "It is required, as PCA is undefined on features that share one unit",
         "It has no effect at all, since the pixels already share one 0-255 scale",
         "It removes the border pixels, since their variance is close to zero"], 0,
        "Standardising divides each column by its own small or large spread.",
        "Dividing a nearly constant pixel by its tiny standard deviation turns rare specks into huge values, so noise "
        "gets the same say as the pixels that form the digit. When features share a unit and their spread is "
        "meaningful, centring alone is often the better choice.",
        topic="scaling", level=3),
    out("""
p = 0.001                       # share of rows where the flag is 1
mean = p
std = (p * (1 - p)) ** 0.5
print(round((1 - mean) / std, 1))
""",
        ["31.6", "1.0", "999.0", "0.03"], 0,
        "A 0/1 column has mean p and variance p(1 - p). How many standard deviations above the mean is a 1?",
        "The standardised value is (1 - 0.001) / sqrt(0.001 x 0.999) = 31.6. One rare flag puts a row 31.6 standard "
        "deviations out, enough to dominate distances and pull a component towards it. Think before standardising "
        "rare one-hot columns.",
        question="A one-hot flag is 1 in 0.1% of the rows and 0 elsewhere. The code prints the value a row with the "
                 "flag gets after the column is standardised. What does it print?",
        topic="scaling", level=4),
    mcq("An analyst runs PCA on the daily returns (all in %) of 50 stocks. She wants the movement that the stocks "
        "share, with every stock counting equally. Unscaled, the first component is dominated by two very "
        "volatile small stocks. What should she do?",
        ["Standardise: she wants shared movement, not the largest swings",
         "Keep it raw: with one shared unit, scaling is never justified",
         "Drop the first component: the second is the market factor",
         "Divide every return by 100, so that the swings become small"], 0,
        "Same unit does not settle it. What question is she asking of the data?",
        "Raw PCA answers \"where is the most variance?\", which here is two noisy stocks. Standardising makes it answer "
        "\"what do the stocks have in common?\". Dividing everything by 100 rescales all columns alike and changes nothing.",
        topic="scaling", level=4),
    # ------------------------------------------------------------------ reconstruction
    out("""
import numpy as np
from sklearn.decomposition import PCA
X = np.array([[1.0, 3], [2, 5], [3, 7], [4, 9]])   # y = 2x + 1
p = PCA(n_components=1).fit(X)
Xr = p.inverse_transform(p.transform(X))
print(p.transform(X).shape, np.allclose(X, Xr))
""",
        ["(4, 1) True", "(4, 1) False", "(4, 2) True", "(1, 2) False"], 0,
        "The four points lie exactly on one straight line.",
        "One component gives one number per row: shape (4, 1). Because the points lie exactly on a line, that one "
        "number (the position along the line) is enough to rebuild both columns, so nothing is lost.",
        question="`transform` squeezes each row to 1 number; `inverse_transform` rebuilds 2 numbers from it. "
                 "What does this print?",
        topic="reconstruction", level=1),
    mcq("What does compressing data with PCA have in common with saving a photo as a low-quality JPEG?",
        ["Both keep the main structure and drop fine detail for good",
         "Both can restore the exact original whenever it is needed",
         "Both shrink the number of rows, not the size of each row",
         "Both need labels to decide which details are worth keeping"], 0,
        "Zoom into a low-quality JPEG. Can the lost sharpness be brought back?",
        "Both are lossy: they store a smaller description that rebuilds something close to the original. What was in "
        "the dropped components is gone, and the inverse transform cannot bring it back.",
        analogy="A low-quality JPEG of a class photo still shows who stood where, but you can no longer read the "
                "name tags.",
        topic="reconstruction", level=1),
    tf("If PCA keeps as many components as there are features, transforming the data and then inverse-transforming "
       "it returns the original data (up to rounding).", True,
       "Keeping every component is only a rotation of the axes.",
       "With all components kept, PCA just describes the same points on rotated axes, and rotating back loses "
       "nothing. Loss appears only when some components are dropped.",
       topic="reconstruction", level=1),
    out("""
import numpy as np
from sklearn.decomposition import PCA
X = np.array([[7.0, 5], [3, 5], [5, 6], [5, 4]])
p = PCA(n_components=1).fit(X)
Xr = p.inverse_transform(p.transform(X))
print(Xr.round(2).tolist()[2], round(float(((X - Xr) ** 2).sum()), 2))
""",
        ["[5.0, 5.0] 2.0", "[5.0, 6.0] 0.0", "[5.0, 5.0] 8.0", "[0.0, 0.0] 2.0"], 0,
        "The points spread more along x (7 and 3) than along y (6 and 4). Which direction is kept?",
        "The first component is the x direction through the mean (5, 5). The kept component cannot describe \"up or "
        "down\", so (5, 6) is rebuilt as (5, 5). Two points are each off by 1, so the total squared error is 1 + 1 = 2: "
        "exactly the spread in the dropped direction.",
        question="Four points form a cross around (5, 5). PCA keeps 1 component and rebuilds the points. The code "
                 "prints the rebuilt version of the third point, (5, 6), then the total squared error. "
                 "What does it print?",
        diagram="""
  y
  6 |        *            (5, 6)
  5 |   *    +    *       (3, 5)  mean  (7, 5)
  4 |        *            (5, 4)
    +-------------- x
        3    5    7
""",
        topic="reconstruction", level=2),
    out("""
images, pixels, k = 1000, 784, 50
raw = images * pixels
compressed = images * k + k * pixels + pixels
print(raw, compressed)
""",
        ["784000 89984", "784000 50000", "784000 39200", "784000 89200"], 0,
        "To rebuild the images you need the scores, the components and the mean.",
        "Raw: 1000 x 784 numbers. Compressed: 50 scores per image (50,000), plus the 50 components of 784 numbers each "
        "(39,200), plus the mean image (784). That is 89,984, about 9 times smaller. The components and mean are a "
        "fixed cost, so the saving grows with more images.",
        question="1,000 images of 784 pixels are compressed with 50 PCA components. The code prints how many numbers "
                 "must be stored before and after. What does it print?",
        analogy="Like sending a team one shared form template, and then only the few fields that differ for each person.",
        topic="reconstruction", level=2),
    out("""
import numpy as np
from sklearn.decomposition import PCA
train = np.array([[0.0, 0], [2, 2], [4, 4]])
p = PCA(n_components=1).fit(train)
z = p.transform(np.array([[2.0, 2], [3, 3]]))
print(np.abs(z).round(2).ravel().tolist())
""",
        ["[0.0, 1.41]", "[2.83, 4.24]", "[0.71, 0.71]", "[0.0, 1.0]"], 0,
        "A new row is centred with the mean that was learned from the training rows, not with its own.",
        "`transform` subtracts the training mean (2, 2) and projects on the training direction. (2, 2) is the mean "
        "itself, so its score is 0. (3, 3) is one diagonal step away: sqrt(2) = 1.41. New rows never change the mean "
        "or the components.",
        question="PCA is fitted on three training points. Then two new points are transformed. The code prints the "
                 "absolute values of their scores. What does it print?",
        analogy="Like marking a late student's paper with the same answer key as everyone else, not with a new key made from that one paper.",
        topic="reconstruction", level=2),
    out("""
import numpy as np
from sklearn.decomposition import PCA
train = np.array([[0.0, 0], [2, 2], [4, 4]])     # the line y = x
p = PCA(n_components=1).fit(train)
new = np.array([[1.0, 1], [1, 5]])
back = p.inverse_transform(p.transform(new))
print(np.linalg.norm(new - back, axis=1).round(2).tolist())
""",
        ["[0.0, 2.83]", "[0.0, 4.0]", "[1.41, 2.83]", "[2.83, 0.0]"], 0,
        "Each point is rebuilt as the nearest point on the learned line. Where is that for (1, 5)?",
        "(1, 1) lies on the learned line, so it is rebuilt exactly: error 0. (1, 5) does not fit the pattern; it is "
        "rebuilt as (3, 3), a distance of sqrt(4 + 4) = 2.83 away. A large reconstruction error flags rows that break "
        "the pattern of the training data.",
        question="PCA learns the line y = x from the training points. Two new points are squeezed to 1 number and "
                 "rebuilt. The code prints how far each rebuilt point is from the original. What does it print?",
        topic="reconstruction", level=3),
    mcq("Why can keeping only the top components remove noise from data?",
        ["Signal piles into a few directions; noise spreads thinly over all",
         "PCA detects which rows are noisy and deletes them from the data",
         "Noise always has the largest variance, so it lands in component 1",
         "The inverse transform averages each row with its nearest neighbours"], 0,
        "If noise is equally likely in every direction, how much of it sits in any one direction?",
        "Real structure makes features move together, so it concentrates in the first few components. Random noise "
        "has no preferred direction, so each component gets a small share. Dropping the last components removes most "
        "of the noise and little of the signal.",
        analogy="Like the minutes of a meeting: the few main decisions are kept, and the small talk scattered "
                "through the hour is left out.",
        topic="reconstruction", level=3),
    tf("Reconstruction error measured on the training rows keeps falling as more components are kept, so \"the k "
       "with the lowest training error\" is not a usable rule for choosing k.", True,
       "What is the training reconstruction error when every component is kept?",
       "Each extra component can only reduce the training error, which reaches zero when all components are kept. "
       "The rule would always pick the largest k. Use held-out rows, an elbow, or the score of the downstream task.",
       topic="reconstruction", level=3),
    mcq("A PCA model with 1 component is fitted on normal sensor readings that lie along the line y = x, between "
        "(0, 0) and (4, 4). Reconstruction error is used as the anomaly score. A faulty sensor sends (100, 100). "
        "What happens?",
        ["Error is 0: the point lies on the line, so the fault is missed",
         "Error is huge: the point is far from every one of the training readings",
         "PCA raises an error: the point is outside the training range",
         "Error is 141.4: the distance from the point to the origin"], 0,
        "Reconstruction error measures the distance to the learned line, not the distance along it.",
        "(100, 100) is on the line y = x, so one component rebuilds it perfectly. Reconstruction error only sees "
        "points that leave the learned subspace. Extreme values inside it need a second check on the scores themselves.",
        diagram="""
  y                              * (100, 100)
  |                           .     on the line:
  |                        .        error = 0
  |   training: * * *   .
  +---------------------------- x
""",
        topic="reconstruction", level=4),
    mcq("PCA denoising (keep 20 of 500 components, then rebuild) is applied to heartbeat recordings before a "
        "detector of rare abnormal beats. Recall on the abnormal beats falls. What is the most likely reason?",
        ["Rare beats add little total variance, so their shape sits in dropped components",
         "Denoising shuffles the order of beats, so labels no longer match their rows",
         "PCA keeps only low-variance directions, which removes all the large peaks",
         "The inverse transform returns 20 features, so the detector input is too short"], 0,
        "Variance is summed over all rows. How much can 1% of the rows contribute?",
        "Components are ranked by variance over the whole dataset. A pattern seen in a handful of rows adds little to "
        "that total, so it is ranked low and treated as noise. Denoising can erase exactly the rare cases you care about.",
        topic="reconstruction", level=4),
    # ------------------------------------------------------------------ lda
    mcq("What does LDA (linear discriminant analysis) use that PCA does not?",
        ["The class label of each row",
         "The mean of each feature column",
         "The variance of the data",
         "The number of features"], 0,
        "One of the two methods is supervised.",
        "LDA is supervised: it needs to know which class each row belongs to, and uses that to find directions that "
        "separate the classes. PCA looks only at the features.",
        topic="lda", level=1),
    fill("With 3 classes and 20 features, LDA can produce at most _____ components.",
         "2",
         "Two classes can be pulled apart along one line. Three class centres always lie on one flat sheet.",
         "LDA gives at most (number of classes - 1) components, so 3 classes give at most 2. With 2 classes there is "
         "only one: a single line on which the two classes are pulled apart.",
         topic="lda", level=1),
    mcq("LDA looks for a direction to project the data onto. What makes a direction good for LDA?",
        ["Class means land far apart and each class stays tightly packed",
         "The projected points have the largest possible overall variance",
         "The projection keeps every pairwise distance exactly unchanged",
         "Each class ends up with the same number of projected points"], 0,
        "After projecting, you want to tell the classes apart. What would make that easy?",
        "LDA wants a large gap between the class centres compared with the spread inside each class. Largest overall "
        "variance is PCA's goal, and it can be a direction along which the classes are completely mixed.",
        diagram="""
good direction:   A A A A          B B B B    apart, tight
poor direction:   A B A B A B A B A B A B     mixed
""",
        analogy="Like seating two rival groups of fans: you want the two blocks far from each other and each block sitting close together.",
        topic="lda", level=1),
    out("""
import numpy as np
a = np.array([1.0, 2.0, 3.0])        # class A on one axis
b = np.array([7.0, 8.0, 9.0])        # class B on the same axis
between = (a.mean() - b.mean()) ** 2
within = ((a - a.mean()) ** 2).sum() + ((b - b.mean()) ** 2).sum()
print(between, within, between / within)
""",
        ["36.0 4.0 9.0", "6.0 4.0 1.5", "36.0 2.0 18.0", "36.0 12.0 3.0"], 0,
        "Find the two class means first. Then, inside each class, square each point's distance from its own mean.",
        "Between: (2 - 8)^2 = 36. Within: each class has squared deviations 1 + 0 + 1 = 2, so 4 in total. The ratio is "
        "9. LDA searches for the direction that makes this ratio as large as possible.",
        question="LDA scores a direction by (spread between the class means) / (spread inside the classes). "
                 "What does this print for two classes on one axis?",
        diagram="""
  A  A  A                 B  B  B
--1--2--3--4--5--6--7--8--9-----> axis
     ^ mean of A             ^ mean of B
""",
        topic="lda", level=2),
    out("""
import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
rng = np.random.default_rng(0)
X = rng.normal(size=(30, 4)) + np.repeat(np.arange(3), 10)[:, None]
y = np.repeat([0, 1, 2], 10)
Z = LinearDiscriminantAnalysis().fit_transform(X, y)
print(Z.shape)
""",
        ["(30, 2)", "(30, 4)", "(30, 3)", "(3, 4)"], 0,
        "Count the classes in y, not the features in X.",
        "There are 30 rows, 4 features and 3 classes. LDA keeps every row and returns at most classes - 1 = 2 "
        "components, whatever the number of features.",
        question="30 rows, 4 features, 3 classes. What shape does LDA's projection have?",
        topic="lda", level=2),
    tf("One fitted LDA model can be used both to project data to fewer dimensions and to predict the class of a "
       "new row.", True,
       "LDA finds directions that separate the classes. What else could you do with such directions?",
       "LDA is a classifier that works by finding class-separating directions, so the same fit gives a projection "
       "(for plots or as input to another model) and a prediction. PCA can only do the first.",
       topic="lda", level=2),
    mcq("Two classes form long horizontal bands, one above the other, as in the picture. Which single direction "
        "does each method pick?",
        ["PCA picks x1 (most spread); LDA picks x2 (separates A from B)",
         "PCA picks x2 (most spread); LDA picks x1 (separates A from B)",
         "Both pick x1, because both methods follow the largest variance",
         "Both pick x2, because both methods look at the class labels"], 0,
        "Along which axis are the points most spread? Along which axis do A and B differ?",
        "The points are spread widely along x1, so PCA keeps x1, where A and B overlap completely. The classes differ "
        "only in x2, so LDA keeps x2. For a classification task the two methods can disagree entirely.",
        lang="text", code="""
 x2
  |   A A A A A A A A A A A A
  |
  |   B B B B B B B B B B B B
  +----------------------------- x1
""",
        topic="lda", level=2),
    fill("A dataset has 10 classes but only 4 features. LDA can produce at most _____ components.",
         "4",
         "There are two limits here, and the smaller one wins.",
         "LDA is limited by classes - 1 = 9 and also by the number of features, 4: you cannot project 4-D data onto "
         "more than 4 directions. The limit is the smaller of the two.",
         topic="lda", level=3),
    mcq("Why can LDA give at most (number of classes - 1) components?",
        ["The class means of c classes span at most c - 1 directions",
         "Each component must be used up by exactly one pair of classes",
         "One component is always reserved for the overall mean of the data",
         "LDA drops the class with the fewest rows before it projects"], 0,
        "Two points define a line; three points define a plane.",
        "LDA separates classes through their means. c mean points lie in a flat space of at most c - 1 dimensions (2 "
        "points on a line, 3 on a plane). Any direction outside that space does not move the means apart at all.",
        topic="lda", level=3),
    mcq("Two classes share the same centre: class A is a tight blob and class B is a wide ring around it. Why does "
        "LDA fail to separate them?",
        ["Their means coincide, and LDA separates classes by their means",
         "LDA needs at least three classes before it can find a direction",
         "The ring has more points, and LDA requires balanced classes",
         "LDA ignores the labels whenever the features are standardised"], 0,
        "What is the average position of a ring around a blob?",
        "LDA assumes the classes differ in their means and share a similar spread. Here the means are equal and only "
        "the spread differs, so no straight direction pulls the means apart. A non-linear method is needed.",
        diagram="""
        B  B  B
     B           B
    B    A A A    B     same centre,
     B    A A    B      different spread
        B  B  B
""",
        topic="lda", level=3),
    mcq("LDA is to be fitted on 60 patients with 5,000 gene features. What goes wrong with plain LDA, and what is "
        "a standard fix?",
        ["Within-class scatter is singular; add shrinkage or reduce with PCA first",
         "Between-class scatter is singular; add more classes or duplicate the rows",
         "LDA allows only 59 features; delete columns at random until it fits",
         "Nothing goes wrong; LDA was designed for many more features than rows"], 0,
        "LDA has to estimate how 5,000 features vary together from 60 rows, and then invert that estimate.",
        "With fewer rows than features the within-class scatter matrix has no inverse, so LDA's ratio has no unique "
        "best direction: some directions split the training classes perfectly by pure chance, and the result depends "
        "on the solver. Shrinkage (regularising the scatter estimate) or a PCA step first makes the problem well-posed.",
        topic="lda", level=4),
    # ------------------------------------------------------------------ tsne-umap
    mcq("What is t-SNE mainly used for?",
        ["Drawing high-dimensional data as a 2-D map of neighbours",
         "Compressing features to store them and rebuild them later",
         "Choosing which original columns a model should keep",
         "Predicting a class label for each new unlabelled row"], 0,
        "Its output is almost always looked at, not fed onwards.",
        "t-SNE places each row on a 2-D (or 3-D) map so that rows that were close neighbours in the original features "
        "stay close on the map. It is a tool for looking at data, not for compressing or predicting.",
        topic="tsne-umap", level=1),
    tf("In a t-SNE plot, the horizontal axis has a fixed meaning, such as \"the direction of greatest variance\".", False,
       "Would the picture mean anything different if you rotated the page?",
       "t-SNE only tries to keep neighbours together; its two axes have no meaning and the map can be rotated or "
       "mirrored freely. That is unlike PCA, where the first axis is the direction of greatest variance.",
       topic="tsne-umap", level=1),
    tf("t-SNE needs the class label of each row in order to place the points on the map.", False,
       "The colours in a t-SNE picture are usually painted on afterwards.",
       "t-SNE is unsupervised: it uses only the features. Labels are often used to colour the finished map, which is "
       "why it is striking when same-coloured points end up together.",
       topic="tsne-umap", level=1),
    mcq("In the t-SNE plot below, cluster B sits close to A and far from C. What can you conclude?",
        ["Only that A, B and C are three groups of similar points",
         "B is more similar to A than to C in the original features",
         "C is an outlier group that should be removed before training",
         "A and B would merge if one more feature were collected"], 0,
        "t-SNE works hard to keep near neighbours near. What does it promise about far-apart points?",
        "t-SNE preserves who is close to whom inside a neighbourhood. The gaps between separate clusters are not "
        "reliable: B could just as well have been drawn beside C. Check between-cluster similarity in the original space.",
        lang="text", code="""
   (A)                          (C)
  o o o                        o o o
  o o o    (B)                 o o o
          o o o
          o o o
""",
        analogy="Like a seating chart at a wedding: who shares a table means something; how far table 3 stands from table 9 does not.",
        topic="tsne-umap", level=2),
    mcq("In a t-SNE plot one cluster looks large and loose, another small and tight. What does this say about the "
        "original data?",
        ["Little: t-SNE tends to even out density, so drawn size misleads",
         "The loose cluster has higher variance in the original features",
         "The tight cluster holds rows that are near-copies of each other",
         "The loose cluster is made of several classes mixed together"], 0,
        "t-SNE adapts its idea of \"near\" to how crowded each region is.",
        "t-SNE widens its neighbourhoods in sparse regions and narrows them in dense ones, so groups with very "
        "different real spreads can be drawn at similar sizes, and the reverse. Do not read spread or density from "
        "the map.",
        topic="tsne-umap", level=2),
    out("""
import numpy as np
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
rng = np.random.default_rng(0)
X = rng.normal(size=(30, 5))
Z = TSNE(perplexity=5, random_state=0).fit_transform(X)
print(Z.shape, hasattr(PCA(), "transform"), hasattr(TSNE(), "transform"))
""",
        ["(30, 2) True False", "(30, 2) True True", "(30, 5) True False", "(2, 30) False True"], 0,
        "PCA learns directions that can be reused. t-SNE only arranges the rows it was given.",
        "t-SNE returns 2 coordinates for each of the 30 rows. PCA has a `transform` method for new rows; t-SNE has "
        "none, because it learns positions for these rows only, not a rule. A new row needs a full rerun, which moves "
        "every point.",
        question="The code runs t-SNE on 30 rows of 5 features, then asks whether PCA and t-SNE objects have a "
                 "`transform` method for new rows. What does it print?",
        analogy="Like a group photo: a latecomer cannot be added without everyone posing again.",
        topic="tsne-umap", level=2),
    mcq("Raising t-SNE's perplexity setting from 5 to 50 does what, roughly?",
        ["Each point attends to more neighbours: broader structure",
         "Each point is drawn 10 times larger, so clusters overlap",
         "The output gets 50 dimensions instead of the usual 2",
         "The run uses 50 random seeds and averages the pictures"], 0,
        "It does not change the size of the output, only how local a view the method takes.",
        "Perplexity sets how many neighbours each point tries to stay close to. Low values show tiny local groups; "
        "higher values show broader structure. The picture can change a lot, so look at several values.",
        topic="tsne-umap", level=2),
    out("""
import numpy as np
from sklearn.manifold import TSNE
rng = np.random.default_rng(0)
X = rng.normal(size=(10, 4))          # only 10 rows
Z = TSNE(random_state=0).fit_transform(X)   # default perplexity = 30
print(Z.shape)
""",
        ["ValueError", "(10, 2)", "(10, 4)", "(30, 2)"], 0,
        "Can each point have about 30 near neighbours when there are 10 points?",
        "Perplexity is roughly the number of neighbours each point attends to, so it must be smaller than the number "
        "of rows. The default of 30 fails on 10 rows with a ValueError. On small data, set a smaller perplexity.",
        question="t-SNE is run with its default settings on only 10 rows. What does this print?",
        topic="tsne-umap", level=3),
    mcq("UMAP is another method for 2-D pictures, used as below. What does it offer here that standard t-SNE does "
        "not?",
        ["A fitted mapping that can place new rows without refitting",
         "Distances between far-apart clusters that are exact to scale",
         "A result that needs no settings such as a neighbour count",
         "Axes that are ordered by the variance they explain"], 0,
        "Look at the last line of the code.",
        "UMAP learns a mapping, so `transform` can place rows it has not seen, and it is usually faster on large "
        "data. It still distorts distances, still depends on settings such as `n_neighbors`, and its axes have no meaning.",
        code="""
import umap
reducer = umap.UMAP(n_neighbors=15, random_state=0)
reducer.fit(X_train)
Z_new = reducer.transform(X_new)
""",
        lang="text",
        topic="tsne-umap", level=3),
    mcq("Two t-SNE runs on the same data with different random seeds give maps that look different: clusters sit "
        "in other places and one cluster is split in the second map. What is the sound way to work?",
        ["Compare several seeds and settings; trust only what stays the same",
         "Keep the map with the clearest clusters, as it has converged best",
         "Average the coordinates of the two maps to cancel the randomness",
         "Treat the data as unstable and collect more rows before plotting"], 0,
        "t-SNE starts from a random layout and improves it step by step.",
        "t-SNE's result depends on its starting layout and settings, so one map is one possible drawing. Features "
        "that appear in every run are worth following up; a split seen once is probably an artefact. Averaging maps "
        "is meaningless because each is free to rotate and rearrange.",
        topic="tsne-umap", level=3),
    mcq("A teammate runs t-SNE on the training and test rows together, trains a classifier on the 2-D coordinates "
        "and reports high test accuracy. What is the main flaw?",
        ["Test rows shaped the map, and a new row cannot be mapped without a refit",
         "Two coordinates can never hold enough signal for any classifier to learn",
         "t-SNE keeps only global distances, so near neighbours are scrambled",
         "The classifier sees perplexity as a feature, which leaks the labels"], 0,
        "What would this system do with one new customer tomorrow?",
        "The test rows took part in building the features, so the score is optimistic, and there is no way to give a "
        "future row coordinates without rerunning t-SNE on everything (which moves all points). For model features use "
        "a method with a real `transform`, such as PCA.",
        topic="tsne-umap", level=4),
    mcq("t-SNE with perplexity 2 is run on 500 points drawn from ONE Gaussian blob, and the map shows many small, "
        "tight clumps. What is the correct reading?",
        ["Artefact: tiny perplexity makes t-SNE split noise into clumps",
         "Discovery: the blob holds real sub-groups that PCA cannot see",
         "Bug: one Gaussian must always be drawn as one perfect circle",
         "Overfit: the clumps are real but need more rows to be stable"], 0,
        "With perplexity 2, each point cares about only a couple of neighbours.",
        "At very low perplexity each point clings to its one or two nearest neighbours, and chance closeness in random "
        "data is drawn as clumps. t-SNE can show clusters that are not there, so confirm any cluster in the original "
        "features and at larger perplexities.",
        topic="tsne-umap", level=4),
    # ------------------------------------------------------------------ selection
    mcq("Feature selection and feature extraction both end with fewer features. What is the difference?",
        ["Selection keeps some original columns; extraction builds new ones",
         "Selection builds new columns; extraction keeps some original ones",
         "Selection needs labels; extraction can never make use of labels",
         "Selection removes rows; extraction removes columns from the table"], 0,
        "To select is to choose from what is already there.",
        "Selection chooses a subset of the existing columns and throws the rest away. Extraction (PCA, LDA) computes "
        "new columns, each a combination of the old ones. Both can be done with or without labels.",
        analogy="Selection is picking 5 of your 20 photos for an album. Extraction is making one collage out of "
                "all 20.",
        diagram="""
selection :  [a  b  c  d  e]  ->  [a  c]         kept as is
extraction:  [a  b  c  d  e]  ->  [z1  z2]       new mixes,
                                  z1 = 0.5a + 0.3b + ...
""",
        topic="selection", level=1),
    out("""
import numpy as np
from sklearn.feature_selection import VarianceThreshold
X = np.array([[1, 7, 0], [2, 7, 1], [3, 7, 0], [4, 7, 1]])
print(VarianceThreshold().fit_transform(X).shape)
""",
        ["(4, 2)", "(4, 3)", "(3, 2)", "(4, 1)"], 0,
        "One column has the same value in every row.",
        "The middle column is 7 in every row, so its variance is 0 and it cannot help tell rows apart. The selector "
        "drops it and keeps the other two columns unchanged: 4 rows, 2 columns.",
        question="`VarianceThreshold()` drops every column whose variance is zero. What does this print?",
        topic="selection", level=1),
    tf("After feature selection a kept column such as `age` still means age, while after PCA each new column is a "
       "blend of all the original columns.", True,
       "One method chooses columns; the other mixes them.",
       "Selection leaves the surviving columns exactly as they were, so they keep their names and units. A principal "
       "component is a weighted sum of every original column, which is harder to explain to a person.",
       topic="selection", level=1),
    fill("Ranking features by a statistic such as their correlation with the target, before any model is trained, "
         "is called a _____ method of feature selection.",
         "filter",
         "The three families are filter, wrapper and embedded.",
         "A filter method scores each feature with a cheap statistic and keeps the top ones, without training the "
         "final model. It is fast, but it judges each feature alone.",
         topic="selection", level=2),
    mcq("Recursive feature elimination trains a model, drops the weakest feature, and repeats until few are left. "
        "Which family does it belong to, and what is the cost?",
        ["Wrapper: it must train the model many times",
         "Filter: it never needs to train any model",
         "Embedded: selection happens inside one single fit",
         "Extraction: it replaces features with components"], 0,
        "Count how many times a model gets fitted before the method is done.",
        "A wrapper method judges feature subsets by training and scoring a model on them. It sees how features work "
        "together, but pays for it with many training runs, which gets slow with many features.",
        topic="selection", level=2),
    out("""
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
X = np.array([[1.0, 5], [2, 1], [1, 4], [9, 5], [8, 1], [9, 4]])
y = np.array([0, 0, 0, 1, 1, 1])
sel = SelectKBest(f_classif, k=1).fit(X, y)
print(sel.get_support().tolist(), sel.transform(X).shape)
""",
        ["[True, False] (6, 1)", "[False, True] (6, 1)", "[True, True] (6, 2)", "[True, False] (1, 2)"], 0,
        "Compare each column with y: which column is small for class 0 and large for class 1?",
        "Column 0 is 1 or 2 for class 0 and 8 or 9 for class 1, so it separates the classes. Column 1 has the same "
        "values (5, 1, 4) in both classes, so it scores nothing. The filter keeps column 0: a mask [True, False] and "
        "6 rows of 1 column.",
        question="`SelectKBest(f_classif, k=1)` scores each column by how well it separates the classes and keeps "
                 "the best one. The code prints which columns are kept and the new shape. What does it print?",
        topic="selection", level=2),
    mcq("A lender must tell each applicant which facts led to a rejection. Why is feature selection a better fit "
        "here than PCA?",
        ["Kept columns are real facts, like income, that can be named",
         "PCA components cannot be used by a logistic regression model",
         "Selection always gives higher accuracy than any extraction",
         "PCA needs the labels, which the lender is not allowed to use"], 0,
        "Imagine the rejection letter. What would it say with PCA features?",
        "With selected columns the reason can be stated in the applicant's own terms: \"income below X\". A component "
        "is a mix such as 0.4 x income - 0.3 x age + ..., which is hard to explain or to act on. When explanations "
        "matter, keep original columns.",
        analogy="A doctor who says \"your blood sugar is high\" is easier to act on than one who says \"your "
                "component 3 is high\".",
        topic="selection", level=2),
    fill("A model that pushes the weights of useless features to exactly zero while it trains (an L1 penalty does "
         "this) is doing _____ feature selection.",
         "embedded",
         "The selection is built into the training itself, not done before it or around it.",
         "In an embedded method the choice of features happens inside the model's own training, in a single fit. "
         "Filters choose before training; wrappers choose by training again and again.",
         topic="selection", level=2),
    out("""
import numpy as np
a = np.array([0, 0, 1, 1])
b = np.array([0, 1, 0, 1])
y = a ^ b                              # 1 when a and b differ
print(round(abs(float(np.corrcoef(a, y)[0, 1])), 2),
      round(abs(float(np.corrcoef(b, y)[0, 1])), 2))
""",
        ["0.0 0.0", "0.5 0.5", "1.0 1.0", "0.71 0.71"], 0,
        "y is [0, 1, 1, 0]. When a is 0, how often is y 1? And when a is 1?",
        "y is 1 half the time whether a is 0 or 1, and the same for b, so each feature alone has zero correlation "
        "with y. Yet a and b together determine y exactly. A filter that scores one feature at a time would drop both.",
        question="The target y is 1 exactly when the two features a and b differ. The code prints the correlation of "
                 "each feature with y. What does it print?",
        diagram="""
 a  b | y
 0  0 | 0
 0  1 | 1
 1  0 | 1
 1  1 | 0
""",
        topic="selection", level=3),
    mcq("A model uses 5 PCA components built from 80 sensor readings. Management asks which sensors can be removed "
        "from the machines to save cost. What is the honest answer?",
        ["None yet: every component is a mix of all 80 readings",
         "All but 5: five sensors are enough for five components",
         "The 75 with the smallest variance, which PCA discarded",
         "Any 75: the components can be rebuilt from five readings"], 0,
        "What do you need in hand to compute component 1 for a new machine?",
        "Each component is a weighted sum of all 80 readings, so all 80 must still be measured to compute the 5 "
        "numbers. PCA reduces what the model sees, not what you have to collect. To drop sensors, use feature selection.",
        analogy="Like five fruit-juice blends made from 80 fruits: you cannot stop buying 75 of the fruits and still pour the same five blends.",
        topic="selection", level=3),
    out("""
import numpy as np
from sklearn.feature_selection import SelectKBest
from sklearn.linear_model import LogisticRegression as LR
from sklearn.model_selection import cross_val_score as cv
from sklearn.pipeline import make_pipeline
rng = np.random.default_rng(0)
X = rng.normal(size=(100, 20000))   # pure noise
y = np.array([0, 1] * 50)           # labels unrelated to X
Xtop = SelectKBest(k=20).fit_transform(X, y)   # picked using ALL rows
leaky = cv(LR(), Xtop, y, cv=5).mean()
honest = cv(make_pipeline(SelectKBest(k=20), LR()), X, y, cv=5).mean()
print(bool(leaky > 0.75), bool(honest > 0.75))
""",
        ["True False", "False True", "False False", "True True"], 0,
        "The features are noise, so an honest score is near 0.5. Which of the two selections saw the validation rows?",
        "Among 20,000 noise columns some match the labels by luck. Picking them on all rows and then cross-validating "
        "gives about 0.9, a score for nothing. With selection inside the pipeline, each fold selects on its own "
        "training part, the lucky columns stop working on the held-out part, and the score stays near chance (0.5).",
        question="X is pure noise and the two classes are balanced, so an honest accuracy is about 0.5. The code "
                 "selects the 20 \"best\" features in two ways and prints whether each cross-validated accuracy "
                 "is above 0.75. What does it print?",
        topic="selection", level=4),
    mcq("Two features are 0.98 correlated. A selection method keeps `f1` and drops `f2`; on a resample of the data "
        "it keeps `f2` and drops `f1`. A stakeholder reads the first result as \"f2 does not matter\". What is the "
        "right correction?",
        ["The pair is interchangeable; the choice between them is unstable",
         "The first run is right; resampling only adds noise to the ranking",
         "Both runs are wrong; correlated features must both be dropped",
         "The method is broken; selection must return the same set each time"], 0,
        "If two columns say nearly the same thing, how much does it matter which one you keep?",
        "Either feature can stand in for the other, so which one survives is decided by small sample differences. "
        "\"Dropped\" means \"not needed once the other is present\", not \"unrelated to the target\". Report the group.",
        topic="selection", level=4),
    # ------------------------------------------------------------------ other-methods
    mcq("PCA can only draw straight axes through the data. What does that mean for points that lie on a ring, as "
        "in the picture?",
        ["No straight axis captures the ring, so PCA cannot flatten it",
         "PCA bends its first axis round the ring and unrolls it flat",
         "PCA finds the ring's centre and returns the radius as PC1",
         "PCA fails with an error, as the covariance is undefined"], 0,
        "Try to lay one straight ruler so that every point's position along it tells the points apart.",
        "PCA is linear: each component is a straight direction. A ring needs a curved coordinate (the angle round the "
        "ring), which no straight axis gives. Curved structure needs a non-linear method such as kernel PCA, t-SNE, "
        "UMAP or an autoencoder.",
        lang="text", code="""
        *  *  *
     *           *
    *      +      *      points on a ring
     *           *
        *  *  *
""",
        topic="other-methods", level=1),
    mcq("An autoencoder is a neural network trained to output its own input after passing it through a narrow "
        "middle layer. Where is the reduced representation?",
        ["In the values of the narrow middle layer",
         "In the weights of the final output layer",
         "In the error between input and output",
         "In the labels predicted for each row"], 0,
        "Which part of the network is forced to be small?",
        "To rebuild 100 inputs through a middle layer of 5 units, the network must pack what matters into those 5 "
        "numbers. They are the low-dimensional code for the row. No labels are involved: the input is its own target.",
        diagram="""
 input (100)  ->  [ 5 units ]  ->  output (100)
   encoder         the code         decoder
                (reduced form)   should match input
""",
        topic="other-methods", level=1),
    out("""
import numpy as np
from sklearn.decomposition import PCA
X = np.array([[1.0, 0], [0, 1], [-1, 0], [0, -1]])   # on a circle
print(PCA().fit(X).explained_variance_ratio_.round(2).tolist())
""",
        ["[0.5, 0.5]", "[1.0, 0.0]", "[0.75, 0.25]", "[0.0, 0.0]"], 0,
        "Is the circle more spread out in one direction than in another?",
        "The points are spread equally in every direction, so each component gets half the variance and neither can "
        "be dropped. PCA sees no structure here, although the points follow a simple rule: they lie on a circle.",
        question="Four points lie on a circle. What explained variance ratios does PCA report?",
        topic="other-methods", level=2),
    out("""
import numpy as np
X = np.array([[0.0, 0, 3], [0, 0, 0], [3, 0, 0]])
Xc = X - X.mean(axis=0)
print(int((X == 0).sum()), int((Xc == 0).sum()))
""",
        ["7 3", "7 7", "7 0", "3 7"], 0,
        "A column of all zeros stays zero after centring. What about a column like 0, 0, 3?",
        "X has 7 zeros. Centring subtracts the mean 1 from the first and last columns, giving values like -1 and 2, so "
        "only the 3 zeros of the all-zero column survive. On a large word-count table this fills memory, which is why "
        "truncated SVD (no centring) is used for sparse text.",
        question="Word-count tables are mostly zeros and are stored sparsely: only the non-zero cells are kept. "
                 "The code prints the number of zero cells before and after the columns are centred, as PCA requires. "
                 "What does it print?",
        topic="other-methods", level=2),
    out("""
import numpy as np
from sklearn.decomposition import PCA
t = np.linspace(0, 2 * np.pi, 40, endpoint=False)
ring = np.c_[np.cos(t), np.sin(t)]
X = np.r_[ring, 5 * ring]            # radius 1 inside radius 5
X3 = np.c_[X, (X ** 2).sum(axis=1)]  # extra column: x^2 + y^2
def split(Z):                        # does component 1 split the rings?
    a, b = Z[:40, 0], Z[40:, 0]
    return bool(a.max() < b.min() or b.max() < a.min())
print(split(PCA(1).fit_transform(X)), split(PCA(1).fit_transform(X3)))
""",
        ["False True", "True True", "False False", "True False"], 0,
        "Project both rings on any straight line: the big ring's shadow covers the small ring's. What values does "
        "the extra column take on each ring?",
        "On any straight axis the small ring lands in the middle of the big one, so PCA on x and y cannot split them. "
        "The extra column is 1 on the small ring and 25 on the big one; it has by far the most variance, so it becomes "
        "the first component and splits the rings. Kernel PCA does this implicitly: its kernel acts like added curved "
        "features, and settings such as an RBF kernel's `gamma` decide whether a helpful one comes out on top.",
        question="The data is a small ring inside a big ring. `split` says whether the first component puts all of "
                 "one ring on one side and all of the other ring on the other side. PCA is run on the two columns, "
                 "then again with a third, curved column added. What does this print?",
        diagram="""
       B   B   B
    B     A A     B
    B    A   A    B      A = small ring
    B     A A     B      B = big ring
       B   B   B
""",
        topic="other-methods", level=3),
    mcq("Kernel PCA worked well on 2,000 rows. On 2 million rows it runs out of memory, while ordinary PCA on the "
        "same 50 features is fine. Why?",
        ["It builds a rows x rows kernel matrix, here 2 million squared",
         "It builds a features x features matrix that grows with the rows",
         "It stores every pair of features raised to a higher power",
         "It keeps one copy of the data for each of its components"], 0,
        "Ordinary PCA's main matrix has one row and one column per feature. What plays that part in kernel PCA?",
        "Kernel PCA decomposes the matrix of similarities between all pairs of rows: 2 million x 2 million entries. "
        "Ordinary PCA needs only a 50 x 50 covariance (or an SVD of the data). Kernel PCA suits small data; for large "
        "data people subsample or use approximations.",
        analogy="Like a round-robin tournament where every team plays every other team: twice the teams means four times the matches.",
        topic="other-methods", level=3),
    tf("Kernel PCA with a linear kernel gives the same projections as ordinary PCA (apart from the sign of each "
       "component).", True,
       "A linear kernel is just the dot product of two rows.",
       "The linear kernel compares rows by their plain dot product, which is the information ordinary PCA uses, so "
       "the projections agree. Kernel PCA becomes non-linear only when the kernel is, as with RBF or polynomial kernels.",
       topic="other-methods", level=3),
    mcq("An autoencoder has one hidden layer of 10 units, no activation functions and a squared-error loss, and is "
        "trained until the loss stops falling. Compared with PCA with 10 components, what does it learn?",
        ["The same 10-D subspace, but not ordered, orthogonal components",
         "A strictly better subspace, since gradient descent is more flexible",
         "A non-linear manifold, since any neural network is non-linear",
         "Nothing useful, since without activations the loss cannot fall"], 0,
        "Without activations the network is two matrix multiplications. What is the best linear rebuild of the data?",
        "A linear autoencoder minimises the same reconstruction error as PCA, so at its best it spans the same "
        "subspace. Its 10 units can be any mix of the top 10 components, with no ordering by variance. The extra power "
        "of autoencoders comes only from non-linear layers.",
        topic="other-methods", level=4),
    mcq("With 3,000 rows of 40 tabular features, a colleague wants a deep autoencoder instead of PCA to compress "
        "the data. What is the best argument for trying PCA first?",
        ["PCA is exact, fast and seed-free; 3,000 rows rarely train a deep net well",
         "Autoencoders cannot be applied to tabular data, only to images and audio",
         "PCA captures curved structure that an autoencoder is unable to model",
         "An autoencoder needs class labels, and compression has none to offer"], 0,
        "Compare what each method needs: data, tuning, and repeatability.",
        "PCA has a closed-form answer, no architecture or learning rate to tune, and gives ordered components with an "
        "explained variance. An autoencoder can model curves, but needs much more data and tuning. Use PCA as the "
        "baseline and move on only if it is clearly not enough.",
        topic="other-methods", level=4),
]
