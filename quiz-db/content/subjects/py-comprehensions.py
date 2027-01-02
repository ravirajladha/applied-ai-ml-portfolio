from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-comprehensions"

TOPICS = [
    ("list-comp", "List comprehension basics"),
    ("filters", "Filtering with if"),
    ("conditional-expr", "if-else inside the expression"),
    ("dict-set", "Dict and set comprehensions"),
    ("nested", "Nested comprehensions"),
    ("genexp", "Generator expressions"),
    ("scope", "Comprehension scope"),
    ("walrus", "Walrus operator in comprehensions"),
    ("readability-perf", "Readability and performance"),
    ("grid-aliasing", "Building nested lists safely"),
    ("ml-patterns", "Comprehensions in ML and data code"),
]

LESSONS = {
    "list-comp": lesson(
        "A list comprehension builds a new list from an existing collection in one line. "
        "It is the most common way Python code transforms data, so you must read it without effort.",
        ["The shape is `[expression for name in iterable]`: the result expression comes first, then the loop, "
         "all inside square brackets.",
         "The name after `for` is the loop variable: it holds one item at a time, and the expression is "
         "worked out once for each item.",
         "It gives the same result as starting with an empty list and calling `.append(expression)` inside "
         "a `for` loop.",
         "The result is always a new list. The source is only read, never changed.",
         "Anything a `for` loop can walk over works as the source: a string gives characters, a dict gives "
         "its keys, and `for i, w in enumerate(words)` unpacks pairs."],
        example="""
words = ["upi", "irctc"]
print([w.upper() for w in words])   # ['UPI', 'IRCTC']
print([len(w) for w in words])      # [3, 5]
print([c * 2 for c in "ab"])        # ['aa', 'bb']
print([0 for _ in range(3)])        # [0, 0, 0]
print(words)                        # ['upi', 'irctc']
""",
        trap="Looping over a string gives a list of characters, not a string: `[c.upper() for c in \"ab\"]` "
             "is `['A', 'B']`. Glue the pieces back with `\"\".join(...)` if you want one string."),
    "filters": lesson(
        "An `if` at the end of a comprehension picks which items get through. "
        "It lets you select and transform data in a single line.",
        ["In `[expr for x in xs if cond]` the trailing `if` is a filter: an item is kept only when `cond` "
         "is true for it.",
         "Items that fail the test are dropped, so the result can be shorter than the input, or even an "
         "empty list `[]`.",
         "The filter decides who stays and the expression on the left decides what is stored, so kept "
         "items appear as values in their original order, not as `True` or `False`.",
         "Combine tests with `and` / `or` inside one `if`, or write a range test like `2 < x < 6`.",
         "Two `if` clauses in a row behave like `and`: the second test runs only for items that passed "
         "the first."],
        example="""
runs = [45, 8, 102, 0, 67]
print([r for r in runs if r >= 50])     # [102, 67]
print([r * 2 for r in runs if r < 10])  # [16, 0]
print([r for r in runs if r > 200])     # []
print([r for r in runs if r if r < 50]) # [45, 8]
print([r >= 50 for r in runs])
# [False, False, True, False, True]
""",
        trap="A condition placed in front does not filter. `[x > 0 for x in xs]` keeps every item and "
             "stores `True` or `False` for each one. Only an `if` after the `for` part drops items."),
    "conditional-expr": lesson(
        "Sometimes you want to keep every item but store one of two values for it, such as a pass or fail "
        "tag. That needs an if-else inside the expression, and where you put it matters.",
        ["`a if cond else b` is a conditional expression: it gives `a` when `cond` is true and `b` "
         "otherwise, so it always produces a value.",
         "In a comprehension it goes in front of `for`, because it is the result expression: "
         "`[a if cond else b for x in xs]`.",
         "It chooses a value for every item, so the result has the same length as the input.",
         "A trailing `if` (no `else`) is a different thing: it is a filter that drops items.",
         "You can use both together: `[a if c1 else b for x in xs if c2]` first filters with `c2`, then "
         "picks a value for each item that is left."],
        example="""
xs = [3, -1, 4]
print([x if x > 0 else 0 for x in xs])  # [3, 0, 4]
print([x for x in xs if x > 0])         # [3, 4]
marks = [72, 20, 35]
tags = ["pass" if m >= 35 else "fail" for m in marks]
print(tags)             # ['pass', 'fail', 'pass']
print(["big" if x > 3 else "small" for x in xs if x > 0])
# ['small', 'big']
""",
        trap="`[x for x in xs if x > 0 else 0]` is a `SyntaxError`: the filter at the end cannot take an "
             "`else`. `[x if x > 0 for x in xs]` also fails, because the form in front needs its `else`."),
    "dict-set": lesson(
        "The same one-line idea builds dictionaries and sets. You will use it to make lookup tables, "
        "flip a mapping around and collect unique values.",
        ["Curly brackets with `key: value` make a dict comprehension: `{w: len(w) for w in words}`.",
         "Curly brackets with a single expression and no colon make a set comprehension, and a set keeps "
         "each value only once.",
         "`{v: k for k, v in d.items()}` swaps keys and values, and a trailing `if` filters entries just "
         "as it does in a list comprehension.",
         "If the same key is produced twice there is no error: the later value silently replaces the "
         "earlier one.",
         "A set has no fixed order, so wrap it in `sorted(...)` when you need a predictable result."],
        example="""
words = ["tea", "chai", "lassi", "milk"]
sizes = {w: len(w) for w in words}
print(sizes["lassi"], len(sizes))        # 5 4
print(sorted({len(w) for w in words}))   # [3, 4, 5]
d = {"a": 1, "b": 2}
print({v: k for k, v in d.items()})      # {1: 'a', 2: 'b'}
print({k: v for k, v in d.items() if v > 1})  # {'b': 2}
print({len(w): w for w in words})
# {3: 'tea', 4: 'milk', 5: 'lassi'}
print(type({}).__name__, type(set()).__name__)  # dict set
""",
        trap="`{}` is an empty dict, not an empty set, so `{}.add(1)` fails with `AttributeError`. "
             "Write `set()` when you need an empty set."),
    "nested": lesson(
        "Data often comes as a list of lists: rows of a table, sentences made of words. "
        "Two `for` clauses let you flatten it, and a comprehension inside a comprehension keeps its shape.",
        ["A comprehension may have more than one `for` clause; they read left to right in the same order "
         "as nested loops written top to bottom.",
         "`[x for row in grid for x in row]` means: for each row, for each x in that row, collect x. "
         "It turns a 2D list into one flat list.",
         "Only the result expression moves to the front; the first `for` is the outer loop and the last "
         "`for` is the inner loop.",
         "Putting a whole comprehension in the expression position, `[[f(x) for x in row] for row in "
         "grid]`, builds one new inner list per row, so the 2D shape is kept.",
         "Two independent `for` clauses give every combination: 3 items against 4 items makes 12 results."],
        example="""
grid = [[1, 2], [3], [4, 5]]
flat = [x for row in grid for x in row]
print(flat)                    # [1, 2, 3, 4, 5]
same = []
for row in grid:
    for x in row:
        same.append(x)
print(same == flat)            # True
print([[x * 2 for x in row] for row in grid])
# [[2, 4], [6], [8, 10]]
print([(a, b) for a in "xy" for b in [1, 2]][:3])
# [('x', 1), ('x', 2), ('y', 1)]
""",
        trap="Reading the clauses inside-out leads to `[x for x in row for row in grid]`. That uses `row` "
             "before any loop has created it, so it raises `NameError` (or quietly uses an old `row`)."),
    "genexp": lesson(
        "A generator expression produces items one at a time instead of building a whole list. "
        "It is how you total, search or check large data without filling memory.",
        ["Round brackets instead of square ones, `(x * 2 for x in nums)`, make a generator: nothing is "
         "computed until something asks for the next item.",
         "A generator is single use. Once its items have been read, a second pass gets nothing.",
         "When it is the only argument of a call the extra brackets can go: `sum(x * x for x in nums)`.",
         "It holds one item at a time, so memory stays small even for millions of items, but it has no "
         "`len()` and cannot be indexed.",
         "`any()` and `all()` stop reading as soon as the answer is known. Over empty data `all()` is "
         "`True` and `any()` is `False`."],
        example="""
g = (x * 2 for x in [1, 2, 3])
print(next(g))                         # 2
print(list(g))                         # [4, 6]
print(list(g))                         # []
print(sum(x * x for x in [1, 2, 3]))   # 14
print(tuple(x for x in range(3)))      # (0, 1, 2)
print(all(x > 0 for x in []))          # True
""",
        trap="`(x for x in xs)` is not a tuple comprehension. It is a generator, and after one pass it is "
             "empty without any error. Use `tuple(...)` for a tuple, or a list if you need the data twice."),
    "scope": lesson(
        "A comprehension keeps its loop variable to itself. Knowing this tells you which names survive "
        "after the line has run and which do not.",
        ["A comprehension has its own scope, meaning its own private set of names, for the loop variable.",
         "The loop variable does not leak: after `[x * x for x in range(3)]`, an outer `x` still has its "
         "old value.",
         "If no outer variable of that name exists, using it after the comprehension raises `NameError`.",
         "A plain `for` loop is different: its variable stays alive afterwards and holds the last item.",
         "The comprehension can still read other names from the surrounding code, such as a threshold "
         "defined on the line above."],
        example="""
x = 10
limit = 2
print([x * x for x in range(4) if x < limit])  # [0, 1]
print(x)           # 10
for x in range(4):
    pass
print(x)           # 3
""",
        trap="Expecting the comprehension to overwrite an outer variable of the same name, as a `for` loop "
             "does. In Python 3 the outer variable is untouched; reusing the name only confuses readers."),
    "walrus": lesson(
        "The walrus operator `:=` gives a value a name in the middle of an expression. In a comprehension "
        "it lets you compute something once, test it, and then store it.",
        ["`(y := f(x))` stores the result of `f(x)` in `y` and also evaluates to that same value, so it "
         "can sit inside a test.",
         "The filter runs before the result expression, so a name assigned in the trailing `if` can be "
         "used in the expression on the left.",
         "Without it you would call `f(x)` twice, once to test and once to store, which wastes time when "
         "`f` is slow.",
         "The brackets are needed: `if (y := x * 10) > 15`. In a comprehension's `if`, leaving them out "
         "is a `SyntaxError`.",
         "A name bound by `:=` leaks into the surrounding code and keeps its last value, unlike the loop "
         "variable. `:=` cannot assign to the loop variable itself (`SyntaxError`)."],
        example="""
prices = [40, 250, 90]
half = [h for p in prices if (h := p // 2) > 40]
print(half)        # [125, 45]
print(h)           # 45
y = (n := 5) > 3
print(n, y)        # 5 True
""",
        trap="Assuming the walrus name stays inside the comprehension like the loop variable does. "
             "It is assigned in the enclosing scope, so it can overwrite a variable you already had."),
    "readability-perf": lesson(
        "A comprehension is one of several ways to write the same loop. Choosing between it, `map`/`filter` "
        "and a plain loop is about clarity first and speed second.",
        ["`map(f, xs)` applies `f` to every item and `filter(f, xs)` keeps items where `f` returns true. "
         "Both return lazy iterators, so wrap them in `list(...)` to get a list.",
         "`[x * 2 for x in xs if x > 0]` does the work of a `filter` followed by a `map`, and reads "
         "better once a `lambda` would be needed.",
         "A list comprehension is usually faster than the same loop with `.append`, but for numeric "
         "arrays a vectorised NumPy operation is faster than both.",
         "Use a comprehension to build a value. For actions such as printing or writing to a file, or "
         "when you need `try`/`except`, write a normal loop.",
         "Beyond about two `for`/`if` clauses a comprehension gets hard to read; a loop is clearer."],
        example="""
nums = [1, -2, 3]
a = [x * 2 for x in nums if x > 0]
pos = filter(lambda x: x > 0, nums)
b = list(map(lambda x: x * 2, pos))
print(a, a == b)                 # [2, 6] True
print(list(map(str, nums)))      # ['1', '-2', '3']
print(type(map(str, nums)).__name__)   # map
""",
        trap="`[print(x) for x in xs]` looks like a neat loop, but it builds a throwaway list of `None` "
             "values just to get the printing done. Use a `for` loop for side effects."),
    "grid-aliasing": lesson(
        "A grid in plain Python is a list of row lists. One popular shortcut for building it makes every "
        "row the same object, and the bug shows up only when you write to a cell.",
        ["`[0] * 3` repeats the item to give `[0, 0, 0]`. This is safe for numbers and strings, which "
         "cannot be changed in place.",
         "`*` copies references, not objects. `[[0] * 3] * 2` holds the same row list twice, so a write "
         "to one row appears in both.",
         "`[[0] * 3 for _ in range(2)]` runs `[0] * 3` again on each pass, so every row is a new, "
         "separate list.",
         "`a is b` tells you whether two names or slots refer to one object; use it to check whether "
         "rows are shared.",
         "The same sharing happens with `[[]] * n` and with `dict.fromkeys(keys, [])`: every slot or key "
         "gets the one same list."],
        example="""
bad = [[0] * 3] * 2
bad[0][1] = 7
print(bad)                  # [[0, 7, 0], [0, 7, 0]]
good = [[0] * 3 for _ in range(2)]
good[0][1] = 7
print(good)                 # [[0, 7, 0], [0, 0, 0]]
print(bad[0] is bad[1])     # True
print(good[0] is good[1])   # False
""",
        trap="`[[0] * n] * m` prints like a normal grid, so it looks right until the first assignment. "
             "Then one write changes that column in every row. Build rows with a comprehension."),
    "ml-patterns": lesson(
        "Models work on numbers, so text and labels are turned into integer ids before training and back "
        "into words afterwards. Comprehensions do most of this glue work.",
        ["A vocabulary maps each word to its position: `{w: i for i, w in enumerate(vocab)}`. "
         "`enumerate` yields `(index, item)` pairs, and the word goes first as the key.",
         "Encoding is a lookup per item, `[w2i[w] for w in words]`. Decoding needs the reverse map, "
         "`{i: w for w, i in w2i.items()}`.",
         "Cleaning and filtering fit in one pass: `[t.lower() for t in tokens if t.strip()]` drops blank "
         "tokens and lower-cases the rest.",
         "A one-hot row is a list of 0s with a single 1 at the label's index, built with an if-else "
         "inside a nested comprehension.",
         "`zip` pairs items at the same position, and `True` counts as 1 in `sum`, so "
         "`sum(p == y for p, y in zip(preds, labels))` counts correct predictions."],
        example="""
vocab = ["<pad>", "namaste", "india"]
w2i = {w: i for i, w in enumerate(vocab)}
i2w = {i: w for w, i in w2i.items()}
ids = [w2i[w] for w in ["india", "namaste"]]
print(ids)                          # [2, 1]
print([i2w[i] for i in ids])        # ['india', 'namaste']
toks = ["Chai", "", "AI", " "]
print([t.lower() for t in toks if t.strip()])
# ['chai', 'ai']
print([[1 if j == y else 0 for j in range(3)] for y in ids])
# [[0, 0, 1], [0, 1, 0]]
""",
        trap="The trailing `if` tests the original item, before the expression changes it. "
             "`[w.lower() for w in words if w not in stop]` keeps `\"The\"` when `stop` holds only "
             "lower-case words. Test `w.lower()` in the filter."),
}

QUESTIONS = [
    # ---------------- Level 1: amateur ----------------
    out('print([x + 1 for x in [5, 6]])',
        ["[6, 7]", "[5, 6, 1]", "[11, 12]", "7"], 0,
        "How many items go in, and what happens to each of them?",
        "The comprehension applies x + 1 to every item and collects the results in a new list.",
        topic="list-comp", level=1),
    out('print([c.upper() for c in "ab"])',
        ["['A', 'B']", "'AB'", "['AB']", "['a', 'b']"], 0,
        "What does the loop see on each pass over a string?",
        "Each character is upper-cased; the result is a list, not a string. Use ''.join(...) to get 'AB'.",
        topic="list-comp", level=1),
    mcq("What does a list comprehension like `[f(x) for x in data]` give you?",
        ["A new list, with f applied to each item",
         "The same list, with f applied in place",
         "One value, from f applied to the list",
         "A function that applies f when called"], 0,
        "Is the original touched?",
        "A comprehension always builds a new list. `data` is left as it was.",
        analogy="data.map(f) in JavaScript also returns a new array.", topic="list-comp", level=1),
    fill("Complete the comprehension that gives the length of each word: `[len(w) ____ w in words]`",
         "for",
         "Think of how an ordinary loop over `words` begins.",
         "[len(w) for w in words]: expression, then `for name in iterable`.",
         topic="list-comp", level=1),
    out('print([n * n for n in range(1, 4)])',
        ["[1, 4, 9]", "[0, 1, 4, 9]", "[1, 4, 9, 16]", "[2, 4, 6]"], 0,
        "Which numbers does range(1, 4) give?",
        "Squares of 1, 2, 3. The stop value 4 is excluded.",
        topic="list-comp", level=1),
    out('print([0 for _ in range(3)])',
        ["[0, 0, 0]", "[0, 1, 2]", "[]", "SyntaxError"], 0,
        "What is the expression in front of the `for`, and does it use `_`?",
        "The expression is always 0, repeated three times. `_` is a convention for an unused loop variable.",
        topic="list-comp", level=1),
    out('print([w for w in ["cat", "dog", "cow"] if w.startswith("c")])',
        ["['cat', 'cow']", "['dog']", "[True, False, True]", "['cat', 'dog', 'cow']"], 0,
        "The if at the end decides what's kept.",
        "Only words starting with 'c' pass the filter. The kept items are the words themselves, not True/False.",
        topic="filters", level=1),
    tf("A comprehension with an `if` at the end always returns a list as long as its input.", False,
       "What happens to an item that fails the test?",
       "The trailing `if` is a filter: items that fail it are dropped, so the result can be shorter than the input, even empty. An `if ... else` before the `for` is different: it keeps every item and only changes its value.",
       topic="filters", level=1),
    mcq("In `[x * 2 for x in nums if x > 0]`, which part decides whether an item is kept?",
        ["if x > 0", "x * 2", "for x in nums", "The square brackets"], 0,
        "One part transforms, one part loops, one part filters.",
        "x * 2 transforms, `for x in nums` loops, `if x > 0` filters.",
        diagram="""
 [ x * 2    for x in nums    if x > 0 ]
   ^make    ^loop            ^keep?
""",
        topic="filters", level=1),
    out('print({x: x * x for x in range(3)})',
        ["{0: 0, 1: 1, 2: 4}", "[0, 1, 4]", "{0, 1, 4}", "{1: 1, 2: 4, 3: 9}"], 0,
        "What do the braces and the colon make together?",
        "A dict comprehension: each x becomes a key mapped to its square.",
        topic="dict-set", level=1),
    out('print(sorted({n % 3 for n in range(10)}))',
        ["[0, 1, 2]", "[0, 1, 2, 0, 1, 2, 0, 1, 2, 0]", "[3]", "[1, 2, 3]"], 0,
        "What kind of collection do these braces build?",
        "n % 3 only gives 0, 1 or 2; the set keeps one of each. sorted() turns it into a list.",
        topic="dict-set", level=1),
    mcq("Which one is a SET comprehension?",
        ["{w.lower() for w in words}", "[w.lower() for w in words]", "{w: w.lower() for w in words}", "(w.lower() for w in words)"], 0,
        "How do you tell a set literal from a dict, a list and a generator?",
        "{...} without key: value is a set. With a colon it's a dict; [] is a list; () is a generator.",
        topic="dict-set", level=1),
    mcq("What does `(x * 2 for x in nums)` create?",
        ["A generator that makes values on demand",
         "A tuple with every value already doubled",
         "A list with every value already doubled",
         "A syntax error, as the brackets are round"], 0,
        "There's no 'tuple comprehension' in Python.",
        "Round brackets make a generator expression: lazy, nothing is computed until you loop over it.",
        topic="genexp", level=1),
    out('print(sum(x for x in [1, 2, 3]))',
        ["6", "[1, 2, 3]", "TypeError", "3"], 0,
        "What does `sum` receive when the square brackets are left out?",
        "The generator produces 1, 2, 3 and sum adds them. No list is built.",
        topic="genexp", level=1),
    out('print([k for k in {"a": 1, "b": 2}])',
        ["['a', 'b']", "[1, 2]", "[('a', 1), ('b', 2)]", "['a', 1, 'b', 2]"], 0,
        "What does a dict hand out when you loop over it?",
        "Same rule as a for loop: iterating a dict yields its keys. Use .items() for pairs.",
        topic="list-comp", level=1),
    tf("`[s * 3 for s in words]` and a for-loop that appends `s * 3` to an empty list produce the same result.", True,
       "A comprehension is shorthand for which pattern?",
       "A list comprehension is the 'empty list + loop + append' pattern written in one expression.",
       code='words = ["a", "b"]\nres = []\nfor s in words:\n    res.append(s * 3)\nassert res == [s * 3 for s in words]',
       topic="list-comp", level=1),

    # ---------------- Level 2: intermediate ----------------
    out('print(["even" if n % 2 == 0 else "odd" for n in range(3)])',
        ["['even', 'odd', 'even']", "['even', 'even']", "['odd', 'even', 'odd']", "SyntaxError"], 0,
        "Work out the value for n = 0, 1 and 2.",
        "Each n becomes 'even' or 'odd', so the result has the same length as the input.",
        topic="conditional-expr", level=2),
    mcq("You want to replace negative numbers with 0 and keep everything else. Which works?",
        ["[x if x > 0 else 0 for x in xs]", "[x for x in xs if x > 0 else 0]", "[x for x in xs if x > 0]", "[if x > 0: x else 0 for x in xs]"], 0,
        "You want to keep every item, so it's a transform, not a filter.",
        "The if-else (a conditional expression) goes before `for`. The trailing-if version drops items; the else-at-the-end version is a SyntaxError.",
        topic="conditional-expr", level=2),
    out('xs = [3, -1, 4]\nprint([x for x in xs if x > 0], [x if x > 0 else 0 for x in xs])',
        ["[3, 4] [3, 0, 4]", "[3, 0, 4] [3, 4]", "[3, 4] [3, 4]", "[3, 0, 4] [3, 0, 4]"], 0,
        "Compare where the `if` sits in each of the two comprehensions.",
        "Trailing if drops -1 (length 2). The if-else in front keeps every item and maps -1 to 0 (length 3).",
        topic="conditional-expr", level=2),
    out('print([x for x in range(20) if x % 2 == 0 if x % 3 == 0])',
        ["[0, 6, 12, 18]", "[0, 2, 3, 4, 6, 8, 9]", "[6, 12, 18]", "SyntaxError"], 0,
        "How do two `if` clauses in a row combine?",
        "Chained ifs act like `and`: divisible by both 2 and 3, i.e. multiples of 6 (0 included).",
        topic="filters", level=2),
    out('print([x for x in range(10) if 2 < x < 6])',
        ["[3, 4, 5]", "[2, 3, 4, 5, 6]", "[3, 4, 5, 6]", "[2, 3, 4, 5]"], 0,
        "Python allows chained comparisons.",
        "2 < x < 6 means 2 < x and x < 6, so 3, 4, 5.",
        topic="filters", level=2),
    out('d = {"a": 1, "b": 2}\nprint({v: k for k, v in d.items()})',
        ["{1: 'a', 2: 'b'}", "{'a': 1, 'b': 2}", "{'a': 'a', 'b': 'b'}", "[1, 2]"], 0,
        "Look at which name comes before the colon.",
        "This inverts the dict. Handy for label maps: id -> name from name -> id.",
        topic="dict-set", level=2),
    out('prices = {"tea": 2, "cake": 5, "pie": 4}\nprint({k: v for k, v in prices.items() if v > 3})',
        ["{'cake': 5, 'pie': 4}", "{'tea': 2}", "{'cake': True, 'pie': True}", "[5, 4]"], 0,
        "A dict comprehension can filter too.",
        "Only entries with value above 3 are kept, with their original keys.",
        topic="dict-set", level=2),
    out('print(type({}).__name__, type({1}).__name__)',
        ["dict set", "set set", "dict dict", "set dict"], 0,
        "Empty curly braces have only one meaning.",
        "{} is an empty dict. An empty set must be written set(). {1} is a set because it has items and no colon.",
        topic="dict-set", level=2),
    out('print({k: v for k, v in zip("ab", [1, 2])})',
        ["{'a': 1, 'b': 2}", "{'ab': [1, 2]}", "[('a', 1), ('b', 2)]", "{1: 'a', 2: 'b'}"], 0,
        "What does zip hand to the comprehension on each pass?",
        "zip pairs 'a' with 1 and 'b' with 2; the comprehension turns pairs into dict entries. dict(zip(...)) does the same.",
        topic="dict-set", level=2),
    out('grid = [[1, 2], [3], [4, 5]]\nprint([x for row in grid for x in row])',
        ["[1, 2, 3, 4, 5]", "[[1, 2], [3], [4, 5]]", "[1, 3, 4]", "NameError"], 0,
        "Read the for clauses left to right like nested loops.",
        "for row in grid (outer), then for x in row (inner): it flattens the 2D list.",
        diagram="""
 for row in grid:        <- 1st for
     for x in row:       <- 2nd for
         result.append(x)
""",
        topic="nested", level=2),
    out('g = (x * 2 for x in [1, 2])\nprint(list(g), list(g))',
        ["[2, 4] []", "[2, 4] [2, 4]", "[] []", "TypeError"], 0,
        "What is left in `g` after the first `list(g)`?",
        "The first list() exhausts the generator. A second pass gets nothing. Use a list if you need it twice.",
        topic="genexp", level=2),
    out('print(tuple(x for x in range(3)))',
        ["(0, 1, 2)", "[0, 1, 2]", "<generator>", "((0, 1, 2),)"], 0,
        "What does `tuple(...)` do with what it is given?",
        "tuple(...) consumes the generator. That's the way to 'build a tuple with a comprehension'.",
        topic="genexp", level=2),
    tf("`(x for x in xs)` is a tuple comprehension.", False,
       "What type would type() report?",
       "It's a generator expression. Python has no tuple comprehension; use tuple(x for x in xs).",
       topic="genexp", level=2),
    out('x = 10\nsquares = [x * x for x in range(3)]\nprint(x)',
        ["10", "2", "4", "NameError"], 0,
        "Does the comprehension's x touch the outer x?",
        "In Python 3 a comprehension has its own scope, so its loop variable doesn't leak or overwrite x. (A plain for loop would set x to 2.)",
        topic="scope", level=2),
    out('data = [1, 2, 3]\nprint([y for x in data if (y := x * 10) > 15])',
        ["[20, 30]", "[2, 3]", "[10, 20, 30]", "SyntaxError"], 0,
        ":= assigns and returns the value in one step.",
        "The walrus stores x * 10 in y during the filter, and the expression reuses y: no computing it twice.",
        topic="walrus", level=2),
    mcq("Which is equivalent to `[x * 2 for x in xs if x > 0]`?",
        ["list(map(lambda x: x * 2, filter(lambda x: x > 0, xs)))",
         "list(filter(lambda x: x * 2, map(lambda x: x > 0, xs)))",
         "list(map(lambda x: x > 0, xs)) * 2",
         "[x * 2 for x in filter(xs, x > 0)]"], 0,
        "In which order does the comprehension test and double each x?",
        "The comprehension filters (filter) then transforms (map). Most Python style guides prefer the comprehension for readability.",
        topic="readability-perf", level=2),
    out('print([w.strip().lower() for w in [" Hi", "YO "]])',
        ["['hi', 'yo']", "[' hi', 'yo ']", "['Hi', 'YO']", "['HI', 'YO']"], 0,
        "Methods can be chained in the expression.",
        "strip() removes surrounding spaces, then lower() lower-cases. A common text-cleaning pattern.",
        topic="list-comp", level=2),

    # ---------------- Level 3: advanced ----------------
    out('xs = [-1, -2, 3]\nprint([x if x > 0 else 0 for x in xs if x != -1])',
        ["[0, 3]", "[0, 0, 3]", "[3]", "SyntaxError"], 0,
        "Which of the two `if`s is applied to an item first?",
        "The trailing if removes -1. The front if-else maps -2 to 0 and keeps 3.",
        topic="conditional-expr", level=3),
    out('print([x for x in range(3) if x > 0 else 0])',
        ["SyntaxError", "[0, 1, 2]", "[1, 2]", "[0, 1, 2, 0]"], 0,
        "Is the `if` after the `for` there to choose a value, or to test?",
        "The trailing if is a filter clause, not an expression, so `else` there is invalid syntax. Move it to the front: [x if x > 0 else 0 for x in ...].",
        topic="conditional-expr", level=3),
    out('def show(tag, v):\n    print(tag, v)\n    return v\n\nr = [show("make", x) for x in range(3) if show("test", x) % 2 == 0]',
        ["test 0\nmake 0\ntest 1\ntest 2\nmake 2", "test 0\ntest 1\ntest 2\nmake 0\nmake 2", "make 0\ntest 0\nmake 1\ntest 1\nmake 2\ntest 2", "make 0\nmake 2"], 0,
        "Where is `show(\"make\", x)` reached, and when is it skipped?",
        "Each item is tested, and the expression runs only for items that pass. Item by item, not 'all filters then all expressions'.",
        topic="filters", level=3),
    out('print({len(w): w for w in ["ab", "cd", "e"]})',
        ["{2: 'cd', 1: 'e'}", "{2: 'ab', 1: 'e'}", "{2: ['ab', 'cd'], 1: ['e']}", "KeyError"], 0,
        "What happens when two items produce the same key?",
        "Both 'ab' and 'cd' map to key 2; the later one overwrites. No error is raised. Use a dict of lists to group.",
        topic="dict-set", level=3),
    out('print([(i, c) for i in range(2) for c in "ab"])',
        ["[(0, 'a'), (0, 'b'), (1, 'a'), (1, 'b')]", "[(0, 'a'), (1, 'a'), (0, 'b'), (1, 'b')]", "[(0, 'a'), (1, 'b')]", "[[(0, 'a'), (0, 'b')], [(1, 'a'), (1, 'b')]]"], 0,
        "Write it as nested loops, keeping the clauses in the same order.",
        "Same order as nested loops: for i (outer), for c (inner). The result is flat, not a list of lists.",
        topic="nested", level=3),
    out('print([[i * j for j in range(3)] for i in range(2)])',
        ["[[0, 0, 0], [0, 1, 2]]", "[0, 0, 0, 0, 1, 2]", "[[0, 0], [0, 1], [0, 2]]", "[[0, 1, 2], [0, 2, 4]]"], 0,
        "What is the expression of the outer comprehension?",
        "The inner comprehension is the expression, so each i gives a row of length 3. This builds a 2x3 matrix.",
        topic="nested", level=3),
    out('m = [[1, 2], [3, 4], [5, 6]]\nprint([[row[i] for row in m] for i in range(2)])',
        ["[[1, 3, 5], [2, 4, 6]]", "[[1, 2], [3, 4], [5, 6]]", "[[1, 2, 3], [4, 5, 6]]", "[1, 3, 5, 2, 4, 6]"], 0,
        "Which loop variable stays fixed while one inner list is built?",
        "This is a transpose: 3x2 becomes 2x3. list(zip(*m)) does the same (giving tuples).",
        topic="nested", level=3),
    out('def check(x):\n    print("checking", x)\n    return x > 1\n\nprint(any(check(x) for x in [1, 2, 3]))',
        ["checking 1\nchecking 2\nTrue", "checking 1\nchecking 2\nchecking 3\nTrue", "True", "checking 1\nFalse"], 0,
        "At what point can any() know its answer?",
        "With a generator, any() pulls items one at a time and stops at the first True. 3 is never checked.",
        topic="genexp", level=3),
    out('def check(x):\n    print("checking", x)\n    return x > 1\n\nprint(any([check(x) for x in [1, 2, 3]]))',
        ["checking 1\nchecking 2\nchecking 3\nTrue", "checking 1\nchecking 2\nTrue", "True", "checking 3\nTrue"], 0,
        "The square brackets change when the work happens.",
        "The list is fully built (all three checks) BEFORE any() sees it. Drop the brackets to short-circuit.",
        topic="genexp", level=3),
    out('import sys\ng = (x for x in range(10**6))\nl = [x for x in range(10**6)]\nprint(sys.getsizeof(g) < 1000, sys.getsizeof(l) > 1_000_000)',
        ["True True", "False True", "True False", "False False"], 0,
        "What does each of the two objects have to hold in memory?",
        "The generator is a small fixed-size object (about 200 bytes); the list holds a million pointers (~8 MB).",
        analogy="A stream vs an array fully loaded into memory.", topic="genexp", level=3),
    out('x = 5\nprint([x for x in range(x)])',
        ["[0, 1, 2, 3, 4]", "[5, 5, 5, 5, 5]", "UnboundLocalError", "[]"], 0,
        "Which x does range(x) see?",
        "The outermost iterable range(x) is evaluated in the surrounding scope (x = 5); the comprehension's x is separate.",
        topic="scope", level=3),
    out('data = [1, 5, 3]\nbig = [y for x in data if (y := x * 2) > 4]\nprint(big, y)',
        ["[10, 6] 6", "[10, 6] NameError", "[10, 6] 10", "[2, 10, 6] 6"], 0,
        "The loop variable stays inside. Does a `:=` name follow the same rule?",
        "y is bound in the enclosing scope and keeps the last value assigned (3 * 2 = 6), whether or not that item passed the filter.",
        topic="walrus", level=3),
    mcq("`results = [y for x in rows if (y := parse(x)) is not None]`. Why use the walrus here?",
        ["parse(x) runs once per row, and y keeps the result",
         "parse(x) runs lazily, when an item of results is read",
         "parse(x) can't be tested for None until it has a name",
         "parse(x) stores y in a private name that can't leak"], 0,
        "What would the version without := look like?",
        "Without it you'd write [parse(x) for x in rows if parse(x) is not None], calling parse twice per row.",
        topic="walrus", level=3),
    out('print([print(x) for x in [1, 2]])',
        ["1\n2\n[None, None]", "1\n2", "[1, 2]", "[None, None]"], 0,
        "What does print() return?",
        "Each print runs (side effect) and returns None, so you also build a useless [None, None]. Use a plain for loop for side effects.",
        topic="readability-perf", level=3),
    mcq("Why is `[x * 2 for x in xs]` usually faster than a for-loop that calls `res.append(x * 2)`?",
        ["It appends with one bytecode, not a method call each time",
         "It works on several items at once, on different CPU cores",
         "It is compiled to machine code before it starts to run",
         "It builds a tuple first, which is faster to fill than a list"], 0,
        "Count the work per iteration in the loop version.",
        "The loop does an attribute lookup plus a method call every pass. Both are still interpreted, so the gain is modest (often 1.2-2x).",
        topic="readability-perf", level=3),
    mcq("Which is the BEST reason to rewrite a comprehension as a regular loop?",
        ["It has three nested loops, or needs a try per item",
         "It has a single filter, placed after the for clause",
         "It builds a dict, so it needs a key and a value",
         "It uses enumerate, so it has to unpack two names"], 0,
        "Comprehensions are for simple transforms.",
        "Once a reader has to untangle it, or you need statements (try, logging), a loop is clearer. Readability counts more than one line.",
        topic="readability-perf", level=3),

    # ---------------- Level 4: expert ----------------
    out('class Config:\n    scale = 10\n    values = [scale * i for i in range(3)]\n\nprint(Config.values)',
        ["NameError", "[0, 10, 20]", "[0, 1, 2]", "AttributeError"], 0,
        "Can code inside the comprehension see names from the class body?",
        "Names defined in a class body are invisible to functions and comprehensions inside it (outside the outermost iterable). scale is not found: NameError.",
        topic="scope", level=4),
    out('n = 5\n\nclass C:\n    n = 2\n    xs = [i for i in range(n)]\n\nprint(C.xs)',
        ["[0, 1]", "[0, 1, 2, 3, 4]", "NameError", "[]"], 0,
        "The outermost iterable is special.",
        "range(n) is evaluated in the class body, where n is 2. Only the rest of the comprehension is cut off from class names.",
        topic="scope", level=4),
    out('g1 = (y for x in [1] for y in missing)\nprint("created")\ntry:\n    g2 = (x for x in missing)\nexcept NameError:\n    print("NameError at creation")',
        ["created\nNameError at creation", "NameError at creation", "created", "NameError"], 0,
        "Which part of a generator expression runs immediately?",
        "Only the outermost iterable is evaluated when the genexp is created. The inner `missing` in g1 is looked up only when iterated, so it doesn't fail yet.",
        topic="genexp", level=4),
    out('n = 1\nlst = [0, 1, 2]\ng = (x * n for x in lst)\nn = 10\nlst = [7]\nprint(list(g))',
        ["[0, 10, 20]", "[0, 1, 2]", "[70]", "[7]"], 0,
        "When is `lst` looked up, and when is `n`?",
        "lst was evaluated when g was created (so rebinding lst doesn't matter), but n is looked up when each item is produced (so n = 10 applies).",
        topic="genexp", level=4),
    out('print([(i := i + 1) for i in range(3)])',
        ["SyntaxError", "[1, 2, 3]", "[0, 1, 2]", "UnboundLocalError"], 0,
        "Both the `for` and the `:=` want to assign `i`.",
        "An assignment expression cannot rebind a comprehension iteration variable; Python rejects this at compile time.",
        topic="walrus", level=4),
    out('fns = {k: (lambda: k) for k in "ab"}\nprint(fns["a"]())',
        ["b", "a", "k", "NameError"], 0,
        "When is `k` looked up: when the lambda is made, or when it is called?",
        "All lambdas share one k, which ends as 'b'. Use lambda k=k: k to freeze each value.",
        topic="scope", level=4),
    tf("Since Python 3.12, list, dict and set comprehensions are inlined into the enclosing code instead of running as a hidden nested function, but their iteration variable still doesn't leak.", True,
       "Think about what a speed optimisation is allowed to change.",
       "PEP 709 inlined comprehensions for speed (no extra function frame); isolation of the loop variable is preserved. Generator expressions are still separate frames.",
       topic="scope", level=4),
    out('m = [[1, 2], [3, 4]]\nprint([x for x in row for row in m])',
        ["NameError", "[1, 2, 3, 4]", "[[1, 2], [3, 4]]", "[1, 3, 2, 4]"], 0,
        "Write it as nested loops in the same clause order.",
        "The first `for x in row` runs before `row` exists. Clause order matches nested loops top to bottom: [x for row in m for x in row].",
        topic="nested", level=4),
    out('pairs = [(a, b, c) for a in range(10) for b in range(10) if a < b for c in range(10)]\nprint(len(pairs))',
        ["450", "1000", "500", "900"], 0,
        "Count the (a, b) pairs that survive first, then bring in c.",
        "The if applies after choosing a and b: 45 pairs with a < b, each times 10 values of c = 450.",
        topic="nested", level=4),
    out('print(sum(x for x in range(3), 10))',
        ["SyntaxError", "13", "3", "TypeError"], 0,
        "How many arguments does this call pass to `sum`?",
        "A generator expression can skip its own parentheses only when it is the sole argument. With a second argument write sum((x for x in range(3)), 10).",
        topic="genexp", level=4),
    out('import numpy as np\na = np.arange(3)\nr = [x * 2 for x in a]\nprint(type(r).__name__, type(r[0]).__name__)',
        ["list int64", "ndarray int64", "list int", "ndarray int"], 0,
        "Two things to ask: what a comprehension builds, and what looping over an array hands out.",
        "Iterating a NumPy array yields NumPy scalars one by one, so you get a list of np.int64 and lose all vectorisation. Write a * 2 instead.",
        topic="readability-perf", level=4),
    mcq("A teammate replaced `np.sqrt(arr)` (10 million floats) with `[math.sqrt(x) for x in arr]` because 'comprehensions are fast'. What's the effect?",
        ["It is much slower, and returns a list of Python floats",
         "It is about as fast, and returns the same kind of array",
         "It is a bit faster, and returns a list of Python floats",
         "It raises TypeError, as math.sqrt rejects NumPy scalars"], 0,
        "Where does the loop run in each version: in Python or in C?",
        "Comprehensions beat append-loops, but they still execute interpreter code per element. np.sqrt runs one C loop over the buffer, so it is often 10x faster or more, and it keeps the result as an array.",
        topic="readability-perf", level=4),
]


# ---------------- Expansion: more questions per topic ----------------
QUESTIONS += [
    # ---------------- Level 1: amateur ----------------
    out('print([0] * 3, [[0] * 2 for _ in range(2)])',
        ["[0, 0, 0] [[0, 0], [0, 0]]", "[0] [[0], [0]]", "0 [[0, 0]]", "[0, 0, 0] [[0, 0, 0, 0]]"], 0,
        "Work out each of the two expressions on its own.",
        "[0] * 3 repeats the item three times. The comprehension builds a fresh [0, 0] row on each of its 2 passes, giving a 2x2 grid of zeros.",
        topic="grid-aliasing", level=1),
    out('labels = ["cat", "dog", "cat"]\nids = {"cat": 0, "dog": 1}\nprint([ids[l] for l in labels])',
        ["[0, 1, 0]", "['cat', 'dog', 'cat']", "[0, 1]", "KeyError"], 0,
        "Look each label up in the dict.",
        "Models need numbers, not words, so text labels are mapped to integer ids like this before training.",
        diagram="""
 "cat" -> 0
 "dog" -> 1
 "cat" -> 0   => [0, 1, 0]
""",
        analogy='Like mapping status strings to enum codes before saving them in a database.',
        topic="ml-patterns", level=1),
    out('vocab = ["hi", "ai"]\nprint({w: i for i, w in enumerate(vocab)})',
        ["{'hi': 0, 'ai': 1}", "{0: 'hi', 1: 'ai'}", "['hi', 'ai']", "{'hi': 1, 'ai': 2}"], 0,
        "Which name sits before the colon?",
        "This is the classic word-to-index vocabulary that every tokenizer builds. The key is the word and the value is its position.",
        diagram="""
 enumerate(vocab): (0, 'hi')  (1, 'ai')
 {w: i ...}:       'hi' -> 0  'ai' -> 1
""",
        topic="ml-patterns", level=1),
    fill("What does this print? Type the exact output.",
         "['1', '2']",
         "What type is each item after `str(n)`, and how does a printed list show it?",
         "The result is a list of strings; the quotes in the output show that. ','.join(...) would then glue them into one string.",
         code='print([str(n) for n in [1, 2]])',
        topic="list-comp",
        level=1),
    tf("`[x for x in nums if x > 100]` can give back an empty list.", True,
       "What if no item passes the test?",
       "If nothing passes the filter, the result is []. That's not an error, but code that then does result[0] will crash, so check it.",
       topic="filters", level=1),
    fill("What does this print? Type the exact output.",
         'True',
         "How many letters end up in the set on the left?",
         "The two l's collapse into one, so the set has 4 letters and equals the literal set. Set equality ignores order.",
         code='print({c for c in "hello"} == {"h", "e", "l", "o"})',
        topic="dict-set",
        level=1),
    fill("Keep only the positive numbers: `[x for x in nums ____ x > 0]`",
         "if",
         "Same keyword you'd use for a condition anywhere else.",
         "A trailing `if` filters: only items where the condition is True make it into the new list.",
         topic="filters", level=1),
    tf('This code prints `[False, True, False, True]`.', False,
        "Which numbers are at least 10?",
        "Only 12 and 20 pass. The kept items are the numbers themselves, in their original order.",
        code='print([n for n in [5, 12, 7, 20] if n >= 10])',
        topic="filters",
        level=1),
    mcq("What does `clean = [w.lower() for w in tokens]` do?",
        ["Makes a lower-case copy; tokens is unchanged",
         "Lower-cases the items inside tokens itself",
         "Drops the tokens that are in lower case already",
         "Joins all the tokens into one lower-case string"], 0,
        "Which names would print differently afterwards?",
        "Each token is lower-cased and collected into a new list. Normalising case like this is one of the first steps in many text pipelines.",
        topic="ml-patterns", level=1),

    # ---------------- Level 2: intermediate ----------------
    mcq('Why does setting grid[0][0] also change grid[1][0]?',
        ["Both slots of the outer list hold the same row object",
         "Python copies a change to every row to keep a grid square",
         "All the zeros are one shared int, which is now set to 1",
         "Assigning to a cell fills its column, as NumPy would do"], 0,
        "How many row objects did the outer `* 2` create?",
        "[[0] * 2] * 2 puts the SAME row object in the list twice, so changing one 'row' changes both. Build grids with a comprehension instead.",
        code='grid = [[0] * 2] * 2\ngrid[0][0] = 1\nprint(grid)',
        diagram="""
 grid[0] --+
           +--> [0, 0]   (one row object)
 grid[1] --+
""",
        analogy="Two shortcuts on your desktop pointing to the same file: edit through one, and both show the change.",
        topic="grid-aliasing",
        level=2),
    tf('This code prints `[[1, 0], [0, 0]]`.', True,
        "How many times is `[0] * 2` evaluated?",
        "Each pass creates a new row, so the rows are independent. This is the correct way to build a list-of-lists grid in plain Python.",
        code='grid = [[0] * 2 for _ in range(2)]\ngrid[0][0] = 1\nprint(grid)',
        topic="grid-aliasing",
        level=2,
        diagram="""
 grid[0] --> [1, 0]   (row object A)
 grid[1] --> [0, 0]   (row object B, built separately)
"""),
    out('w2i = {"<pad>": 0, "hi": 1}\ni2w = {i: w for w, i in w2i.items()}\nprint([i2w[i] for i in [1, 0, 1]])',
        ["['hi', '<pad>', 'hi']", "[1, 0, 1]", "KeyError", "['<pad>', 'hi', '<pad>']"], 0,
        "First invert the vocab, then decode the ids.",
        "Tokenizers keep both directions: word -> id to encode text, and id -> word to decode the model's output back into text.",
        diagram="""
 w2i: '<pad>' -> 0   'hi' -> 1     (encode)
 i2w:  0 -> '<pad>'   1 -> 'hi'    (decode)
""",
        topic="ml-patterns", level=2),
    out('print([[1 if j == y else 0 for j in range(3)] for y in [2, 0]])',
        ["[[0, 0, 1], [1, 0, 0]]", "[[1, 0, 0], [0, 0, 1]]", "[[0, 1, 0], [1, 0, 0]]", "[2, 0]"], 0,
        "What do `y` and `j` each stand for here?",
        "This is one-hot encoding: label 2 becomes [0, 0, 1]. In real code np.eye(n)[labels] or torch.nn.functional.one_hot does it without a Python loop.",
        diagram="""
 label 2 -> [0, 0, 1]
 label 0 -> [1, 0, 0]
 column:     0  1  2
""",
        topic="ml-patterns", level=2),
    out('tokens = ["Hi", "", "AI", " "]\nprint([t.lower() for t in tokens if t.strip()])',
        ["['hi', 'ai']", "['hi', '', 'ai', ' ']", "['hi', 'ai', ' ']", "['Hi', 'AI']"], 0,
        "What does `t.strip()` give for each token, and is that truthy?",
        "t.strip() is '' for blank tokens, so the filter drops them, and the expression lower-cases the rest. Filter and clean in one pass.",
        analogy='Like trimming and lower-casing emails before checking them for duplicates.',
        topic="ml-patterns", level=2),
    out('print([f"{i}:{c}" for i, c in enumerate("ab")])',
        ["['0:a', '1:b']", "['1:a', '2:b']", "['a:0', 'b:1']", "['0:a1:b']"], 0,
        "enumerate gives (index, item) pairs, unpacked into i and c.",
        "The loop target of a comprehension can unpack, just like a for loop. f-strings make the formatting readable.",
        topic="list-comp", level=2),
    out('print([a * b for a, b in zip([1, 2, 3], [4, 5, 6])])',
        ["[4, 10, 18]", "[5, 7, 9]", "32", "[4, 5, 6, 8, 10, 12]"], 0,
        "zip pairs items at the same position.",
        "Element-wise products: 1*4, 2*5, 3*6. Wrapping it in sum() gives the dot product (32), the core operation behind similarity scores.",
        diagram="""
 a: 1   2   3
 b: 4   5   6
 *: 4  10  18   -> sum = 32 (dot product)
""",
        topic="list-comp", level=2),
    out('words = ["apple", "Bob", "cat"]\nprint([w for w in words if w[0].isupper() or len(w) == 3])',
        ["['Bob', 'cat']", "['Bob']", "['cat']", "['apple', 'Bob', 'cat']"], 0,
        "Test each word against both conditions.",
        "'Bob' passes both tests, 'cat' passes the length test, and 'apple' fails both. Use `or`/`and` inside one if for complex filters.",
        topic="filters", level=2),
    tf("This code prints `['ai', 'ml']`.", True,
        "What are the three words after lower-casing?",
        "'AI' and 'ai' both become 'ai', so the set keeps one. Sorting makes the order predictable, since sets have no fixed order.",
        code='print(sorted({w.lower() for w in ["AI", "ai", "Ml"]}))',
        topic="dict-set",
        level=2),
    out('names = ["a", "b"]\nprint({n: i * 10 for i, n in enumerate(names, 1)})',
        ["{'a': 10, 'b': 20}", "{'a': 0, 'b': 10}", "{10: 'a', 20: 'b'}", "{'a': 1, 'b': 2}"], 0,
        "What does the second argument of enumerate change?",
        "enumerate(names, 1) counts 1, 2, so the values are 10 and 20.",
        topic="dict-set", level=2),
    out('print([[x * 2 for x in row] for row in [[1, 2], [3]]])',
        ["[[2, 4], [6]]", "[2, 4, 6]", "[[1, 2, 1, 2], [3, 3]]", "[[2, 4, 6]]"], 0,
        "What does the outer `for` put into the list on each pass?",
        "The outer comprehension makes one new row per input row, so the 2D shape is kept. Compare with [x * 2 for row in m for x in row], which flattens.",
        analogy='Like mapping over each page of results while keeping the pages separate.',
        topic="nested", level=2),
    fill("What does this print? Type the exact output.",
         '3',
         "max can consume a generator directly.",
         "The generator yields 1, 3, 2 and max picks 3. Note this gives the length, while max(words, key=len) would give the word itself.",
         code='print(max(len(w) for w in ["a", "abc", "ab"]))',
        topic="genexp",
        level=2),
    fill("What does this print? Type the exact output.",
         '0 1',
         "A generator remembers where it stopped.",
         "Each next() resumes the generator and gets the next value.",
         code='g = (n for n in range(3))\nprint(next(g), next(g))',
        topic="genexp",
        level=2,
        analogy='Like reading a paginated API with a cursor: each call returns the next page, never the first one again.'),
    tf('This code prints `False False`.', False,
        "Is there any counter-example in an empty list? Any example?",
        "all() of nothing is True (no item fails) and any() of nothing is False (no item passes). A validation check like all(...) on empty data quietly 'passes'.",
        code='print(all(x > 0 for x in []), any(x > 0 for x in []))',
        topic="genexp",
        level=2,
        analogy="Like a test suite with zero tests reporting 'all passed'."),
    out('print([x for x in range(3)])\nprint(x)',
        ["[0, 1, 2]\nNameError", "[0, 1, 2]\n2", "[0, 1, 2]\n3", "NameError"], 0,
        "Does the comprehension's x exist after it finishes?",
        "The list is printed, then the second line fails: the comprehension variable lives only inside the comprehension. A plain for loop would have left x = 2.",
        analogy="Like `let` in a JS for-loop: the counter doesn't exist after the loop.",
        topic="scope", level=2),
    out('nums = [3, 8, 1]\nprint([(n, sq) for n in nums if (sq := n * n) > 5])',
        ["[(3, 9), (8, 64)]", "[(8, 64)]", "[(3, 9), (8, 64), (1, 1)]", "SyntaxError"], 0,
        "When is `sq` set, and which items reach the output?",
        "sq is computed once per item, tested in the filter, and reused in the output. The brackets around (sq := n * n) are required.",
        topic="walrus", level=2),
    tf("`list(map(str, nums))` and `[str(n) for n in nums]` give the same list.", True,
       "Think about what `map` yields when you turn it into a list.",
       "They are equivalent. map with a ready-made function is short and fast; the comprehension is clearer once you need a lambda or a filter.",
       code='nums = [1, 2, 3]\nassert list(map(str, nums)) == [str(n) for n in nums]',
       topic="readability-perf", level=2),
    mcq("You want an empty set to add unique labels to. Which is right?",
        ["labels = set()", "labels = {}", "labels = {set}", "labels = []"], 0,
        "Two of these make a dict or a list.",
        "{} is an empty dict, so .add() on it fails with AttributeError. set() is the only way to write an empty set.",
        analogy='Like `{}` in JavaScript being an object, not a Set: you need new Set() / set().',
        topic="dict-set", level=2),

    # ---------------- Level 3: advanced ----------------
    mcq('How many inner list objects does `[[]] * 3` contain?',
        ["One, which all three slots share",
         "Three, each with its own items",
         "Three, until the first one is changed",
         "None, as the list is still empty"], 0,
        "What would `rows[0] is rows[1]` give?",
        "There is one empty list, referenced three times, so appending through any slot shows up in all three. Use [[] for _ in range(3)].",
        code='rows = [[]] * 3\nrows[0].append("x")\nprint(rows)',
        topic="grid-aliasing",
        level=3,
        diagram="""
 rows[0] --+
 rows[1] --+--> [ ]   one list object
 rows[2] --+
""",
        analogy='Three street signs pointing at one house: paint the house and every sign leads to the new colour.'),
    mcq("What's the safe way to give every key its own empty list?",
        ["{k: [] for k in keys}",
         "{k: list for k in keys}",
         "dict.fromkeys(keys, [][:])",
         "dict.fromkeys(keys, [] * 2)"], 0,
        "How many times is the default value created?",
        "fromkeys takes one object and shares it between all the keys, however that object was made. `list` without brackets stores the type itself as every value, not a new list. {k: [] for k in keys} runs [] again for each key. When grouping, collections.defaultdict(list) works too.",
        code='d = dict.fromkeys(["a", "b"], [])\nd["a"].append(1)\nprint(d)',
        topic="grid-aliasing",
        level=3,
        diagram="""
 fromkeys:      'a' --+
                'b' --+--> [1]       (one shared list)
 comprehension: 'a' --> []   'b' --> []   ([] runs per key)
"""),
    out('a = [[0] * 2] * 2\nb = [[0] * 2 for _ in range(2)]\nprint(a[0] is a[1], b[0] is b[1])',
        ["True False", "False False", "True True", "False True"], 0,
        "`is` checks whether two names are the same object.",
        "is shows the difference directly: a's rows are one object, b's are two. When a bug looks like 'changing one row changes another', test with is.",
        topic="grid-aliasing", level=3),
    mcq('What kind of copy does `[r for r in rows]` make?',
        ["A new outer list that holds the same inner lists",
         "A new outer list that holds new inner lists",
         "The same outer list under a second name",
         "A read-only view of the original outer list"], 0,
        "What would `copy[0] is rows[0]` give?",
        "The comprehension copies the outer list only (a shallow copy), and the inner lists are shared. Use [r[:] for r in rows] or copy.deepcopy for a full copy.",
        code='rows = [[1], [2]]\ncopy = [r for r in rows]\ncopy[0].append(9)\nprint(rows, copy is rows)',
        topic="grid-aliasing",
        level=3,
        diagram="""
 rows --> [ * , * ]
 copy --> [ * , * ]   new outer list
            |   |
           [1,9] [2]  same inner lists
""",
        analogy='Copying a folder of shortcuts: the new folder still opens the same files.'),
    mcq('Why is padding needed before turning a batch like this into a tensor?',
        ["A tensor needs rows of equal length",
         "A tensor needs a zero to end each row",
         "A tensor needs rows sorted by length",
         "A list can't hold rows of mixed length"], 0,
        "Each sequence gets as many zeros as it's short of the longest.",
        "Right-padding to the longest length turns a ragged batch into a rectangle, which is what a tensor needs. 0 is the usual <pad> id.",
        code='batch = [[5, 3], [7], [1, 2, 9]]\nn = max(len(s) for s in batch)\nprint([s + [0] * (n - len(s)) for s in batch])',
        diagram="""
 [5, 3]     + [0]       -> [5, 3, 0]
 [7]        + [0, 0]    -> [7, 0, 0]
 [1, 2, 9]  + []        -> [1, 2, 9]
""",
        topic="ml-patterns",
        level=3,
        analogy='Like normalising rows before a bulk insert into a table with fixed columns.'),
    mcq('What is a mask like this used for in a transformer?',
        ["Telling attention to ignore the padding",
         "Counting the words in the vocabulary",
         "Dropping random tokens during training",
         "Turning the token ids into embeddings"], 0,
        "Which id becomes a 0 here, and what does that id stand for?",
        "This is an attention mask: it tells a transformer which positions are real so it ignores the padding. int(True) is 1.",
        code='batch = [[5, 3, 0], [7, 0, 0]]\nprint([[int(t != 0) for t in s] for s in batch])',
        topic="ml-patterns",
        level=3,
        diagram="""
 ids:  5  3  0      7  0  0
 mask: 1  1  0      1  0  0
       real   pad   real  pad pad
"""),
    mcq("On 1 million tokens with 50,000 unique words, why is `{w: tokens.count(w) for w in set(tokens)}` a bad way to count words?",
        ["Each count() scans the whole list, once per unique word",
         "Each count() stops at the first match, so totals are low",
         "Each count() reads from a set, so repeated words are lost",
         "Each count() sorts the tokens, so the list gets changed"], 0,
        "How much work is one tokens.count(w)?",
        "It's O(unique x n): 50,000 x 1,000,000 is 50 billion comparisons. collections.Counter(tokens) does one O(n) pass. Correct code that is quadratic is a classic interview red flag.",
        analogy='Like running one COUNT(*) query per distinct value instead of a single GROUP BY.',
        topic="ml-patterns", level=3),
    mcq('What does this vocabulary step produce?',
        ["Words seen at least twice, most frequent first",
         "Every different word once, most frequent first",
         "Words seen only once, in the order they appear",
         "The two most common words, each with its count"], 0,
        "most_common gives (word, count) pairs, highest first.",
        "Keeping words above a minimum count is how vocabularies drop rare words (min_freq). Counter does the counting and the comprehension does the filtering.",
        code='from collections import Counter\ntokens = "a b a c a b".split()\ncounts = Counter(tokens)\nprint([w for w, c in counts.most_common() if c >= 2])',
        topic="ml-patterns",
        level=3,
        diagram="""
 Counter: a=3  b=2  c=1
 c >= 2:  a    b    (c dropped as rare)
"""),
    out('data = list(range(7))\nprint([data[i:i + 3] for i in range(0, len(data), 3)])',
        ["[[0, 1, 2], [3, 4, 5], [6]]", "[[0, 1, 2], [3, 4, 5]]", "[[0, 3, 6]]", "[[0, 1, 2], [3, 4, 5], [6, None, None]]"], 0,
        "range with a step gives each batch's start index.",
        "Slicing never goes out of range, so the last batch is simply shorter. A one-line way to chunk a list into mini-batches.",
        analogy='Like OFFSET/LIMIT paging: offsets 0, 3, 6, and the last page is short.',
        topic="ml-patterns", level=3),
    mcq('Why does the result come out in sorted order?',
        ["Dicts keep insertion order, and the pairs go in sorted",
         "Dict comprehensions sort their entries by value",
         "sorted() returns a dict, which is then copied as it is",
         "print() shows a dict's entries with the largest first"], 0,
        "Which step decides the order, and what does a dict do with it?",
        "Dicts keep insertion order, so the rebuilt dict stays sorted. This is a top-k selection such as keeping the 2 most likely labels.",
        code='scores = {"a": 0.2, "b": 0.9, "c": 0.5}\ntop = {k: v for k, v in sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[:2]}\nprint(top)',
        topic="ml-patterns",
        level=3,
        analogy='Like ORDER BY score DESC LIMIT 2, then loading the rows into an ordered map.'),
    mcq('What goes wrong with these ids?',
        ["'a' gets id 2, so id 0 is unused and 2 is too large",
         "'a' gets ids 0 and 2, so looking it up returns a list",
         "'a' keeps id 0, so the last word is lost from vocab",
         "'a' raises KeyError the second time it is added"], 0,
        "What happens when a dict is given the same key twice?",
        "'a' ends up as id 2 and id 0 is never used, so the ids have a gap and an embedding table sized len(w2i) would be too small for id 2. Deduplicate first: list(dict.fromkeys(vocab)).",
        code='vocab = ["a", "b", "a"]\nw2i = {w: i for i, w in enumerate(vocab)}\nprint(w2i, len(w2i))',
        topic="ml-patterns",
        level=3,
        diagram="""
 i: 0    1    2
 w: a    b    a
 w2i: a -> 0, then overwritten -> 2;  b -> 1
 ids used: 1, 2   (0 is a hole, len = 2)
"""),
    out('data = {"a": (1, 2), "b": (3, 4)}\nprint([k + str(x + y) for k, (x, y) in data.items()])',
        ["['a3', 'b7']", "['a12', 'b34']", "ValueError", "['a(1, 2)', 'b(3, 4)']"], 0,
        "What do `x` and `y` hold for the first item?",
        "Nested unpacking in the for clause pulls apart ('a', (1, 2)) in one step, with no indexing like v[0], v[1].",
        topic="list-comp", level=3),
    out('print([x, -x for x in range(2)])',
        ["SyntaxError", "[0, 0, 1, -1]", "[(0, 0), (1, -1)]", "[[0, 0], [1, -1]]"], 0,
        "What is the comprehension's expression here?",
        "Two values in the expression need parentheses to form a tuple: [(x, -x) for x in ...]. Without them Python reports a SyntaxError.",
        topic="list-comp", level=3),
    mcq("Why doesn't this raise ZeroDivisionError?",
        ["`and` skips the division when v != 0 is False",
         "`//` gives 0, not an error, in a comprehension",
         "The filter runs after the expression on the left",
         "The comprehension drops any item that raises"], 0,
        "For v = 0, which parts of the filter are evaluated?",
        "v != 0 is checked first, so 10 // 0 is never computed. Put guard conditions first in a filter. 10 // 4 = 2 fails the second test; 10 // 2 = 5 passes.",
        code='vals = [4, 0, 2]\nprint([10 // v for v in vals if v != 0 and 10 // v > 2])',
        topic="filters",
        level=3,
        analogy='Like `user && user.name` in JavaScript: the guard on the left protects the access on the right.'),
    out('print([x if x % 2 else None for x in range(4) if x])',
        ["[1, None, 3]", "[None, 1, None, 3]", "[1, 3]", "SyntaxError"], 0,
        "Which `if` decides what is kept, and which decides the value?",
        "0 is filtered out. Of the rest, odd numbers are kept and even ones become None. A filter and a transform together, in the right positions.",
        topic="conditional-expr", level=3),
    mcq('How many times does each helper run?',
        ["a once and b once, as just the chosen branch runs",
         "a twice and b twice, as both branches always run",
         "a twice and b once, as b runs if the test fails",
         "a once and b twice, as the else part always runs"], 0,
        "What does Python evaluate first: a(x), b(x) or x > 0?",
        "For each item, only one of a or b runs. That matters when a branch is expensive or would fail on some inputs.",
        code='def a(x):\n    print("a", x)\n    return x\n\ndef b(x):\n    print("b", x)\n    return -x\n\nr = [a(x) if x > 0 else b(x) for x in [1, -2]]\nprint(r)',
        topic="conditional-expr",
        level=3),
    tf('This code prints `[0, 6]`.', False,
        "Which is applied first: `*`, or `if ... else`?",
        "It reads as (x * 2) if x else -1, not x * (2 if x else -1). Add parentheses when the precedence isn't obvious.",
        code='print([x * 2 if x else -1 for x in [0, 3]])',
        topic="conditional-expr",
        level=3),
    mcq('How does Python group this chained conditional?',
        ["\"pos\" if x > 0 else (\"neg\" if x < 0 else \"zero\")",
         "(\"pos\" if x > 0 else \"neg\") if x < 0 else \"zero\"",
         "\"pos\" if (x > 0 else \"neg\" if x < 0) else \"zero\"",
         "It's a SyntaxError; conditionals can't be chained"], 0,
        "Work out what each grouping gives for x = 3.",
        "Conditional expressions can chain, like elif: whatever follows the first else is the rest of the chain. Grouped from the left, x = 3 would give 'zero'. More than two branches gets hard to read, so a small helper function is often clearer.",
        code='print(["pos" if x > 0 else "neg" if x < 0 else "zero" for x in [3, 0, -2]])',
        topic="conditional-expr",
        level=3),
    tf("This code prints `{'a': 0, 'b': 0, 'n': 0}`.", False,
        "In what order do the keys first show up?",
        "Dicts keep insertion order, and re-assigning an existing key doesn't move it. So the order is b, a, n: first-seen order.",
        code='print({k: 0 for k in "banana"})',
        topic="dict-set",
        level=3,
        diagram="""
 b a n a n a
 b: new  a: new  n: new  a, n, a: already there
 keys in first-seen order: b, a, n
"""),
    out('print({[x] for x in range(2)})',
        ["TypeError", "{[0], [1]}", "[{0}, {1}]", "{0, 1}"], 0,
        "What do set items have to be?",
        "Set items and dict keys must be hashable. Lists aren't, so you get TypeError: unhashable type: 'list'. Use tuples: {(x,) for x in ...}.",
        topic="dict-set", level=3),
    out('m = [[1, 2], [], [3]]\nprint([x for row in m if row for x in row if x != 2])',
        ["[1, 3]", "[1, 2, 3]", "[[1], [3]]", "SyntaxError"], 0,
        "Each if filters the for clause just before it.",
        "`if row` skips empty rows (here just a check, it would also guard row[0]); `if x != 2` filters items. Clauses read left to right, like nested loops.",
        diagram="""
 for row in m:          [1, 2]   []     [3]
   if row:              yes      skip   yes
     for x in row:      1  2            3
       if x != 2:       1  -            3
""",
        topic="nested", level=3),
    mcq('Why is there no pair with a = 0?',
        ["range(0) is empty, so b has no value to take",
         "0 is falsy, so a = 0 is left out by the loop",
         "range(3) starts at 1 when it is used in pairs",
         "b can't be equal to a, so (0, 0) is left out"], 0,
        "The inner range depends on the outer variable.",
        "For a = 0 the inner range is empty; for a = 1 it gives b = 0; for a = 2, b = 0 and 1. A later for clause can use earlier loop variables.",
        code='print([(a, b) for a in range(3) for b in range(a)])',
        topic="nested",
        level=3,
        diagram="""
 a = 0: b in range(0) -> (none)
 a = 1: b in range(1) -> (1, 0)
 a = 2: b in range(2) -> (2, 0) (2, 1)
"""),
    mcq('Why is `list(evens)` empty at the end?',
        ["sq read every item of evens while making its own",
         "evens never started, as no loop was run over it",
         "the slice [:3] removed the items from evens too",
         "a generator is emptied once three items are read"], 0,
        "Where does sq get each n from, and when?",
        "Chained generators form a lazy pipeline. Consuming sq used up evens too, so evens is empty afterwards. Also note list(sq)[:3] built the whole list before slicing.",
        code='nums = range(10)\nevens = (n for n in nums if n % 2 == 0)\nsq = (n * n for n in evens)\nprint(list(sq)[:3], list(evens))',
        topic="genexp",
        level=3,
        diagram="""
 range --> evens --> sq --> list()
 list(sq) drains sq, which drains evens
""",
        analogy="Like Unix pipes: `cat | grep | head` - once data has flowed through, it's gone."),
    out('print(len(x for x in range(3)))',
        ["TypeError", "3", "0", "None"], 0,
        "Does a generator know how many items it will produce?",
        "Generators have no len(), because the count isn't known until they finish. Use sum(1 for _ in g), or build a list if you need the length.",
        analogy="Like asking a live stream how many frames it has before it's finished.",
        topic="genexp", level=3),
    fill("What does this print? Type the exact output.",
         'None',
         "min has a keyword for the empty case.",
         "min/max of an empty input raise ValueError unless you pass default=. With a generator argument plus a keyword, the generator needs its own brackets.",
         code='print(min((x for x in []), default=None))',
        topic="genexp",
        level=3),
    mcq("Why does `list('ab')` still work after this line?",
        ["The loop variable is private to the comprehension",
         "The name list is a keyword that can't be reassigned",
         "The built-in names come back after each statement",
         "The comprehension is skipped, as its result is unused"], 0,
        "Where does the comprehension's variable live?",
        "The comprehension's `list` is private to it, so the built-in list is untouched afterwards. A for loop named list would have shadowed the built-in and broken this call.",
        code='[list for list in range(2)]\nprint(list("ab"))',
        topic="scope",
        level=3),
    mcq('Why does total equal 6 after the comprehension?',
        ["The walrus binds total in the surrounding scope",
         "Every name in a comprehension leaks to the outside",
         "An int is shared, so adding to it changes each copy",
         "print adds up the list before it shows the total"], 0,
        "x is private to the comprehension. Is the same true of total?",
        "Each step updates the outer total, giving running sums, and total keeps the final value. itertools.accumulate is the clearer tool for this.",
        code='total = 0\nprint([total := total + x for x in [1, 2, 3]], total)',
        topic="walrus",
        level=3,
        diagram="""
 x:      1   2   3
 total:  1   3   6   (outer variable, updated each step)
"""),
    fill("What does this print? Type the exact output.",
         '8',
         "How far through `nums` does any() get?",
         "This captures the first item that passed (a 'witness'). any stopped at 8, so big is 8, not 12.",
         code='nums = [3, 8, 12]\nif any((big := n) > 5 for n in nums):\n    print(big)',
        topic="walrus",
        level=3,
        diagram="""
 n = 3: big = 3, 3 > 5? no
 n = 8: big = 8, 8 > 5? yes -> any() stops
 n = 12: never reached       -> big is 8
"""),
    tf("You can put try/except inside a list comprehension to skip items that fail to parse.", False,
       "Is `try` an expression or a statement?",
       "try is a statement, so it can't go in a comprehension. Write a helper (def safe_float(s): try... except: return None) and filter on its result, or use a loop.",
       topic="readability-perf", level=3),
    fill("What does this print? Type the exact output.",
         '[3, 1, 2]',
         "What happens to a key that is added a second time?",
         "dict.fromkeys removes duplicates while keeping first-seen order, which list(set(...)) does not promise. Handy for deduplicating a vocabulary.",
         code='print(list(dict.fromkeys([3, 1, 3, 2, 1])))',
        topic="readability-perf",
        level=3,
        analogy='Like SELECT DISTINCT that also remembers the order rows first appeared.'),
    mcq("Which makes the clearest copy of a list called `items`?",
        ["items.copy()",
         "[*items]",
         "[x for x in items]",
         "list(map(lambda x: x, items))"], 0,
        "A comprehension that changes nothing hides your intent.",
        "All four make the same shallow copy, but only .copy() says so by name (list(items) is just as clear). [x for x in items] makes readers look for a transform that isn't there. Use a comprehension when you transform or filter.",
        topic="readability-perf", level=3),
    out('import numpy as np\nlabels = np.array([2, 0])\nprint(np.eye(3, dtype=int)[labels].tolist())',
        ["[[0, 0, 1], [1, 0, 0]]", "[[1, 0, 0], [0, 0, 1]]", "[[2], [0]]", "IndexError"], 0,
        "What does indexing a 2D array with the array `[2, 0]` pick out?",
        "Fancy indexing picks rows 2 and 0 of the identity matrix in one vectorised step: the same one-hot result as a nested comprehension, without a Python loop.",
        topic="ml-patterns", level=3),

    # ---------------- Level 4: expert ----------------
    mcq("Why doesn't deepcopy fix the shared rows?",
        ["It copies a row once, then reuses that copy for repeats",
         "It copies the outer list, but keeps the original rows",
         "It can't copy ints, so it leaves every row as it was",
         "It copies each row twice, then merges the equal ones"], 0,
        "What should deepcopy do when it meets the same object again?",
        "deepcopy keeps a memo of objects it has already copied, so a row that was shared stays shared in the copy. Deep-copying doesn't fix aliasing; rebuild the grid with a comprehension.",
        code='import copy\ngrid = [[0] * 2] * 2\ng2 = copy.deepcopy(grid)\ng2[0][0] = 1\nprint(g2)',
        topic="grid-aliasing",
        level=4),
    mcq('In this grid, which rows are the same object?',
        ['Rows 0 and 2, and rows 1 and 3', 'All four rows', 'None of them', 'Rows 0 and 1, and rows 2 and 3'], 0,
        "How many distinct rows does the comprehension make, and what does the last `* 2` add?",
        "Rows 0 and 2 are the same object, and so are 1 and 3. Half-fixing an aliasing bug like this is easy to miss because only some rows change together.",
        code='grid = [[0] * 2 for _ in range(2)] * 2\ngrid[0][0] = 1\nprint(grid)',
        diagram="""
 grid[0], grid[2] --> row A [1, 0]
 grid[1], grid[3] --> row B [0, 0]
""",
        topic="grid-aliasing",
        level=4),
    out('g = (10 // x for x in [5, 0, 2])\nout = []\ntry:\n    for v in g:\n        out.append(v)\nexcept ZeroDivisionError:\n    pass\nprint(out, list(g))',
        ["[2] []", "[2] [5]", "[2, 5] []", "ZeroDivisionError"], 0,
        "What state is a generator in after an exception escapes it?",
        "Once an exception propagates out of a generator, the generator is finished for good. The 2 still waiting is lost, so catch errors inside the per-item code, not around the whole stream.",
        diagram="""
 x=5 -> 2       appended
 x=0 -> ZeroDivisionError escapes -> generator is DONE
 x=2 -> never produced
""",
        analogy='Like a crashed stream consumer: everything after the failure is lost unless errors are handled per message.',
        topic="genexp", level=4),
    tf('This code prints `[1, 2]`.', False,
        "Does the generator copy the list, or only hold on to it?",
        "The genexp grabbed an iterator over this list, not a snapshot. Mutating the list before consuming is visible; rebinding x to a new list would not be.",
        code='x = [1, 2]\ng = (i for i in x)\nx.append(3)\nprint(list(g))',
        topic="genexp",
        level=4,
        diagram="""
 g created: holds iter(x) --> the SAME list object
 x.append(3): list is now [1, 2, 3]
 list(g): reads 1, 2, 3
"""),
    fill("What does this print? Type the exact output.",
         '3',
         "Which scope does a walrus inside a comprehension write to?",
         "The walrus target binds in the function that contains the comprehension, so f's total becomes 0 + 0 + 1 + 2 = 3. It's the one deliberate scope leak in comprehensions.",
         code='def f():\n    total = 0\n    [total := total + x for x in range(3)]\n    return total\n\nprint(f())',
        topic="walrus",
        level=4),
    out('class C:\n    xs = [y := 1 for _ in range(2)]',
        ["SyntaxError", "Nothing is printed", "NameError", "TypeError"], 0,
        "Where would the walrus target have to live?",
        "In a class body the target would have to bind in the class namespace, which Python forbids: assignment expression within a comprehension cannot be used in a class body.",
        analogy="Like a rule that a helper can't write into a config object while it's still being defined.",
        topic="walrus", level=4),
    out('print([x for x in (data := [1, 2])])',
        ["SyntaxError", "[1, 2]", "NameError", "[[1, 2]]"], 0,
        "Notice where the `:=` sits: in the part being looped over.",
        "PEP 572 forbids := in a comprehension's iterable expression, to avoid confusing scope. Assign data on its own line first.",
        analogy='Like a linter rule that bans assignments inside a for-loop header: legal elsewhere, confusing there.',
        topic="walrus", level=4),
    mcq("Why does 'inner built' print twice?",
        ["The second for clause runs inner() on each outer pass",
         "The whole comprehension runs twice, to find its size",
         "The print runs for a and then again for b in each pair",
         "The function is a generator, so it is resumed twice"], 0,
        "Write it as two nested for loops: where does inner() sit?",
        "Only the first for clause's iterable is evaluated once. Later for clauses are re-evaluated on each pass of the outer loop, just like a nested loop. Hoist expensive inner iterables into a variable first.",
        code='def inner():\n    print("inner built")\n    return [1, 2]\n\nprint([(a, b) for a in "xy" for b in inner()])',
        topic="nested",
        level=4,
        diagram="""
 for a in "xy":          <- "xy" evaluated once
     for b in inner():   <- inner() called per a
         append((a, b))
"""),
    mcq("Why does `x in seen or seen.add(x)` work as a 'not seen before' test?",
        ["seen.add(x) returns None, so a new x is added and kept",
         "seen.add(x) returns True for a new x, so x is kept",
         "seen.add(x) returns the set, which is truthy, so x is kept",
         "seen.add(x) runs before `in`, so repeats are dropped"], 0,
        "What does seen.add(x) return?",
        "New x: x in seen is False, then seen.add(x) runs and gives None, so `not None` is True and x is kept. It works, but hiding a side effect in a filter is an anti-pattern; list(dict.fromkeys(xs)) says the same thing plainly.",
        code='seen = set()\nprint([x for x in [1, 2, 1, 3, 2] if not (x in seen or seen.add(x))])',
        topic="readability-perf",
        level=4,
        diagram="""
 x=1: in seen? no -> add -> None -> not None = True  keep
 x=2: in seen? no -> add -> None -> True             keep
 x=1: in seen? yes -> True -> not True = False       drop
"""),
    mcq("For a list `nums` of 1 million ints, which is usually fastest?",
        ["list(map(str, nums))",
         "[str(n) for n in nums]",
         "list(map(lambda n: str(n), nums))",
         "a for loop with res.append(str(n))"], 0,
        "What extra work does each version do per item?",
        "map calls the C function str directly, so no bytecode runs per item. map plus a lambda adds a Python function call per item and is usually the slowest; the comprehension sits in between. Measure with timeit before choosing.",
        analogy='Like calling a stored procedure directly vs wrapping it in an extra app-level function per row.',
        topic="readability-perf", level=4),
    mcq("Why doesn't this comprehension loop forever?",
        ["The filter stops the appends once xs has 4 items",
         "The loop runs over a snapshot of xs from the start",
         "The None from append ends the comprehension early",
         "The comprehension may only double the input's size"], 0,
        "The comprehension iterates over the same list it's growing.",
        "The list iterator sees the appended items, but the len check stops further appends once xs has 4 items. Mutating the source inside a comprehension is legal and very hard to read.",
        code='xs = [1, 2]\nr = [xs.append(x) or x for x in xs if len(xs) < 4]\nprint(r, xs)',
        topic="readability-perf",
        level=4),
    out('import numpy as np\nrows = [[1, 2], [3]]\ntry:\n    np.array([r for r in rows])\nexcept ValueError:\n    print("ragged")',
        ["ragged", "Nothing is printed", "[[1, 2], [3]]", "TypeError"], 0,
        "What shape would this array need to have?",
        "Since NumPy 1.24, ragged nested lists raise ValueError (older versions quietly made an object array). That's why batches are padded to equal length before becoming arrays or tensors.",
        diagram="""
 [[1, 2],
  [3]   ]   <- row lengths 2 and 1
 shape?  (2, ?)  -> not rectangular -> ValueError
""",
        topic="ml-patterns", level=4),
    out('import io\nwith io.StringIO("a\\nb\\n") as f:\n    lines = (l.strip() for l in f)\nprint(list(lines))',
        ["ValueError", "['a', 'b']", "[]", "StopIteration"], 0,
        "At which line are the file's lines actually read?",
        "The genexp only stored an iterator over f; the lines are read when list() runs, by which point the file is closed: ValueError: I/O operation on closed file. Consume inside the with block, or use a list.",
        analogy="Like returning a database cursor from a function that closes the connection on the way out.",
        diagram="""
 with ...:  lines = genexp over f   (nothing read yet)
 exit with: f.close()
 list(lines): reads f -> closed -> ValueError
""",
        topic="ml-patterns", level=4),
    mcq('Since Python 3.8, which part of `{k(i): v(i) for i in ...}` is evaluated first?',
        ['The key, then the value', 'The value, then the key', 'Both at the same time', "It depends on the key's hash"], 0,
        "Python 3.8 fixed the evaluation order of dict comprehensions.",
        "The key is evaluated before the value, matching dict literals and normal left-to-right reading. Before 3.8 dict comprehensions evaluated the value first.",
        code='def k(x):\n    print("key", x)\n    return x\n\ndef v(x):\n    print("val", x)\n    return x\n\nd = {k(i): v(i) for i in range(1)}',
        topic="dict-set",
        level=4),
    tf("This code prints `{1: 'bool'}`.", True,
        "How many different keys does a dict see in `[1, 1.0, True]`?",
        "All three are the same dict key. The first key object (1) is kept and the value is overwritten each time, ending as 'bool'. Mixing ints, floats and bools as keys silently merges them.",
        code='print({k: type(k).__name__ for k in [1, 1.0, True]})',
        topic="dict-set",
        level=4,
        diagram="""
 1 == 1.0 == True, same hash -> ONE key
 k=1    -> {1: 'int'}
 k=1.0  -> {1: 'float'}   key object 1 kept
 k=True -> {1: 'bool'}
"""),
    mcq("A preprocessing function does `return [tokenize(line) for line in open(path)]` on a 40 GB file. What's the main problem, and the fix?",
        ["It keeps every result in RAM; yield them one at a time",
         "It is slower than a for loop; append each line instead",
         "It can't read from a file; call readlines() on it first",
         "It opens the file for each line; open it before the loop"], 0,
        "Where do 40 GB of results live?",
        "The list version needs memory for the whole result. A generator processes one line at a time, so memory stays constant, which is how streaming datasets work. Opening inside a with block also guarantees the file gets closed.",
        analogy='Like streaming a large HTTP response instead of buffering the whole body in memory.',
        topic="ml-patterns", level=4),

    # ---- round 3: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("Which list comprehension gives `[1, 4, 9]` from `[1, 2, 3]`?",
        ["[n * n for n in [1, 2, 3]]",
         "[for n in [1, 2, 3]: n * n]",
         "[n * n if n in [1, 2, 3]]",
         "(n * n in [1, 2, 3])"], 0,
        "Which comes first inside the brackets: the result or the loop?",
        "A list comprehension puts the result expression first, then `for name in iterable`, all inside square brackets. "
        "There's no colon and no indented body. It reads almost like English: 'n times n, for each n in the list'.",
        topic="list-comp", level=1,
        diagram="""
 [ n * n   for n   in [1, 2, 3] ]
   -----   -----   -----------
   result  name    source
"""),
    tf("`doubled = [x * 2 for x in nums]` leaves `nums` unchanged and gives back a brand-new list.", True,
       "Where does the result go?",
       "A comprehension builds a new list from the values it reads; the source list is only read, not modified. "
       "That's like JavaScript's nums.map(x => x * 2), which also returns a new array. To replace the original, assign back: nums = [x * 2 for x in nums].",
       topic="list-comp", level=1),
    fill("In `[word.upper() for word in items]`, which name holds one element of `items` at a time? ____", "word",
         "Which part of the comprehension takes a new value on each pass?",
         "The name after `for` is the loop variable: it takes each item of the source in turn, and the expression on the left uses it. "
         "You can pick any name; short ones like w, x or row are common, and `_` means 'I don't need the value'.",
         topic="list-comp", level=1),
    tf("In `[0 for _ in range(3)]`, the underscore is a special keyword that tells Python not to store the loop value.", False,
       "Could you print `_` inside the comprehension, like any other name?",
       "`_` is an ordinary variable name and does receive each value; writing it is a convention that tells readers (and linters) the value isn't used. The comprehension gives [0, 0, 0]. You'll see `for _ in range(n_epochs)` in training scripts for the same reason.",
       topic="list-comp", level=1),
    mcq("Which comprehension keeps only the words longer than 3 letters?",
        ["[w for w in words if len(w) > 3]",
         "[len(w) > 3 for w in words]",
         "[w if len(w) > 3 for w in words]",
         "[w for len(w) > 3 in words]"], 0,
        "Does each version drop words, change them, or fail to run?",
        "A trailing `if` decides which items are kept. Putting the condition in front ([len(w) > 3 for w in words]) keeps every item but turns each into True or False. "
        "`w if cond` with no else in front is a SyntaxError.",
        topic="filters", level=1),
    tf("A list comprehension has to include an `if` part: without one, `[x * 2 for x in nums]` is a SyntaxError.", False,
       "Do you always need to drop something?",
       "The filter is optional. Without it every item goes through the expression, so the result has the same length as the input. Add `if` only when you want to skip items.",
       topic="filters", level=1),
    mcq("What does a dict comprehension have that a list comprehension doesn't?",
        ["Curly braces and a `key: value` pair",
         "Curly braces and a second for clause",
         "The word `dict` before the brackets",
         "An if clause that can't be left out"], 0,
        "A dict needs two things for every entry.",
        "Swap the square brackets for curly ones and produce key: value. Without the colon, {len(w) for w in words} is a set comprehension instead. "
        "It's the comprehension form of building an object in JS with Object.fromEntries(words.map(w => [w, w.length])).",
        topic="dict-set", level=1),
    tf("A set comprehension such as `{len(w) for w in words}` keeps one entry for each word, even when two words have the same length.", False,
       "What can a set not contain twice?",
       "A set keeps each value once, so three words of length 3 contribute a single 3. That's handy for 'which labels appear in this dataset?'. Use a list comprehension when you need one entry per word.",
       topic="dict-set", level=1),
    mcq("What is the visible difference between a list comprehension and a generator expression?",
        ["The generator uses round brackets",
         "The generator has `yield` before the for",
         "The generator has an if at the end",
         "The generator has two names after the for"], 0,
        "How little would you have to retype to turn one into the other?",
        "Same inside, different brackets: [x * 2 for x in nums] builds the whole list right away; (x * 2 for x in nums) makes a generator that produces items one at a time when asked. It's not a 'tuple comprehension': for a tuple you'd write tuple(x * 2 for x in nums).",
        topic="genexp", level=1,
        diagram="""
 [x * 2 for x in nums]  -> [2, 4, 6]   all built now
 (x * 2 for x in nums)  -> <generator> nothing yet
        next() -> 2, next() -> 4, next() -> 6
"""),
    mcq("`labels = [\"cat\", \"dog\", \"bird\"]`. Which builds `{\"cat\": 0, \"dog\": 1, \"bird\": 2}`?",
        ["{lab: i for i, lab in enumerate(labels)}",
         "{i: lab for i, lab in enumerate(labels)}",
         "{lab: i for lab, i in enumerate(labels)}",
         "[lab: i for i, lab in enumerate(labels)]"], 0,
        "What are the two parts of each pair that enumerate gives?",
        "enumerate yields (0, 'cat'), (1, 'dog'), ..., so unpack as i, lab and put the label first as the key. Starting with `i: lab` builds the reverse id -> label map (also useful, for decoding predictions). `for lab, i in enumerate(...)` unpacks in the wrong order, and square brackets can't hold key: value.",
        topic="ml-patterns", level=1),
    fill("To get each word's position as well as the word, write `[f\"{i}:{w}\" for i, w in ____(words)]`.", "enumerate",
         "The built-in that pairs a counter with each item.",
         "enumerate(words) yields (0, words[0]), (1, words[1]), ..., which the comprehension unpacks into i and w. "
         "It replaces the error-prone `for i in range(len(words))` pattern and is how token-to-index vocabularies are usually built.",
         topic="ml-patterns", level=1),
    mcq("Before building a vocabulary you want to drop empty strings from `tokens`. Which comprehension does it?",
        ["[t for t in tokens if t]",
         "[t for t in tokens if t is None]",
         "[t if t for t in tokens]",
         "[t for t in tokens if len(t) == 0]"], 0,
        "What does bool('') give?",
        "`if t` keeps every non-empty string, because '' is falsy. `is None` tests for a different value entirely, `len(t) == 0` keeps ONLY the empty ones, "
        "and an if without else in front of the for is a SyntaxError. Add .strip() (`if t.strip()`) if whitespace-only tokens should go too.",
        topic="ml-patterns", level=1),

    # ---------------------------------------------------------------- level 2
    mcq("You want the total number of characters in all of `words`. Which line gives the WRONG answer?",
        ["sum({len(w) for w in words})",
         "sum(len(w) for w in words)",
         "sum([len(w) for w in words])",
         "sum(map(len, words))"], 0,
        "Two of the three words have the same length. Work out each line.",
        "Curly braces make a set, so words of the same length count once: here the set is {2, 3}, which adds up to 5 instead of 7. The other three give the right total. The bare generator version is the idiomatic one: no list is built, and a generator that's the only argument needs no extra brackets.",
        topic="genexp", level=2,
        code='words = ["ab", "cd", "efg"]'),
    tf("`[x if x > 0 else 0 for x in xs]` always returns a list with the same length as `xs`.", True,
       "Does this if-else drop anything?",
       "An if-else in front of the for is a conditional expression: it picks a value for every item, so nothing is removed. "
       "Only a trailing `if` (with no else) filters. Same-length output is what you want when values must stay aligned with labels or row ids.",
       topic="conditional-expr", level=2),
    fill("Python rejects `[\"pos\" if p > 0.5 for p in probs]` with a ____ because the `else` is missing.", "SyntaxError",
         "Would Python notice while reading the code, or only while running it?",
         "An `if` placed before the `for` is a conditional expression (a ternary, like JS's `p > 0.5 ? 'pos' : 'neg'`), so it needs both branches; without `else` the code can't even be parsed. A filter goes after the `for` and takes no `else`.",
         topic="conditional-expr", level=2),
    mcq("You want to drop the settings that are `None` from `cfg` and keep everything else. Which comprehension is right?",
        ["{k: v for k, v in cfg.items() if v is not None}",
         "{k: v for k, v in cfg.items() if v}",
         "{k: v for k, v in cfg if v is not None}",
         "{k for k, v in cfg.items() if v is not None}"], 0,
        "dropout = 0.0 is a real setting, not a missing one.",
        "`if v` also throws away 0.0, False and empty strings, so a dropout of 0 disappears. Looping over cfg directly gives keys only, so `k, v` tries to unpack each key string. "
        "Without the colon you build a set of keys, not a dict. Test for the exact value you mean to remove.",
        topic="dict-set", level=2,
        code='cfg = {"lr": 0.01, "dropout": 0.0, "seed": None}'),
    mcq("How do you read `[x for row in grid for x in row]`?",
        ["As nested loops: for row in grid, then for x in row",
         "As nested loops: for x in row, then for row in grid",
         "As two loops that run side by side, the way zip does",
         "As one loop over grid, with x set to each row in turn"], 0,
        "Write it out as two ordinary for loops.",
        "The for clauses appear in the same order you'd nest the loops; only the result expression moves to the front. "
        "That's why `[x for x in row for row in grid]` fails: row is used before the clause that defines it.",
        topic="nested", level=2,
        diagram="""
 [x  for row in grid  for x in row]
      |                |
 for row in grid:      |
     for x in row:  <--+
         result.append(x)
"""),
    mcq("When should you use a generator expression instead of a list comprehension?",
        ["When the values are read once, in order",
         "When you need the length of the result",
         "When you loop over the result many times",
         "When you need to look up items by index"], 0,
        "What can a list do that a generator can't?",
        "A generator holds one item at a time, so it suits sum, max, any or writing lines out, and memory stays tiny even for millions of items. But it can be read only once and has no len() or indexing. If you need the results twice or need result[3], build a list. SDE analogy: a stream versus an array.",
        topic="genexp", level=2,
        analogy="Like reading a file line by line versus loading the whole file into memory first."),
    mcq("What does the `:=` operator do?",
        ["Assigns a value and returns it as well",
         "Compares two values and returns a bool",
         "Creates a constant that can't be changed",
         "Assigns a value if the name is still unset"], 0,
        "Why can `:=` be used inside an if condition when `=` can't?",
        "`(y := f(x))` stores f(x) in y and evaluates to that same value. In a comprehension it lets you compute something once and use it in both the filter and the result: "
        "[y for x in rows if (y := parse(x)) is not None]. Added in Python 3.8.",
        topic="walrus", level=2),
    fill("`[f(x) for x in xs]` can also be written with a built-in as `list(____(f, xs))`.", "map",
         "The functional-programming cousin of a comprehension.",
         "map applies a function to every item and returns a lazy iterator, hence the list(...) around it. With a ready-made function (map(str, nums)) it's short and quick; "
         "with a lambda, the comprehension is usually clearer and just as fast.",
         topic="readability-perf", level=2),
    tf("`[[0] * 3 for _ in range(2)]` gives two independent rows even though it uses `*`, because `*` only repeats the int 0 inside each freshly built row.", True,
       "Which object does * repeat here, and which object does the comprehension build?",
       "The comprehension runs `[0] * 3` once per row, creating a new list each time. Inside a row, * repeats references to 0, which is harmless because ints can't be changed in place. "
       "The bug only appears when * repeats a mutable object, as in [[0] * 3] * 2, where both rows are the same list.",
       topic="grid-aliasing", level=2,
       diagram="""
 [[0]*3 for _ in range(2)]     [[0]*3] * 2
 row0 -> [0, 0, 0]             row0 --+
 row1 -> [0, 0, 0]             row1 --+--> [0, 0, 0]
 two lists                     one list, two references
"""),
    mcq("Which comprehension lowercases tokens AND removes stopwords, so that 'The' is dropped too?",
        ["[w.lower() for w in tokens if w.lower() not in STOP]",
         "[w.lower() for w in tokens if w not in STOP]",
         "[w for w in tokens if w.lower() not in STOP]",
         "[w.lower() for w in tokens] if w not in STOP"], 0,
        "The filter sees the original item, not the transformed one.",
        "The trailing if runs on w as it is in the input, before the expression on the left. 'The' isn't in {'the', 'a'}, so filtering with `w not in STOP` keeps it, as 'the'. Starting with plain `w` filters correctly but keeps the original case. When filter and transform must agree, apply the same normalisation in both places (or normalise first in a separate step).",
        topic="ml-patterns", level=2,
        code='STOP = {"the", "a"}\ntokens = ["The", "cat", "a", "mat"]'),
    mcq("`[x for x in xs if x > 0 if x % 2 == 0]` has two `if` clauses. What does it mean?",
        ["x must pass both tests, as with `and`",
         "x must pass one of the tests, as with `or`",
         "x must pass the last test, which wins",
         "x can't have two tests: it's a SyntaxError"], 0,
        "Write it as a for loop, with one line for each clause.",
        "Each extra if is nested inside the previous one, so both must be True and they're checked left to right (the second runs only when the first passes). "
        "Most people find a single `if a and b` easier to read; the stacked form shows up mainly in generated or older code.",
        topic="filters", level=2,
        analogy="Like two security checks in a row at an airport: you only reach the second if you pass the first."),
    mcq("`preds` and `labels` are equal-length lists of class ids. Which line computes accuracy?",
        ["sum(p == y for p, y in zip(preds, labels)) / len(labels)",
         "sum(p == y for p in preds for y in labels) / len(labels)",
         "sum(preds == labels) / len(labels)",
         "len([p for p in preds if p in labels]) / len(labels)"], 0,
        "You want to compare item i with item i, not every item with every item.",
        "zip pairs items at the same position, and True counts as 1 in sum. Two for clauses compare every prediction with every label (a cross product of n * n pairs). "
        "preds == labels compares the whole lists and gives one bool, so sum() fails. `p in labels` only asks whether that class appears anywhere. In NumPy this is (preds == labels).mean().",
        topic="ml-patterns", level=2,
        analogy="zip is a SQL join on row position; two for clauses are a CROSS JOIN.",
        code='preds = [1, 0, 1, 1]\nlabels = [1, 1, 1, 0]'),

    # ---------------------------------------------------------------- level 3
    mcq("Both lines transpose `m`. What's the difference?",
        ["The first gives a list of tuples, the second a list of lists",
         "The first gives a list of lists, the second a list of tuples",
         "The first leaves out the last column, the second keeps it",
         "The first works on square grids, the second on any shape"], 0,
        "What type does zip produce for each group?",
        "*m unpacks the rows into zip, which groups the i-th items of each row into a tuple: the columns. Wrap each in list() if you need to mutate them. "
        "Careful with ragged rows: zip silently stops at the shortest row (pass strict=True in 3.10+ to get an error instead).",
        topic="nested", level=3,
        code='m = [[1, 2, 3], [4, 5, 6]]\nprint(list(zip(*m)))\nprint([list(col) for col in zip(*m)])'),
    mcq("You can't put try/except inside a comprehension. What's the clean way to convert strings to floats and skip the ones that fail?",
        ["Call a helper that returns None on failure, and filter out None",
         "Wrap the whole comprehension in try/except, and skip bad items",
         "Filter with s.isnumeric(), and call float() on what is left",
         "Filter with `if float(s)`, and call float() on what is left"], 0,
        "Try each approach on '1.5', 'n/a' and '0'.",
        "A try around the whole comprehension aborts on the first bad item and you get nothing. isnumeric() rejects '1.5' and '-2', and `if float(s)` itself raises on 'n/a' (and would drop '0'). A helper keeps the error handling in one tested place, and the walrus avoids parsing each string twice: [v for s in raw if (v := safe_float(s)) is not None].",
        topic="readability-perf", level=3,
        code='raw = ["1.5", "n/a", "2"]',
        diagram="""
 def safe_float(s):
     try:
         return float(s)
     except ValueError:
         return None

 [v for s in raw
  if (v := safe_float(s)) is not None]   -> [1.5, 2.0]
"""),
    fill("To take just the first 5 items from a generator without consuming the rest, use `itertools.____(gen, 5)`.", "islice",
         "It lives in the same module as `chain` and `count`.",
         "Generators don't support gen[:5]. itertools.islice(gen, 5) pulls exactly five items lazily and leaves the remainder for later, "
         "which is how you peek at the first few examples of a streaming dataset without loading it all.",
         topic="genexp", level=3),
    mcq("`probs` maps each label to its predicted probability. Which line gives the 2 most likely labels?",
        ["sorted(probs, key=probs.get, reverse=True)[:2]",
         "sorted(probs.values(), reverse=True)[:2]",
         "sorted(probs, reverse=True)[:2]",
         "[k for k in probs if probs[k] > 0.5][:2]"], 0,
        "What do you get when you loop over a dict: keys, values or pairs?",
        "Iterating a dict gives its keys; key=probs.get ranks each key by its probability. Sorting probs.values() returns the numbers, not the labels; sorting without a key puts the labels in reverse alphabetical order; a > 0.5 filter depends on a threshold and dict order. For a big dict, heapq.nlargest(2, probs, key=probs.get) avoids the full sort.",
        topic="ml-patterns", level=3,
        diagram="""
 keys:      cat   dog   fox
 probs.get: 0.1   0.7   0.2
 sort by value, high first: dog fox cat
 [:2] -> ['dog', 'fox']
""",
        code='probs = {"cat": 0.1, "dog": 0.7, "fox": 0.2}'),
    tf("`copy = [row[:] for row in grid]` gives a grid of numbers whose cells can be changed without affecting the original.", True,
       "What kind of copy does `row[:]` make, and of what?",
       "The comprehension copies every row, and the cells are ints, which can't be mutated, so the two grids are fully independent. "
       "If cells were themselves lists (a grid of token lists) you'd need another level of copying or copy.deepcopy. [r for r in grid] would copy only the outer list.",
       topic="grid-aliasing", level=3),
    mcq("You need to clip every value into the range 0..1 while keeping the list's length. Which works?",
        ["[min(max(x, 0.0), 1.0) for x in xs]",
         "[x for x in xs if 0 <= x <= 1]",
         "[max(min(x, 0.0), 1.0) for x in xs]",
         "[x if 0 <= x <= 1 for x in xs]"], 0,
        "Try each one on -0.5 and on 1.7.",
        "max(x, 0.0) lifts negatives to 0 and min(..., 1.0) caps at 1. A trailing if filters, so out-of-range values vanish and the list gets shorter. With min and max swapped, max(min(x, 0.0), 1.0) returns 1.0 for everything, and an if in front of the for needs an else (SyntaxError). With arrays, np.clip(arr, 0, 1) does it vectorised.",
        topic="conditional-expr", level=3,
        code='xs = [-0.5, 0.3, 1.7]'),
    mcq("Why does swapping the order of the two `if` clauses raise TypeError?",
        ["Stacked ifs run left to right, so `x > 0` meets the None",
         "Stacked ifs run right to left, so the None check is late",
         "Python runs only the first if, so the None check is ignored",
         "Python runs every if on every item, so None is compared"], 0,
        "What does `None > 0` do in Python 3?",
        "Stacked ifs behave like `and`: the second test only runs for items that passed the first. With the guard first, None never reaches the comparison, and -1 is still dropped by the second test; swapped, `None > 0` raises TypeError. Same rule as `user is not None and user.active` in any condition: put the protective check first.",
        topic="filters", level=3,
        diagram="""
 x = None
 if x is not None  -> False -> skipped, next item
 if x > 0          -> never reached
 swapped: None > 0 -> TypeError
""",
        code='xs = [3, None, -1, 5]\nprint([x for x in xs if x is not None if x > 0])\ntry:\n    print([x for x in xs if x > 0 if x is not None])\nexcept TypeError:\n    print("TypeError")'),
    tf("`{frozenset(p) for p in pairs}` can deduplicate unordered pairs like ('a', 'b') and ('b', 'a'), while `{set(p) for p in pairs}` raises TypeError.", True,
       "Set items must be hashable.",
       "A set is mutable and therefore unhashable, so it can't be an item of another set or a dict key. A frozenset is the immutable version, hashable and order-free, "
       "so both pairs become the same frozenset and the snippet counts 2 unique pairs. Useful for deduplicating co-occurrence pairs or undirected graph edges.",
       topic="dict-set", level=3,
       code='pairs = [("a", "b"), ("b", "a"), ("a", "c")]\nprint(len({frozenset(p) for p in pairs}))'),
    tf("`sorted(score(x) for x in huge_dataset)` keeps memory constant because it receives a generator.", False,
       "Can you sort values you haven't all seen yet?",
       "The generator avoids an extra list, but sorted() must hold every value to order them, so it builds a full list anyway. "
       "Genexps save memory only for consumers that need one item at a time: sum, max, min, any, all, or writing to a file. For 'top 10 of a huge stream', use heapq.nlargest(10, gen), which keeps just 10 items.",
       topic="genexp", level=3,
       analogy="Streaming an HTTP response saves memory only if the client processes chunks as they arrive; a client that buffers the whole body to sort it gains nothing."),

    # ---------------------------------------------------------------- level 4
    mcq("Why is the variance 0.0 when a generator is passed in?",
        ["The first sum() uses up xs, so the second adds nothing",
         "The generator turns floats into ints, so x - m is 0",
         "The generator has no length, so n is taken to be 0",
         "The mean comes out wrong, as xs is read out of order"], 0,
        "How many times is `xs` iterated inside the function?",
        "The function reads xs twice. A list can be read any number of times; a generator is exhausted after the first pass, and the second pass silently yields nothing, so the variance is 0.0 with no error. "
        "Functions that iterate more than once should call list(xs) first or document that they need a sequence (typing.Sequence rather than Iterable).",
        topic="genexp", level=4,
        code='def mean_and_var(xs, n):\n    m = sum(xs) / n\n    v = sum((x - m) ** 2 for x in xs) / n\n    return m, v\n\ndata = [1.0, 2.0, 3.0]\nprint(mean_and_var((x for x in data), 3))\nprint(mean_and_var([x for x in data], 3))',
        diagram="""
 gen:  1.0 2.0 3.0 | (empty)
       ^ sum #1    ^ sum #2 sees nothing -> 0.0
 list: [1.0, 2.0, 3.0]  re-read freely
"""),
    mcq("A training script builds `w2i = {w: i for i, w in enumerate(set(tokens))}` and saves the model. At inference, a fresh process rebuilds w2i the same way and predictions are garbage. Why?",
        ["A set of strings has a new order each run, so the ids change",
         "A set drops the words that were seen once, so the ids shift",
         "A dict sorts its keys when it is rebuilt, so the ids are swapped",
         "enumerate starts at 1 in a new process, so the ids are off by one"], 0,
        "Run that line in two separate processes. Which part could differ?",
        "A set's iteration order depends on its elements' hashes, and Python randomises str hashes for every new process (PYTHONHASHSEED), so the same tokens can come out in a different order. "
        "The model's embedding rows then no longer match the words. Make the order explicit (sorted, or dict.fromkeys for first-seen order) and save the vocab file next to the checkpoint.",
        topic="ml-patterns", level=4,
        analogy="Like generating database primary keys from the iteration order of a HashMap: the next deploy reshuffles every foreign key."),
    mcq("Why does the generator version raise RuntimeError instead of quietly returning [1, 2]?",
        ["A StopIteration inside a generator becomes RuntimeError",
         "A generator expression isn't allowed to call next()",
         "A range that is longer than the iterator raises an error",
         "A generator that was never started can't become a list"], 0,
        "What would happen if StopIteration from inside the generator were allowed out?",
        "list() stops when the generator raises StopIteration. If a next() inside the body could leak one, the generator would just look shorter and hide the bug. Since Python 3.7 (PEP 479) it is converted into RuntimeError('generator raised StopIteration'). The list comprehension version isn't a generator, so it raises the StopIteration itself. Pass a default (next(it, None)) or use zip/islice instead.",
        topic="genexp", level=4,
        code='it = iter([1, 2])\ntry:\n    list(next(it) for _ in range(3))\nexcept RuntimeError as e:\n    print("RuntimeError:", e)'),
    tf("Since PEP 709 inlined comprehensions (Python 3.12), a comprehension in a class body can read class-level names in its expression.", False,
       "Inlining was meant to be an invisible speed-up.",
       "PEP 709 changed how comprehensions are compiled, not what they can see: the class body still isn't an enclosing scope for them, so `[n for _ in range(2)]` raises NameError when n is a class attribute. "
       "Only the outermost iterable is evaluated in the class scope. Work around it with a module-level constant or by computing the value in a method or classmethod.",
       topic="scope", level=4,
       code='try:\n    class C:\n        n = 3\n        xs = [n for _ in range(2)]\nexcept NameError as e:\n    print("NameError:", e)'),
    tf("If computing one value in a dict comprehension raises, the target variable keeps its old value: no half-built dict is ever assigned.", True,
       "When does the assignment `d = ...` happen?",
       "The comprehension builds a temporary dict and the assignment runs only after it finishes. An exception skips the assignment, so d is still 'old' in the snippet. "
       "That's atomic from the caller's view, but the work done so far is lost: on a long-running job, a loop that records failures (or a helper returning None) can be more useful.",
       topic="dict-set", level=4,
       analogy="Like a database transaction that rolls back: either the whole dict is committed to d, or nothing is.",
       code='d = "old"\ntry:\n    d = {k: 1 / k for k in [1, 0]}\nexcept ZeroDivisionError:\n    pass\nprint(d)'),
    fill("To make the iteration order of a set of strings the same in every Python run, set the environment variable ____ to a fixed value.", "PYTHONHASHSEED",
         "It controls the random salt used when hashing str and bytes.",
         "By default Python salts str hashes per process (a defence against hash-flooding attacks), so set iteration order can change between runs. "
         "PYTHONHASHSEED=0 fixes it, which also helps make experiments reproducible. Don't rely on it for correctness, though: sorting explicitly is the robust fix.",
         topic="ml-patterns", level=4),
    fill("Creating the generator `(f(x) for x in data if keep(x))` evaluates just one of `f`, `data` and `keep` straight away: ____.", "data",
         "What must Python have before the first item can even be asked for?",
         "The first `for` clause's iterable, called the outermost iterable, is evaluated immediately, so an error there shows up at creation. `f`, `keep` and any later `for` clauses run only when items are pulled, which is why a typo in them hides until the generator is consumed.",
         topic="genexp", level=4),
]
