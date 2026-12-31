from textwrap import dedent

from helpers import mcq, tf, out, fill, lesson


def C(s):
    return dedent(s).strip("\n")


def ask(question, code, options, correct, hint, explanation, **kw):
    """An mcq about a code snippet (the snippet is shown and must run)."""
    return mcq(question, options, correct, hint, explanation, code=code, **kw)


SUBJECT = "np-operations"

TOPICS = [
    ("ufuncs", "Element-wise arithmetic and ufuncs"),
    ("broadcasting", "Broadcasting rules"),
    ("aggregation", "Aggregation and the axis argument"),
    ("compare-where", "Comparisons, np.where and np.clip"),
    ("sorting", "Sorting, argsort and unique"),
    ("linalg", "Linear algebra: dot, @, solve, norm"),
    ("vectorisation", "Vectorisation vs Python loops"),
    ("inplace", "In-place operations and out="),
    ("precision", "Integer overflow and float precision"),
    ("random", "Random numbers with seeds"),
    ("ml-idioms", "ML idioms: scaling, one-hot, softmax, distances"),
    ("stability", "Numerical stability"),
    ("ml-numpy", "ML from scratch in NumPy: linear models, k-NN, mini-batches"),
]

LESSONS = {
    "ufuncs": lesson(
        "NumPy does maths on a whole array in one expression, with no loop. Almost every ML formula is "
        "built from these element-wise operations.",
        ["Arithmetic between an array and a number applies to every element: `a + 10` adds 10 to each one.",
         "Between two arrays of the same shape, `+`, `-`, `*` and `/` pair up elements in the same position, "
         "so `a * a` squares each element. It is not a matrix product.",
         "A ufunc (universal function) such as `np.sqrt`, `np.exp` or `np.abs` works on each element in fast "
         "compiled code. Maths ufuncs like `np.sqrt` return floats even for integer input.",
         "`/` is true division and always gives floats; `//` is floor division, which rounds down, so "
         "`-5 // 2` is `-3`.",
         "`np.maximum(a, b)` compares two arrays pair by pair, while `np.max(a)` reduces one array to its "
         "largest value."],
        example="""
import numpy as np
a = np.array([1, 4, 9])
print(a + 10)            # [11 14 19]
print(a * a)             # [ 1 16 81]
print(np.sqrt(a))        # [1. 2. 3.]
print(a / 2)             # [0.5 2.  4.5]
print(a // 2)            # [0 2 4]
print(np.maximum(a, 5))  # [5 5 9]
""",
        trap="`a ^ 2` is not a square. `^` is bitwise XOR, so it runs without an error and returns the wrong "
             "numbers (`5 ^ 2` is 7). Use `a ** 2` for powers."),
    "broadcasting": lesson(
        "Broadcasting lets arrays of different shapes work together, such as subtracting one row of column "
        "means from a whole table. Knowing the rule lets you predict the result shape, or the error, before "
        "you run the code.",
        ["A number combined with an array is treated as if it were repeated for every element. This is the "
         "simplest broadcast.",
         "For two arrays, write the shapes one under the other, aligned on the right. Each pair of sizes "
         "must be equal, or one of them must be 1.",
         "A missing axis on the left counts as 1, and a size-1 axis is stretched to match the other, so "
         "`(4, 3)` with `(3,)` gives `(4, 3)`.",
         "A `(2, 1)` column with a `(3,)` row gives a `(2, 3)` table of every combination. `a[:, None]` "
         "turns a 1D array into such a column.",
         "Only the per-axis rule matters, not the total number of elements. The stretched inputs are never "
         "copied, but the full result is allocated."],
        example="""
import numpy as np
X = np.ones((2, 3))
row = np.array([10, 20, 30])       # shape (3,)
print((X + row).shape)             # (2, 3)
col = np.array([[0], [10]])        # shape (2, 1)
print(col + np.array([1, 2, 3]))
# [[ 1  2  3]
#  [11 12 13]]
print(np.broadcast_shapes((4, 1), (3,)))   # (4, 3)
""",
        trap="`(2, 3)` with `(2,)` raises ValueError: from the right, 3 is compared with 2. To use one "
             "value per row, make it a `(2, 1)` column with `keepdims=True` or `v[:, None]`."),
    "aggregation": lesson(
        "Aggregations squash many numbers into a few: a total, an average, the best score. The `axis` "
        "argument decides whether you get one answer for the whole array, one per column or one per row.",
        ["`sum`, `mean`, `min` and `max` with no axis use every element and return one value. `mean` always "
         "gives a float, even for integers.",
         "`axis` names the axis that disappears: on a `(rows, cols)` array, `axis=0` collapses the rows and "
         "leaves one value per column, and `axis=1` leaves one value per row.",
         "`argmax` and `argmin` return the position of the largest or smallest value, not the value itself.",
         "With no axis, `argmax` gives a position in the flattened array (rows laid end to end), not a "
         "(row, column) pair.",
         "`keepdims=True` keeps the collapsed axis with size 1, so a `(2, 3)` array summed over `axis=1` "
         "gives `(2, 1)` and can divide the original row by row."],
        example="""
import numpy as np
m = np.array([[70, 80, 90],     # marks: 2 students,
              [50, 60, 100]])   # 3 subjects
print(m.mean(axis=1))           # [80. 70.]  per student
print(m.max(axis=0))            # [ 70  80 100]  per subject
print(m.argmax())               # 5  (flattened position)
print(m.argmax(axis=1))         # [2 2]
print(m.sum(axis=1, keepdims=True).shape)   # (2, 1)
""",
        trap="Reading `axis=0` as \"per row\". `axis=0` runs down the rows and removes them, so you get one "
             "result per column. Ask which axis should disappear, then name that one."),
    "compare-where": lesson(
        "Comparisons turn an array into a mask of True and False values. With `np.where` and `np.clip` you "
        "can then pick, replace or limit values without writing a loop.",
        ["A comparison such as `a > 2` or `a == b` works element by element and returns a boolean array of "
         "the same shape, not a single True or False.",
         "Reduce a mask to one answer with `.any()` (at least one True) or `.all()` (every one True). "
         "`.sum()` counts the True values.",
         "`np.where(cond, x, y)` takes `x` where the condition is True and `y` elsewhere. With only a "
         "condition, it returns a tuple of index arrays that say where the condition is True.",
         "`np.clip(a, lo, hi)` raises values below `lo` to `lo` and lowers values above `hi` to `hi`. Pass "
         "`None` for a side that needs no limit.",
         "`np.array_equal(a, b)` gives one bool and needs the shapes to match too, while `(a == b).all()` "
         "broadcasts first."],
        example="""
import numpy as np
a = np.array([-5, 2, 8, -1])
print(a > 0)                  # [False  True  True False]
print((a > 0).any(), (a > 0).all())   # True False
print(np.where(a > 0, a, 0))  # [0 2 8 0]
print(np.where(a > 0)[0])     # [1 2]
print(np.clip(a, 0, 5))       # [0 2 5 0]
""",
        trap="`if a > 0:` raises ValueError when `a` has more than one element, because a mask has no "
             "single truth value. Say which you mean: `(a > 0).any()` or `(a > 0).all()`."),
    "sorting": lesson(
        "Sorting tells you the smallest and largest values, and `argsort` tells you in what order to visit "
        "the rows. Rankings, top scores and class counts are all built on these.",
        ["`np.sort(a)` returns a new array in ascending order and leaves `a` unchanged. `a.sort()` sorts `a` "
         "itself and returns `None`.",
         "There is no descending option: reverse the sorted result with `[::-1]`.",
         "`np.argsort(a)` returns the positions that would sort the array, so its first entry is the "
         "position of the smallest value and `a[np.argsort(a)]` is sorted.",
         "To order a table by one column and keep each row together, index the rows with that column's "
         "argsort: `X[X[:, 1].argsort()]`.",
         "`np.unique(a)` returns the distinct values in sorted order, and `return_counts=True` also gives "
         "how many times each one appears."],
        example="""
import numpy as np
runs = np.array([45, 102, 7, 63])
print(np.sort(runs))          # [  7  45  63 102]
print(np.sort(runs)[::-1])    # [102  63  45   7]
order = np.argsort(runs)
print(order)                  # [2 0 3 1]
print(runs[order])            # [  7  45  63 102]
vals, counts = np.unique([4, 6, 4, 4], return_counts=True)
print(vals, counts)           # [4 6] [3 1]
""",
        trap="`a = a.sort()` leaves `a` as `None`, because the method sorts in place and returns nothing. "
             "Call `a.sort()` on its own line, or write `a = np.sort(a)`."),
    "linalg": lesson(
        "A linear layer, a prediction and a similarity score are all matrix products. Knowing `@` and its "
        "shape rule lets you read model code and fix shape errors quickly.",
        ["`A * B` multiplies matching positions. `A @ B` is matrix multiplication, where each output is a "
         "row of `A` dotted with a column of `B`.",
         "The dot product of two 1D arrays multiplies the pairs and adds them up into one number: `a @ b` "
         "or `np.dot(a, b)`.",
         "Shape rule: `(m, k) @ (k, n)` gives `(m, n)`. The inner sizes must match, otherwise NumPy raises "
         "ValueError.",
         "`@` is the operator form of `np.matmul`, and `.T` swaps the rows and columns of a matrix, which "
         "is often what fixes an inner-size mismatch.",
         "`np.linalg.norm(v)` is the length of a vector, the square root of `v @ v`. `np.linalg.solve(A, b)` "
         "finds `x` in `A @ x = b` without computing an inverse."],
        example="""
import numpy as np
A = np.array([[1, 2], [3, 4]])
B = np.array([[0, 1], [1, 0]])
print(A * B)     # [[0 2]
                 #  [3 0]]
print(A @ B)     # [[2 1]
                 #  [4 3]]
v = np.array([3.0, 4.0])
print(v @ v, np.linalg.norm(v))        # 25.0 5.0
print((np.ones((2, 3)) @ np.ones((3, 4))).shape)  # (2, 4)
""",
        trap="Writing `A * B` where `A @ B` was meant. When the shapes match or broadcast, `*` returns "
             "element-wise numbers with no error and the model is quietly wrong. Check the result shape."),
    "vectorisation": lesson(
        "Vectorising means writing the maths on whole arrays so that NumPy runs the loop in compiled code. "
        "It is the main reason NumPy code is both short and fast.",
        ["A loop that computes `c[i]` from `a[i]` and `b[i]` at the same index becomes one element-wise "
         "expression on the arrays.",
         "A loop that adds up products, `s += w[i] * x[i]`, is a dot product: `np.dot(w, x)` or `w @ x`.",
         "A Python `for` loop over an array is slow because every step runs interpreter code and builds a "
         "new NumPy scalar object. It is often slower than looping over a plain list.",
         "Reductions take an axis, so `X.mean(axis=1)` replaces a loop over the rows.",
         "`np.vectorize(f)` only hides the loop: it still calls the Python function once per element, so "
         "it gives no real speed-up."],
        example="""
import numpy as np
price = np.array([100.0, 250.0, 40.0])   # rupees
qty = np.array([2.0, 1.0, 5.0])
total = 0.0
for i in range(len(price)):      # one step at a time
    total += price[i] * qty[i]
print(total)                     # 650.0
print(price @ qty)               # 650.0  one compiled loop
print(price * qty)               # [200. 250. 200.]
""",
        trap="Replacing an element-wise loop with `a @ b`. The loop `c[i] = a[i] * b[i]` keeps one result "
             "per element, which is `a * b`. `@` adds everything into a single number."),
    "inplace": lesson(
        "`a += 1` and `a = a + 1` look the same but treat memory differently. The difference decides whether "
        "other variables, and the code that called your function, see the change.",
        ["`a += b` writes the result into the existing array, so every other name or view of that array "
         "sees the new values.",
         "`a = a + b` builds a new array and rebinds the name `a`. Other names still point to the old, "
         "unchanged array.",
         "An in-place operation cannot change the dtype: adding a float to an int array in place raises a "
         "casting error (`UFuncTypeError`, a kind of `TypeError`).",
         "It cannot change the shape either: if broadcasting would make the result bigger than `a`, "
         "`a += b` raises ValueError.",
         "`out=` tells a ufunc where to write, as in `np.add(a, b, out=a)`. No new array is allocated and "
         "the call returns that same array."],
        example="""
import numpy as np
a = np.array([10, 20, 30])
b = a                 # second name, same array
a += 5
print(b)              # [15 25 35]
a = a + 5             # new array; b keeps the old one
print(a, b)           # [20 30 40] [15 25 35]
x = np.array([1.0, 2.0])
r = np.multiply(x, 3, out=x)
print(r is x, x)      # True [3. 6.]
""",
        trap="A function that does `v -= v.mean()` also changes the caller's array, because the argument "
             "is the same array, not a copy. Write `v = v - v.mean()`, or copy first, when the caller "
             "should keep the original."),
    "precision": lesson(
        "Computers store numbers in a fixed number of bits, so integers can overflow and decimals get "
        "rounded. Knowing this saves you from checks that fail for no visible reason and from totals that "
        "are silently wrong.",
        ["Most decimals, such as 0.1, have no exact binary form, so `0.1 + 0.2` is `0.30000000000000004` "
         "and comparing it with `0.3` using `==` gives False.",
         "Compare floats with a tolerance: `np.isclose(a, b)` works element by element, and "
         "`np.allclose(a, b)` gives one True only if every pair is close.",
         "An integer dtype has a fixed range, for example int8 holds -128 to 127. Array arithmetic that "
         "goes past the end wraps around silently, with no error or warning.",
         "`np.isclose` accepts a difference up to `atol + rtol * abs(b)`, with defaults `atol=1e-8` and "
         "`rtol=1e-5`, so very tiny numbers all look close unless you set `atol=0`.",
         "float32 keeps about 7 significant digits and stores whole numbers exactly only up to 2**24 "
         "(16,777,216). float64 keeps about 16 digits."],
        example="""
import numpy as np
print(0.1 + 0.2)                     # 0.30000000000000004
print(0.1 + 0.2 == 0.3)              # False
print(np.isclose(0.1 + 0.2, 0.3))    # True
a = np.array([120], dtype=np.int8)
print(a + 10)                        # [-126]
print(np.float32(16777217))          # 16777216.0
""",
        trap="Filtering with `x == 0.3` on computed floats, such as a grid from `np.arange(0, 1, 0.1)`, can "
             "match nothing, with no error. Use `np.isclose(x, 0.3)` instead."),
    "random": lesson(
        "Splits, shuffles and starting weights all use random numbers. A seed makes them repeat exactly, so "
        "you and others can reproduce a result.",
        ["`rng = np.random.default_rng(42)` creates a generator. The seed fixes the whole sequence of "
         "numbers, so every run of the script draws the same values.",
         "Each call moves along the sequence, so two calls in a row give different numbers. What repeats "
         "from run to run is the sequence.",
         "`rng.integers(low, high)` leaves out `high`, like `range`. `rng.random(n)` gives floats from 0 up "
         "to but not including 1. `rng.normal(loc, scale)` has mean `loc` and standard deviation `scale`.",
         "`rng.shuffle(a)` reorders `a` in place and returns `None`. `rng.permutation(n)` returns a new "
         "shuffled array. `rng.choice(a, size, replace=False)` never picks the same item twice.",
         "To shuffle features and labels together, draw one permutation of the row numbers and index both "
         "arrays with it."],
        example="""
import numpy as np
rng = np.random.default_rng(42)
print(rng.integers(1, 7, size=5))    # [1 5 4 3 3]  dice
again = np.random.default_rng(42)
print(again.integers(1, 7, size=5))  # [1 5 4 3 3]  same
X = np.array([[0, 0], [1, 1], [2, 2], [3, 3]])
y = np.array([0, 10, 20, 30])
idx = rng.permutation(len(X))        # one order for both
print(idx)                           # [3 0 1 2]
print(X[idx][:, 0], y[idx])   # [3 0 1 2] [30  0 10 20]
""",
        trap="Calling `default_rng(0)` again inside a loop or a per-batch function restarts the same "
             "sequence, so every batch gets identical \"random\" numbers. Create the generator once and "
             "pass it around."),
    "ml-idioms": lesson(
        "A handful of one-line NumPy patterns appear in almost every ML script: accuracy, feature scaling, "
        "one-hot labels. Learn to read each one and you can follow most data-preparation code.",
        ["Accuracy is `(y_true == y_pred).mean()`: the comparison gives a mask, and the mean of a mask is "
         "the fraction of True values.",
         "`scores.argmax(axis=1)` gives the predicted class for each row, which is the column holding the "
         "largest score.",
         "Min-max scaling, `(x - x.min()) / (x.max() - x.min())`, maps the smallest value to 0 and the "
         "largest to 1.",
         "Standardising, `(X - X.mean(axis=0)) / X.std(axis=0)`, gives every column mean 0 and standard "
         "deviation 1. `axis=0` matters, because each feature needs its own statistics.",
         "`np.eye(k)[y]` one-hot encodes integer labels by picking row `y[i]` of the identity matrix. "
         "Dividing by `np.linalg.norm(X, axis=1, keepdims=True)` gives every row length 1."],
        example="""
import numpy as np
scores = np.array([[0.1, 0.7, 0.2],
                   [0.8, 0.1, 0.1],
                   [0.3, 0.3, 0.4]])
pred = scores.argmax(axis=1)
print(pred)                      # [1 0 2]
y = np.array([1, 0, 0])
print((pred == y).mean())        # 0.6666666666666666
print(np.eye(3, dtype=int)[y])
# [[0 1 0]
#  [1 0 0]
#  [1 0 0]]
""",
        trap="`(X - X.mean()) / X.std()` with no axis uses one mean and one std for the whole table, so a "
             "large-scale column such as price swamps a small one such as rating. Pass `axis=0`, and take "
             "the statistics from the training data only."),
    "stability": lesson(
        "A formula that is correct on paper can still return `inf` or `nan` on a computer, because floats "
        "have a largest value and limited digits. A few standard rewrites keep softmax and log-losses safe.",
        ["`np.exp` overflows to `inf` for inputs above about 709 in float64, and `inf / inf` is `nan`, so a "
         "plain softmax breaks on large scores (logits).",
         "Subtracting the largest score first is exact, not an approximation: softmax of `x - c` equals "
         "softmax of `x` for any constant `c`, because the factor `exp(-c)` cancels top and bottom.",
         "After the shift every exponent is 0 or negative, so the largest term is `exp(0) = 1` and nothing "
         "can overflow.",
         "The log of a sum of exponentials (logsumexp) is computed as `m + np.log(np.exp(x - m).sum())` "
         "with `m = x.max()`.",
         "`np.log(0)` is `-inf`, which turns a loss into `inf` or `nan`. Get log-probabilities directly as "
         "`x - logsumexp(x)` instead of taking the log of probabilities."],
        example="""
import numpy as np
x = np.array([1000.0, 1001.0])       # two large logits
with np.errstate(over="ignore", invalid="ignore"):
    print(np.exp(x) / np.exp(x).sum())   # [nan nan]
m = x.max()
e = np.exp(x - m)
print((e / e.sum()).round(3))        # [0.269 0.731]
lse = m + np.log(e.sum())            # logsumexp
print(round(float(lse), 3))          # 1001.313
print((x - lse).round(3))            # [-1.313 -0.313]
""",
        trap="A naive softmax works on small scores, then returns `nan` once training pushes a logit past "
             "about 709. NumPy only warns, so it is easy to miss. Always subtract the max first, or work "
             "in log space."),
    "ml-numpy": lesson(
        "With dot products, broadcasting and reductions you can write a linear model from scratch: predict, "
        "measure the error and improve the weights. Seeing it in plain NumPy shows what ML libraries do "
        "underneath.",
        ["A linear model's prediction for one input is the dot product `w @ x`: multiply each feature by "
         "its weight and add the results.",
         "For a batch `X` of shape `(n, d)` and weights `w` of shape `(d,)`, `X @ w + b` has shape `(n,)`: "
         "one prediction per row, with the bias `b` broadcast to all of them.",
         "Mean squared error is `((pred - y) ** 2).mean()`: subtract, square, average.",
         "Adding a column of ones to `X` folds the bias into the weights, because the extra weight "
         "multiplies 1 in every sample.",
         "One gradient-descent step for MSE is `w = w - lr * grad` with "
         "`grad = (2 / n) * X.T @ (X @ w - y)`, and `grad` must have the same shape as `w`."],
        example="""
import numpy as np
X = np.array([[2.0, 1.0],      # 3 samples, 2 features
              [0.0, 3.0],
              [1.0, 1.0]])
w = np.array([1.5, -0.5])
b = 1.0
pred = X @ w + b
print(pred)                        # [ 3.5 -0.5  2. ]
y = np.array([3.0, 0.0, 2.0])
print(((pred - y) ** 2).mean())    # 0.16666666666666666
""",
        trap="Mixing a `(n,)` label array with `(n, 1)` predictions. `pred - y` then broadcasts to an "
             "`(n, n)` table with no error, and the loss and gradient are wrong. Check that both shapes "
             "match before you subtract."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ ufuncs
    out(C("""
        import numpy as np
        a = np.array([1, 2, 3])
        print(a + 10)
        """),
        ["[11 12 13]", "[1 2 3 10]", "[11, 12, 13]", "16"], 0,
        "The 10 is used for every element.",
        "Arithmetic between an array and a number applies to every element: 1+10, 2+10, 3+10.",
        topic="ufuncs", level=1),
    out(C("""
        import numpy as np
        a = np.array([1, 2, 3])
        print(a * a)
        """),
        ["[1 4 9]", "14", "[1 2 3 1 2 3]", "[[1 2 3]\n [2 4 6]\n [3 6 9]]"], 0,
        "* pairs up elements in the same position.",
        "* is element-wise: 1*1, 2*2, 3*3. It is NOT the dot product (that would be 14, via @).",
        topic="ufuncs", level=1),
    mcq("What is a NumPy 'ufunc' (universal function), such as `np.sqrt` or `np.exp`?",
        ["A function that works on each element, looping in compiled code",
         "A function that works on single numbers, one call per element",
         "A function that works on any Python object, strings included",
         "A function that works on whole arrays, returning a Python list"], 0,
        "Universal = works on any shape.",
        "A ufunc takes arrays of any shape and works on each element, running the loop in C. "
        "np.sqrt(np.array([4, 9])) gives [2. 3.] in one call.",
        topic="ufuncs", level=1),
    out(C("""
        import numpy as np
        print(np.sqrt(np.array([4, 9, 16])))
        """),
        ["[2. 3. 4.]", "[2 3 4]", "[16 81 256]", "29.0"], 0,
        "Square roots are usually not whole numbers, so what dtype comes back?",
        "np.sqrt works element-wise and returns float64, so 2.0, 3.0, 4.0 print as '2.', '3.', '4.'.",
        topic="ufuncs", level=1),
    fill("Which ufunc computes e to the power of every element: `np.____(a)`?", "exp",
         "Short for exponential.",
         "np.exp(a) gives e**a for each element. It is the heart of softmax and sigmoid.",
         topic="ufuncs", level=1),
    out(C("""
        import numpy as np
        a = np.array([1, 2])
        print(a / 2)
        print(a // 2)
        """),
        ["[0.5 1. ]\n[0 1]", "[0 1]\n[0 1]", "[0.5 1. ]\n[0.5 1. ]", "[0 1]\n[0.5 1. ]"], 0,
        "/ and // are different operators, like in Python.",
        "/ is true division and always returns float. // is floor division and keeps ints.",
        topic="ufuncs", level=2),
    ask("What do floor division and modulo give for 5 and -5?", C("""
        import numpy as np
        a = np.array([5, -5])
        print(a // 2, a % 2)
        """),
        ["[ 2 -3] [1 1]", "[ 2 -2] [ 1 -1]", "[ 2 -2] [1 1]", "[ 2 -3] [ 1 -1]"], 0,
        "Which whole number is the floor of -2.5?",
        "-5 // 2 = floor(-2.5) = -3, and -5 % 2 = 1 so that (-3)*2 + 1 = -5. Same as Python, unlike C/Java/JS, which give -2 and -1.",
        topic="ufuncs", level=2),
    out(C("""
        import numpy as np
        a = np.array([1, 2, 3])
        print(a ** 2)
        print(a ^ 2)
        """),
        ["[1 4 9]\n[3 0 1]", "[1 4 9]\n[1 4 9]", "[2 4 6]\n[3 0 1]", "[1 4 9]\nTypeError"], 0,
        "^ is not 'power' in Python.",
        "** is power. ^ is bitwise XOR: 1^2=3, 2^2=0, 3^2=1. Same as in JS and Java.",
        topic="ufuncs", level=2),
    out(C("""
        import numpy as np
        print(np.maximum(np.array([1, 5, 2]), np.array([3, 4, 2])))
        print(np.max(np.array([1, 5, 2])))
        """),
        ["[3 5 2]\n5", "5\n5", "[3 5 2]\n[3 5 2]", "[1 4 2]\n5"], 0,
        "One compares two arrays pair by pair; the other reduces one array.",
        "np.maximum is an element-wise ufunc (pairwise max). np.max is a reduction over the array. "
        "np.maximum(x, 0) is ReLU.",
        topic="ufuncs", level=2),
    ask("What table does np.add.outer build?", C("""
        import numpy as np
        print(np.add.outer(np.array([1, 2]), np.array([10, 20, 30])))
        """),
        ["[[11 21 31]\n [12 22 32]]", "[11 22]", "[[11 12]\n [21 22]\n [31 32]]", "ValueError"], 0,
        "Think of a multiplication table, but with + in place of *.",
        "ufunc.outer builds a table: row i, column j = a[i] + b[j], shape (2, 3). Same as a[:, None] + b.",
        topic="ufuncs", level=3),
    ask("Which pair of calls give identical results for `a = np.array([1, 2, 3, 4])`?",
        C("""
        import numpy as np
        a = np.array([1, 2, 3, 4])
        print(np.add.reduce(a), np.add.accumulate(a))
        print(a.sum(), a.cumsum())
        """),
        ["np.add.reduce(a) with a.sum(), np.add.accumulate(a) with a.cumsum()",
         "np.add.reduce(a) with a.cumsum(), np.add.accumulate(a) with a.sum()",
         "np.add.reduce(a) with a.max(), np.add.accumulate(a) with a.cumsum()",
         "np.add.reduce(a) with a.sum(), np.add.accumulate(a) with a.cumprod()"], 0,
        "Which of the two names suggests one number, and which suggests four?",
        "Every binary ufunc has .reduce (fold to one value) and .accumulate (running fold). sum and cumsum are "
        "add.reduce and add.accumulate; prod and cumprod are the multiply versions.",
        analogy="reduce is JS array.reduce; accumulate is a 'scan' that keeps every intermediate value.",
        topic="ufuncs", level=3),
    ask("What does the guarded division return?", C("""
        import numpy as np
        a = np.array([1.0, 2.0, 3.0])
        b = np.array([0.0, 4.0, 0.0])
        r = np.divide(a, b, out=np.zeros_like(a), where=b != 0)
        print(r)
        """),
        ["[0.  0.5 0. ]", "[inf 0.5 inf]", "[nan 0.5 nan]", "ZeroDivisionError"], 0,
        "where= decides which positions are computed; out= decides what the others hold.",
        "Only the position where b != 0 is divided. The other positions keep the value from out (zeros). "
        "Without out=, those positions would be uninitialised memory.",
        topic="ufuncs", level=4),
    tf("`np.exp` applied to an int64 array returns an int64 array.", False,
       "What is e**1?",
       "Most maths ufuncs (exp, log, sqrt, sin) have no integer loop, so ints are cast to float64 first.",
       topic="ufuncs", level=2),

    # ------------------------------------------------------------------ broadcasting
    tf("`np.array([1, 2, 3]) + 5` adds 5 to every element; this is the simplest case of broadcasting.", True,
       "The 5 is 'stretched' to the array's shape.",
       "Broadcasting lets NumPy treat a smaller operand as if it were repeated to match the bigger one, "
       "without actually copying it.",
       topic="broadcasting", level=1),
    mcq("What is the broadcasting rule for two shapes?",
        ["Right to left, each pair of sizes must be equal or include a 1",
         "Left to right, each pair of sizes must be equal or include a 1",
         "Right to left, each pair of sizes must be equal, 1s included",
         "In any order, both shapes must hold the same number of elements"], 0,
        "(3, 4) works with (4,) but not with (3,). What does that tell you?",
        "Compare trailing dimensions first. A missing dimension counts as 1, and a 1 stretches to match the other size.",
        diagram="""
A:      4 x 3
B:          3     -> treated as 1 x 3
result: 4 x 3     (3 == 3, 1 stretches to 4)
""",
        topic="broadcasting", level=2),
    out(C("""
        import numpy as np
        col = np.arange(3).reshape(3, 1)
        row = np.arange(3)
        print(col + row)
        """),
        ["[[0 1 2]\n [1 2 3]\n [2 3 4]]", "[0 2 4]", "ValueError", "[[0 0 0]\n [1 1 1]\n [2 2 2]]"], 0,
        "(3, 1) and (3,) stretch in different directions.",
        "The column stretches across, the row stretches down, giving a 3x3 table of col[i] + row[j].",
        diagram="""
(3,1)  [[0]     (3,)  [0 1 2]
        [1]
        [2]]
     \\              /
       (3,3)  [[0 1 2]
               [1 2 3]
               [2 3 4]]
""",
        topic="broadcasting", level=2),
    out(C("""
        import numpy as np
        X = np.ones((2, 3))
        print((X + np.array([10, 20, 30])).shape)
        print(X + np.array([10, 20]))
        """),
        ["(2, 3)\nValueError", "(2, 3)\n(2, 3)", "ValueError", "(2, 3)\n[[11. 21.]]"], 0,
        "Compare from the right: 3 vs 3, then 3 vs 2.",
        "(2, 3) + (3,) works: the row is added to each row. (2, 3) + (2,) compares 3 with 2, which are "
        "different and neither is 1, so ValueError.",
        topic="broadcasting", level=2),
    ask("What is the broadcast result shape?", C("""
        import numpy as np
        a = np.zeros((8, 1, 6, 1))
        b = np.zeros((7, 1, 5))
        print((a + b).shape)
        """),
        ["(8, 7, 6, 5)", "ValueError", "(8, 7, 5, 6)", "(8, 1, 6, 5)"], 0,
        "Pad the shorter shape with 1s on the LEFT, then take the max of each pair.",
        "b becomes (1, 7, 1, 5). Pairwise: 8/1 -> 8, 1/7 -> 7, 6/1 -> 6, 1/5 -> 5.",
        diagram="""
a:  8  1  6  1
b:     7  1  5   -> 1 7 1 5
    ----------
    8  7  6  5
""",
        topic="broadcasting", level=3),
    out(C("""
        import numpy as np
        X = np.arange(12.0).reshape(4, 3)
        print((X - X.mean(axis=0)).shape)
        print(X - X.mean(axis=1))
        """),
        ["(4, 3)\nValueError", "(4, 3)\n(4, 3)", "ValueError", "(3,)\nValueError"], 0,
        "What shape does each mean have, and how does it line up from the right?",
        "mean(axis=0) has shape (3,), which matches the last axis: fine. mean(axis=1) has shape (4,), which is "
        "compared with 3 -> ValueError. Use X.mean(axis=1, keepdims=True) for per-row centring.",
        diagram="""
X              4 x 3
mean(axis=0)       3   -> 3 == 3  OK
mean(axis=1)       4   -> 4 vs 3  ValueError
keepdims=True  4 x 1   -> 1 stretches to 3  OK
""",
        topic="broadcasting", level=3),
    ask("What does `np.broadcast_shapes` return for these inputs?",
        C("""
        import numpy as np
        print(np.broadcast_shapes((5, 1), (1, 4)), np.broadcast_shapes((3,), (2, 1)))
        """),
        ["(5, 4) (2, 3)", "(5, 4) (3, 2)", "(5, 1) (2, 3)", "ValueError"], 0,
        "Apply the rule pair by pair from the right.",
        "(5,1) and (1,4): 1 vs 4 -> 4, 5 vs 1 -> 5. (3,) becomes (1,3) against (2,1) -> (2,3). "
        "Use broadcast_shapes to check shapes before running big computations.",
        topic="broadcasting", level=3),
    out(C("""
        import numpy as np
        a = np.zeros(3)
        b = np.ones((3, 3))
        a += b
        print(a)
        """),
        ["ValueError", "[1. 1. 1.]", "[3. 3. 3.]", "[[1. 1. 1.]\n [1. 1. 1.]\n [1. 1. 1.]]"], 0,
        "In-place operations cannot change the shape of the left side.",
        "a + b would broadcast to (3, 3), but += must write into a, which is only (3,). NumPy raises ValueError "
        "(non-broadcastable output operand).",
        topic="broadcasting", level=3),
    tf("Broadcasting `np.ones((1000, 1)) + np.ones((1, 1000))` first copies both inputs to shape (1000, 1000) before adding.", False,
       "Think about stride 0.",
       "The inputs are never materialised: NumPy iterates with stride 0 along the stretched axes. Only the "
       "(1000, 1000) result is allocated.",
       topic="broadcasting", level=3),
    mcq("You compute pairwise differences `A[:, None, :] - B[None, :, :]` with A of shape (20000, 512) and B of "
        "shape (20000, 512), both float64. What happens?",
        ["It asks for a result of about 1.6 TB and runs out of memory",
         "It asks for a result of about 80 MB and finishes quickly",
         "It raises a ValueError, as these shapes do not broadcast",
         "It uses no extra memory, as broadcasting makes no copies"], 0,
        "Write down the shape of the result and multiply it out in bytes.",
        "The result has shape (20000, 20000, 512): 20000 x 20000 x 512 x 8 bytes is about 1.6e12 bytes, so the allocation fails with a memory error. Broadcasting avoids copying inputs but must store the output. Use the ||a||^2 + ||b||^2 - 2 a.b trick (a matrix multiply) or process in chunks.",
        topic="broadcasting", level=4),
    out(C("""
        import numpy as np
        a = np.arange(3)
        b = np.broadcast_to(a, (2, 3))
        print(b.strides)
        b[0, 0] = 99
        """),
        ["(0, 8)\nValueError", "(24, 8)\n", "(0, 8)", "(8, 0)\nValueError"], 0,
        "Writing one element of a stride-0 view would change every row.",
        "broadcast_to returns a read-only view with stride 0 on the new axis. Assigning raises ValueError "
        "(assignment destination is read-only).",
        topic="broadcasting", level=4),
    ask("What 'accuracy' does this buggy code report?", C("""
        import numpy as np
        y_true = np.array([0, 1, 1])
        y_pred = np.array([[0], [1], [1]])
        print((y_true == y_pred).mean())
        """),
        ["0.5555555555555556", "1.0", "0.3333333333333333", "ValueError"], 0,
        "(3,) == (3, 1) does not compare position by position.",
        "Broadcasting turns this into a (3, 3) table of every pair, and 5 of 9 pairs match. Real accuracy is 1.0. "
        "Classic silent bug: always .ravel() or check shapes before comparing predictions.",
        diagram="""
y_true (3,)   -> (1, 3)  [0 1 1]
y_pred (3, 1)            [[0]
                          [1]
                          [1]]
result (3, 3): every pred vs every label
""",
        topic="broadcasting", level=4),

    # ------------------------------------------------------------------ aggregation
    out(C("""
        import numpy as np
        a = np.array([1, 2, 3, 4])
        print(a.sum(), a.mean(), a.max())
        """),
        ["10 2.5 4", "10 2 4", "10.0 2.5 4.0", "[10] [2.5] [4]"], 0,
        "mean divides, so it gives a float.",
        "sum of ints stays int (10), mean is always float (2.5), max returns an element (4).",
        topic="aggregation", level=1),
    mcq("For a 2D array of shape (rows, cols), what does `a.sum(axis=0)` give?",
        ["One total per column",
         "One total per row",
         "One total for the whole array",
         "The first row of the array"], 0,
        "axis=0 is the axis that disappears.",
        "The axis you name gets squashed. axis=0 runs down the rows, leaving one value per column.",
        diagram="""
        axis=1 ->
axis=0 [[0 1 2]
  |     [3 4 5]]
  v
sum(axis=0) -> [3 5 7]    sum(axis=1) -> [ 3 12]
""",
        topic="aggregation", level=1),
    out(C("""
        import numpy as np
        a = np.arange(6).reshape(2, 3)
        print(a.sum(axis=0))
        print(a.sum(axis=1))
        """),
        ["[3 5 7]\n[ 3 12]", "[ 3 12]\n[3 5 7]", "15\n15", "[0 1 2]\n[0 3]"], 0,
        "a = [[0 1 2], [3 4 5]].",
        "axis=0 adds down each column: 0+3, 1+4, 2+5. axis=1 adds across each row: 0+1+2, 3+4+5.",
        topic="aggregation", level=2),
    ask("What do the three argmax calls return?", C("""
        import numpy as np
        a = np.array([[1, 9], [8, 2]])
        print(a.argmax(), a.argmax(axis=1), a.argmax(axis=0))
        """),
        ["1 [1 0] [1 0]", "9 [9 8] [8 9]", "(0, 1) [1 0] [1 0]", "1 [0 1] [1 0]"], 0,
        "Without an axis, argmax looks at the FLATTENED array.",
        "Flattened: [1 9 8 2], the max is at index 1. Per row: row 0 max at col 1, row 1 at col 0. "
        "Per column: col 0 max at row 1, col 1 at row 0. Use np.unravel_index to turn a flat index into (row, col).",
        topic="aggregation", level=2),
    ask("What shapes come out of these sums on a (2, 3) array?",
        C("""
        import numpy as np
        a = np.ones((2, 3))
        print(a.sum(axis=1).shape, a.sum(axis=1, keepdims=True).shape)
        """),
        ["(2,) (2, 1)", "(2, 1) (2, 1)", "(3,) (1, 3)", "(2,) (2,)"], 0,
        "Which axis is added up, and does anything stay in its place?",
        "axis=1 removes the column axis: (2,). keepdims=True keeps it as size 1: (2, 1), which broadcasts back "
        "against (2, 3) correctly.",
        diagram="""
a            (2, 3)
sum(axis=1)  (2,)     axis 1 removed
keepdims     (2, 1)   axis 1 kept as size 1
(2, 3) / (2, 1) -> each row divided by its own total
""",
        topic="aggregation", level=2),
    fill("Which aggregation returns the INDEX of the largest value: `a.____()`?", "argmax",
         "'arg' = the argument (position) that gives the max.",
         "argmax returns the position, max returns the value. In classification, argmax over the class axis gives the predicted label.",
         topic="aggregation", level=2),
    out(C("""
        import numpy as np
        a = np.array([[1, 2], [3, 4]])
        print(a.cumsum(), a.cumsum(axis=0).tolist())
        """),
        ["[ 1  3  6 10] [[1, 2], [4, 6]]", "[[1 3]\n [3 7]] [[1, 2], [4, 6]]", "10 [[1, 2], [4, 6]]",
         "[ 1  3  6 10] [[1, 3], [3, 7]]"], 0,
        "Like sum, cumsum without an axis flattens first.",
        "No axis: running total over 1, 2, 3, 4. axis=0: running total down each column: [1, 2] then [1+3, 2+4].",
        topic="aggregation", level=3),
    ask("What do the two standard deviations come out as?", C("""
        import numpy as np
        x = np.array([1, 2, 3, 4])
        print(np.std(x), np.std(x, ddof=1))
        """),
        ["1.118033988749895 1.2909944487358056", "1.2909944487358056 1.118033988749895",
         "1.25 1.6666666666666667", "1.118033988749895 1.118033988749895"], 0,
        "Which of the two divides by the smaller number?",
        "np.std uses ddof=0 (population std, divide by n). ddof=1 divides by n - 1 (sample std), which is "
        "what pandas' .std() uses by default, so the two libraries disagree unless you set ddof.",
        topic="aggregation", level=3),
    ask("What shape does reducing over two axes give?",
        C("""
        import numpy as np
        a = np.ones((2, 3, 4))
        print(a.sum(axis=(0, 2)).shape, a.mean(axis=-1).shape)
        """),
        ["(3,) (2, 3)", "(2, 4) (3, 4)", "(3,) (3, 4)", "(2, 4) (2, 3)"], 0,
        "Remove the named axes; -1 is the last one.",
        "Summing over axes 0 and 2 leaves axis 1: (3,). mean(axis=-1) removes the last axis: (2, 3). "
        "Example: mean over the sequence axis of a (batch, seq, dim) tensor.",
        topic="aggregation", level=3),
    out(C("""
        import numpy as np
        print(np.array([]).sum())
        print(np.array([]).max())
        """),
        ["0.0\nValueError", "0.0\n0.0", "ValueError", "nan\nnan"], 0,
        "What is the max of nothing?",
        "The empty sum is 0 (the identity of +). max has no identity, so it raises ValueError. Pass initial= "
        "(e.g. np.max(a, initial=-np.inf)) if empty inputs are possible.",
        topic="aggregation", level=3),
    out(C("""
        import numpy as np
        a = np.array([100, 100], dtype=np.int8)
        print(a.sum(), a.sum().dtype)
        print(a + a)
        """),
        ["200 int64\n[-56 -56]", "-56 int8\n[-56 -56]", "200 int64\n[200 200]", "-56 int8\n[200 200]"], 0,
        "Reductions and element-wise ops treat small ints differently.",
        "sum of a small int type is accumulated in the default int (int64), so 200 fits. a + a keeps int8 "
        "and silently wraps: 200 - 256 = -56.",
        topic="aggregation", level=4),
    out(C("""
        import numpy as np
        x = np.arange(24).reshape(2, 3, 4)
        m = x.max(axis=1, keepdims=True)
        print(m.shape, (x - m).shape, (x - x.max(axis=1)).shape)
        """),
        ["ValueError", "(2, 1, 4) (2, 3, 4) ValueError", "(2, 1, 4) (2, 3, 4) (2, 3, 4)", "(2, 4) (2, 3, 4) ValueError"], 0,
        "Without keepdims the result is (2, 4); line it up from the right against (2, 3, 4).",
        "With keepdims, (2, 1, 4) broadcasts back fine. Without it, (2, 4) is compared as (1, 2, 4) vs (2, 3, 4): "
        "2 vs 3 fails. Because the print evaluates all three first, the error happens before anything is printed.",
        question="What does this print? (Careful: when is the print evaluated?)",
        topic="aggregation", level=4),

    # ------------------------------------------------------------------ compare-where
    out(C("""
        import numpy as np
        a = np.array([1, 5, 10])
        print(np.clip(a, 2, 8))
        """),
        ["[2 5 8]", "[5]", "[1 5 10]", "[2 8]"], 0,
        "clip squashes values into a range.",
        "Values below 2 become 2, values above 8 become 8, the rest stay. Common for keeping probabilities away from 0 and 1.",
        topic="compare-where", level=1),
    out(C("""
        import numpy as np
        a = np.array([-2, 3, -1, 4])
        print(np.where(a > 0, a, 0))
        """),
        ["[0 3 0 4]", "[1 3]", "[3 4]", "[-2 0 -1 0]"], 0,
        "np.where(condition, if_true, if_false).",
        "Element by element: keep a where it is positive, otherwise 0. This is the ReLU activation.",
        analogy="It is a vectorised ternary: cond ? a : 0 for every element.",
        topic="compare-where", level=1),
    tf("`np.array([1, 2]) == np.array([1, 3])` returns a single True or False.", False,
       "Comparisons are element-wise too.",
       "It returns [ True False]. Use (a == b).all() or np.array_equal(a, b) for one answer.",
       topic="compare-where", level=1),
    ask("What does np.where return when given only a condition?", C("""
        import numpy as np
        a = np.array([5, 1, 7, 9])
        print(np.where(a > 4))
        """),
        ["(array([0, 2, 3]),)", "[5 7 9]", "[ True False  True  True]", "[0 2 3]"], 0,
        "With ONE argument, np.where tells you WHERE.",
        "np.where(cond) returns a tuple with one index array per axis (same as np.nonzero). For a 1D input "
        "that is a 1-tuple, which is why you often see np.where(...)[0].",
        topic="compare-where", level=2),
    out(C("""
        import numpy as np
        a = np.array([1, -2, 3])
        print(np.any(a < 0), np.all(a > 0), (a > 0).sum())
        """),
        ["True False 2", "False True 2", "True True 2", "True False 3"], 0,
        "any = at least one, all = every one.",
        "One element is negative, so any(a < 0) is True and all(a > 0) is False. Two are positive.",
        topic="compare-where", level=2),
    out(C("""
        import numpy as np
        a = np.array([1, 2, 3])
        print(np.array_equal(a, [1, 2, 3]), np.array_equal(a, [[1, 2, 3]]))
        print((a == [[1, 2, 3]]).all())
        """),
        ["True False\nTrue", "True True\nTrue", "True False\nFalse", "True True\nFalse"], 0,
        "array_equal also checks the shape; == broadcasts.",
        "array_equal requires identical shapes, so (3,) vs (1, 3) is False. == broadcasts them and every pair matches, so .all() is True.",
        topic="compare-where", level=2),
    out(C("""
        import numpy as np
        x = np.array([-3.0, 0.5, 7.0])
        print(np.clip(x, 0, None))
        """),
        ["[0.  0.5 7. ]", "[0. 0. 0.]", "TypeError", "[-3.   0.5  0. ]"], 0,
        "None means 'no limit on that side'.",
        "Only the lower bound applies, so negatives become 0. Equivalent to np.maximum(x, 0).",
        topic="compare-where", level=2),
    out(C("""
        import numpy as np
        x = np.array([0.0, 2.0])
        with np.errstate(divide="raise"):
            print(np.where(x != 0, 1 / x, 0))
        """),
        ["FloatingPointError", "[0.  0.5]", "[inf 0.5]", "ZeroDivisionError"], 0,
        "Arguments are evaluated before the function runs.",
        "np.where is a normal function: 1 / x is computed for EVERY element first, including 1/0. With divide='raise' "
        "that raises FloatingPointError. Normally it only warns, and where hides the inf. Use np.divide(..., where=...) to avoid it.",
        topic="compare-where", level=3),
    out(C("""
        import numpy as np
        score = np.array([45, 72, 90])
        grade = np.select([score >= 85, score >= 60], ["A", "B"], default="C")
        print(grade)
        """),
        ["['C' 'B' 'A']", "['A' 'B' 'C']", "['C' 'A' 'A']", "['B' 'B' 'A']"], 0,
        "np.select takes the FIRST condition that is true.",
        "90 matches >= 85 first -> A. 72 fails the first but matches >= 60 -> B. 45 matches nothing -> default C. "
        "It is a vectorised if / elif / else.",
        topic="compare-where", level=3),
    ask("What dtype does np.where give when the two branches differ?",
        C("""
        import numpy as np
        r = np.where(np.array([True, False]), 1, 0.5)
        print(r, r.dtype)
        """),
        ["[1.  0.5] float64", "[1 0] int64", "[1 0.5] object", "TypeError"], 0,
        "Both branches must fit in one result dtype.",
        "np.where promotes the two branches to a common dtype, int and float -> float64.",
        topic="compare-where", level=3),
    out(C("""
        import numpy as np
        a = np.array([3, 1, 2])
        lo = np.array([2, 2, 2])
        hi = np.array([2, 5, 2])
        print(np.clip(a, lo, hi))
        """),
        ["[2 2 2]", "[3 1 2]", "[2 1 2]", "ValueError"], 0,
        "The bounds can be arrays and broadcast like everything else.",
        "Per element: 3 clipped to [2, 2] -> 2; 1 clipped to [2, 5] -> 2; 2 clipped to [2, 2] -> 2.",
        topic="compare-where", level=4),
    tf("`np.where(cond, a, b)` short-circuits like `a if cond else b`, so `b` is only computed where `cond` is False.", False,
       "np.where is a function call.",
       "Both a and b are full arrays computed BEFORE np.where runs. Expensive or unsafe branches (log of negatives, "
       "division by zero) still run everywhere.",
       topic="compare-where", level=4),

    # ------------------------------------------------------------------ sorting
    out(C("""
        import numpy as np
        print(np.sort(np.array([3, 1, 2])))
        """),
        ["[1 2 3]", "[3 2 1]", "[1 2 0]", "None"], 0,
        "np.sort returns a new sorted array.",
        "np.sort sorts in ascending order and returns a copy. a.sort() sorts in place.",
        topic="sorting", level=1),
    out(C("""
        import numpy as np
        a = np.array([30, 10, 20])
        print(np.argsort(a))
        """),
        ["[1 2 0]", "[10 20 30]", "[2 0 1]", "[0 1 2]"], 0,
        "argsort gives the positions, in the order that would sort the array.",
        "The smallest (10) is at index 1, then 20 at index 2, then 30 at index 0: [1 2 0]. a[np.argsort(a)] is sorted.",
        topic="sorting", level=2),
    out(C("""
        import numpy as np
        a = np.array([3, 1, 2])
        r = a.sort()
        print(r, a)
        """),
        ["None [1 2 3]", "[1 2 3] [3 1 2]", "[1 2 3] [1 2 3]", "None [3 1 2]"], 0,
        "Methods that change the object in place usually return None.",
        "a.sort() sorts a itself and returns None, like Python's list.sort(). Use np.sort(a) for a sorted copy.",
        topic="sorting", level=2),
    ask("What do unique and its counts come out as?", C("""
        import numpy as np
        vals, counts = np.unique(np.array([3, 1, 3, 2, 1, 3]), return_counts=True)
        print(vals, counts)
        """),
        ["[1 2 3] [2 1 3]", "[3 1 2] [3 2 1]", "[1 2 3] [3 1 2]", "[3 1 3 2 1 3] [1 1 1 1 1 1]"], 0,
        "In what order does unique list the values it finds?",
        "np.unique sorts the distinct values and return_counts gives how often each appears: a quick class-balance check.",
        topic="sorting", level=2),
    fill("Reverse a sorted array to get descending order: `np.sort(a)[____]`", "::-1",
         "A slice with step -1.",
         "np.sort has no 'descending' flag; reverse the result with [::-1], or sort the negated values.",
         topic="sorting", level=2),
    out(C("""
        import numpy as np
        a = np.array([[3, 1], [2, 5]])
        print(np.sort(a))
        print(np.sort(a, axis=None))
        """),
        ["[[1 3]\n [2 5]]\n[1 2 3 5]", "[[2 1]\n [3 5]]\n[1 2 3 5]", "[1 2 3 5]\n[1 2 3 5]", "[[1 2]\n [3 5]]\n[1 2 3 5]"], 0,
        "The default axis for sort is the LAST one.",
        "np.sort sorts each row independently (axis=-1). axis=None flattens first.",
        topic="sorting", level=3),
    out(C("""
        import numpy as np
        X = np.array([[1, 30], [2, 10], [3, 20]])
        print(X[X[:, 1].argsort()])
        """),
        ["[[ 2 10]\n [ 3 20]\n [ 1 30]]", "[[ 1 10]\n [ 2 20]\n [ 3 30]]", "[[ 1 30]\n [ 2 10]\n [ 3 20]]", "[1 2 0]"], 0,
        "argsort one column, then use it to reorder whole rows.",
        "X[:, 1].argsort() is [1 2 0]; fancy indexing the rows with it keeps each row intact, sorted by column 1. "
        "Like ORDER BY col1 in SQL.",
        topic="sorting", level=3),
    ask("What does argsort applied twice produce?", C("""
        import numpy as np
        a = np.array([40, 10, 30, 20])
        print(a.argsort().argsort())
        """),
        ["[3 0 2 1]", "[1 3 2 0]", "[0 1 2 3]", "[10 20 30 40]"], 0,
        "The first argsort gives [1 3 2 0]. Now sort those positions.",
        "The rank of each element (0 = smallest): 40 is rank 3, 10 rank 0, 30 rank 2, 20 rank 1.",
        topic="sorting", level=3),
    ask("How does np.unique encode these labels?", C("""
        import numpy as np
        labels = np.array(["cat", "dog", "cat", "bird"])
        classes, ids = np.unique(labels, return_inverse=True)
        print(classes, ids)
        """),
        ["['bird' 'cat' 'dog'] [1 2 1 0]", "['cat' 'dog' 'bird'] [0 1 0 2]", "['bird' 'cat' 'dog'] [0 1 0 2]",
         "['cat' 'dog' 'bird'] [1 2 1 0]"], 0,
        "return_inverse maps each original element to its position in the sorted unique array.",
        "classes are sorted: bird, cat, dog. Each label is replaced by its index in classes: label encoding in one line. "
        "classes[ids] rebuilds the original.",
        topic="sorting", level=3),
    ask("Which two values come out as the top 2?", C("""
        import numpy as np
        a = np.array([5, 9, 1, 7, 3])
        top2 = a[np.argpartition(a, -2)[-2:]]
        print(np.sort(top2))
        """),
        ["[7 9]", "[1 3]", "[9 7]", "[5 9]"], 0,
        "argpartition puts the k largest at the end, in no particular order.",
        "np.argpartition(a, -2) guarantees the last 2 positions hold the 2 largest values (unordered). Sorting just "
        "those gives [7 9]. It runs in O(n), faster than a full sort for top-k.",
        topic="sorting", level=3),
    out(C("""
        import numpy as np
        a = np.array([2, 1, 2, 1])
        print(np.argsort(a, kind="stable"))
        """),
        ["[1 3 0 2]", "[3 1 2 0]", "[1 3 2 0]", "[0 2 1 3]"], 0,
        "A stable sort keeps equal elements in their original order.",
        "The two 1s (positions 1 and 3) keep their order, then the two 2s (positions 0 and 2). The default quicksort "
        "('introsort') does not promise this.",
        topic="sorting", level=4),
    mcq("You need the 10 highest-scoring items out of 50 million scores, in order. What is the best approach?",
        ["np.argpartition for the top 10, then np.argsort on just those 10",
         "np.argsort on all the scores, then a slice of the last 10",
         "A Python loop over the scores that keeps a running top-10 list",
         "np.unique on all the scores, then a slice of the last 10"], 0,
        "How much of the ordering work would you throw away?",
        "argpartition finds the top 10 in O(n), then sorting 10 items is trivial. A full argsort gives the right items too, but costs O(n log n) for an order you throw away, and a Python loop over 50 million scores runs at interpreter speed. np.unique also drops tied scores and returns values, not items.",
        topic="sorting", level=4),
    out(C("""
        import numpy as np
        print(np.unique(np.array([1.0, np.nan, np.nan, 1.0])))
        print(np.searchsorted(np.array([10, 20, 30]), [5, 20, 35]))
        """),
        ["[ 1. nan]\n[0 1 3]", "[ 1. nan nan]\n[0 1 3]", "[ 1. nan]\n[0 2 3]", "[1.]\n[0 1 2]"], 0,
        "NumPy 2's unique collapses NaNs by default (equal_nan=True).",
        "unique merges all NaNs into one. searchsorted gives the insertion index that keeps the array sorted, "
        "inserting on the LEFT of equal values: 5 -> 0, 20 -> 1, 35 -> 3. It is binary search.",
        topic="sorting", level=4),

    # ------------------------------------------------------------------ linalg
    mcq("For two arrays `A` and `B`, what is the difference between `A * B` and `A @ B`?",
        ["* works element by element; @ is the matrix product",
         "* is the matrix product; @ works element by element",
         "* works on any shapes; @ works on 1D arrays only",
         "* and @ give the same result for square matrices"], 0,
        "One of them is how linear layers work.",
        "* pairs up matching positions. @ is the matrix product: each output is a dot product of a row of A with a column of B.",
        topic="linalg", level=1),
    out(C("""
        import numpy as np
        a = np.array([1, 2, 3])
        b = np.array([4, 5, 6])
        print(a @ b, np.dot(a, b))
        """),
        ["32 32", "[ 4 10 18] [ 4 10 18]", "32 [ 4 10 18]", "[ 4 10 18] 32"], 0,
        "Multiply the pairs, then add them up.",
        "For 1D arrays both are the dot product: 1*4 + 2*5 + 3*6 = 32.",
        topic="linalg", level=1),
    ask("What shape is the product of a (2, 3) matrix and a (3, 4) matrix?",
        C("""
        import numpy as np
        A = np.ones((2, 3))
        B = np.ones((3, 4))
        print((A @ B).shape)
        """),
        ["(2, 4)", "(3, 3)", "(2, 3, 4)", "(4, 2)"], 0,
        "Which two of the four sizes have to agree?",
        "(2, 3) @ (3, 4): the 3s match and cancel, leaving (2, 4).",
        diagram="""
 (2, 3) @ (3, 4)
     \\____/
   must match
 result: (2, 4)
""",
        topic="linalg", level=2),
    out(C("""
        import numpy as np
        A = np.ones((2, 3))
        print(A @ A)
        """),
        ["ValueError", "[[1. 1. 1.]\n [1. 1. 1.]]", "[[3. 3.]\n [3. 3.]]", "[[2. 2. 2.]\n [2. 2. 2.]]"], 0,
        "Inner sizes: 3 and 2.",
        "(2, 3) @ (2, 3) has inner sizes 3 vs 2, so ValueError. A @ A.T (shape (2, 2)) would work.",
        topic="linalg", level=2),
    ask("What do A * I and A @ I give?", C("""
        import numpy as np
        A = np.array([[1, 2], [3, 4]])
        I = np.eye(2, dtype=int)
        print(A * I)
        print(A @ I)
        """),
        ["[[1 0]\n [0 4]]\n[[1 2]\n [3 4]]", "[[1 2]\n [3 4]]\n[[1 2]\n [3 4]]",
         "[[1 0]\n [0 4]]\n[[1 0]\n [0 4]]", "[[1 2]\n [3 4]]\n[[1 0]\n [0 4]]"], 0,
        "What is A[0, 1] times I[0, 1]?",
        "A * I zeroes everything off the diagonal (element-wise). A @ I is the matrix product, which returns A.",
        topic="linalg", level=2),
    out(C("""
        import numpy as np
        print(np.linalg.norm(np.array([3, 4])))
        """),
        ["5.0", "7", "25", "3.5"], 0,
        "The length of a vector, Pythagoras style.",
        "The default norm is the Euclidean (L2) length: sqrt(3**2 + 4**2) = 5.0.",
        topic="linalg", level=2),
    out(C("""
        import numpy as np
        A = np.array([[2.0, 1.0], [1.0, 3.0]])
        b = np.array([3.0, 5.0])
        x = np.linalg.solve(A, b)
        print(x, np.allclose(A @ x, b))
        """),
        ["[0.8 1.4] True", "[1.4 0.8] True", "[1.5 1.6667] True", "[0.8 1.4] False"], 0,
        "Solve 2x + y = 3 and x + 3y = 5.",
        "solve finds x with A @ x = b: x = 0.8, y = 1.4. allclose confirms A @ x reproduces b.",
        topic="linalg", level=3),
    mcq("Why prefer `np.linalg.solve(A, b)` over `np.linalg.inv(A) @ b`?",
        ["solve does less work and adds less rounding error than inv",
         "solve works for any shape of A, while inv needs a square A",
         "solve is still in NumPy 2, while inv has been removed from it",
         "solve returns exact fractions, while inv returns rounded floats"], 0,
        "Count the steps each one takes to reach x.",
        "solve uses an LU factorisation and back-substitution. inv computes the full inverse (more work) and then multiplies, compounding rounding error, especially for badly conditioned matrices. Both need a square A; for other shapes use lstsq.",
        topic="linalg", level=3),
    ask("What shapes result from mixing 1D vectors and 2D matrices with @?",
        C("""
        import numpy as np
        v = np.ones(3)
        M = np.ones((3, 2))
        N = np.ones((2, 3))
        print((v @ M).shape, (N @ v).shape)
        """),
        ["(2,) (2,)", "(1, 2) (2, 1)", "(3, 2) (2, 3)", "ValueError"], 0,
        "A 1D operand acts as a row on the left and a column on the right, then that axis is dropped.",
        "v @ M: v is treated as (1, 3) -> (1, 2) -> (2,). N @ v: v is treated as (3, 1) -> (2, 1) -> (2,).",
        topic="linalg", level=3),
    ask("What does .T do to a 1D vector?", C("""
        import numpy as np
        v = np.array([1, 2, 3])
        print(v.T.shape, v.reshape(-1, 1).T.shape)
        """),
        ["(3,) (1, 3)", "(3, 1) (1, 3)", "(1, 3) (3, 1)", "(3,) (3,)"], 0,
        "What does it mean to swap the axes of something with one axis?",
        ".T on a 1D array does nothing: there is only one axis. Make it 2D first (reshape(-1, 1) or v[:, None]) if you need a row/column.",
        topic="linalg", level=3),
    out(C("""
        import numpy as np
        A = np.array([[1.0, 2.0], [2.0, 4.0]])
        print(np.linalg.inv(A))
        """),
        ["LinAlgError", "[[ 4. -2.]\n [-2.  1.]]", "[[inf inf]\n [inf inf]]", "ZeroDivisionError"], 0,
        "Row 2 is exactly twice row 1.",
        "The rows are linearly dependent, so A is singular (determinant 0) and has no inverse: numpy.linalg.LinAlgError.",
        topic="linalg", level=3),
    ask("What shape does @ give for a batch of matrices?",
        C("""
        import numpy as np
        A = np.ones((5, 2, 3))
        B = np.ones((5, 3, 4))
        print((A @ B).shape)
        """),
        ["(5, 2, 4)", "(5, 2, 5, 4)", "(2, 4)", "ValueError"], 0,
        "Which two axes hold each single matrix?",
        "matmul multiplies the last two axes and broadcasts the rest: 5 independent (2,3) @ (3,4) products -> (5, 2, 4).",
        diagram="""
A: (5,  2, 3)
B: (5,  3, 4)
    ^   \\__/  inner 3s match
  batch
A @ B: (5, 2, 4)
""",
        topic="linalg", level=3),
    ask("What shapes do np.dot and np.matmul give on 3D inputs?", C("""
        import numpy as np
        a = np.ones((2, 3, 4))
        b = np.ones((2, 4, 5))
        print(np.dot(a, b).shape, np.matmul(a, b).shape)
        """),
        ["(2, 3, 2, 5) (2, 3, 5)", "(2, 3, 5) (2, 3, 5)", "(2, 3, 5) (2, 3, 2, 5)", "ValueError"], 0,
        "np.dot on N-d arrays is not a batch operation.",
        "np.dot sums over a's last axis and b's SECOND-TO-LAST axis, combining every block of a with every block "
        "of b: (2, 3) + (2, 5). matmul/@ broadcasts the batch axis instead. Use @ for batches.",
        topic="linalg", level=4),
    out(C("""
        import numpy as np
        M = np.array([[3.0, 4.0], [0.0, 0.0]])
        print(np.linalg.norm(M), np.linalg.norm(M, axis=1), np.linalg.norm(M, ord=1))
        """),
        ["5.0 [5. 0.] 4.0", "5.0 [5. 0.] 7.0", "7.0 [5. 0.] 4.0", "5.0 [3. 4.] 7.0"], 0,
        "For a matrix, ord=1 is the max column sum, not the sum of all entries.",
        "Default on a matrix: Frobenius norm sqrt(9 + 16) = 5. axis=1: one L2 norm per row. ord=1 on a matrix: "
        "the largest absolute column sum, max(3, 4) = 4.",
        topic="linalg", level=4),
    out(C("""
        import numpy as np
        A = np.arange(6).reshape(2, 3)
        B = np.ones((2, 3))
        print(np.einsum("ij,ij->i", A, B), np.einsum("ij->j", A))
        """),
        ["[ 3. 12.] [3 5 7]", "[ 3. 12.] [ 3 12]", "15.0 [3 5 7]", "[[0. 1. 2.]\n [3. 4. 5.]] [3 5 7]"], 0,
        "Indexes missing from the output are summed over.",
        "'ij,ij->i' multiplies matching elements and sums over j: a row-wise dot product. 'ij->j' sums over i: "
        "column sums. einsum is a tiny language for these contractions.",
        topic="linalg", level=4),
    mcq("`np.linalg.cond(A)` returns about 1e16 for a float64 matrix. What should you conclude?",
        ["A is nearly singular: the solution may have no correct digits",
         "A is well conditioned: the solution has about 16 correct digits",
         "A is very large: the solver will need about 1e16 steps to finish",
         "A is safely invertible: a large cond means a large determinant"], 0,
        "float64 carries about 16 significant digits.",
        "The condition number estimates how much input error is amplified. Around 1e16 you can lose all ~16 significant digits of float64, so A is numerically singular and the solution of A x = b may be meaningless. Use regularisation (e.g. ridge) or lstsq/pinv.",
        topic="linalg", level=4),

    # ------------------------------------------------------------------ vectorisation
    tf("'Vectorising' code means replacing Python for-loops over elements with whole-array NumPy operations.", True,
       "Who runs the loop?",
       "Vectorised code expresses the maths on whole arrays (a * b, a.sum()) so the loop runs in compiled C.",
       analogy="Like one bulk SQL UPDATE instead of updating rows one by one in an application loop.",
       topic="vectorisation", level=1),
    mcq("Which line replaces this loop?\n`for i in range(n): c[i] = a[i] * b[i] + 1`",
        ["c = a * b + 1", "c = a @ b + 1", "c = np.dot(a, b) + 1", "c = (a + 1) * b"], 0,
        "Each element only uses the elements at the same index.",
        "Element-wise maths on whole arrays matches the loop exactly. @ / np.dot would sum everything into one number.",
        topic="vectorisation", level=2),
    ask("Do the loop and the vectorised version agree?",
        C("""
        import numpy as np
        a = np.array([1.0, 2.0, 3.0])
        total = 0.0
        for x in a:
            total += x ** 2
        print(total, np.sum(a ** 2), a @ a)
        """),
        ["Yes: all three print 14.0", "No: the loop prints 14.0, the others 6.0", "No: a @ a gives [1. 4. 9.]",
         "No: np.sum(a ** 2) gives 36.0"], 0,
        "Sum of squares = dot product of a with itself.",
        "1 + 4 + 9 = 14. np.sum(a ** 2) and a @ a are vectorised forms of the loop; a @ a skips the temporary array.",
        topic="vectorisation", level=2),
    fill("Replace the loop `s = 0; for i in range(n): s += w[i] * x[i]` with one NumPy call: `s = np.____(w, x)`",
         "dot",
         "Multiply pairs and add them up.",
         "np.dot(w, x) (or w @ x) is the weighted sum: exactly what a neuron computes before its activation.",
         topic="vectorisation", level=2),
    mcq("Why is a Python loop over a million floats typically 50-100x slower than the NumPy equivalent?",
        ["Each step runs bytecode and unboxes objects; NumPy runs one typed C loop",
         "Each step runs on one core; NumPy spreads the work over all the cores",
         "Each step compiles the loop body again; NumPy compiles its loop once",
         "Each step uses more precise floats; NumPy rounds them to save time"], 0,
        "Count the work done per element in each case.",
        "In Python each iteration runs bytecode, boxes and unboxes a float and looks up the operation dynamically: tens of nanoseconds per element. A C loop over packed doubles (often SIMD) takes about a nanosecond or less. Most NumPy ufuncs are single-threaded; the win is removing per-element overhead.",
        topic="vectorisation", level=3),
    tf("`np.vectorize(f)` compiles `f` to C, so it runs as fast as a built-in ufunc.", False,
       "Read the docs' note on performance.",
       "np.vectorize is a convenience wrapper: it still calls the Python function once per element. Real speed-ups "
       "come from rewriting f with array operations (or numba).",
       topic="vectorisation", level=3),
    mcq("Which loop CANNOT be replaced by a single element-wise expression like `a * b`?",
        ["x[i] = x[i-1] * 0.9 + a[i]",
         "c[i] = a[i] * 0.9 + b[i]",
         "c[i] = max(a[i], 0)",
         "c[i] = a[i] ** 2 if a[i] > 0 else 0"], 0,
        "Look for a dependency between iterations.",
        "A recurrence needs the previous output, so it is sequential. Some have special tools (cumsum, ufunc.accumulate, scipy.signal.lfilter); the others are plain a * 0.9 + b, np.maximum and np.where.",
        topic="vectorisation", level=3),
    out(C("""
        import numpy as np
        f = np.vectorize(lambda v: v / 2 if v > 1 else 0)
        print(f(np.array([0, 3])))
        g = np.vectorize(lambda v: v / 2 if v > 1 else 0, otypes=[float])
        print(g(np.array([0, 3])))
        """),
        ["[0 1]\n[0.  1.5]", "[0.  1.5]\n[0.  1.5]", "[0 1]\n[0 1]", "[0 1.5]\n[0.  1.5]"], 0,
        "np.vectorize guesses the output dtype from the FIRST call.",
        "The first element returns int 0, so the output array is int and 1.5 is truncated to 1. Pass otypes to fix it.",
        topic="vectorisation", level=4),
    mcq("X and Y each hold 10,000 float32 points with 128 features. The distance matrix takes only 400 MB, but `((X[:, None] - Y[None]) ** 2).sum(-1)` needs about 51 GB. Which rewrite avoids that, with no loop?",
    ["Expand the square and get the cross term from `X @ Y.T`",
     "Use `np.subtract.outer(X, Y)`, then square and sum the result",
     "Use `np.einsum` to sum the squares of `X[:, None] - Y[None]`",
     "Use `np.broadcast_to` on X and Y, then subtract the two views"], 0,
    "Which array has 128 as its third axis, and does the answer need it?",
    "The difference has shape (10000, 10000, 128): 12.8 billion floats. Since |x - y|^2 = |x|^2 + |y|^2 - 2 x.y, the cross term is one matrix product of shape (10000, 10000), and no 3D array is ever made. The other three still build every difference (subtract.outer builds even more). The price is some rounding error when points are very close together.",
    diagram=""" X[:, None] - Y[None]   (10000, 10000, 128)   51 GB
 X @ Y.T                (10000, 10000)       0.4 GB""",
    topic="vectorisation", level=4),
    mcq("Which version computes the mean of every row of a (n, d) array most efficiently?",
        ["X.mean(axis=1)",
         "X.mean(axis=0)",
         "np.array([row.mean() for row in X])",
         "np.apply_along_axis(np.mean, 1, X)"], 0,
        "Check two things: which axis is averaged, and where the loop runs.",
        "X.mean(axis=1) is a single C reduction with one mean per row. axis=0 is just as fast but gives one mean per column. The comprehension and apply_along_axis give the right values, but loop in Python over the rows.",
        topic="vectorisation", level=3),

    # ------------------------------------------------------------------ inplace
    out(C("""
        import numpy as np
        a = np.array([1, 2, 3])
        b = a
        a += 1
        print(b)
        a = a + 1
        print(b)
        """),
        ["[2 3 4]\n[2 3 4]", "[1 2 3]\n[1 2 3]", "[2 3 4]\n[3 4 5]", "[1 2 3]\n[2 3 4]"], 0,
        "+= modifies the object; x = x + 1 creates a new one.",
        "a += 1 writes into the array that b also names, so b sees it. a = a + 1 builds a new array and rebinds a; "
        "b still points at the old one.",
        topic="inplace", level=2),
    out(C("""
        import numpy as np
        a = np.array([1, 2, 3])
        a += 0.5
        print(a)
        """),
        ["UFuncTypeError", "[1.5 2.5 3.5]", "[1 2 3]", "[2 2 4]"], 0,
        "An in-place op cannot change the array's dtype.",
        "The result (float) cannot be stored safely into int64, so NumPy raises a casting error (UFuncTypeError, "
        "a subclass of TypeError). a = a + 0.5 would work and give a new float array.",
        topic="inplace", level=2),
    ask("Does `out=` reuse the existing array?",
        C("""
        import numpy as np
        a = np.array([1.0, 2.0, 3.0])
        r = np.multiply(a, 2, out=a)
        print(r is a, a)
        """),
        ["Yes: r is a, and a is now [2. 4. 6.]", "No: r is a new array, a is unchanged",
         "Yes, but a is unchanged", "No: out= only works with np.add"], 0,
        "out= says where to write the result.",
        "With out=a the ufunc writes into a and returns that same object. No new memory is allocated.",
        topic="inplace", level=2),
    ask("What is `a` after the overlapping in-place add?", C("""
        import numpy as np
        a = np.array([1, 1, 1, 1])
        a[1:] += a[:-1]
        print(a)
        """),
        ["[1 2 2 2]", "[1 2 3 4]", "[2 2 2 1]", "[1 1 1 1]"], 0,
        "Do the inputs see the values already overwritten?",
        "The source and destination overlap. NumPy detects this and buffers, so the result is as if a[:-1] had been "
        "copied first: every element just adds the original 1. For a running total use cumsum.",
        topic="inplace", level=3),
    mcq("Why do training loops on big arrays use `np.add(a, b, out=a)` or `a += b` instead of `a = a + b`?",
        ["They reuse a's memory instead of allocating a new array each step",
         "They keep more digits of precision, because nothing is copied",
         "They accept any mix of dtypes, while a = a + b needs a match",
         "They run on several cores, while a = a + b runs on only one"], 0,
        "What does a + b have to create?",
        "a + b allocates a full-size result each time. In-place versions reuse a's buffer, which matters for "
        "multi-GB arrays. (Autograd frameworks may forbid in-place ops on tensors they need for backprop.)",
        topic="inplace", level=3),
    out(C("""
        import numpy as np
        a = np.ones(3, dtype=np.int64)
        np.multiply(a, 2.5, out=a, casting="unsafe")
        print(a)
        """),
        ["[2 2 2]", "[2.5 2.5 2.5]", "[3 3 3]", "UFuncTypeError"], 0,
        "casting='unsafe' allows the float result to be squeezed into int.",
        "The product 2.5 is computed in float and then cast (truncated) into the int64 output: 2. You asked for it explicitly.",
        topic="inplace", level=3),
    mcq("What is wrong with `r = np.divide(a, b, where=b != 0)` (no `out=`)?",
        ["Where b == 0, r holds leftover values from uninitialised memory",
         "Where b == 0, r holds NaN, which then spreads to later sums",
         "Where b == 0, the division still runs and raises an error",
         "Where b == 0, r holds 0, which hides the missing divisions"], 0,
        "where= skips positions. What is in the skipped slots?",
        "Without out=, NumPy allocates a fresh (np.empty-like) result and never writes the skipped positions. Always pair where= with out=np.zeros_like(a) (or another default). The leftovers can happen to be zeros in a quick test, which hides the bug.",
        topic="inplace", level=4),
    out(C("""
        import numpy as np
        x = np.arange(4.0)
        y = x[::2]
        np.exp(y, out=y)
        print(x)
        """),
        ["[1.        1.        7.3890561 3.       ]", "[0. 1. 2. 3.]",
         "[ 1.          2.71828183  7.3890561  20.08553692]", "ValueError"], 0,
        "y is a view on every second element of x.",
        "Writing the result into the view y changes x at positions 0 and 2 only: exp(0) = 1, exp(2) ~ 7.389.",
        topic="inplace", level=4),

    # ------------------------------------------------------------------ precision
    tf("In NumPy, `np.float64(0.1) + np.float64(0.2) == 0.3` is False, just like in plain Python.", True,
       "NumPy uses the same IEEE 754 doubles.",
       "0.1 and 0.2 are not exactly representable in binary, so the sum is 0.30000000000000004. Compare floats with a tolerance.",
       topic="precision", level=1),
    out(C("""
        import numpy as np
        print(0.1 + 0.2 == 0.3, np.isclose(0.1 + 0.2, 0.3))
        """),
        ["False True", "True True", "False False", "True False"], 0,
        "isclose allows a tiny tolerance.",
        "== demands exact bits; np.isclose checks |a - b| <= atol + rtol * |b| (defaults 1e-8 and 1e-5).",
        topic="precision", level=2),
    out(C("""
        import numpy as np
        a = np.array([1.0, 2.0])
        b = a + 1e-9
        print((a == b).all(), np.allclose(a, b))
        """),
        ["False True", "True True", "False False", "True False"], 0,
        "allclose is isclose(...).all().",
        "Tiny differences break ==. allclose returns one True if every pair is within tolerance; use it in tests.",
        analogy="Like assertEquals(expected, actual, delta) for doubles in JUnit.",
        topic="precision", level=2),
    out(C("""
        import numpy as np
        a = np.array([127], dtype=np.int8)
        print(a + 1)
        """),
        ["[-128]", "[128]", "OverflowError", "[127]"], 0,
        "int8 holds -128..127.",
        "Array integer arithmetic wraps around silently: 127 + 1 overflows to -128. No error, no warning.",
        diagram="""
int8 is a ring:   ... 126  127 | -128 -127 ...
                            +1 wraps here
""",
        topic="precision", level=2),
    mcq("Why should you never test floats with `==` in ML code (e.g. `if loss == 0.3`)?",
        ["Rounding makes results that should be equal differ slightly",
         "Comparing floats with == raises a TypeError in NumPy",
         "Comparing floats with == is far slower than np.isclose",
         "Comparing floats with == ignores the digits after the point"], 0,
        "Think 0.1 + 0.2.",
        "Different operation orders give slightly different results. Use np.isclose / np.allclose or compare with a tolerance.",
        topic="precision", level=2),
    ask("What is element 3 of the arange grid, and does it equal 0.3?", C("""
        import numpy as np
        print(np.arange(0, 1, 0.1)[3], np.arange(0, 1, 0.1)[3] == 0.3)
        """),
        ["0.30000000000000004 False", "0.3 True", "0.3 False", "0.30000000000000004 True"], 0,
        "arange computes start + i * step.",
        "3 * 0.1 = 0.30000000000000004 in floating point, so == 0.3 fails. Filtering with x == 0.3 on such grids silently matches nothing.",
        topic="precision", level=3),
    out(C("""
        import numpy as np
        print(np.array([2**62]) * 4)
        print(np.float32(16777217))
        """),
        ["[0]\n16777216.0", "[18446744073709551616]\n16777217.0", "OverflowError\n", "[0]\n16777217.0"], 0,
        "int64 wraps modulo 2**64; float32 has a 24-bit mantissa.",
        "2**62 * 4 = 2**64, which wraps to 0 in int64. float32 cannot represent 2**24 + 1, so it rounds to 16777216.",
        topic="precision", level=3),
    ask("What does np.isclose say about 1e-10 vs 2e-10?", C("""
        import numpy as np
        print(np.isclose(1e-10, 2e-10), np.isclose(1e-10, 2e-10, atol=0))
        """),
        ["True False", "False False", "True True", "False True"], 0,
        "The default atol is 1e-8, much bigger than these numbers.",
        "|1e-10 - 2e-10| = 1e-10 <= atol (1e-8), so the default says 'close' even though one is double the other. "
        "For tiny values set atol=0 (or scale your data).",
        topic="precision", level=3),
    tf("`np.int8(127) + np.int8(1)` on scalars gives -128 and emits a RuntimeWarning about overflow.", True,
       "Scalar and array integer overflow are reported differently.",
       "NumPy scalar integer arithmetic warns on overflow (and still wraps to -128); array arithmetic wraps silently.",
       code=C("""
           import numpy as np
           import warnings
           warnings.simplefilter("ignore")
           print(np.int8(127) + np.int8(1))
           """),
       topic="precision", level=3),
    out(C("""
        import numpy as np
        print(np.isclose(100, 101, rtol=0.00995, atol=0), np.isclose(101, 100, rtol=0.00995, atol=0))
        """),
        ["True False", "True True", "False False", "False True"], 0,
        "The tolerance is relative to the SECOND argument only.",
        "isclose(a, b) checks |a - b| <= rtol * |b|. With b = 101 the tolerance is 1.005 (pass); with b = 100 it is 0.995 (fail). "
        "isclose is not symmetric; math.isclose uses max(|a|, |b|) instead.",
        topic="precision", level=4),
    out(C("""
        import numpy as np
        x = np.array([1e16])
        print(x + 1 - 1e16, x - 1e16 + 1)
        """),
        ["[0.] [1.]", "[1.] [1.]", "[0.] [0.]", "[1.] [0.]"], 0,
        "Floating-point addition is not associative.",
        "At 1e16 the gap between doubles is 2, so 1e16 + 1 rounds back to 1e16. Order of operations changes the result, "
        "which is why parallel GPU sums are not bit-for-bit reproducible.",
        topic="precision", level=4),
    out(C("""
        import numpy as np
        eps = np.finfo(np.float32).eps
        print(eps, np.float32(1) + np.float32(1e-8) == 1)
        """),
        ["1.1920929e-07 True", "2.220446049250313e-16 True", "1.1920929e-07 False", "1e-08 False"], 0,
        "eps is the gap between 1.0 and the next representable float.",
        "float32 eps is 2**-23 ~ 1.19e-7. Adding 1e-8 to 1 is below half that gap, so it disappears. float64 eps is 2.2e-16.",
        topic="precision", level=4),

    # ------------------------------------------------------------------ random
    mcq("Why do ML notebooks set a random seed, e.g. `rng = np.random.default_rng(42)`?",
        ["So every run draws the same numbers and can be repeated",
         "So every run draws better spread and less biased numbers",
         "So every run draws its numbers faster than without a seed",
         "So every run draws new numbers that nobody can predict"], 0,
        "Without a seed, what changes when you restart the notebook?",
        "A seed fixes the starting point of the pseudo-random sequence, so splits, initial weights and shuffles repeat exactly.",
        topic="random", level=1),
    out(C("""
        import numpy as np
        rng = np.random.default_rng(0)
        r = rng.integers(1, 7, size=1000)
        print(r.min(), r.max())
        """),
        ["1 6", "1 7", "0 6", "0 7"], 0,
        "The high value is exclusive, like range().",
        "rng.integers(1, 7) draws from 1..6 (dice rolls). With 1000 draws both ends appear.",
        topic="random", level=1),
    ask("What can you say about `rng.random(3)`?",
        C("""
        import numpy as np
        rng = np.random.default_rng(1)
        x = rng.random(3)
        print(x.shape, ((x >= 0) & (x < 1)).all())
        """),
        ["Shape (3,), every value in [0, 1)", "Shape (3,), values in [0, 3)", "Shape (1, 3), values in [-1, 1]",
         "One float, between 0 and 3"], 0,
        "Look at the check in the code: which end of the range is left out?",
        "rng.random(size) returns floats uniform on [0, 1): 0 included, 1 excluded.",
        topic="random", level=2),
    out(C("""
        import numpy as np
        rng = np.random.default_rng(0)
        x = rng.normal(loc=5, scale=2, size=100_000)
        print(round(x.mean()), round(x.std()))
        """),
        ["5 2", "0 1", "5 4", "2 5"], 0,
        "loc is the mean and scale is the standard deviation.",
        "normal(loc, scale) samples a bell curve centred at loc with spread scale. With 100k samples the estimates are very close.",
        topic="random", level=2),
    out(C("""
        import numpy as np
        rng = np.random.default_rng(0)
        print(np.sort(rng.choice(5, size=5, replace=False)))
        """),
        ["[0 1 2 3 4]", "[0 0 1 3 4]", "[1 2 3 4 5]", "ValueError"], 0,
        "Without replacement, nothing can repeat.",
        "Choosing 5 of 0..4 without replacement must pick each exactly once, so the sorted result is all of them (a shuffle).",
        topic="random", level=2),
    out(C("""
        import numpy as np
        rng = np.random.default_rng(0)
        a = np.arange(5)
        r = rng.shuffle(a)
        p = rng.permutation(5)
        print(r, np.sort(a), np.sort(p))
        """),
        ["None [0 1 2 3 4] [0 1 2 3 4]", "[0 1 2 3 4] [0 1 2 3 4] [0 1 2 3 4]", "None [0 1 2 3 4] None",
         "[4 2 0 1 3] [0 1 2 3 4] [0 1 2 3 4]"], 0,
        "One shuffles in place, the other returns a new array.",
        "rng.shuffle(a) shuffles a itself and returns None. rng.permutation returns a shuffled copy. "
        "Either way the values are unchanged, only their order.",
        topic="random", level=2),
    ask("After the shared permutation, are the samples still matched with their labels?", C("""
        import numpy as np
        rng = np.random.default_rng(0)
        X = np.arange(10).reshape(5, 2)
        y = X[:, 0] * 10
        idx = rng.permutation(len(X))
        Xs, ys = X[idx], y[idx]
        print((Xs[:, 0] * 10 == ys).all())
        """),
        ["True", "False", "IndexError", "It depends on the seed"], 0,
        "Both arrays are reordered with the SAME index array.",
        "One permutation applied to both X and y keeps every sample matched with its label. Shuffling X and y "
        "separately would scramble the labels.",
        topic="random", level=3),
    ask("Does drawing all at once match drawing one at a time from the same seed?",
        C("""
        import numpy as np
        a = np.random.default_rng(7).random(3)
        rng = np.random.default_rng(7)
        b = np.array([rng.random() for _ in range(3)])
        print(np.array_equal(a, b))
        """),
        ["Yes: the generator produces the same stream either way", "No: batch draws use a different algorithm",
         "No: the second generator is reseeded on every call", "It is random each run"], 0,
        "How far does the generator's state move with each number drawn?",
        "A Generator is a deterministic stream: three single draws consume the same numbers as one draw of size 3. "
        "Any extra call in between, though, shifts everything after it.",
        topic="random", level=3),
    mcq("A data pipeline creates `rng = np.random.default_rng(0)` inside a function called once per batch. What goes wrong?",
        ["Every batch gets the same numbers, so the same augmentations",
         "Every batch gets correlated numbers, since 0 is a weak seed",
         "The second call raises, since a seed can be used only once",
         "Batches get new numbers, but only after the first epoch"], 0,
        "What state does a freshly seeded generator start in?",
        "Re-creating the generator with the same seed restarts the same sequence each time. Create it once and pass it "
        "around, or derive child generators with rng.spawn / SeedSequence.",
        topic="random", level=3),
    mcq("You start 8 worker processes for a simulation. What is the recommended way to give each its own random stream?",
        ["Spawn one child seed per worker from a single SeedSequence",
         "Use default_rng(42) in each worker so that runs repeat",
         "Create one Generator and send a copy of it to each worker",
         "Seed each worker with the current time in whole seconds"], 0,
        "You want independent AND reproducible streams.",
        "np.random.SeedSequence(42).spawn(8) produces statistically independent child seeds from one root seed; build a Generator from each. The run is reproducible and workers don't share or correlate streams. Identical seeds, a copied Generator or the same clock second would make every worker do the same thing.",
        topic="random", level=4),
    out(C("""
        import numpy as np
        rng = np.random.default_rng(0)
        print(rng.integers(0, 2, size=10_000).max(), rng.integers(0, 2, size=10_000, endpoint=True).max())
        """),
        ["1 2", "2 2", "1 1", "0 1"], 0,
        "endpoint=True makes the high value inclusive.",
        "By default integers(low, high) excludes high, so the max is 1. endpoint=True includes it, so 2 appears.",
        topic="random", level=4),
    tf("Two Generators created with `default_rng(0)` on different machines with the same NumPy version produce the same numbers.", True,
       "The algorithm (PCG64) is fully specified.",
       "Bit generators are deterministic and platform-independent for a given NumPy version. NumPy does not promise "
       "the same streams across major versions for every distribution method, so pin versions for exact reproducibility.",
       topic="random", level=4),

    # ------------------------------------------------------------------ ml-idioms
    out(C("""
        import numpy as np
        y_true = np.array([1, 0, 1, 1])
        y_pred = np.array([1, 0, 0, 1])
        print((y_true == y_pred).mean())
        """),
        ["0.75", "3", "0.25", "[ True  True False  True]"], 0,
        "The mean of booleans is the fraction of Trues.",
        "3 of 4 predictions match, so accuracy = 0.75. mean() of a mask is the standard accuracy one-liner.",
        topic="ml-idioms", level=1),
    out(C("""
        import numpy as np
        x = np.array([10.0, 20.0, 30.0])
        print((x - x.min()) / (x.max() - x.min()))
        """),
        ["[0.  0.5 1. ]", "[10. 20. 30.]", "[-1.  0.  1.]", "[0.33 0.67 1.  ]"], 0,
        "Shift so the min is 0, then scale so the max is 1.",
        "Min-max scaling: (x - 10) / 20 gives 0, 0.5, 1.",
        topic="ml-idioms", level=2),
    ask("After standardising, what are the column means and stds?", C("""
        import numpy as np
        rng = np.random.default_rng(0)
        X = rng.normal(50, 10, size=(100, 3))
        Z = (X - X.mean(axis=0)) / X.std(axis=0)
        print(np.allclose(Z.mean(axis=0), 0), np.allclose(Z.std(axis=0), 1))
        """),
        ["True True", "True False", "False True", "ValueError"], 0,
        "axis=0 gives one mean and std per feature (column).",
        "Standardising per column gives every feature mean 0 and std 1. The (3,) stats broadcast across the 100 rows.",
        topic="ml-idioms", level=2),
    out(C("""
        import numpy as np
        y = np.array([0, 2, 1])
        print(np.eye(3)[y])
        """),
        ["[[1. 0. 0.]\n [0. 0. 1.]\n [0. 1. 0.]]", "[[1. 0. 0.]\n [0. 1. 0.]\n [0. 0. 1.]]", "[0. 2. 1.]",
         "[[0. 0. 1.]\n [1. 0. 0.]\n [0. 1. 0.]]"], 0,
        "Row k of the identity matrix is the one-hot vector for class k.",
        "Fancy indexing the rows of eye(3) with the labels picks one identity row per label: one-hot encoding.",
        diagram="""
np.eye(3)        y = [0, 2, 1]
row 0 [1 0 0] <- label 0
row 1 [0 1 0] <- label 1
row 2 [0 0 1] <- label 2
""",
        topic="ml-idioms", level=2),
    ask("What does dividing each row by its norm do?",
        C("""
        import numpy as np
        X = np.array([[3.0, 4.0], [1.0, 0.0]])
        U = X / np.linalg.norm(X, axis=1, keepdims=True)
        print(U)
        print(np.linalg.norm(U, axis=1))
        """),
        ["Makes every row a unit vector (length 1) while keeping its direction", "Makes every column sum to 1",
         "Standardises each column to mean 0", "Raises, because the shapes (2, 2) and (2, 1) don't broadcast"], 0,
        "keepdims makes the norms a (2, 1) column.",
        "Each row is divided by its own length, so rows become unit vectors: [0.6 0.8] and [1 0]. After this, "
        "cosine similarity is just a dot product.",
        topic="ml-idioms", level=2),
    ask("What does the broadcast comparison produce?", C("""
        import numpy as np
        y = np.array([2, 0, 1])
        print((y[:, None] == np.arange(3)).astype(int))
        """),
        ["[[0 0 1]\n [1 0 0]\n [0 1 0]]", "[[1 0 0]\n [0 1 0]\n [0 0 1]]", "[0 0 1 1 0 0 0 1 0]", "ValueError"], 0,
        "(3, 1) compared with (3,) broadcasts to a 3x3 table.",
        "Row i, column j is True where y[i] == j: one-hot encoding by broadcasting, no loop and no identity matrix.",
        topic="ml-idioms", level=3),
    out(C("""
        import numpy as np
        logits = np.array([[1.0, 2.0, 3.0], [1.0, 1.0, 1.0]])
        e = np.exp(logits - logits.max(axis=1, keepdims=True))
        p = e / e.sum(axis=1, keepdims=True)
        print(p.sum(axis=1), p.argmax(axis=1), round(p[1, 0], 4))
        """),
        ["[1. 1.] [2 0] 0.3333", "[1. 1.] [2 2] 0.3333", "[6. 3.] [2 0] 1.0", "[1. 1.] [2 0] 0.0"], 0,
        "Softmax rows sum to 1; ties go to the first index.",
        "Each row is a probability distribution (sums to 1). Row 0 is most confident in class 2. Row 1 is uniform "
        "(1/3 each) and argmax returns the first maximum, index 0.",
        topic="ml-idioms", level=3),
    out(C("""
        import numpy as np
        logits = np.array([[1.0, 2.0, 3.0], [3.0, 1.0, 1.0], [0.0, 0.0, 5.0]])
        e = np.exp(logits)
        p = e / e.sum(axis=1)
        print(np.allclose(p.sum(axis=1), 1))
        """),
        ["False", "True", "ValueError", "nan"], 0,
        "e.sum(axis=1) has shape (3,). Which axis does it line up with?",
        "Without keepdims the (3,) row sums broadcast across COLUMNS, so element [i, j] is divided by the sum of row j. "
        "With a square batch there is no error, just wrong probabilities. Always use keepdims=True.",
        diagram="""
e          (3, 3)
row sums   (3,)  -> lined up as (1, 3): one per COLUMN
p[i, j] = e[i, j] / rowsum[j]     wrong!
keepdims   (3, 1): p[i, j] = e[i, j] / rowsum[i]
""",
        topic="ml-idioms", level=3),
    out(C("""
        import numpy as np
        a = np.array([1.0, 0.0])
        b = np.array([1.0, 1.0])
        cos = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
        print(round(cos, 4))
        """),
        ["0.7071", "1.0", "0.5", "1.4142"], 0,
        "cos = dot / (length x length).",
        "a . b = 1, |a| = 1, |b| = sqrt(2), so cos = 1/sqrt(2) ~ 0.7071: a 45 degree angle.",
        topic="ml-idioms", level=3),
    ask("What shape is the pairwise distance matrix?",
        C("""
        import numpy as np
        A = np.ones((5, 3))
        B = np.zeros((4, 3))
        D = np.linalg.norm(A[:, None, :] - B[None, :, :], axis=-1)
        print(D.shape, round(D[0, 0], 4))
        """),
        ["(5, 4), and D[0, 0] = 1.7321", "(5, 3), and D[0, 0] = 3.0", "(4, 5), and D[0, 0] = 1.7321", "(5, 4, 3), and D[0, 0] = 1.0"], 0,
        "(5, 1, 3) - (1, 4, 3) -> (5, 4, 3); then norm over the last axis.",
        "Broadcasting builds every A-row minus B-row pair (5, 4, 3); the norm over the features gives a (5, 4) matrix. "
        "D[0, 0] = |(1, 1, 1)| = sqrt(3).",
        diagram="""
A[:, None, :]  (5, 1, 3)
B[None, :, :]  (1, 4, 3)
difference     (5, 4, 3)
norm(axis=-1)  (5, 4)    D[i, j] = |A[i] - B[j]|
""",
        topic="ml-idioms", level=3),
    out(C("""
        import numpy as np
        probs = np.array([0.1, 0.5, 0.15, 0.25])
        print(np.argsort(probs)[::-1][:2])
        """),
        ["[1 3]", "[0 2]", "[0.5  0.25]", "[3 1]"], 0,
        "argsort is ascending; reverse it for the best first.",
        "Ascending order of indexes is [0 2 3 1]; reversed it is [1 3 2 0]; the top 2 classes are 1 and 3.",
        topic="ml-idioms", level=3),
    mcq("You standardise features before a train/test split, using the mean and std of ALL the data. What is the problem?",
        ["Test-set statistics leak into the training features",
         "Test-set features end up scaled twice by the same mean",
         "Training features lose their units, so the model can't fit",
         "Training needs ddof=1, while the test set needs ddof=0"], 0,
        "In production, what would you know about future rows?",
        "This is data leakage: the test set must act like unseen data, but here it influences training. Compute the mean and std on train only, then reuse those exact numbers on test.",
        topic="ml-idioms", level=3),
    ask("What shapes do the batched attention-score computations give?",
        C("""
        import numpy as np
        Q = np.ones((2, 4, 8))
        K = np.ones((2, 4, 8))
        S = Q @ K.transpose(0, 2, 1)
        S2 = np.einsum("bqd,bkd->bqk", Q, K)
        print(S.shape, np.array_equal(S, S2), S[0, 0, 0])
        """),
        ["(2, 4, 4), equal, 8.0", "(2, 8, 8), equal, 4.0", "(2, 4, 4), not equal, 8.0", "(4, 4), equal, 16.0"], 0,
        "Transpose only the last two axes of K: (2, 8, 4).",
        "(2, 4, 8) @ (2, 8, 4) -> (2, 4, 4): one query-by-key score matrix per batch item. Each score is a dot of two "
        "8-dim ones vectors = 8. The einsum writes the same thing explicitly.",
        topic="ml-idioms", level=4),
    ask("What do the expanded formula and the direct formula give for the squared distance?", C("""
        import numpy as np
        X = np.array([[1e8 + 1.0, 1e8], [1e8, 1e8 + 1.0]])
        sq = (X ** 2).sum(axis=1)
        D2 = sq[:, None] + sq[None, :] - 2 * X @ X.T
        print(D2[0, 1], ((X[0] - X[1]) ** 2).sum())
        """),
        ["0.0 2.0", "2.0 2.0", "-2.0 2.0", "0.0 0.0"], 0,
        "The expansion subtracts two huge, nearly equal numbers.",
        "|a|^2 + |b|^2 - 2a.b is fast (one matmul) but each term is ~4e16 here, where float64 spacing is 8, so the true "
        "answer 2 is lost. Centre the data first, and clip at 0 before sqrt because results can even go negative.",
        topic="ml-idioms", level=4),
    out(C("""
        import numpy as np
        logits = np.array([2.0, 1.0, 0.1])
        p = np.exp(logits) / np.exp(logits).sum()
        print(np.argmax(p) == np.argmax(logits), np.allclose(p, np.exp(logits - 5) / np.exp(logits - 5).sum()))
        """),
        ["True True", "True False", "False True", "False False"], 0,
        "exp is increasing, and softmax(x) = softmax(x + c).",
        "Because exp preserves order, argmax(softmax) = argmax(logits): you can skip softmax at prediction time. "
        "Shifting all logits by a constant leaves softmax unchanged, which is the basis of the max-subtraction trick.",
        topic="ml-idioms", level=4),

    # ------------------------------------------------------------------ stability
    out(C("""
        import numpy as np
        x = np.array([1000.0, 1001.0])
        with np.errstate(over="ignore", invalid="ignore"):
            naive = np.exp(x) / np.exp(x).sum()
        stable = np.exp(x - x.max()) / np.exp(x - x.max()).sum()
        print(naive, stable)
        """),
        ["[nan nan] [0.26894142 0.73105858]", "[0.26894142 0.73105858] [0.26894142 0.73105858]",
         "[inf inf] [0.26894142 0.73105858]", "[0. 1.] [0.26894142 0.73105858]"], 0,
        "exp(1000) is far beyond the largest float64 (~1.8e308).",
        "exp overflows to inf, and inf / inf = nan. Subtracting the max first makes the largest exponent exp(0) = 1, "
        "so nothing overflows and the answer is unchanged.",
        topic="stability", level=3),
    mcq("Why is subtracting the max before softmax safe, i.e. why doesn't it change the answer?",
        ["The factor exp(-max) appears above and below, so it cancels",
         "The largest element becomes 0, so it drops out of the sum",
         "The shift changes the result by less than rounding error",
         "The identity exp(x - max) = exp(x) - exp(max) keeps the order"], 0,
        "Use the rule for exponents to split exp(x_i - max).",
        "exp(x_i - c) = exp(x_i) * exp(-c), so every term in the numerator and denominator gets the same factor exp(-c), which cancels for any constant c. Choosing c = max(x) keeps every exponent <= 0, so nothing overflows and at least one term is exactly 1.",
        topic="stability", level=3),
    out(C("""
        import numpy as np
        x = np.array([1000.0, 1000.0])
        with np.errstate(over="ignore"):
            print(np.log(np.sum(np.exp(x))))
        m = x.max()
        print(m + np.log(np.sum(np.exp(x - m))))
        """),
        ["inf\n1000.6931471805599", "1000.6931471805599\n1000.6931471805599", "nan\n1000.0", "inf\n1000.0"], 0,
        "log(e^1000 + e^1000) = 1000 + log 2.",
        "The naive log-sum-exp overflows. Factoring out the max gives m + log(sum(exp(x - m))) = 1000 + log(2). "
        "This logsumexp trick is how cross-entropy is computed from logits.",
        topic="stability", level=3),
    tf("Computing `np.log(p)` for predicted probabilities can return `-inf` when a probability underflows to 0, which then turns the loss into inf or nan.", True,
       "What is log(0)?",
       "log(0) = -inf. That is why losses clip p to [eps, 1 - eps] or, better, compute log-softmax directly from logits.",
       topic="stability", level=3),
    out(C("""
        import numpy as np
        print(np.log(1 + 1e-20), np.log1p(1e-20))
        print(np.exp(1e-20) - 1, np.expm1(1e-20))
        """),
        ["0.0 1e-20\n0.0 1e-20", "1e-20 1e-20\n1e-20 1e-20", "0.0 0.0\n0.0 0.0", "1e-20 0.0\n1e-20 0.0"], 0,
        "1 + 1e-20 is exactly 1.0 in float64.",
        "The tiny value is lost when added to 1 before log is applied. log1p and expm1 compute log(1 + x) and exp(x) - 1 "
        "accurately for small x.",
        topic="stability", level=4),
    ask("What do the textbook variance formula and np.var give?", C("""
        import numpy as np
        x = 1e8 + np.array([1.0, 2.0, 3.0, 4.0])
        naive = (x ** 2).mean() - x.mean() ** 2
        print(naive, x.var())
        """),
        ["2.0 1.25", "1.25 1.25", "0.0 1.25", "-2.0 1.25"], 0,
        "E[x^2] - E[x]^2 subtracts two numbers around 1e16.",
        "The textbook formula suffers catastrophic cancellation: both terms are ~1e16, so their tiny difference is "
        "garbage. np.var subtracts the mean first (two-pass), giving the true 1.25.",
        topic="stability", level=4),
    ask("What do sum() and the running cumsum give in float32?", C("""
        import numpy as np
        a = np.ones(2**24 + 10, dtype=np.float32)
        print(a.sum(), a.cumsum()[-1])
        """),
        ["16777226.0 16777216.0", "16777226.0 16777226.0", "16777216.0 16777216.0", "16777216.0 16777226.0"], 0,
        "float32 cannot represent 2**24 + 1.",
        "A running float32 total gets stuck at 2**24 = 16777216, because adding 1 rounds back. np.sum uses pairwise "
        "summation (adds partial sums of similar size), so it stays exact. Accumulate in float64 when unsure.",
        topic="stability", level=4),
    out(C("""
        import numpy as np
        x = np.array([-1000.0, 0.0, 1000.0])
        with np.errstate(over="ignore", divide="ignore"):
            naive = np.log(1 / (1 + np.exp(-x)))
        stable = -np.logaddexp(0, -x)
        print(naive[0], stable[0], np.allclose(naive[1:], stable[1:]))
        """),
        ["-inf -1000.0 True", "-1000.0 -1000.0 True", "nan -1000.0 True", "-inf -inf True"], 0,
        "For x = -1000, exp(1000) overflows, so the sigmoid becomes exactly 0.",
        "log(sigmoid(x)) = -log(1 + e^-x) = -logaddexp(0, -x), which never forms the overflowing value. The naive "
        "form gives -inf at -1000 instead of the correct -1000. This is why frameworks offer 'with logits' losses.",
        topic="stability", level=4),
    mcq("A model trained in float16 suddenly shows `loss = nan`. Which is the most likely cause, and fix?",
        ["Values overflowed float16's small range: keep sums in float32",
         "Negative values don't exist in float16: shift weights above 0",
         "The learning rate is too low for float16: raise it tenfold",
         "The random seed was never set for float16: fix it, then retrain"], 0,
        "What is the largest number float16 can hold?",
        "float16 overflows above about 65,504 to inf, and inf - inf or 0 * inf gives nan. Mixed-precision training keeps master weights and sums in float32, or uses bfloat16 (float32's range with fewer digits). Loss scaling guards the other end, where tiny gradients underflow to 0.",
        topic="stability", level=4),
    mcq("Why do numerically careful libraries compute the norm of a vector without simply doing `np.sqrt(np.sum(x**2))`?",
        ["x**2 can overflow even when the norm itself would fit",
         "np.sqrt loses about half of the digits of its input",
         "np.sum adds in random order, so the norm varies by run",
         "x**2 drops the sign of each x, which the norm needs"], 0,
        "Try x = 1e200.",
        "(1e200)**2 = inf in float64, yet the norm 1e200 is fine; tiny values can underflow to 0 in the same way. Scaling by s = max|x| gives s * sqrt(sum((x/s)**2)), which avoids both (the idea behind hypot).",
        topic="stability", level=4),

    # ------------------------------------------------------------------ extra concept checks
    fill("Which argument of `sum`/`mean`/`max` keeps the reduced axis as size 1 so the result broadcasts back? `____=True`",
         "keepdims",
         "It 'keeps the dimensions'.",
         "keepdims=True turns a (n,) result into (n, 1) (or (1, d)), so X / X.sum(axis=1, keepdims=True) divides each row by its own total.",
         topic="aggregation", level=2),
    fill("Which function keeps values inside a range, e.g. `np.____(p, 1e-7, 1 - 1e-7)` before taking log(p)?", "clip",
         "Like a hair clip holding things in place.",
         "np.clip(x, lo, hi) replaces values below lo with lo and above hi with hi, preventing log(0) = -inf in a loss.",
         topic="compare-where", level=2),
    fill("Which linear-algebra function solves `A @ x = b` for x without computing an inverse? `np.linalg.____(A, b)`",
         "solve",
         "It does exactly what the name says.",
         "np.linalg.solve(A, b) factorises A and back-substitutes: faster and more accurate than inv(A) @ b.",
         topic="linalg", level=3),
    fill("Which Generator method returns a shuffled COPY of `np.arange(n)` (or of an array): `rng.____(n)`?", "permutation",
         "Not shuffle: that one works in place.",
         "rng.permutation(n) returns a new shuffled array; rng.shuffle(a) shuffles a in place and returns None.",
         topic="random", level=2),
    tf("Broadcasting works on any two shapes as long as they have the same total number of elements.", False,
       "The rule is about each axis, not the total.",
       "(2, 3) and (3, 2) both have 6 elements but don't broadcast (3 vs 2 on the last axis). (4, 1) and (3,) have "
       "different sizes but do broadcast, to (4, 3).",
       topic="broadcasting", level=2),
    tf("`a @ b` and `np.matmul(a, b)` are the same operation.", True,
       "@ is an operator that calls a function.",
       "The @ operator calls np.matmul (via __matmul__). np.dot is the one that differs for N-d inputs.",
       topic="linalg", level=2),
    tf("For an int64 array `a`, `a.mean()` returns a float64 even though every element is an integer.", True,
       "What is the mean of 1 and 2?",
       "mean always uses floating point for integer input, so the result is float64 (1.5 for [1, 2]).",
       topic="aggregation", level=1),
    tf("Python loops over NumPy arrays are faster than loops over Python lists, because the data is in an array.", False,
       "Each a[i] in a loop has to create something.",
       "Indexing a NumPy array element by element creates a new NumPy scalar object each time, which is often SLOWER "
       "than reading a list. NumPy is only fast when you hand it the whole array.",
       topic="vectorisation", level=2),

    # ------------------------------------------------------------------ round 2: gentle L1
    out(C("""
        import numpy as np
        print(np.abs(np.array([-3, 2, -1])))
        """),
        ["[3 2 1]", "[-3 2 -1]", "[3 -2 1]", "6"], 0,
        "abs means 'distance from zero'.",
        "np.abs makes every element non-negative and keeps the shape. It's used for errors like the mean absolute "
        "error: np.abs(y_true - y_pred).mean().",
        topic="ufuncs", level=1),
    out(C("""
        import numpy as np
        a = np.array([4, 1, 7])
        print(a.min(), a.argmin())
        """),
        ["1 1", "1 0", "0 1", "4 0"], 0,
        "One gives the value, the other its position (counting from 0).",
        "min() returns the smallest value (1); argmin() returns where it is: index 1. The 'arg' functions answer "
        "'where?', which is how you find the predicted class (argmax) or the nearest neighbour (argmin).",
        analogy="Like SQL's MIN(price) versus asking for the id of the row that has the minimum price.",
        topic="aggregation", level=1),
    ask("What does rounding to one decimal give?", C("""
        import numpy as np
        print(np.round(np.array([1.234, 5.678]), 1))
        """),
        ["[1.2 5.7]", "[1.23 5.68]", "[1. 6.]", "[1.2 5.6]"], 0,
        "The second argument is the number of decimals to keep.",
        "np.round(a, 1) rounds every element to one decimal place: 1.234 -> 1.2, 5.678 -> 5.7. Handy when printing "
        "metrics, but keep full precision for the maths itself.",
        topic="ufuncs", level=1),
    mcq("What does `np.mean([1, 2, 3, 4])` return?",
        ["2.5", "2", "10", "An error, because the input is a list, not an array"], 0,
        "Add them up and divide by how many there are.",
        "NumPy functions accept plain lists and convert them to arrays first. The mean is 10 / 4 = 2.5, and it's a "
        "float even though the inputs are integers.",
        topic="aggregation", level=1),
    tf("`np.sum(a)` and `a.sum()` give the same result for a NumPy array `a`.", True,
       "One is a function, the other a method.",
       "Most reductions exist both as a function (np.sum, np.mean, np.max) and as a method (a.sum(), ...). They do "
       "the same thing; the function form also works on lists.",
       topic="aggregation", level=1),
    fill("Which method returns the position of the largest value in a 1D array of class scores: `scores.____()`?", "argmax",
         "arg + the word for 'largest'.",
         "scores.argmax() returns the index of the biggest score, i.e. the predicted class. scores.max() would "
         "return the score itself.",
         topic="ml-idioms", level=1),
    mcq("A model's weights are a (3,) array `w` and one input is a (3,) array `x`. Which expression gives the model's "
        "prediction `w1*x1 + w2*x2 + w3*x3`?",
        ["w @ x", "w * x", "w + x", "np.max(w * x)"], 0,
        "You want ONE number: multiply pairwise, then add up.",
        "w @ x (the dot product) multiplies matching elements and sums them: one number. w * x gives the three "
        "products without adding them. This dot product is the heart of every linear model and neuron.",
        topic="ml-numpy", level=1),
    out(C("""
        import numpy as np
        y_true = np.array([3.0, 5.0])
        y_pred = np.array([2.0, 7.0])
        print(((y_true - y_pred) ** 2).mean())
        """),
        ["2.5", "5.0", "1.5", "-1.0"], 0,
        "Subtract, square, then average.",
        "Errors are 1 and -2; squared 1 and 4; mean 2.5. This is the mean squared error (MSE), the standard "
        "regression loss, in one line of NumPy.",
        topic="ml-numpy", level=1),

    # ------------------------------------------------------------------ round 2 depth: linalg / einsum
    ask("What shape are the attention scores from this einsum?", C("""
        import numpy as np
        Q = np.ones((2, 4, 8))    # (batch, queries, dim)
        K = np.ones((2, 6, 8))    # (batch, keys, dim)
        print(np.einsum("bqd,bkd->bqk", Q, K).shape)
        """),
        ["(2, 4, 6)", "(2, 6, 4)", "(2, 4, 8)", "(4, 6)"], 0,
        "Letters missing from the output are summed over.",
        "d appears in both inputs but not in the output, so it is contracted; b, q, k are kept in that order. "
        "It's Q @ K.transpose(0, 2, 1) written so the shapes document themselves. Swapping to 'bkd,bqd->bqk' "
        "would still run, which is why einsum strings deserve a shape assert in tests.",
        diagram=C("""
            Q : b q d    (2, 4, 8)
            K : b k d    (2, 6, 8)
            d in both inputs, not in output -> summed
            out: b q k   (2, 4, 6)
            """),
        topic="linalg", level=3),
    ask("What do the three einsum calls return?", C("""
        import numpy as np
        A = np.arange(4).reshape(2, 2)
        print(np.einsum("ii", A), np.einsum("ij->ji", A).tolist(), np.einsum("ij->", A))
        """),
        ["3 [[0, 2], [1, 3]] 6", "[0 3] [[0, 1], [2, 3]] 6", "3 [[0, 1], [2, 3]] 3", "6 [[0, 2], [1, 3]] 3"], 0,
        "Which letters are missing after the arrow? With no arrow, a repeated letter is summed.",
        "'ii' sums the diagonal (trace: 0 + 3). 'ij->ji' reorders axes (transpose). 'ij->' drops both indices, "
        "so it sums every element (6). One notation covers trace, transpose, sums, dot, outer and batched matmul.",
        topic="linalg", level=3),
    out(C("""
        import numpy as np
        a = np.ones((2, 3, 4))
        b = np.ones((2, 4, 5))
        try:
            print((a * b).shape)
        except ValueError:
            print("ValueError")
        print((a @ b).shape)
        """),
        ["ValueError\n(2, 3, 5)", "(2, 3, 5)\n(2, 3, 5)", "ValueError\nValueError", "(2, 3, 4)\n(2, 3, 5)"], 0,
        "* needs broadcastable shapes; @ needs matching inner dimensions.",
        "a * b is element-wise: (2, 3, 4) vs (2, 4, 5) fails on the last two axes. a @ b treats the leading axis "
        "as a batch and multiplies (3, 4) @ (4, 5) for each: (2, 3, 5). If * had happened to broadcast, you'd get "
        "a wrong result with no error, the dangerous case.",
        topic="linalg", level=3),
    ask("What shape does `@` give for a batch of sequences times one weight matrix?", C("""
        import numpy as np
        X = np.ones((32, 10, 16))   # (batch, tokens, features)
        W = np.ones((16, 64))
        print((X @ W).shape)
        """),
        ["(32, 10, 64)", "(32, 64)", "ValueError", "(32, 10, 16)"], 0,
        "@ works on the last two axes of X. What happens to the first one?",
        "matmul treats W as (1, 16, 64) and broadcasts it over the 32 batch items: every token's 16 features are "
        "projected to 64. This is exactly a Linear layer applied to a sequence. No loop, no reshape needed.",
        topic="linalg", level=3),
    ask("For two (n, d) arrays of embeddings A and B, which computes the n row-by-row dot products (a_i . b_i) without building an n x n matrix?",
        None,
        ["np.einsum('ij,ij->i', A, B)", "A @ B.T", "np.dot(A, B.T).diagonal()", "(A @ B).sum(axis=1)"], 0,
        "How many numbers does each expression compute before it returns n of them?",
        "einsum('ij,ij->i') (or (A * B).sum(axis=1)) does O(n*d) work. A @ B.T computes all n^2 pairs and the "
        "diagonal throws away all but n, a huge waste for big n. A @ B fails unless d == n.",
        topic="linalg", level=3),

    # ------------------------------------------------------------------ round 2 depth: broadcasting
    ask("x is a batch of images in NCHW layout, shape (8, 3, 4, 4). Which line subtracts the per-channel mean?", C("""
        import numpy as np
        x = np.ones((8, 3, 4, 4))   # (batch, channels, height, width)
        """),
        ["x - x.mean(axis=(0, 2, 3), keepdims=True)",
         "x - x.mean(axis=(0, 1), keepdims=True)",
         "x - x.mean(axis=1, keepdims=True)",
         "x - x.mean(axis=(0, 2, 3))"], 0,
        "How many numbers should the mean have, and which axis must they line up with?",
        "Without keepdims the mean has shape (3,) and broadcasts against the LAST axis (width 4): ValueError, or a silent bug when width happens to be 3. keepdims=True gives (1, 3, 1, 1), which lines up with channels. The axes you name are the ones averaged away, so naming axis 1 removes the channels. In NHWC layout the plain (3,) mean would work, because channels are last.",
        diagram=C("""
            x       : 8  3  4  4     (N, C, H, W)
            mean    :       3        no keepdims -> lines up with W
            keepdims: 1  3  1  1     lines up with C
            """),
        topic="broadcasting", level=3),
    ask("What does normalising each column over the batch give?", C("""
        import numpy as np
        X = np.array([[1.0, 2.0], [3.0, 6.0]])
        eps = 1e-5
        Xn = (X - X.mean(axis=0)) / np.sqrt(X.var(axis=0) + eps)
        print(np.round(Xn, 3).tolist())
        """),
        ["[[-1.0, -1.0], [1.0, 1.0]]", "[[-0.707, -0.707], [0.707, 0.707]]",
         "[[-1.0, 1.0], [-1.0, 1.0]]", "[[0.0, 0.0], [1.0, 1.0]]"], 0,
        "This is batch normalisation by hand: each column is normalised over the batch.",
        "Column means 2 and 4, variances 1 and 4, so each column becomes -1, +1 (eps barely matters). axis=0 means "
        "'over the batch', one statistic per feature; LayerNorm would use axis=1, one per sample. "
        "-0.707 is what you get with the ddof=1 std, which batch norm does not use.",
        diagram=C("""
                      feat0  feat1
            sample0     1      2      axis=0 (batch norm):
            sample1     3      6        one mean per column
            axis=1 (layer norm): one mean per row
            """),
        topic="broadcasting", level=3),
    tf("For `a` of shape (n, 1) and `b` of shape (m,), `a - b` has shape (n, m) and allocates n*m elements even though neither input is copied.",
       True,
       "Broadcasting saves the input copies, not the output.",
       "The inputs are stretched virtually with stride 0, but the RESULT is a real (n, m) array. That's why "
       "pairwise distance matrices for large n and m run out of memory and must be computed in chunks.",
       topic="broadcasting", level=3),

    # ------------------------------------------------------------------ round 2 depth: sorting
    ask("Which indexes does argpartition return for the top 3, and in what order?", C("""
        import numpy as np
        a = np.array([5, 9, 1, 7, 3])
        print(np.argpartition(a, -3)[-3:].tolist())
        """),
        ["The indexes of 5, 9 and 7, in no guaranteed order",
         "The indexes of 5, 9 and 7, from largest to smallest",
         "The indexes of 5, 9 and 7, from first to last in a",
         "The indexes of 5, 1 and 3, in no guaranteed order"], 0,
        "How much of the sorting work does a partition skip?",
        "argpartition puts the 3 largest in the last 3 slots but does not sort them. Here it gives [0, 3, 1], which happens to run from smallest to largest, but that is not promised. If you need a ranked top-k, sort just those k afterwards: idx = idx[np.argsort(-a[idx])]. Treating the raw output as ranked is a classic recommender bug.",
        diagram=C("""
            a        : 5  9  1  7  3
            partition: [ 3  1 | 5  7  9 ]   (one possible order)
                        rest  | top 3, NOT sorted
            """),
        topic="sorting", level=3),
    out(C("""
        import numpy as np
        s = np.array([[3, 1, 2], [9, 7, 8]])
        i = np.argsort(s, axis=1)
        print(np.take_along_axis(s, i, axis=1).tolist())
        print(s[i].shape)
        """),
        ["[[1, 2, 3], [7, 8, 9]]\nIndexError", "[[1, 2, 3], [7, 8, 9]]\n(2, 3)",
         "[[1, 2, 3], [7, 8, 9]]\n(2, 3, 3)", "[[3, 1, 2], [9, 7, 8]]\nIndexError"], 0,
        "s[i] uses every entry of i as a ROW number. How many rows does s have?",
        "take_along_axis pairs each row of i with the same row of s: per-row sorting. s[i] instead treats every "
        "entry of i as a row index into s; i contains 2 and s only has rows 0 and 1, so it raises IndexError "
        "(with 3+ rows it would silently return whole rows, shape (2, 3, 3)). Use take_along_axis to apply "
        "per-row argsort/argmax results, e.g. top-k logits per sample.",
        topic="sorting", level=3),
    out(C("""
        import numpy as np
        a = np.array([1, 2, 2, 1])
        print(np.argsort(-a, kind="stable").tolist(), np.argsort(a, kind="stable")[::-1].tolist())
        """),
        ["[1, 2, 0, 3] [2, 1, 3, 0]", "[1, 2, 0, 3] [1, 2, 0, 3]", "[2, 1, 3, 0] [2, 1, 3, 0]",
         "[2, 1, 0, 3] [1, 2, 3, 0]"], 0,
        "Reversing a stable ascending sort also reverses the order of ties.",
        "Sorting -a stably keeps tied items in original order (1 before 2, 0 before 3). Reversing an ascending "
        "stable sort puts later items first among ties. Both are 'descending', but for leaderboards or "
        "deterministic tie-breaking in top-k, only the first keeps first-come order.",
        diagram=C("""
            a = [1, 2, 2, 1]   ties: (1, 2) and (0, 3)
            argsort(-a, stable)      -> 1 2 0 3   ties in order
            argsort(a, stable)[::-1] -> 2 1 3 0   ties reversed
            """),
        topic="sorting", level=4),
    ask("In what order does lexsort put the rows?", C("""
        import numpy as np
        team = np.array(["b", "a", "b", "a"])
        score = np.array([2, 3, 1, 1])
        print(np.lexsort((score, team)).tolist())
        """),
        ["[3, 1, 2, 0]", "[1, 3, 0, 2]", "[2, 3, 0, 1]", "[0, 2, 1, 3]"], 0,
        "Which key decides first: the first one you pass, or the last?",
        "lexsort sorts by team first (the last key), then by score: a/1 (index 3), a/3 (1), b/1 (2), b/2 (0). "
        "Passing the keys in 'natural' order gives the opposite priority, a frequent multi-column sort bug. "
        "It's ORDER BY team, score written backwards.",
        analogy="SQL's ORDER BY team, score, but with the keys listed in reverse.",
        topic="sorting", level=4),

    # ------------------------------------------------------------------ round 2 depth: aggregation
    ask("What is the weighted average?", C("""
        import numpy as np
        print(np.average(np.array([1.0, 2.0, 3.0]), weights=[3, 1, 0]))
        """),
        ["1.25", "2.0", "1.6666666666666667", "5.0"], 0,
        "Weighted sum divided by the sum of the weights.",
        "(1*3 + 2*1 + 3*0) / (3 + 1 + 0) = 5 / 4 = 1.25. np.mean has no weights argument; np.average does. Use it "
        "for sample-weighted metrics or for averaging per-batch losses when the last batch is smaller.",
        topic="aggregation", level=3),
    ask("What shape does argmax with keepdims return?", C("""
        import numpy as np
        a = np.array([[1, 9], [8, 2]])
        print(a.argmax(axis=1, keepdims=True).shape)
        """),
        ["(2, 1)", "(2,)", "(1, 2)", "TypeError: argmax has no keepdims"], 0,
        "keepdims works for arg-reductions too (NumPy 1.22+).",
        "argmax(axis=1, keepdims=True) keeps the reduced axis as size 1, so the result can be fed straight into "
        "np.take_along_axis(a, idx, axis=1) to pick each row's max value.",
        topic="aggregation", level=3),
    out(C("""
        import numpy as np
        h = np.ones(10_000, dtype=np.float16)
        print(h.sum(), np.cumsum(h)[-1])
        """),
        ["10000.0 2048.0", "10000.0 10000.0", "2048.0 2048.0", "inf 2048.0"], 0,
        "float16 can't count past 2048 one at a time; how does sum add things up?",
        "cumsum adds one at a time, and from 2048 on, 2048 + 1 rounds back to 2048 in float16, so it gets stuck. "
        "sum uses pairwise summation (adding blocks of similar size), so the partial sums stay exact. A running "
        "loss total kept in low precision has the same bug: accumulate in float32 or float64.",
        topic="aggregation", level=4),

    # ------------------------------------------------------------------ round 2 depth: compare-where
    ask("Which labels does np.select assign?", C("""
        import numpy as np
        x = np.array([5, 15, 25])
        print(np.select([x > 10, x > 20], ["mid", "high"], default="low"))
        """),
        ["['low' 'mid' 'mid']", "['low' 'mid' 'high']", "['low' 'high' 'high']", "['mid' 'mid' 'high']"], 0,
        "When two conditions are true, which choice does select use?",
        "np.select takes the FIRST true condition, like an if/elif chain. 25 > 10 is checked first, so it's 'mid'. "
        "Order the conditions from most to least specific (x > 20 before x > 10) to get 'high'.",
        analogy="Like a switch with fall-through order or an if/elif chain: the first matching branch wins.",
        topic="compare-where", level=3),
    out(C("""
        import numpy as np
        print(np.clip(np.array([1, 3, 5]), 4, 2))
        """),
        ["[2 2 2]", "[4 4 4]", "[2 3 4]", "ValueError"], 0,
        "clip is minimum(maximum(a, lo), hi).",
        "With lo > hi, every value is first raised to at least 4, then capped at 2: all 2s, with no error. "
        "Swapped bounds (e.g. clip(p, 1 - eps, eps)) silently turn every probability into a constant, so the "
        "loss stops moving and nothing complains.",
        analogy='Like Math.min(Math.max(x, lo), hi) in JavaScript with lo and hi swapped: every input comes out as hi.',
        topic="compare-where", level=4),

    # ------------------------------------------------------------------ round 2 depth: inplace / vectorisation
    ask("What does the overlapping shift assignment leave in x?", C("""
        import numpy as np
        x = np.arange(4)
        x[1:] = x[:-1]
        print(x)
        """),
        ["[0 0 1 2]", "[0 0 0 0]", "[1 2 3 3]", "[0 1 2 3]"], 0,
        "Does NumPy notice that source and destination overlap?",
        "NumPy detects the overlap and copies the source first, so you get a clean shift right. A naive C loop "
        "copying forward would smear x[0] across everything ([0 0 0 0]), the memcpy vs memmove problem. "
        "Handy for rolling buffers, e.g. shifting a window of recent observations.",
        analogy='Like memmove versus memcpy in C: NumPy behaves like memmove and handles overlapping ranges safely.',
        topic="inplace", level=3),
    out(C("""
        import numpy as np
        a = np.arange(4).reshape(2, 2)
        a += a.T
        print(a.tolist())
        """),
        ["[[0, 3], [3, 6]]", "[[0, 3], [5, 6]]", "[[0, 1], [2, 3]]", "ValueError"], 0,
        "a.T is a view of the very buffer being overwritten. Does NumPy notice?",
        "a.T reads the same memory that += writes. NumPy detects the overlap and buffers the input, so you get the "
        "correct symmetric a + a.T. A naive in-place loop would read a[1, 0] AFTER it was updated and produce "
        "[[0, 3], [5, 6]] (very old NumPy versions really did this on big arrays). Correct, but the hidden copy "
        "means it saves no memory; for clarity write a = a + a.T.",
        diagram=C("""
            a = [[0 1]     a.T = [[0 2]    same buffer!
                 [2 3]]           [1 3]]
            naive: a01 = 1+2 = 3, then a10 = 2+3(new) = 5
            NumPy: buffers a.T  -> a10 = 2+1 = 3
            """),
        topic="inplace", level=4),
    out(C("""
        import numpy as np
        a = np.array([1, 2, 3])
        try:
            a *= 0.5
        except Exception as e:
            print(type(e).__name__)
        print(a)
        """),
        ["UFuncTypeError\n[1 2 3]", "[0.5 1.  1.5]", "[0 1 1]", "TypeError\n[0 1 1]"], 0,
        "In-place ops can't change the dtype of the left-hand array.",
        "a *= 0.5 would need to store floats in an int64 array; the same_kind casting rule forbids it, so it raises "
        "UFuncTypeError (a TypeError subclass) and a is untouched. Write a = a * 0.5 or make a float from the start, "
        "e.g. scaling int pixel arrays.",
        topic="inplace", level=3),
    ask("What do the running max and the differences come out as?", C("""
        import numpy as np
        print(np.maximum.accumulate(np.array([1, 3, 2, 5, 4])), np.diff(np.array([1, 4, 9, 16])))
        """),
        ["[1 3 3 5 5] [3 5 7]", "[1 3 2 5 4] [3 5 7]", "[1 3 3 5 5] [1 3 5 7]", "[5 5 5 5 5] [3 5 7]"], 0,
        "accumulate keeps every intermediate result of the reduction.",
        "maximum.accumulate is a running max (e.g. best validation score so far, or drawdown in a time series). "
        "diff gives consecutive differences, one shorter than the input. Both replace Python loops with a "
        "carried state, which plain element-wise ops can't express.",
        topic="vectorisation", level=3),
    mcq("You compute k-NN for 100,000 test points against 1,000,000 training points (float32). Which approach fits in "
        "memory AND stays vectorised?",
        ["Take 1,000 test points at a time and keep each one's top-k neighbours",
         "Build the full distance matrix once, then run argsort along each row",
         "Loop in Python over the test points and over the training points",
         "Wrap the distance function in np.vectorize and call it on all pairs"], 0,
        "How big is a 1e5 x 1e6 float32 matrix?",
        "The full matrix is 1e11 floats = 400 GB. Chunking keeps each block at 1,000 x 1,000,000 x 4 bytes = 4 GB (smaller chunks for less), each still a single matmul; argpartition then finds the top k per point, and only those are stored. A pure Python loop and np.vectorize are both interpreter-speed. It's batching a big SQL export instead of one giant SELECT into memory.",
        analogy="Like paginating a huge query result instead of loading the whole table into RAM at once.",
        topic="vectorisation", level=4),

    # ------------------------------------------------------------------ round 2 depth: precision
    out(C("""
        import numpy as np
        x = np.float32(0.1)
        t = np.float32(0)
        for _ in range(100_000):
            t += x
        print(t, np.full(100_000, 0.1, dtype=np.float32).sum())
        """),
        ["9998.557 10000.001", "10000.0 10000.0", "10000.001 10000.001", "9998.557 9998.557"], 0,
        "A running float32 total grows; each small add gets rounded against it.",
        "Once t is in the thousands, float32's spacing is about 0.001, so every += 0.1 loses a bit and the errors pile "
        "up. np.sum uses pairwise summation, adding similar-sized partial sums, and lands within 0.001. Accumulating "
        "a training loss in a Python loop over float32 values has the same drift; use float64 or np.sum.",
        analogy='Like adding cents to a big running float total in JavaScript: each tiny add gets rounded, and the error compounds.',
        topic="precision", level=3),
    ask("What does the int64 product of 1..25 print?", C("""
        import numpy as np
        print(np.prod(np.arange(1, 26)))
        """),
        ["7034535277573963776", "15511210043330985984000000", "-1", "OverflowError"], 0,
        "25! needs about 84 bits.",
        "25! is about 1.55e25, which doesn't fit in int64 (max about 9.2e18). The product wraps silently, and this "
        "time the wrapped value is even positive, so nothing looks wrong. Use float64 or work in log space "
        "(np.sum(np.log(...))), which is also how likelihoods are multiplied in ML.",
        topic="precision", level=4),
    tf("In float32, `1e8 + 1` equals `1e8`.", True,
       "float32 has about 7 significant decimal digits.",
       "float32 stores integers exactly only up to 2**24 (about 1.7e7). At 1e8 the spacing between floats is 8, so "
       "adding 1 rounds back to 1e8. Large ids, timestamps or counters stored as float32 silently collide.",
       code=C("""
           import numpy as np
           print((np.array([1e8], np.float32) + np.float32(1))[0] == 1e8)
           """),
       topic="precision", level=3),

    # ------------------------------------------------------------------ round 2 depth: stability
    out(C("""
        import numpy as np
        logits = np.array([[2.0, 1.0, 0.0], [0.0, 0.0, 0.0]])
        y = np.array([0, 2])
        m = logits.max(axis=1, keepdims=True)
        log_p = logits - (m + np.log(np.exp(logits - m).sum(axis=1, keepdims=True)))
        loss = -log_p[np.arange(2), y]
        print(np.round(loss, 4).tolist(), round(float(loss.mean()), 4))
        """),
        ["[0.4076, 1.0986] 0.7531", "[0.4076, 0.0] 0.2038", "[1.0986, 0.4076] 0.7531", "[-0.4076, -1.0986] -0.7531"], 0,
        "log_softmax = logits - logsumexp(logits); then pick each row's true class.",
        "Row 1: log-prob of class 0 is 2 - log(e^2 + e^1 + e^0) = -0.4076. Row 2 is uniform over 3 classes: "
        "-log(1/3) = 1.0986 (a loss of ln C means 'knows nothing'). log_p[np.arange(n), y] is the fancy-index "
        "idiom for 'each row's own label'. This is cross-entropy from logits, the stable form frameworks use.",
        topic="stability", level=3),
    mcq("Why do frameworks compute cross-entropy from logits (log-softmax) instead of `np.log(softmax(z))`?",
        ["softmax can underflow to 0, whose log is -inf",
         "softmax can return values above 1, whose log is positive",
         "softmax can return negative values, whose log is NaN",
         "softmax can drop small classes, whose log is missing"], 0,
        "What is softmax of a logit 800 below the max, in float64?",
        "exp(-800) underflows to 0.0, so log(softmax) gives -inf and the loss becomes inf (and the gradient NaN). "
        "log_softmax = z - logsumexp(z) computes the same value directly: -800 - small, perfectly finite. "
        "Same function mathematically, very different numerically.",
        topic="stability", level=3),
    out(C("""
        import numpy as np
        x = np.array([-np.inf, -np.inf])   # every position masked out
        m = x.max()
        with np.errstate(invalid="ignore"):
            print(m + np.log(np.exp(x - m).sum()))
        """),
        ["nan", "-inf", "0.0", "inf"], 0,
        "What is -inf - (-inf)?",
        "The max is -inf, and x - m = -inf - (-inf) = nan, which poisons everything. Mathematically the answer is "
        "-inf, but the max trick breaks when a whole row is masked, e.g. an attention row where every key is "
        "padding. Real implementations replace a -inf max by 0 (or guard fully masked rows) before subtracting.",
        diagram=C("""
            x       = [-inf, -inf]
            m       = max(x) = -inf
            x - m   = -inf - (-inf) = nan
            exp/sum/log of nan      = nan
            """),
        topic="stability", level=4),
    out(C("""
        import numpy as np
        z = np.array([-1000.0, 0.0, 1000.0])   # logits
        y = np.array([1.0, 1.0, 0.0])          # labels
        stable = np.maximum(z, 0) - z * y + np.log1p(np.exp(-np.abs(z)))
        with np.errstate(all="ignore"):
            p = 1 / (1 + np.exp(-z))
            naive = -(y * np.log(p) + (1 - y) * np.log(1 - p))
        print(np.round(stable, 4).tolist(), np.round(naive, 4).tolist())
        """),
        ["[1000.0, 0.6931, 1000.0] [inf, 0.6931, inf]", "[1000.0, 0.6931, 1000.0] [1000.0, 0.6931, 1000.0]",
         "[inf, 0.6931, inf] [inf, 0.6931, inf]", "[0.0, 0.6931, 0.0] [nan, 0.6931, nan]"], 0,
        "In the naive form, sigmoid(-1000) is exactly 0.0 in float64.",
        "The stable form max(z, 0) - z*y + log1p(exp(-|z|)) never exponentiates a large positive number, so "
        "confidently wrong predictions get a large but finite loss (1000). Naively, p rounds to 0 or 1 and log "
        "gives inf. That is why frameworks offer a 'with logits' binary cross-entropy and you should feed it raw scores.",
        topic="stability", level=4),
    out(C("""
        import numpy as np
        h = np.array([10.0, 11.0], dtype=np.float16)
        with np.errstate(over="ignore"):
            print(np.exp(h) / np.exp(h).sum())
        e = np.exp(h - h.max())
        print(np.round(e / e.sum(), 3))
        """),
        ["[0. 0.]\n[0.269 0.731]", "[0.269 0.731]\n[0.269 0.731]", "[nan nan]\n[0.269 0.731]", "[inf inf]\n[0.269 0.731]"], 0,
        "e^11 is about 59874, and float16 tops out at 65504. What about the sum?",
        "Each exp fits in float16, but their sum (about 81,900) overflows to inf, so both probabilities become "
        "x / inf = 0. Logits of only 10-11 are enough to break an fp16 softmax; with the max shift the largest "
        "exponent is e^0 = 1. This is why mixed-precision code runs softmax in float32.",
        diagram=C("""
            e^10 = 22026   e^11 = 59874   both < 65504
            sum  = 81900   > 65504  -> inf in float16
            p    = e^z / inf = 0
            """),
        topic="stability", level=4),

    # ------------------------------------------------------------------ round 2 depth: random
    out(C("""
        import numpy as np
        rng = np.random.default_rng(0)
        saved = rng.bit_generator.state
        a = rng.random(2)
        rng.bit_generator.state = saved
        b = rng.random(2)
        print((a == b).all())
        """),
        ["True", "False", "AttributeError", "TypeError"], 0,
        "The state is a plain dict you can save and restore.",
        "rng.bit_generator.state captures the exact position in the stream; restoring it replays the same numbers. "
        "Saving it in a checkpoint is how you resume a run and get the same shuffles and augmentations as if it "
        "had never stopped. Re-seeding with the original seed would instead replay from the beginning.",
        analogy='Like saving a Kafka consumer offset: you resume exactly where you stopped instead of replaying from the start.',
        topic="random", level=3),
    ask("What is the mean of the weighted class draws, to 2 decimals?", C("""
        import numpy as np
        rng = np.random.default_rng(0)
        draws = rng.choice(3, size=10_000, p=[0.7, 0.2, 0.1])
        print(round(float(draws.mean()), 2))
        """),
        ["0.4", "1.0", "0.33", "1.5"], 0,
        "With this many draws the mean lands close to the expected value.",
        "choice with p samples classes with those probabilities; the expected mean is 0.4 and 10,000 draws land "
        "right on it. This is how you sample the next token from a softmax distribution, or oversample a rare "
        "class. p must sum to 1, or choice raises ValueError.",
        topic="random", level=3),
    ask("What do rng.permuted and rng.permutation do with axis=1 on a matrix?", C("""
        import numpy as np
        M = np.arange(6).reshape(2, 3)
        print(np.random.default_rng(0).permuted(M, axis=1).tolist())
        print(np.random.default_rng(0).permutation(M, axis=1).tolist())
        """),
        ["permuted shuffles each row separately; permutation moves whole columns",
         "permuted moves whole columns; permutation shuffles each row separately",
         "permuted and permutation both move whole columns together",
         "permuted and permutation both shuffle each row separately"], 0,
        "One of them keeps the columns lined up across rows.",
        "permutation(M, axis=1) applies ONE column order to all rows ([2, 0, 1] here), keeping rows aligned, like "
        "shuffling features. permuted(M, axis=1) shuffles every row on its own, which breaks the column "
        "relationships; that's what you want for a per-row permutation test, never for features you'll index together.",
        topic="random", level=4),
    tf("`rng.spawn(2)` on a Generator returns two child Generators whose streams are independent of each other and of the parent's future output.",
       True,
       "spawn is built on SeedSequence.spawn.",
       "Generator.spawn (NumPy 1.25+) derives children from the parent's SeedSequence, so they're statistically "
       "independent and reproducible from the one parent seed. Seeding workers with seed + worker_id is the "
       "ad-hoc alternative that can give correlated streams for some generators.",
       code=C("""
           import numpy as np
           c1, c2 = np.random.default_rng(0).spawn(2)
           print(c1.random() == c2.random())
           """),
       topic="random", level=4),

    # ------------------------------------------------------------------ ml-numpy
    ask("What does the linear model predict for the batch?", C("""
        import numpy as np
        X = np.array([[1.0, 2.0], [3.0, 4.0], [0.0, 1.0]])   # 3 samples, 2 features
        w = np.array([0.5, -1.0])
        b = 2.0
        print(X @ w + b)
        """),
        ["[ 0.5 -0.5  1. ]", "[2.5 0.5 1. ]", "[[0.5 -1.] [1.5 -4.] [0. -1.]]", "ValueError"], 0,
        "One prediction per row: dot that row with w, then add b.",
        "Row 1: 0.5 - 2 + 2 = 0.5; row 2: 1.5 - 4 + 2 = -0.5; row 3: 0 - 1 + 2 = 1. X @ w + b is a whole linear "
        "regression forward pass for the batch, with b broadcast to every row. A Linear layer in PyTorch does "
        "the same thing (with W transposed).",
        topic="ml-numpy", level=2),
    mcq("A common trick folds the bias b into the weights so a linear model is just `X_aug @ w`. How do you build X_aug from X of shape (n, d)?",
        ["np.hstack([X, np.ones((len(X), 1))]): add a column of ones",
         "np.vstack([X, np.ones(X.shape[1])]): add a row of ones",
         "X + 1",
         "np.ones_like(X) @ X"], 0,
        "The extra weight should multiply a constant 1 in every sample.",
        "Appending a column of ones gives each sample a constant feature, so its weight acts as the bias: "
        "X_aug @ [w, b] = X @ w + b. Adding a ROW of ones creates a fake extra sample instead. This is the form "
        "used by the normal equations and np.linalg.lstsq.",
        topic="ml-numpy", level=2),
    out(C("""
        import numpy as np
        X = np.array([[1.0], [2.0]])
        y = np.array([2.0, 4.0])
        w = np.zeros(1)
        grad = 2 / len(y) * X.T @ (X @ w - y)
        w = w - 0.1 * grad
        print(grad, w)
        """),
        ["[-10.] [1.]", "[10.] [-1.]", "[-5.] [0.5]", "[-10.] [-1.]"], 0,
        "Residuals are X @ w - y = [-2, -4]; the gradient of the MSE is (2/n) X.T @ residuals.",
        "X.T @ [-2, -4] = -2 - 8 = -10, times 2/2 = -10. Gradient descent steps AGAINST the gradient: "
        "w = 0 - 0.1 * (-10) = 1. The true w is 2, so a few more steps get there. Getting the sign of "
        "(pred - y) vs (y - pred) wrong makes the loss climb instead.",
        diagram=C("""
            loss
             |\\
             | \\        grad < 0 here, so
             |  \\       step right: w = w - lr*grad
             |   \\__/
             +------------- w
             0   1   2 (minimum)
            """),
        topic="ml-numpy", level=3),
    out(C("""
        import numpy as np
        X_train = np.array([0.0, 1.0, 2.0, 10.0, 11.0])
        y_train = np.array([0, 0, 1, 1, 1])
        d = np.abs(X_train - 1.6)
        nn = np.argsort(d)[:3]
        print(nn.tolist(), np.bincount(y_train[nn]).argmax())
        """),
        ["[2, 1, 0] 0", "[2, 1, 0] 1", "[0, 1, 2] 0", "[1, 2, 3] 1"], 0,
        "The single nearest point is class 1. Count the labels of all three.",
        "Distances are 1.6, 0.6, 0.4, 8.4, 9.4, so the 3 nearest are indexes 2, 1, 0 with labels 1, 0, 0. "
        "bincount counts votes per class and argmax picks the majority: 0. That's 3-NN in two lines; with k=1 the "
        "answer would be 1, which is why k is a hyperparameter you tune on validation data.",
        diagram=C("""
            x=1.6
             0    1  [x] 2                  10   11
             c0   c0     c1                 c1   c1
             3 nearest: 2 (c1), 1 (c0), 0 (c0) -> vote 0
            """),
        topic="ml-numpy", level=3),
    ask("What does this vectorised 1-NN classifier predict?", C("""
        import numpy as np
        X_train = np.array([[0.0, 0.0], [0.0, 1.0], [5.0, 5.0]])
        y_train = np.array([0, 0, 1])
        X_test = np.array([[0.2, 0.4], [4.0, 4.0]])
        D = ((X_test[:, None, :] - X_train[None, :, :]) ** 2).sum(axis=-1)
        print(D.shape, y_train[D.argmin(axis=1)].tolist())
        """),
        ["(2, 3) [0, 1]", "(3, 2) [0, 1]", "(2, 3) [0, 0]", "(2, 3, 2) [0, 1]"], 0,
        "D[i, j] is the squared distance from test point i to training point j.",
        "Broadcasting (2, 1, 2) - (1, 3, 2) gives (2, 3, 2) differences; summing the last axis gives a (2, 3) "
        "distance table. argmin over training points finds each test point's neighbour. Squared distance is fine: "
        "sqrt doesn't change which one is smallest, and skipping it saves time.",
        topic="ml-numpy", level=3),
    ask("What coefficients does least squares recover for y = 2x + 1?", C("""
        import numpy as np
        x = np.arange(5.0)
        A = np.c_[x, np.ones(5)]
        y = 2 * x + 1
        coef, *_ = np.linalg.lstsq(A, y)
        print(np.round(coef, 6).tolist())
        """),
        ["[2.0, 1.0]", "[1.0, 2.0]", "[2.0, 0.0]", "LinAlgError"], 0,
        "The columns of A are [x, 1], so the coefficients come out in that order.",
        "lstsq solves min |A @ coef - y|^2 directly (via SVD), no gradient descent needed: slope 2, intercept 1. "
        "np.c_ stacks columns, the bias-column trick. For small linear problems this closed form beats "
        "iterating, and it's what scikit-learn's LinearRegression does under the hood.",
        topic="ml-numpy", level=3),
    ask("Which loop gives correctly shuffled mini-batches that cover every sample exactly once per epoch?", None,
        ["perm = rng.permutation(n); for i in range(0, n, bs): idx = perm[i:i + bs]; xb, yb = X[idx], y[idx]",
         "for i in range(0, n, bs): idx = rng.integers(0, n, bs); xb, yb = X[idx], y[idx]",
         "rng.shuffle(X); rng.shuffle(y); then slice both in order",
         "for i in range(0, n, bs): xb, yb = X[i:i + bs], y[i:i + bs] with the data sorted by label"], 0,
        "How often may one sample appear in an epoch, and which label must go with it?",
        "Slicing one permutation visits each sample once and keeps X and y aligned. rng.integers samples with "
        "replacement (some samples repeat, some are skipped). Shuffling X and y separately scrambles labels. "
        "Sorted-by-label batches give the model one class at a time and wreck SGD.",
        topic="ml-numpy", level=3),
    out(C("""
        import numpy as np
        X = np.ones((4, 2))
        w = np.zeros((2, 1))   # column vector
        y = np.ones(4)         # flat vector
        print((X.T @ (X @ w - y)).shape)
        """),
        ["(2, 4)", "(2, 1)", "(2,)", "ValueError"], 0,
        "X @ w is (4, 1). What is (4, 1) - (4,)?",
        "(4, 1) - (4,) broadcasts to a (4, 4) residual table, so the 'gradient' is (2, 4) instead of (2, 1). "
        "w -= lr * grad would then raise (in-place can't grow) or, with w = w - ..., silently turn w into a "
        "(2, 4) matrix. Keep y and predictions the same shape, and assert grad.shape == w.shape.",
        topic="ml-numpy", level=4),
    out(C("""
        import numpy as np
        f = lambda w: (w ** 2).sum()
        w = np.array([1.0, -2.0])
        h = 1e-5
        num = np.array([(f(w + h * e) - f(w - h * e)) / (2 * h) for e in np.eye(2)])
        print(np.round(num, 6).tolist(), (2 * w).tolist())
        """),
        ["[2.0, -4.0] [2.0, -4.0]", "[1.0, -2.0] [2.0, -4.0]", "[2.0, 4.0] [2.0, -4.0]", "[0.0, 0.0] [2.0, -4.0]"], 0,
        "Each row of np.eye(2) nudges one weight at a time.",
        "A central-difference gradient check: nudge each weight by +/-h and measure the slope. It matches the "
        "analytic gradient 2w. Gradient checking is the unit test for a hand-written backward pass; central "
        "differences have O(h^2) error, so use float64 and h around 1e-5 (float32 cancellation ruins it).",
        analogy='Like checking a hand-optimised function against a slow, obviously-correct reference implementation in a unit test.',
        topic="ml-numpy", level=4),
    ask("What do the softmax cross-entropy gradient checks report?", C("""
        import numpy as np
        Z = np.array([[2.0, 1.0, 0.0], [0.0, 0.0, 0.0]])
        P = np.exp(Z - Z.max(axis=1, keepdims=True))
        P /= P.sum(axis=1, keepdims=True)
        Y = np.eye(3)[[0, 2]]
        G = (P - Y) / len(Z)
        print(np.allclose(G.sum(axis=1), 0), (G[0] < 0).tolist())
        """),
        ["True [True, False, False]", "False [True, False, False]", "True [False, True, True]", "True [True, True, True]"], 0,
        "Each row of P sums to 1, and so does each row of Y.",
        "The gradient of softmax cross-entropy w.r.t. the logits is (P - Y) / n. Rows of P and Y both sum to 1, so "
        "every gradient row sums to 0: it pushes the true class's logit up (negative gradient) and the others down. "
        "That (P - Y) form is why frameworks fuse softmax and cross-entropy.",
        topic="ml-numpy", level=4),
    ask("Why is solving linear regression with the normal equations `inv(X.T @ X) @ X.T @ y` worse than `np.linalg.lstsq(X, y)`?", C("""
        import numpy as np
        X = np.array([[1.0, 1.0], [1.0, 1.0001]])
        print(f"{np.linalg.cond(X):.1e}", f"{np.linalg.cond(X.T @ X):.1e}")
        """),
        ["Forming X.T @ X squares the condition number, so more digits are lost",
         "Forming X.T @ X takes longer, though the accuracy stays the same",
         "Forming X.T @ X is only possible when X is a square matrix",
         "Forming X.T @ X gives a matrix larger than X, so memory runs out"], 0,
        "The snippet computes one number for X and one for X.T @ X. How are they related?",
        "The condition number roughly says how many digits of accuracy you lose. X.T @ X has cond(X)**2 (here 4e4 becomes 1.6e9), so nearly collinear features (like two almost-identical columns) push it towards 1e16 and float64 gives garbage weights. lstsq works on X directly via SVD/QR. Interview line: never invert X.T @ X in production.",
        topic="ml-numpy", level=4),
    tf("With the default `optimize=False`, `np.einsum('bqd,bkd->bqk', Q, K)` uses its own C loops rather than BLAS, so the equivalent `Q @ K.transpose(0, 2, 1)` is often much faster for big arrays.",
       True,
       "Which one gets handed to the tuned matrix-multiply library?",
       "matmul dispatches to BLAS (multi-threaded, cache-blocked) for float inputs; plain einsum runs a generic "
       "sum-of-products loop. Passing optimize=True lets einsum reorder the contraction and call tensordot/BLAS. "
       "einsum is great for clarity; benchmark before using it on a hot path.",
       topic="linalg", level=4),
    tf("Running the same float32 `X @ W` on two machines with the same NumPy version can give results that differ in the last few bits.",
       True,
       "Floating-point addition isn't associative. Who decides the summation order?",
       "The BLAS library picks blocking, SIMD width and thread split based on the CPU, so partial sums are added in "
       "different orders. Results agree to tolerance, not bit for bit. Tests on model outputs should use "
       "np.allclose with a sensible rtol, never ==, and golden files should not be compared byte-wise.",
       topic="precision", level=4),
    tf("For k-NN, ranking training points by squared Euclidean distance gives the same neighbours as ranking by the true distance.",
       True,
       "Is sqrt increasing?",
       "sqrt is monotonic on non-negative numbers, so it never changes the order, and skipping it saves work. "
       "It does matter when the distance value itself is used, e.g. distance-weighted voting or a radius cut-off.",
       topic="ml-numpy", level=3),
    tf("`np.add(a, b, out=a)` first allocates a temporary result array and then copies it into `a`.", False,
       "What is the point of out=?",
       "With out=, the ufunc writes results straight into a's buffer: no temporary for the result. That's why "
       "out= (or a += b) is used for big weight updates. The exception is when inputs and output overlap in a "
       "tricky way; then NumPy may buffer the inputs internally to keep the result correct.",
       topic="inplace", level=3),
    fill("Batched matmul in einsum notation: `np.einsum('bij,bjk->____', A, B)`", "bik",
         "Keep the batch and the two outer indexes; j is summed.",
         "'bij,bjk->bik' multiplies (i, j) by (j, k) for every batch b, the same as A @ B for 3D arrays.",
         diagram=C("""
             A : b i j
             B : b   j k
             j shared and dropped -> summed
             out: b i k
             """),
         topic="linalg", level=3),
    fill("Least-squares fit without forming an inverse: `coef, *_ = np.linalg.____(A, y)`", "lstsq",
         "least squares, abbreviated.",
         "np.linalg.lstsq solves min |A @ coef - y|^2 via SVD, also for non-square and rank-deficient A. "
         "np.linalg.solve needs a square, non-singular A.",
         topic="ml-numpy", level=3),
    fill("Pick each row's value at per-row indexes `idx` (shape (n, k)) from `a` (shape (n, m)): `np.____(a, idx, axis=1)`",
         "take_along_axis",
         "It takes values along an axis, pairing rows.",
         "np.take_along_axis(a, idx, axis=1) pairs row i of idx with row i of a, the right way to use per-row "
         "argsort or argpartition output (e.g. the top-k logits of each sample). a[idx] would use idx as row numbers.",
         topic="sorting", level=3),
    fill("Unbuffered scatter-add that counts repeated indexes: `np.____.at(counts, token_ids, 1)`", "add",
         "It is a method of the addition ufunc.",
         "np.add.at(counts, ids, 1) adds 1 for EVERY occurrence, unlike counts[ids] += 1, which counts duplicates once. "
         "For simple counting np.bincount(ids, minlength=V) is faster; add.at works for any shape and ufunc.",
         topic="ufuncs", level=3),
    fill("Save a Generator's exact position in its stream for a checkpoint: `saved = rng.bit_generator.____`", "state",
         "It's a property you can also assign to.",
         "rng.bit_generator.state is a dict describing the PCG64 state. Assign it back to resume the same stream, "
         "e.g. after restarting a crashed training job, so data order and augmentations replay exactly.",
         topic="random", level=4),

    # ------------------------------------------------------------------ round 3: conceptual mix
    mcq("In plain Python, `[1, 2, 3] * 2` gives `[1, 2, 3, 1, 2, 3]`. What does `np.array([1, 2, 3]) * 2` give?",
        ["[2 4 6]: every element is doubled",
         "[1 2 3 1 2 3]: the array is repeated",
         "TypeError: an array can't take * 2",
         "12: the elements are summed, then doubled"], 0,
        "Arrays do maths; lists do sequence operations.",
        "On a NumPy array, * is element-wise arithmetic, so each element is multiplied by 2. The list behaviour "
        "(repetition) is the trap: converting a list to an array silently changes what * and + mean, so "
        "`[1, 2] + [3, 4]` concatenates but the array version adds.",
        topic="ufuncs", level=1),
    mcq("For `a = np.array([1, 5, 3])`, what is `a > 2`?",
        ["A boolean array of the same shape: [False  True  True]",
         "A single True, because at least one element is bigger than 2",
         "A single False, because not every element is bigger than 2",
         "The values bigger than 2: [5 3]"], 0,
        "Comparisons are ufuncs too.",
        "> compares element by element and returns a boolean mask. To get the values, index with it: a[a > 2]. "
        "To get one answer, reduce it with .any() or .all(). Masks like this drive filtering, accuracy and ReLU.",
        topic="compare-where", level=1),
    tf("`A @ B` only works when the number of columns of A equals the number of rows of B.", True,
       "Each output is a row of A dotted with a column of B.",
       "A row of A and a column of B must have the same length to be dotted, so (m, k) @ (k, n) is fine and "
       "(m, k) @ (j, n) with k != j raises ValueError. In a neural net, this is why a layer's weight shape must "
       "match the previous layer's output size.",
       topic="linalg", level=1),
    tf("After `rng = np.random.default_rng(0)`, calling `rng.random()` twice returns the same number both times.", False,
       "The seed fixes the sequence, not each value.",
       "A seed fixes the whole stream; each call moves along it, so the two numbers differ. What repeats is the "
       "sequence: re-run the script and you get the same first, second, third number again.",
       analogy="Like a playlist with a fixed shuffle order: the same songs in the same order every run, "
               "but pressing 'next' still gives a new song.",
       topic="random", level=1),
    mcq("`X` holds 100 samples with 3 features, shape (100, 3), and `w` is a (3,) weight vector. What shape is `X @ w`?",
        ["(100,): one prediction per sample", "(3,): one value per feature", "(100, 3)", "(1,): a single number"], 0,
        "Which axis do X and w have in common?",
        "(100, 3) @ (3,) contracts the feature axis, leaving one weighted sum per row: 100 predictions. "
        "If you got (100, 3), you used * instead of @.",
        topic="ml-numpy", level=1),
    fill("Compare two floats with a tolerance instead of `==`: `np.____(a, b)`", "isclose",
         "Is it close enough?",
         "np.isclose(a, b) returns True when |a - b| <= atol + rtol * |b|, element by element. np.allclose "
         "gives one answer for whole arrays, like assertAlmostEqual in a unit test.",
         topic="precision", level=1),
    tf("`np.round(2.5)` gives 3.0.", False,
       "NumPy does not round halves the way school maths does.",
       "np.round rounds exact halves to the nearest EVEN number (banker's rounding): 2.5 -> 2.0, 1.5 -> 2.0, "
       "0.5 -> 0.0. Python's built-in round does the same. It avoids an upward bias when rounding many values, "
       "but surprises people who expect 'half up'.",
       topic="ufuncs", level=2),
    mcq("You have `a` of shape (4,) and `b` of shape (3,), and you want the (4, 3) table of every difference "
        "`a[i] - b[j]`. Which expression gives it?",
        ["a[:, None] - b", "a - b", "a - b[:, None]", "np.subtract(a, b, axis=1)"], 0,
        "Turn one of them into a column.",
        "a[:, None] has shape (4, 1); against (3,) it broadcasts to (4, 3). a - b fails (4 vs 3). a - b[:, None] "
        "also broadcasts, but to (3, 4), the transposed table. This is the pattern behind every pairwise "
        "distance matrix.",
        diagram=C("""
            a[:, None]  (4, 1)    b  (3,) -> (1, 3)
                         \\         /
                     result (4, 3): a[i] - b[j]
            b[:, None] instead -> (3, 4), transposed
            """),
        topic="broadcasting", level=2),
    mcq("`scores` has shape (n_students, n_subjects). Which call gives each student's average mark?",
        ["scores.mean(axis=1)", "scores.mean(axis=0)", "scores.mean()", "np.mean(scores, axis=-2)"], 0,
        "Name the axis you want to collapse.",
        "Each student is a row, so you average across the subjects axis (axis=1) and get one value per student. "
        "axis=0 (and axis=-2, the same axis here) gives one average per subject; no axis gives a single "
        "class-wide number.",
        diagram=C("""
                      subjects (axis=1) ->
            student 0 [ 70  80  90 ]  -> mean(axis=1) = 80
            student 1 [ 50  60  70 ]  -> 60
                        |   |   |
                     mean(axis=0) = [60 70 80] per subject
            """),
        topic="aggregation", level=2),
    tf("For a 2D array `a`, `a.max(axis=0)` and `a.argmax(axis=0)` have the same shape.", True,
       "Both collapse the same axis.",
       "Both remove axis 0 and give one result per column; max gives the values, argmax the row positions. "
       "That's why `a[a.argmax(axis=0), np.arange(a.shape[1])]` equals `a.max(axis=0)`.",
       topic="aggregation", level=2),
    mcq("`if losses > 0:` raises `ValueError: The truth value of an array with more than one element is ambiguous`. "
        "What is the right fix?",
        ["Reduce the mask first with .any() or .all()",
         "Convert the mask first with bool(losses > 0)",
         "Compare the mask first: losses > 0 == True",
         "Join two tests with and: losses and losses > 0"], 0,
        "A mask of many booleans has no single truth value.",
        "losses > 0 is a whole boolean array, and Python's if needs ONE bool. NumPy refuses to guess whether you meant 'any' or 'all', so say it: if (losses > 0).any(): or if (losses > 0).all():. bool(...) raises the same error, and so do the chained comparison and `and`, which call bool() too. (A size-1 array is allowed, which is why the bug can hide until the batch grows.)",
        analogy="Like asking 'is the test suite green?' with a list of 50 results: you must say whether one pass "
                "or all passes counts.",
        topic="compare-where", level=2),
    fill("Check that two arrays have the same shape AND the same elements, giving one bool: `np.____(a, b)`",
         "array_equal",
         "Two words joined by an underscore.",
         "np.array_equal(a, b) is False if the shapes differ, whereas (a == b).all() broadcasts first and can say "
         "True for (3,) vs (1, 3). For floats, use np.allclose instead.",
         topic="compare-where", level=2),
    mcq("A table `X` has rows of (user_id, score). To order it by score, a teammate writes `np.sort(X, axis=0)`. What goes wrong?",
        ["Each column is sorted on its own, so ids and scores no longer match",
         "Each row is sorted on its own, so ids and scores can swap places",
         "Whole rows are sorted, but by user_id instead of by the score",
         "Whole rows are sorted by score, but from the highest to the lowest"], 0,
        "Follow one user_id: what keeps it next to its score?",
        "np.sort(X, axis=0) sorts every column independently, silently mixing records. To keep rows intact, sort "
        "by an index: X[X[:, 1].argsort()], the NumPy version of ORDER BY score.",
        diagram=C("""
            X (id, score)     np.sort(X, axis=0)
            [[3, 70],         [[1, 70],   <- id 1 had 90!
             [1, 90],          [2, 80],
             [2, 80]]          [3, 90]]
            fix: X[X[:, 1].argsort()] keeps rows whole
            """),
        topic="sorting", level=2),
    mcq("A layer stores its weights PyTorch-style as `W` of shape (out_features, in_features) = (4, 3). The batch "
        "`X` has shape (5, 3). Which expression gives the (5, 4) outputs?",
        ["X @ W.T",
         "W.T @ X",
         "X @ W",
         "X * W.T"], 0,
        "Line up the inner sizes.",
        "(5, 3) @ (3, 4) = (5, 4), so W must be transposed. X @ W is (5, 3) @ (4, 3) and raises ValueError; W.T @ X is (3, 4) @ (5, 3) and fails too; X * W.T tries element-wise broadcasting. This is exactly what torch.nn.Linear computes: x @ W.T + b.",
        topic="linalg", level=2),
    ask("What happens to the caller's array here?", C("""
        import numpy as np

        def centre(v):
            v -= v.mean()
            return v

        data = np.array([1.0, 2.0, 3.0])
        out = centre(data)
        """),
        ["data is changed too: it is now [-1. 0. 1.], because v and data are the same array",
         "data is unchanged; the function received a copy",
         "data is unchanged, because -= inside a function creates a local array",
         "It raises an error, because function arguments are read-only"], 0,
        "Do v and data name two arrays, or one?",
        "v and data name the same buffer, and -= writes into it, so the caller's data is mutated. Use "
        "v = v - v.mean() (new array) or copy first if callers don't expect it. With an int array, the same "
        "line raises UFuncTypeError, since the float mean can't be written into ints.",
        analogy="Like passing a JS object to a function that does obj.count -= 1: the caller sees the change.",
        topic="inplace", level=2),
    fill("Write a ufunc's result into an existing array instead of allocating a new one: `np.add(a, b, ____=a)`", "out",
         "Where the output goes.",
         "out= makes the ufunc write straight into the given buffer, so no new array is allocated. The buffer must "
         "already have the broadcast result shape and a dtype the result can be cast to.",
         topic="inplace", level=2),
    fill("Create the recommended random generator object: `rng = np.random.____(42)`", "default_rng",
         "It returns a Generator, not the legacy global state.",
         "np.random.default_rng(seed) gives an independent Generator you pass around. The legacy np.random.seed "
         "sets one global state that every library shares, so any import that draws a random number shifts your "
         "results, like a mutable global singleton.",
         topic="random", level=2),
    mcq("Features are price (around 1000s) and rating (1-5). What is wrong with `Z = (X - X.mean()) / X.std()`?",
        ["One mean and std cover both features, so rating barely varies",
         "One mean and std per row mix each price with its own rating",
         "One mean and std per column hide how the two features relate",
         "One mean and std can't be subtracted from an array with 2 axes"], 0,
        "How many numbers does X.mean() return here?",
        "X.mean() is one number across both columns, dominated by the prices. The rating column then has a "
        "std of about 0.001 instead of 1, so a model barely sees it. Use X.mean(axis=0) and X.std(axis=0): "
        "one statistic per feature, computed on the training set only.",
        topic="ml-idioms", level=2),
    ask("You count token frequencies with a fancy-indexed in-place add. Why is the count for token 0 wrong?", C("""
        import numpy as np
        counts = np.zeros(3, dtype=int)
        ids = np.array([0, 0, 2])
        counts[ids] += 1
        print(counts)          # [1 0 1], expected [2 0 1]
        """),
        ["It adds 1 to the old values first, then writes, so both zeros write 1",
         "It overflows the int dtype, so the second add for token 0 is lost",
         "It works on a copy of counts, so nothing is written back at all",
         "It runs from right to left, so the last id overwrites the first"], 0,
        "Write the += out in full, then follow the two entries for token 0.",
        "The line becomes counts[ids] = counts[ids] + 1: the right side is [1, 1, 1], and writing it to "
        "position 0 twice still leaves 1. np.add.at(counts, ids, 1) is unbuffered and counts every occurrence; "
        "np.bincount(ids, minlength=3) is faster for plain counting. Classic bug in histogram and gradient "
        "scatter code.",
        topic="ufuncs", level=3),
    mcq("Attention scores have shape (B, H, T, T) (batch, heads, queries, keys). The padding mask is (B, T), True "
        "for real keys. Which reshape lets the mask broadcast over heads and queries?",
        ["mask[:, None, None, :]  -> (B, 1, 1, T)",
         "mask[:, None, :]  -> (B, 1, T)",
         "mask[None, None, :, :]  -> (1, 1, B, T)",
         "mask.reshape(B, T, 1, 1)"], 0,
        "Right-align the mask's key axis with the scores' last axis.",
        "(B, 1, 1, T) matches batch and keys and stretches over heads and queries. (B, 1, T) right-aligns as "
        "(1, B, 1, T): it raises if B != H, and silently mixes batch with heads if B == H. (B, T, 1, 1) masks "
        "queries instead of keys. Same rule as PyTorch attention masks.",
        diagram=C("""
            scores   B  H  T  T
            mask     B  1  1  T   OK: keys line up
            mask     .  B  1  T   wrong: B lines up with H
            """),
        topic="broadcasting", level=3),
    fill("A feature column contains a few NaNs, so `x.mean()` returns nan. Which function averages while ignoring them? `np.____(x)`",
         "nanmean",
         "Prefix the usual name with what it skips.",
         "np.nanmean skips NaNs (np.nansum, np.nanmax, np.nanstd work the same way). One NaN poisons a plain "
         "reduction, and a NaN mean then spreads into every standardised value. Still count the NaNs first: "
         "silently ignoring missing data is a modelling decision.",
         topic="aggregation", level=3),
    mcq("For `x = np.array(['b', 'a', 'b', 'c'])`, `np.unique(x)` returns `['a' 'b' 'c']`. How do you get the distinct values in order of "
        "FIRST appearance, `['b' 'a' 'c']`?",
        ["x[np.sort(np.unique(x, return_index=True)[1])]",
         "x[np.unique(x, return_inverse=True)[1]]",
         "x[np.unique(x, return_index=True)[1]]",
         "np.unique(x)[::-1]"], 0,
        "unique can also tell you where each value first appears.",
        "With x as the input array, return_index gives the first position of each unique value; sorting those positions restores the original order. Without the sort you get the values in sorted order again. return_inverse maps every element to its unique value, and reversing a sorted result is not the same as first-appearance order. (Python's list(dict.fromkeys(x)) does the same for small lists.)",
        topic="sorting", level=3),
    fill("Bucket ages with edges `[18, 30, 50]` so that an age exactly on an edge (30) goes to the UPPER bucket: "
         "`np.searchsorted(edges, ages, side=\"____\")`",
         "right",
         "The default is the other side.",
         "side='right' puts equal values after the edge, so 30 lands in bucket 2 ([30, 50)). The default "
         "side='left' would put 30 in bucket 1. np.digitize(ages, edges) gives the same as side='right' here.",
         topic="sorting", level=3),
    mcq("A and B are (n, n) matrices and v is an (n,) vector, with n = 5000. Which is much faster, and why?",
        ["A @ (B @ v), since it needs only matrix-vector products",
         "(A @ B) @ v, since BLAS is fastest on matrix products",
         "A @ B @ v, since Python evaluates it from right to left",
         "None of them, since @ is associative and the work is equal"], 0,
        "Count the multiply-adds for each bracketing.",
        "Both give the same answer (up to rounding), but A @ B costs about n^3 = 1.25e11 multiply-adds, while "
        "each matrix-vector product is n^2 = 2.5e7. A @ B @ v is evaluated LEFT to right, so it is the slow "
        "one. np.linalg.multi_dot picks the cheapest order for chains.",
        diagram=C("""
            (A @ B) @ v :  n x n x n  +  n x n   ~ n^3
            A @ (B @ v) :  n x n      +  n x n   ~ 2 n^2
            n = 5000   ->  1.25e11  vs  5e7 multiply-adds
            """),
        analogy="Like a database query plan: same result, but joining two big tables first is far slower than "
                "filtering down to one row and then joining.",
        topic="linalg", level=3),
    ask("Why is this loop slow for large n?", C("""
        import numpy as np
        out = np.empty(0)
        for i in range(1000):
            out = np.append(out, i * 2)
        """),
        ["np.append copies the whole array every time, so the loop does O(n^2) work",
         "np.append is a Python function, so each call is compiled again",
         "It isn't slow: np.append grows the array in place like list.append",
         "The empty starting array forces float64, which is slower than int"], 0,
        "NumPy arrays have a fixed size.",
        "An array can't grow in place, so np.append allocates a new array and copies all existing elements on "
        "every call. Collect values in a Python list and call np.array once, or preallocate np.empty(n) and "
        "fill by index; here it is just np.arange(1000) * 2.",
        analogy="Like building a long string with s = s + piece in a loop in Java: every step copies everything "
                "so far. Use a StringBuilder (a Python list here).",
        topic="vectorisation", level=3),
    tf("If `a` is float32 and `b` is float64, `a += b` works and `a` stays float32.", True,
       "In-place ops allow 'same_kind' casts.",
       "The sum is computed as float64 and cast back to float32, which is allowed because both are floats "
       "(same_kind casting). Only crossing kinds fails, e.g. int += float. The catch: you silently lose the "
       "extra precision, which matters for running totals.",
       topic="inplace", level=3),
    mcq("`np.arange(1, 1.3, 0.1)` returns 4 values, the last printing as `1.3`, even though the stop is meant to be "
        "excluded. What is the robust way to build a float grid?",
        ["np.linspace(1, 1.2, 3)",
         "np.arange(1, 1.3, 0.1)[:-1]",
         "np.round(np.arange(1, 1.3, 0.1), 1)",
         "np.arange(1, 1.3, 0.1, dtype=\"f4\")"], 0,
        "The length of arange depends on (stop - start) / step in floating point.",
        "arange computes its length as ceil((stop - start) / step), and 0.3 / 0.1 is slightly above 3, so a 4th "
        "point (1.3000000000000003) sneaks in. Slicing off the last element breaks for other ranges, and float32 "
        "or rounding don't fix the length. linspace takes a count, so the length is exact.",
        topic="precision", level=3),
    tf("A bootstrap sample `rng.choice(n, size=n, replace=True)` contains only about 63% of the distinct original rows "
       "when n is large.", True,
       "The chance a given row is never picked is (1 - 1/n)^n.",
       "(1 - 1/n)^n tends to 1/e, about 0.368, so about 63.2% of rows appear at least once and the rest are "
       "duplicates. The left-out ~37% are the 'out-of-bag' rows random forests use as a free validation set.",
       topic="random", level=3),
    tf("Subtracting the max in softmax only matters for large positive logits; very negative logits are always safe.", False,
       "What is exp(-1000) in float64?",
       "exp(-1000) underflows to 0, so a row of all very negative logits gives 0 / 0 = nan with the naive "
       "formula. After subtracting the max, the largest term is exp(0) = 1, so the sum is at least 1 and both "
       "overflow AND underflow are handled.",
       topic="stability", level=3),
    mcq("A sequence model multiplies 1000 per-token probabilities of about 0.01 each and gets exactly 0.0. What is the "
        "standard fix?",
        ["Add the log-probabilities instead of multiplying",
         "Average the probabilities instead of multiplying",
         "Multiply in float32 so that rounding errors cancel",
         "Clip the final product so it stays above 1e-300"], 0,
        "0.01 ** 1000 = 1e-2000, far below what float64 can store.",
        "float64's smallest positive value is about 5e-324, so the product underflows to 0, and log(0) = -inf. Summing logs gives about -4605, perfectly representable. float32 underflows even sooner, clipping loses the real value, and an average is not the sequence's probability. logsumexp then combines log-probabilities when you need a sum.",
        diagram=C("""
            product:  0.01 x 0.01 x ... (1000)  -> 1e-2000 -> 0.0
            logs:     -4.6 + -4.6 + ... (1000)  -> -4605.2  OK
            """),
        topic="stability", level=3),
    mcq("A k-NN vote uses `np.bincount(neighbour_labels).argmax()`. With k = 2 and neighbour labels [2, 0], what "
        "does it predict, and what is the problem?",
        ["Label 0: argmax takes the first maximum, so low labels win ties",
         "Label 2: argmax takes the last maximum, so high labels win ties",
         "Label 2: bincount keeps input order, so the nearest one wins ties",
         "Label 0: argmax picks at random, so ties change from run to run"], 0,
        "argmax of [1, 0, 1].",
        "bincount gives [1, 0, 1] and argmax returns the first index with the max, so label 0 wins every tie, a "
        "quiet bias toward low class ids. Use an odd k for two classes, break ties by distance, or weight "
        "votes by 1 / distance.",
        topic="ml-numpy", level=3),
    mcq("Under NumPy 2's promotion rules (NEP 50), which of these results is float64?",
        ["np.ones(3, np.float32) * np.float64(2)",
         "np.ones(3, np.float32) * np.float32(2)",
         "np.ones(3, np.float32) * 2.0",
         "np.float32(0.1) + 0.2"], 0,
        "Python numbers are 'weak'; NumPy scalars have a real dtype.",
        "A plain Python int or float adapts to the array's dtype, so * 2.0 and + 0.2 stay float32. A NumPy scalar like np.float64(2) is strongly typed, so float32 with float64 promotes to float64, even though it is a scalar. NumPy 1 did the opposite in two places (value-based casting), which is why upgrades can change dtypes, memory use and results in old code.",
        topic="ufuncs", level=4),
    mcq("An activation is written as `np.where(x > 0, x, 0)`. Upstream, a bad batch produces NaNs. What does this ReLU do "
        "with them, compared to `np.maximum(x, 0)`?",
        ["np.where turns NaN into 0, while np.maximum keeps the NaN",
         "np.where keeps the NaN, while np.maximum turns it into 0",
         "np.where and np.maximum both turn the NaN into 0",
         "np.where and np.maximum both keep the NaN"], 0,
        "What does nan > 0 evaluate to?",
        "NaN > 0 is False, so np.where picks the 0 branch and the NaN silently disappears, so training "
        "carries on with corrupted data. np.maximum propagates NaNs (np.fmax is the variant that ignores them). "
        "When debugging divergence, prefer the op that lets NaNs surface, or assert np.isfinite(x).all().",
        analogy="Like a try/except that swallows every exception: the service stays up, but you lose the signal "
                "that something upstream broke.",
        topic="compare-where", level=4),
    tf("A determinant very close to 0 is a reliable sign that a matrix is nearly singular.", False,
       "Scale a perfectly healthy matrix by 0.1.",
       "det scales with size and units: 0.1 * np.eye(100) has det 1e-100 but condition number 1 (perfectly "
       "safe), while a nearly collinear matrix scaled by 1e6 can have det about 100 and condition number about "
       "2.5e11. Use np.linalg.cond or np.linalg.matrix_rank (based on singular values) to judge.",
       topic="linalg", level=4),
    mcq("`a` is a C-ordered float64 array of shape (4000, 4000). A hot loop reads the column `a[:, 0]` thousands of times and never changes it. Which change speeds up those reads?",
    ["Make `c = np.ascontiguousarray(a[:, 0])` once and read `c`",
     "Make `c = a[:, 0]` once, before the loop, and read `c`",
     "Make `c = a.T[0]` once, so the column is a row, and read `c`",
     "Make `c = a.astype(np.float64, copy=False)[:, 0]` and read `c`"], 0,
    "For each option, ask whether the 4000 numbers have moved closer together in memory.",
    "The column's values are 32,000 bytes apart, so each read touches 4000 separate cache lines. Only a real copy packs them side by side (stride 8). a[:, 0] and a.T[0] are views with the same 32,000-byte stride, and astype with copy=False returns the same array when the dtype already matches. One copy pays for itself when the column is read many times.",
    diagram="""a[:, 0]   stride 32000   x ........ x ........ x
a.T[0]    stride 32000   the same memory
copy      stride 8       xxx""",
    topic="vectorisation", level=4),
    tf("`x[x > 0][0] = 99` sets the first positive element of `x` to 99.", False,
       "Which half of that line is a read?",
       "x[x > 0] is a boolean-mask read, which returns a COPY; [0] = 99 then writes into that temporary, and x "
       "never changes. A single indexing step on the left of = does write: x[x > 0] = 99, or "
       "x[np.flatnonzero(x > 0)[0]] = 99 for just the first one. Same family as pandas' chained-assignment trap.",
       diagram=C("""
           x[x > 0][0] = 99
           \\______/
            copy  -> write goes into the copy, x unchanged
           x[x > 0] = 99   -> one __setitem__ on x: writes
           """),
       topic="inplace", level=4),
    tf("Seeding workers with `default_rng(0)`, `default_rng(1)`, `default_rng(2)` gives highly correlated streams "
       "because the seeds are adjacent numbers.", False,
       "The seed goes through SeedSequence before it reaches the bit generator.",
       "default_rng hashes the seed with SeedSequence, so neighbouring seeds give unrelated streams. The real risks "
       "are seed COLLISIONS (e.g. seed = epoch + worker_id repeats across epochs) and hand-managed bookkeeping; "
       "rng.spawn(n) or SeedSequence(seed).spawn(n) avoids both.",
       topic="random", level=4),
    mcq("A language model has a 50,000-token vocabulary and you compute cross-entropy for 1,000,000 tokens. Why not "
        "build one-hot targets with `np.eye(50_000)[y]`?",
        ["It needs about 400 GB, while integer indexing needs no matrix",
         "It fails, since np.eye can't be indexed with a token array",
         "It returns views of np.eye, so all the targets are shared",
         "It gives a different loss from the one integer labels give"], 0,
        "Multiply the shape by 8 bytes.",
        "1,000,000 x 50,000 x 8 bytes = 4e11 bytes. Multiplying by a one-hot row just selects one entry, so "
        "gathering log_p[np.arange(n), y] gives the same loss with no extra memory. This is why frameworks take "
        "integer class labels (sparse categorical cross-entropy).",
        analogy="Like storing a user's favourite product as a 50,000-column row of zeros with one 1, instead of "
                "just storing the product id.",
        topic="ml-idioms", level=4),
    ask("Why does this 'numerically stable' sigmoid still print overflow warnings for z = [-1000, 0, 1000]?", C("""
        import numpy as np
        z = np.array([-1000.0, 0.0, 1000.0])
        s = np.where(z >= 0, 1 / (1 + np.exp(-z)), np.exp(z) / (1 + np.exp(z)))
        print(s)
        """),
        ["np.where gets both branches fully computed, exp(1000) included",
         "np.where tests z >= 0, which sends z = 0 to the wrong branch",
         "np.where swaps its branches, so exp(z) is used where z >= 0",
         "np.where works in float32, where exp overflows above about 88"], 0,
        "Which arrays must already exist when np.where is called?",
        "Both branch arrays are built in full, so exp(1000) overflows (and inf / inf gives nan) in positions that np.where then throws away. The output is right, but the bad values were really computed and can surface as nan in gradients; np.errstate would only hide the warnings. Computing e = np.exp(-np.abs(z)) once keeps every exponent <= 0: np.where(z >= 0, 1 / (1 + e), e / (1 + e)).",
        topic="stability", level=4),
    mcq("A central-difference gradient check with h = 1e-5 agrees to about 1e-10 in float64 but only to about 1e-3 "
        "in float32. What is going on?",
        ["Rounding error in f is divided by 2h, which swamps float32",
         "Truncation error grows with h, so float32 needs a smaller h",
         "The analytic gradient loses its sign when cast to float32",
         "The difference formula is only defined for float64 inputs"], 0,
        "float32 epsilon is about 1.2e-7; compare it with h.",
        "The rounding error in each f value is about eps * |f|, and dividing by 2h makes the relative error up to about "
        "eps / h: 1e-7 / 1e-5 = 1e-2 in float32 vs 1e-16 / 1e-5 = 1e-11 in float64. A smaller h makes it worse. "
        "Run gradient checks in float64 (as PyTorch's gradcheck requires).",
        topic="ml-numpy", level=4),
]
