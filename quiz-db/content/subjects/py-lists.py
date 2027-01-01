from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-lists"

TOPICS = [
    ("indexing-slicing", "Indexing and slicing"),
    ("methods", "List methods"),
    ("copying", "Aliasing, shallow and deep copy"),
    ("nested", "Nested lists (2-D)"),
    ("tuples", "Tuples and unpacking"),
    ("stack-queue", "Lists as stack / queue, deque"),
    ("sorting", "Sorting"),
    ("complexity", "Time complexity"),
    ("mutable-defaults", "Mutable default arguments"),
    ("internals", "How lists work inside"),
    ("iter-tools", "Looping helpers: enumerate, zip, reversed"),
    ("ml-patterns", "Lists in ML code: batches, padding, metrics"),
]

LESSONS = {
    "indexing-slicing": lesson(
        "A list keeps its items in order, and you pick them out by position. Indexing takes one item; "
        "slicing takes a run of items as a new list.",
        ["Positions start at 0, so the first item is `a[0]` and the last item of an n-item list is `a[n - 1]`.",
         "Negative indexes count from the end: `a[-1]` is the last item and `a[-2]` is the one before it.",
         "A slice `a[start:stop]` gives a new list from `start` up to but not including `stop`, so `a[1:3]` holds two "
         "items. Leave out a side to mean \"from the beginning\" or \"to the end\".",
         "A third number is the step: `a[::2]` takes every second item and `a[::-1]` is a reversed copy. "
         "Slicing never changes the original list.",
         "Assigning to a slice changes the list in place and can change its length: `a[1:2] = [7, 8, 9]` replaces "
         "one item with three."],
        example="""
a = [10, 20, 30, 40, 50]
print(a[0], a[-1])       # 10 50
print(a[1:4])            # [20, 30, 40]
print(a[:2], a[-2:])     # [10, 20] [40, 50]
print(a[1::2])           # [20, 40]
print(a[::-1])           # [50, 40, 30, 20, 10]
print(a[7:], a[3:99])    # [] [40, 50]
a[1:3] = [0]             # two items out, one in
print(a)                 # [10, 0, 40, 50]
""",
        trap="`a[10]` on a short list raises `IndexError`, but the slice `a[10:]` quietly returns `[]`. "
             "A slice that runs out of range never fails, it just gives fewer items."),
    "methods": lesson(
        "Lists grow, shrink and get searched through their methods. Most of them change the list in place, "
        "and that decides how you call them.",
        ["`a.append(x)` adds one item at the end, `len(a)` counts the items, and `x in a` tells you whether a value "
         "is present.",
         "`append` always adds exactly one item, even when that item is a list. `a.extend(other)` adds each item of "
         "`other` separately.",
         "`a.insert(i, x)` puts `x` before position `i`. `a.pop()` removes and returns the last item, and `a.pop(i)` "
         "does the same for the item at index `i`.",
         "`a.remove(x)` deletes only the first match and `a.index(x)` returns its position. Both raise `ValueError` "
         "when `x` is absent, while `a.count(x)` simply returns 0.",
         "Methods that change the list (`append`, `extend`, `insert`, `remove`, `sort`, `reverse`, `clear`) return "
         "`None`. `pop` is the exception: it returns the item it removed."],
        example="""
a = [5, 3]
a.append(5)
a.extend([1, 2])
print(a)                 # [5, 3, 5, 1, 2]
a.remove(5)              # the first 5 only
a.insert(1, 9)
print(a)                 # [3, 9, 5, 1, 2]
last = a.pop()
print(last, a)           # 2 [3, 9, 5, 1]
print(a.index(5), a.count(7), 9 in a)   # 2 0 True
a.append([7, 8])         # one item: a list
print(len(a), a[-1])     # 5 [7, 8]
""",
        trap="`a = a.append(5)` throws the list away: `append` returns `None`, so `a` is now `None`. "
             "Call `a.append(5)` on its own line. Also, `a.extend(\"hi\")` adds `'h'` and `'i'`, "
             "because a string is a sequence of characters."),
    "copying": lesson(
        "A list can have more than one name. Knowing when you hold a second name and when you hold a real copy "
        "saves you from data that changes \"by itself\".",
        ["`b = a` copies nothing: `a` and `b` are two names for one list (an alias), so a change made through either "
         "name shows through both.",
         "`a.copy()`, `a[:]` and `list(a)` each build a new outer list, so appending to the copy or replacing one of "
         "its items leaves the original alone.",
         "These are shallow copies: the new list holds the same item objects, so an inner list is still shared between "
         "the original and the copy.",
         "`copy.deepcopy(a)` copies the inner lists as well, which gives a fully independent structure.",
         "`==` asks whether two lists have equal contents, and `is` asks whether they are the very same object. "
         "A copy is `==` to the original but is not the same object."],
        example="""
import copy
a = [1, [2, 3]]
alias, shallow, deep = a, a.copy(), copy.deepcopy(a)
a[0] = 99
a[1].append(4)
print(alias)     # [99, [2, 3, 4]]
print(shallow)   # [1, [2, 3, 4]]
print(deep)      # [1, [2, 3]]
print(alias is a, shallow is a)       # True False
print(a[:] == a, a[:] is a)           # True False
""",
        trap="`b = a[:]` looks like a full copy, but with nested lists `b[0].append(1)` also changes `a[0]`, "
             "because both outer lists point to the same inner list. Use `copy.deepcopy` for nested data."),
    "nested": lesson(
        "A list of lists is the plain-Python way to hold a table or grid: each inner list is one row. "
        "It is the step before a NumPy 2-D array.",
        ["`m[r]` gives row `r`, and `m[r][c]` then picks column `c` from that row. Both indexes start at 0.",
         "`len(m)` is the number of rows and `len(m[0])` is the number of columns in the first row.",
         "`for row in m` walks the rows one by one, and `[row[0] for row in m]` collects the first column.",
         "Build a grid with a comprehension such as `[[0] * 3 for _ in range(2)]`, which makes a separate row list "
         "each time round.",
         "`zip(*m)` swaps rows and columns: `list(zip(*m))` gives the columns as tuples."],
        example="""
m = [[1, 2, 3],
     [4, 5, 6]]
print(m[0][2], len(m), len(m[0]))   # 3 2 3
print([row[0] for row in m])        # [1, 4]
print(list(zip(*m)))     # [(1, 4), (2, 5), (3, 6)]
good = [[0] * 2 for _ in range(2)]
bad = [[0] * 2] * 2      # one row, listed twice
good[0][0] = bad[0][0] = 7
print(good)              # [[7, 0], [0, 0]]
print(bad)               # [[7, 0], [7, 0]]
""",
        trap="`[[0] * 3] * 3` does not make three rows. It makes one row and three references to it, so "
             "`grid[0][0] = 1` shows up in every row. Build the rows with a comprehension."),
    "tuples": lesson(
        "A tuple is a fixed group of values, like a (latitude, longitude) pair. It also powers one of Python's "
        "handiest features: giving several names their values in one line.",
        ["A tuple is written with commas, usually inside round brackets: `(3, 4)`. You index and slice it just like a "
         "list.",
         "A tuple is immutable, meaning it cannot be changed after it is made: `t[0] = 10` raises `TypeError`, and "
         "there is no `append`.",
         "Unpacking gives each item its own name: `x, y = (3, 4)`. The number of names must match the number of items, "
         "or you get `ValueError`.",
         "`a, b = b, a` swaps two values, and a starred name collects the leftover items as a list: "
         "`first, *rest = [10, 20, 30]`.",
         "A tuple of immutable items is hashable (it has a fixed hash value), so it can be a dict key or a set member. "
         "A list cannot."],
        example="""
point = (28.61, 77.21)          # lat, lon of Delhi
lat, lon = point
print(lon)                      # 77.21
lo, hi = 9, 2
lo, hi = hi, lo                 # swap
print(lo, hi)                   # 2 9
head, *tail = ["a", "b", "c"]
print(head, tail)               # a ['b', 'c']
seats = {("S1", 42): "Asha"}    # tuple as a dict key
print(seats[("S1", 42)])        # Asha
print(len((5,)))                # 1
""",
        trap="`(5)` is just the int 5 in brackets, not a tuple. A one-item tuple needs a trailing comma: `(5,)`. "
             "The comma makes the tuple, not the brackets."),
    "stack-queue": lesson(
        "Two everyday patterns: a stack hands back the newest item first (like undo), and a queue serves the "
        "oldest first (like a ticket line). Python has a good tool for each.",
        ["A stack is last in, first out. A plain list does it well: `append(x)` pushes on top and `pop()` takes the "
         "top item off, both at the end of the list.",
         "A queue is first in, first out: items leave in the order in which they arrived.",
         "`a.pop(0)` can serve as a queue but is slow on a long list, because every remaining item has to shift one "
         "place left each time.",
         "`collections.deque` (a double-ended queue) adds and removes quickly at both ends, with `append`, "
         "`appendleft`, `pop` and `popleft`.",
         "`deque(maxlen=n)` keeps only the newest `n` items and drops the oldest automatically, which suits a sliding "
         "window such as the last few loss values."],
        example="""
from collections import deque
stack = ["open", "type"]
stack.append("paste")
print(stack.pop(), stack[-1])   # paste type
q = deque(["asha", "kiran"])
q.append("meena")               # joins at the back
print(q.popleft(), list(q))     # asha ['kiran', 'meena']
q.appendleft("vip")
print(list(q))                  # ['vip', 'kiran', 'meena']
last3 = deque(maxlen=3)
last3.extend([0, 1, 2, 3, 4])   # only 3 fit
print(list(last3))              # [2, 3, 4]
""",
        trap="Draining a long list with `tasks.pop(0)` in a loop takes time that grows with the square of its length, "
             "since each call shifts all the remaining items. Use a `deque` and `popleft()`."),
    "sorting": lesson(
        "Sorting puts items in order: scores from high to low, names from A to Z, files by size. Python gives "
        "you two ways to do it, and they differ in what they return.",
        ["`sorted(a)` returns a new sorted list and leaves `a` unchanged, and it accepts any iterable. `a.sort()` "
         "sorts the list itself in place.",
         "Both sort from smallest to largest by default. Pass `reverse=True` for largest first.",
         "`key=` takes a function that is called once per item, and the items are ordered by its results: "
         "`sorted(words, key=len)` orders words by length.",
         "The sort is stable: items with equal keys keep their original order. A key that returns a tuple, such as "
         "`(-score, name)`, sorts by the first field and breaks ties with the second.",
         "Strings compare character by character, so every uppercase letter sorts before lowercase and `\"10\"` sorts "
         "before `\"9\"`. Comparing an `int` with a `str` raises `TypeError`."],
        example="""
nums = [40, 25, 90]
print(sorted(nums), nums)     # [25, 40, 90] [40, 25, 90]
nums.sort(reverse=True)
print(nums)                   # [90, 40, 25]
towns = ["pune", "goa", "agra", "delhi"]
print(sorted(towns, key=len))
# ['goa', 'pune', 'agra', 'delhi']
print(sorted(["v9", "v10", "V2"]))   # ['V2', 'v10', 'v9']
runs = [("gill", 60), ("rohit", 82), ("asha", 82)]
print(sorted(runs, key=lambda r: (-r[1], r[0])))
# [('asha', 82), ('rohit', 82), ('gill', 60)]
""",
        trap="`result = nums.sort()` leaves `result` as `None`, because `.sort()` sorts in place and returns nothing. "
             "Write `nums.sort()` on its own line, or use `result = sorted(nums)`."),
    "complexity": lesson(
        "The same job can take a blink or a minute depending on which list operation you pick. Big-O notation "
        "says how the work grows as the list grows to n items.",
        ["O(1) means the time stays about the same however long the list is. O(n) means the time grows in step with "
         "the number of items.",
         "Reading or writing `a[i]`, `len(a)`, `a.append(x)` and `a.pop()` are O(1). For append this is an average "
         "(amortised): an occasional append is slower while the list makes more room.",
         "`x in a`, `a.index(x)`, `a.count(x)` and `a.remove(x)` are O(n), because Python checks the items one by one.",
         "`a.insert(0, x)` and `a.pop(0)` are O(n), because every other item has to shift one place.",
         "For many membership checks, convert once to a set, where `x in s` is O(1) on average. For work at the front, "
         "use `collections.deque`."],
        example="""
Operation on a list of n items       Cost
a[i]   len(a)                        O(1)
a.append(x)   a.pop()                O(1)
x in a   a.index(x)   a.remove(x)    O(n)
a.insert(0, x)   a.pop(0)            O(n)

1,000 lookups among 1,000,000 ids:
  in a list: up to 1,000 x 1,000,000 comparisons
  in a set:  about 1,000 hash lookups
""",
        lang="text",
        trap="`if x in big_list` inside a loop looks harmless, but each check scans the list, so n checks on n items "
             "cost O(n^2). Build `seen = set(big_list)` once and test against that."),
    "mutable-defaults": lesson(
        "A default argument value is created once and then reused. With a list as the default, that gives one "
        "of Python's best-known surprises: a function that remembers earlier calls.",
        ["A default value such as `bucket=[]` is evaluated once, when the `def` line runs, not each time the function "
         "is called.",
         "So every call that leaves the argument out gets the same list object, and anything appended in one call is "
         "still there in the next.",
         "Defaults that cannot be changed in place, such as `0`, `\"\"`, `None` or a tuple, are safe.",
         "The standard fix is `def f(x, acc=None):` followed by `if acc is None: acc = []`, which makes a fresh list "
         "on each call.",
         "The stored defaults are visible in `f.__defaults__`, and that is where the growing list lives."],
        example="""
def log_bad(msg, seen=[]):
    seen.append(msg)
    return seen

def log_ok(msg, seen=None):
    if seen is None:
        seen = []            # fresh list per call
    seen.append(msg)
    return seen

print(log_bad("a"), log_ok("a"))   # ['a'] ['a']
print(log_bad("b"), log_ok("b"))   # ['a', 'b'] ['b']
""",
        trap="`def add(item, bucket=[])` does not start with an empty list on each call. The one list made at `def` "
             "time keeps growing, so a later call also returns the earlier calls' items. Default to `None` and "
             "create the list inside the function."),
    "internals": lesson(
        "Seeing what a list really is in memory explains its speed and its copy behaviour: why indexing is "
        "instant, why append is cheap, and why copies share items.",
        ["A list does not hold its items directly. It holds references, which are pointers to objects stored "
         "elsewhere in memory, in one continuous block (an array).",
         "That is why one list can mix types, why `a[i]` is equally fast for any `i`, and why a shallow copy shares "
         "the same item objects.",
         "When the block is full, Python moves the references to a bigger block with spare slots, so most appends "
         "just fill a free slot. This over-allocation makes append O(1) on average.",
         "The list object stays the same while it grows: `id(a)` does not change, and every other name for the list "
         "sees the new items.",
         "`sys.getsizeof(a)` counts only the list's own block of references, not the objects they point to."],
        example="""
import sys
a = []
before = id(a)
sizes = []
for i in range(9):
    a.append(i)
    sizes.append(sys.getsizeof(a))
print(id(a) == before)        # True: same list object
print(len(set(sizes)))        # 3: size grows in jumps
row = [0]
pair = [row, row]             # two references, one object
print(pair[0] is pair[1])     # True
""",
        trap="`sys.getsizeof(a)` is not the memory used by your data. For a list of long strings it reports only the "
             "references, 8 bytes each on 64-bit Python, while the strings themselves take far more."),
    "iter-tools": lesson(
        "Python loops rarely need index arithmetic. A few built-in helpers give you positions, pairs, reverse "
        "order and quick summaries in code that reads well.",
        ["`enumerate(a)` gives `(index, item)` pairs, so `for i, x in enumerate(a)` replaces `range(len(a))`. "
         "Add `start=1` to count from 1.",
         "`zip(a, b)` pairs items by position as tuples: first with first, second with second. It stops at the shorter "
         "input without any error.",
         "`reversed(a)` walks a list from last to first without building a reversed copy. Like `zip` and `enumerate`, "
         "it gives an iterator, which can be read only once.",
         "`min(a)`, `max(a)` and `sum(a)` summarise a list of numbers. `min` and `max` raise `ValueError` on an empty "
         "list unless you pass `default=`.",
         "The loop variable is only a name for the current item: giving it a new value (`x = x * 10`) does not change "
         "the list. Assign to `a[i]`, with `i` from `enumerate`, to change it."],
        example="""
names = ["asha", "kiran", "meena"]
marks = [91, 78]
for i, n in enumerate(names, start=1):
    print(i, n)              # 1 asha / 2 kiran / 3 meena
print(list(zip(names, marks)))
# [('asha', 91), ('kiran', 78)]
print(list(reversed(marks)))         # [78, 91]
print(min(marks), sum(marks))        # 78 169
print(max([], default=0))            # 0
for m in marks:
    m = m + 5                # new value for m only
print(marks)                 # [91, 78]
""",
        trap="`zip(a, b)` with lists of different lengths drops the extra items silently, so a missing label goes "
             "unnoticed. `zip(a, b, strict=True)` raises `ValueError` instead."),
    "ml-patterns": lesson(
        "Before data reaches NumPy or PyTorch it usually lives in plain lists: file paths, token ids, a loss "
        "per epoch. A few list habits cover most of that code.",
        ["Keep a metric history by starting with an empty list and calling `losses.append(value)` once per epoch. "
         "`losses[-1]` is then the latest value.",
         "Cut data into batches with slices: take `data[i:i + size]` for each `i` in `range(0, len(data), size)`. "
         "The last batch may be smaller.",
         "Lists are not vectors: `a + b` joins two lists and `a * 2` repeats one. Convert to a NumPy array for "
         "element-wise maths.",
         "`max(runs, key=...)` picks the best run from a list of results. Shuffle the data before a train/validation "
         "split, so both parts are a fair mix and not just the order the file came in.",
         "Rows of different lengths cannot become a NumPy array directly (`ValueError`), so pad each row to the same "
         "length first."],
        example="""
ids = [11, 12, 13, 14, 15]
batches = [ids[i:i + 2] for i in range(0, len(ids), 2)]
print(batches)           # [[11, 12], [13, 14], [15]]
print([1, 2] + [10, 20], [0] * 3)
# [1, 2, 10, 20] [0, 0, 0]
rows = [[5, 6, 7], [8]]
width = max(len(r) for r in rows)
padded = [r + [0] * (width - len(r)) for r in rows]
print(padded)            # [[5, 6, 7], [8, 0, 0]]
runs = [("lr=0.1", 0.81), ("lr=0.01", 0.93)]
print(max(runs, key=lambda r: r[1])[0])   # lr=0.01
""",
        trap="`random.shuffle(X)` followed by `random.shuffle(y)` puts the two lists in different orders, so each "
             "feature row gets the wrong label and nothing fails. Shuffle one list of `(x, y)` pairs, or shuffle "
             "a list of indexes and use it for both."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- level 1
    out('colors = ["red", "green", "blue"]\nprint(colors[-1])',
        ["blue", "red", "green", "IndexError"], 0,
        "Negative numbers count from the end.",
        "-1 means 'the last item', so colors[-1] is 'blue'. In JS you'd write colors[colors.length - 1].",
        topic="indexing-slicing", level=1,
        diagram="""
 colors = [ "red" | "green" | "blue" ]
 index        0        1        2
 negative    -3       -2       -1
"""),
    out('nums = [10, 20, 30]\nprint(nums[3])',
        ["IndexError", "30", "None", "[]"], 0,
        "How many items are there, and where does counting start?",
        "Valid indexes are 0, 1, 2. Index 3 is past the end, so Python raises IndexError (JS would quietly give undefined).",
        topic="indexing-slicing", level=1,
        analogy="Like asking for seat 4 in a row of 3 seats: there's nothing there, and Python says so instead of handing you an empty chair."),
    out('letters = ["a", "b", "c", "d", "e"]\nprint(letters[1:3])',
        ["['b', 'c']", "['b', 'c', 'd']", "['a', 'b', 'c']", "['c', 'd']"], 0,
        "A slice [start:stop] includes start but stops BEFORE stop.",
        "Index 1 is 'b', index 2 is 'c', and index 3 is excluded: ['b', 'c'].",
        topic="indexing-slicing", level=1,
        diagram="""
 index:    0    1    2    3    4
         [ a  | b  | c  | d  | e ]
              ^start    ^stop (not included)
 result:   ['b', 'c']
"""),
    fill("To get the first three items of a list `a` without writing a start index, write `a[____]` (no spaces).", ":3",
         "Leave out the start and it begins at 0.",
         "a[:3] means 'from the start up to (not including) index 3', i.e. items 0, 1, 2.",
         topic="indexing-slicing", level=1),
    out('fruits = ["apple", "banana"]\nprint("banana" in fruits, "cherry" in fruits)',
        ["True False", "False True", "True True", "1 -1"], 0,
        "`in` asks a yes/no question.",
        "`x in list` gives True if the item is in the list, otherwise False. It's like JS includes().",
        topic="methods", level=1),
    out('stack = [1, 2, 3]\ntop = stack.pop()\nprint(top, stack)',
        ["3 [1, 2]", "1 [2, 3]", "3 [1, 2, 3]", "None [1, 2]"], 0,
        "pop() with no argument works on the end of the list.",
        "pop() removes and returns the last item: 3 comes out, [1, 2] is left.",
        topic="methods", level=1),
    mcq("Which line adds the number 5 to the end of the list `nums`?",
        ["nums.append(5)", "nums.push(5)", "nums.add(5)", "nums + 5"], 0,
        "The JS name doesn't work in Python.",
        "Python lists use append(). push() is JavaScript; add() is for sets; nums + 5 raises TypeError.",
        topic="methods", level=1),
    tf("Every item in a Python list must have the same type, so `[1, 'two', 3.0]` raises TypeError.", False,
       "Think of a JS array.",
       "Lists hold references to any objects, so mixed types are allowed and nothing is raised (though in data work you usually keep one type).",
       topic="methods", level=1),
    out('a = [1, 2, 3]\nb = a\nb[0] = 99\nprint(a[0])',
        ["99", "1", "None", "IndexError"], 0,
        "Did `b = a` make a new list?",
        "b = a just gives the same list a second name, so changing b[0] changes what a sees too.",
        topic="copying", level=1,
        analogy="Two people holding the same house key: if one repaints the house, the other sees it too."),
    out('grid = [[1, 2, 3],\n        [4, 5, 6]]\nprint(grid[1][0])',
        ["4", "2", "1", "5"], 0,
        "First pick the row, then the column inside that row.",
        "grid[1] is the second row [4, 5, 6]; [0] of that is 4.",
        topic="nested", level=1,
        diagram="""
          col 0  col 1  col 2
 row 0 [    1      2      3  ]
 row 1 [    4      5      6  ]   <- grid[1]
            ^ grid[1][0]
"""),
    out('grid = [[1, 2], [3, 4], [5, 6]]\nprint(len(grid), len(grid[0]))',
        ["3 2", "2 3", "6 2", "3 6"], 0,
        "len counts the items at the top level only.",
        "The outer list has 3 rows; the first row has 2 items.",
        topic="nested", level=1),
    mcq("Which of these creates a tuple?",
        ["point = (3, 4)", "point = [3, 4]", "point = {3, 4}", "point = <3, 4>"], 0,
        "What does Python print for a function that returns two values?",
        "( ) makes a tuple, [ ] a list, { } a set. A tuple is a list you can't change.",
        topic="tuples", level=1),
    out('point = (3, 4)\npoint[0] = 10',
        ["TypeError", "IndexError", "ValueError", "(10, 4)"], 0,
        "What did choosing round brackets over square ones promise?",
        "Tuples are immutable (can't be changed after creation), so item assignment raises TypeError.",
        topic="tuples", level=1),
    out('x, y = (3, 4)\nprint(y)',
        ["4", "3", "(3, 4)", "ValueError"], 0,
        "Each name on the left gets one value from the right, in order.",
        "This is unpacking: x gets 3 and y gets 4. Like JS destructuring const [x, y] = [3, 4].",
        topic="tuples", level=1),
    out('nums = [3, 1, 2]\nnums.sort()\nprint(nums)',
        ["[1, 2, 3]", "[3, 1, 2]", "[3, 2, 1]", "None"], 0,
        "Does .sort() change this list, or hand back a separate one?",
        "list.sort() rearranges the list in place into ascending order.",
        topic="sorting", level=1,
        analogy='sort() rearranges the books on your own shelf; sorted() gives you a new, sorted shelf and leaves yours as it was.'),
    tf("A stack (last in, first out) can be built with a plain list using append() and pop().", True,
       "Where does append add, and where does pop() take from?",
       "Both work at the end of the list, so the last thing you append is the first thing pop() returns.",
       topic="stack-queue", level=1,
       analogy="A stack of plates: you put plates on top and take from the top. Same as the browser's back-button history."),
    out('history = []\nhistory.append("home")\nhistory.append("search")\nhistory.append("cart")\nhistory.pop()\nprint(history[-1])',
        ["search", "cart", "home", "IndexError"], 0,
        "pop() removes the last thing added.",
        "'cart' is popped off, so the new last item is 'search'.",
        topic="stack-queue", level=1),

    # ---------------------------------------------------------------- level 2
    out('nums = [0, 1, 2, 3, 4, 5, 6]\nprint(nums[::2])',
        ["[0, 2, 4, 6]", "[0, 2]", "[1, 3, 5]", "[0, 1]"], 0,
        "The third slice number is the step.",
        "[::2] takes every second item from start to end: 0, 2, 4, 6.",
        topic="indexing-slicing", level=2,
        diagram="""
 [ 0  1  2  3  4  5  6 ]
   ^     ^     ^     ^     step 2: take, skip, take...
 -> [0, 2, 4, 6]
"""),
    out('word = ["p", "y", "t", "h", "o", "n"]\nprint(word[::-1][:2])',
        ["['n', 'o']", "['p', 'y']", "['o', 'n']", "['y', 'p']"], 0,
        "Reverse first, then take the first two.",
        "[::-1] reverses to n, o, h, t, y, p; then [:2] keeps ['n', 'o'].",
        topic="indexing-slicing", level=2),
    out('a = [1, 2, 3]\nprint(a[10:], a[1:100])',
        ["[] [2, 3]", "IndexError", "None [2, 3]", "[] IndexError"], 0,
        "What does a slice do when a bound lies past the end?",
        "Out-of-range slice bounds are clipped to the list, so a[10:] is [] and a[1:100] is [2, 3]. Only a[10] would raise.",
        topic="indexing-slicing", level=2),
    out('a = [1, 2]\na.append([3, 4])\nprint(a, len(a))',
        ["[1, 2, [3, 4]] 3", "[1, 2, 3, 4] 4", "[1, 2, [3, 4]] 4", "[1, 2, 3, 4] 3"], 0,
        "append always adds exactly ONE item.",
        "append puts the whole list [3, 4] in as a single item, so the list nests and has length 3. Use extend to add each item.",
        topic="methods", level=2),
    out('a = [1, 2]\na.extend([3, 4])\nprint(a)',
        ["[1, 2, 3, 4]", "[1, 2, [3, 4]]", "[[1, 2], [3, 4]]", "None"], 0,
        "extend unpacks the iterable it gets.",
        "extend adds each item of [3, 4] separately: [1, 2, 3, 4]. Like JS a.push(...other).",
        topic="methods", level=2),
    out('a = [5, 3, 5, 1]\na.remove(5)\nprint(a)',
        ["[3, 5, 1]", "[3, 1]", "[5, 3, 1]", "[5, 3, 5]"], 0,
        "remove takes a value, not an index, and stops early.",
        "remove(x) deletes only the FIRST item equal to x. To remove by position use pop(i) or del a[i].",
        topic="methods", level=2,
        diagram="""
 [ 5 | 3 | 5 | 1 ]
   ^ first 5 found -> removed, search stops
 [ 3 | 5 | 1 ]
"""),
    out('a = ["x", "y"]\na.insert(1, "NEW")\nprint(a)',
        ["['x', 'NEW', 'y']", "['NEW', 'x', 'y']", "['x', 'y', 'NEW']", "['x', 'NEW']"], 0,
        "insert(i, x) puts x so that it ends up AT index i.",
        "Everything from index 1 onwards shifts right: ['x', 'NEW', 'y'].",
        topic="methods", level=2,
        diagram="""
 before:  [ x | y ]
               ^ insert at 1
 after:   [ x | NEW | y ]   (y shifts right)
"""),
    out('nums = [4, 2, 9]\nresult = nums.sort()\nprint(result)',
        ["None", "[2, 4, 9]", "[4, 2, 9]", "True"], 0,
        "What does a method that changes the list in place return?",
        "list.sort() sorts nums in place and returns None. Use sorted(nums) if you want the sorted list back as a value.",
        topic="sorting", level=2),
    out('words = ["kiwi", "fig", "banana"]\nprint(sorted(words, key=len))',
        ["['fig', 'kiwi', 'banana']", "['banana', 'fig', 'kiwi']", "['banana', 'kiwi', 'fig']", "['kiwi', 'fig', 'banana']"], 0,
        "key=len means 'compare by length'.",
        "Lengths are 4, 3, 6, so sorted by length: fig (3), kiwi (4), banana (6).",
        topic="sorting", level=2,
        analogy="Like Array.sort((a, b) => a.length - b.length) in JS, but you give one function that makes a sort key instead of a comparator."),
    out('scores = [70, 95, 82]\nprint(sorted(scores, reverse=True)[0])',
        ["95", "70", "82", "[95, 82, 70]"], 0,
        "reverse=True sorts from biggest to smallest.",
        "Sorted descending gives [95, 82, 70]; [0] is the top score, 95.",
        topic="sorting", level=2),
    out('a = [1, [2, 3]]\nb = a.copy()\nb.append(4)\nprint(a)',
        ["[1, [2, 3]]", "[1, [2, 3], 4]", "[1, [2, 3, 4]]", "[1, 4]"], 0,
        "copy() gives a new outer list.",
        "b is a separate list, so appending to b doesn't touch a.",
        topic="copying", level=2),
    mcq("Which of these does NOT make a new list (it only creates another name for `a`)?",
        ["Assigning it: b = a",
         "Slicing it: b = a[:]",
         "Converting it: b = list(a)",
         "Copying it: b = a.copy()"], 0,
        "Three of them build a fresh outer list.",
        "a[:], list(a) and a.copy() all build a new (shallow) copy. b = a just binds a second name to the same object.",
        topic="copying", level=2),
    out('grid = [[0] * 3 for _ in range(2)]\ngrid[0][0] = 1\nprint(grid)',
        ["[[1, 0, 0], [0, 0, 0]]", "[[1, 0, 0], [1, 0, 0]]", "[[1, 1, 1], [0, 0, 0]]", "[[0, 0, 0], [0, 0, 0]]"], 0,
        "The comprehension runs [0] * 3 once per row.",
        "Each row is a brand-new list, so changing grid[0][0] only touches the first row. This is the safe way to build a grid.",
        topic="nested", level=2,
        analogy="Each row is its own sheet of paper; writing on one sheet doesn't show through on the others."),
    out('a, b = 1, 2\na, b = b, a\nprint(a, b)',
        ["2 1", "1 2", "2 2", "1 1"], 0,
        "The right side is built completely before anything is assigned.",
        "b, a makes the tuple (2, 1) first, then unpacks it into a and b. A swap without a temp variable.",
        topic="tuples", level=2,
        diagram="""
 right side first:  (b, a) -> (2, 1)
 then unpack:        a = 2,  b = 1
"""),
    out('first, *rest = [10, 20, 30, 40]\nprint(first, rest)',
        ["10 [20, 30, 40]", "10 (20, 30, 40)", "[10] [20, 30, 40]", "10 20"], 0,
        "The starred name collects 'everything else'.",
        "first gets 10; *rest gathers the remaining items into a list (always a list, even from a tuple).",
        topic="tuples", level=2,
        diagram="""
 [ 10 | 20   30   40 ]
   |    '-----+-----'
 first      *rest -> [20, 30, 40]
"""),
    out('t = (5)\nprint(type(t).__name__)',
        ["int", "tuple", "list", "SyntaxError"], 0,
        "Compare it with (2 + 3) * 4: what are those brackets doing?",
        "(5) is just the number 5 in brackets. A one-item tuple needs a comma: (5,).",
        topic="tuples", level=2),
    out('from collections import deque\nq = deque(["a", "b"])\nq.append("c")\nprint(q.popleft(), list(q))',
        ["a ['b', 'c']", "c ['a', 'b']", "a ['a', 'b', 'c']", "b ['a', 'c']"], 0,
        "A queue is first in, first out.",
        "popleft() takes from the front: 'a' comes out and ['b', 'c'] is left. deque does this in O(1).",
        topic="stack-queue", level=2,
        diagram="""
 popleft <- [ a | b | c ] <- append
   front                  back
"""),
    mcq("You process a to-do queue by calling `tasks.pop(0)` on a Python list of 1 million items. What's the problem?",
        ["Each call shifts every remaining item left",
         "Each call builds a new list without the item",
         "Each call removes the last item, not the first",
         "Each call searches the list for the value 0"], 0,
        "Would tasks.pop(), at the other end, have the same problem?",
        "A list is a contiguous array, so removing the front means moving all other items: O(n) per call. Use collections.deque and popleft() for O(1).",
        topic="stack-queue", level=2,
        diagram="""
 pop(0):  [ X | b | c | d | ... ]
               <-  <-  <-  every item moves one slot left
"""),
    mcq("What's the typical time complexity of `x in my_list` for a list of n items?",
        ["O(n): it checks the items one by one",
         "O(1): it looks up the item by its hash",
         "O(log n): it halves the list each time",
         "O(n log n): it sorts the list first"], 0,
        "Does a list know where a value is without looking?",
        "A list has no index by value, so `in` scans from the start. For many membership checks convert to a set (O(1) average).",
        topic="complexity", level=2,
        analogy='Finding a name on an unsorted paper guest list: you read down from the top until you find it.'),
    tf("Appending to the end of a Python list is O(1) on average (amortised).", True,
       "What does the list do when it runs out of room, and how often?",
       "Lists over-allocate spare capacity, so most appends just fill a free slot; the occasional resize is spread across many appends.",
       topic="complexity", level=2),
    out('def add(item, bucket=[]):\n    bucket.append(item)\n    return bucket\n\nadd(1)\nprint(add(2))',
        ["[1, 2]", "[2]", "[1]", "None"], 0,
        "Is a new empty list made on every call?",
        "The default [] is created once when def runs and reused, so the second call sees the 1 from the first call.",
        topic="mutable-defaults", level=2,
        analogy="A whiteboard left in a meeting room: every meeting finds the previous meeting's notes still on it."),

    # ---------------------------------------------------------------- level 3
    out('a = [1, 2, 3]\na[1:2] = [7, 8, 9]\nprint(a)',
        ["[1, 7, 8, 9, 3]", "[1, [7, 8, 9], 3]", "[1, 7, 3]", "ValueError"], 0,
        "A normal slice assignment can replace a piece with a bigger piece.",
        "The slice [1:2] (just the 2) is replaced by three items, so the list grows: [1, 7, 8, 9, 3].",
        topic="indexing-slicing", level=3,
        diagram="""
 before: [ 1 | 2 | 3 ]
              ^^^ a[1:2]
 after:  [ 1 | 7 | 8 | 9 | 3 ]
"""),
    out('a = [0, 1, 2, 3, 4]\na[::2] = [9]\nprint(a)',
        ["ValueError", "[9, 1, 3]", "[9, 1, 2, 3, 4]", "[9, 1, 9, 3, 9]"], 0,
        "Count the positions a[::2] picks, then count the new values.",
        "a[::2] picks 3 positions (0, 2, 4); an extended-slice assignment must supply exactly 3 values, otherwise ValueError.",
        topic="indexing-slicing", level=3,
        analogy='Three reserved seats and only one guest: an extended slice must fill every seat it picks.'),
    out('a = [0, 1, 2, 3, 4, 5]\ndel a[::2]\nprint(a)',
        ["[1, 3, 5]", "[0, 2, 4]", "[2, 3, 4, 5]", "TypeError"], 0,
        "del works on slices too.",
        "a[::2] is the even positions 0, 2, 4; deleting them leaves [1, 3, 5].",
        topic="indexing-slicing", level=3),
    out('a = [1, 2]\na.extend("hi")\nprint(a)',
        ["[1, 2, 'h', 'i']", "[1, 2, 'hi']", "TypeError", "[1, 2, ['h', 'i']]"], 0,
        "A string is iterable, one character at a time.",
        "extend iterates whatever it's given; iterating 'hi' yields 'h' then 'i'. Use append('hi') to add the whole string.",
        topic="methods", level=3),
    out('a = [1, 2]\nb = a\na += [3]\nprint(b)\na = a + [4]\nprint(b)',
        ["[1, 2, 3]\n[1, 2, 3]", "[1, 2]\n[1, 2]", "[1, 2, 3]\n[1, 2, 3, 4]", "[1, 2, 3, 4]\n[1, 2, 3, 4]"], 0,
        "One of these mutates, the other builds a new list.",
        "a += [3] extends the existing list in place (b sees it). a = a + [4] creates a new list and rebinds only a, so b stays [1, 2, 3].",
        topic="methods", level=3,
        diagram="""
 a += [3]:     a, b --> [1, 2, 3]       (same list grew)
 a = a + [4]:  a ----> [1, 2, 3, 4]    (new list)
               b ----> [1, 2, 3]
"""),
    out('a = [1, 2, 3]\nalias = a\na = []\nprint(alias)\nb = [1, 2, 3]\nalias2 = b\nb.clear()\nprint(alias2)',
        ["[1, 2, 3]\n[]", "[]\n[]", "[1, 2, 3]\n[1, 2, 3]", "[]\n[1, 2, 3]"], 0,
        "Rebinding a name vs emptying the object.",
        "a = [] points a at a new empty list; the old one (still held by alias) is untouched. b.clear() empties the shared object, so alias2 sees [].",
        topic="methods", level=3),
    out('a = [[1, 2], [3, 4]]\nb = a[:]\nb[0].append(99)\nprint(a)',
        ["[[1, 2, 99], [3, 4]]", "[[1, 2], [3, 4]]", "[[1, 2], [3, 4], 99]", "[[99], [3, 4]]"], 0,
        "a[:] copies the outer list. What about the rows inside?",
        "A shallow copy makes a new outer list but both lists point at the SAME inner lists, so b[0].append changes a[0] too.",
        topic="copying", level=3,
        diagram="""
 a ---> [ * , * ]
          |   |
          v   v
        [1,2] [3,4]     <- shared rows
          ^   ^
          |   |
 b ---> [ * , * ]       (new outer list)
"""),
    out('import copy\na = [[1, 2], [3, 4]]\nb = copy.deepcopy(a)\nb[0].append(99)\nprint(a, b[0])',
        ["[[1, 2], [3, 4]] [1, 2, 99]", "[[1, 2, 99], [3, 4]] [1, 2, 99]", "[[1, 2], [3, 4]] [1, 2]", "TypeError"], 0,
        "deepcopy copies every level.",
        "deepcopy also copies the inner lists, so b's rows are independent and a is untouched.",
        topic="copying", level=3,
        analogy="Shallow copy is copying a folder of shortcuts; deep copy is copying the folder and every file the shortcuts point to."),
    out('grid = [[0] * 3] * 3\ngrid[0][0] = 1\nprint(grid)',
        ["[[1, 0, 0], [1, 0, 0], [1, 0, 0]]", "[[1, 0, 0], [0, 0, 0], [0, 0, 0]]", "[[1, 1, 1], [0, 0, 0], [0, 0, 0]]", "TypeError"], 0,
        "* 3 on the outer list repeats a reference, not a fresh row.",
        "[[0]*3]*3 makes ONE row and three references to it, so changing grid[0][0] shows up in every row. Use [[0]*3 for _ in range(3)].",
        topic="nested", level=3,
        diagram="""
 grid -> [ * , * , * ]
           \\   |   /
            v  v  v
          [ 0, 0, 0 ]   <- one row, three arrows
"""),
    out('m = [[1, 2, 3], [4, 5, 6]]\nt = list(zip(*m))\nprint(t)',
        ["[(1, 4), (2, 5), (3, 6)]", "[[1, 4], [2, 5], [3, 6]]", "[(1, 2, 3), (4, 5, 6)]", "[(1, 2), (3, 4), (5, 6)]"], 0,
        "*m passes each row as a separate argument; zip pairs up items by position.",
        "zip(row0, row1) gives (1, 4), (2, 5), (3, 6): the transpose, as tuples (not lists).",
        topic="nested", level=3,
        diagram="""
 m:  [1, 2, 3]       zip(*m):  (1, 4)
     [4, 5, 6]                 (2, 5)
                               (3, 6)
 rows become columns
"""),
    out('t = (1, [2, 3])\nt[1].append(4)\nprint(t)',
        ["(1, [2, 3, 4])", "TypeError", "(1, [2, 3])", "(1, [2, 3], 4)"], 0,
        "The tuple can't change which objects it holds. Can those objects change?",
        "The tuple still holds the same list object; the list itself is mutable, so append works.",
        topic="tuples", level=3),
    out('d = {}\nd[(1, 2)] = "ok"\nd[[1, 2]] = "bad"',
        ["TypeError", "KeyError", "ValueError", "Nothing is printed and both keys are stored"], 0,
        "Only hashable things can be dict keys.",
        "A tuple of ints is hashable and works as a key; a list is mutable and unhashable, so d[[1, 2]] raises TypeError.",
        topic="tuples", level=3),
    out('from collections import deque\nlast = deque(maxlen=3)\nfor x in [1, 2, 3, 4, 5]:\n    last.append(x)\nprint(list(last))',
        ["[3, 4, 5]", "[1, 2, 3]", "[1, 2, 3, 4, 5]", "IndexError"], 0,
        "A full bounded deque drops from the opposite end.",
        "With maxlen=3, each new append pushes the oldest item out the left: you keep the last 3. Handy for moving averages of training loss.",
        topic="stack-queue", level=3,
        diagram="""
 append 4:  [1, 2, 3] -> [2, 3, 4]   (1 falls out)
 append 5:  [2, 3, 4] -> [3, 4, 5]   (2 falls out)
"""),
    out('rows = [("bob", 30), ("amy", 25), ("cat", 30)]\nprint(sorted(rows, key=lambda r: r[1]))',
        ["[('amy', 25), ('bob', 30), ('cat', 30)]", "[('amy', 25), ('cat', 30), ('bob', 30)]", "[('bob', 30), ('cat', 30), ('amy', 25)]", "TypeError"], 0,
        "Python's sort is stable.",
        "Sort by age; bob and cat tie at 30, and a stable sort keeps their original order (bob before cat).",
        topic="sorting", level=3),
    out('rows = [("bob", 30), ("amy", 25), ("cat", 30)]\nprint(sorted(rows, key=lambda r: (-r[1], r[0])))',
        ["[('bob', 30), ('cat', 30), ('amy', 25)]", "[('amy', 25), ('bob', 30), ('cat', 30)]", "[('cat', 30), ('bob', 30), ('amy', 25)]", "TypeError"], 0,
        "Tuples compare item by item; the minus flips one direction.",
        "Key (-age, name): age descending first, then name ascending to break ties: bob, cat, then amy.",
        topic="sorting", level=3),
    out('print(sorted(["banana", "Apple", "cherry"]))',
        ["['Apple', 'banana', 'cherry']", "['banana', 'Apple', 'cherry']", "['Apple', 'cherry', 'banana']", "['cherry', 'banana', 'Apple']"], 0,
        "Strings compare by character code.",
        "Uppercase letters have smaller codes than lowercase, so 'Apple' comes first. Use key=str.lower for case-insensitive order.",
        topic="sorting", level=3),
    out('print(sorted([3, "1", 2]))',
        ["TypeError", "[2, 3, '1']", "['1', 2, 3]", "[1, 2, 3]"], 0,
        "Can Python decide whether 3 < '1'?",
        "Python 3 refuses to order int against str and raises TypeError (JS would coerce silently).",
        topic="sorting", level=3,
        analogy='Like asking whether a banana is bigger than the number 3: Python refuses to guess, where JS would quietly convert one of them.'),
    mcq("You need to check `user_id in seen` 100,000 times against 100,000 ids. Which is the right fix if `seen` is a list?",
        ["Convert seen to a set once, then check membership",
         "Sort seen once, then check membership with `in`",
         "Call seen.index(user_id) and catch the ValueError",
         "Convert seen to a tuple once, then check membership"], 0,
        "What does a single check cost in each version?",
        "List membership is O(n), so 100k checks is ~10^10 steps. A set is hashed: O(1) average per check.",
        topic="complexity", level=3,
        analogy='A list is reading the whole guest list each time; a set is a bouncer who knows instantly whether a name is on it.'),
    mcq("Which operation on a list of n items is O(n), not O(1)?",
        ["a.insert(0, x)",
         "a.append(x)",
         "x = a[n // 2]",
         "a.pop()"], 0,
        "How many existing items have to move in each case?",
        "Inserting at the front moves all n items one slot right. Append, pop from the end and access by index don't move anything.",
        topic="complexity", level=3),
    out('def add(item, bucket=None):\n    if bucket is None:\n        bucket = []\n    bucket.append(item)\n    return bucket\n\nadd(1)\nprint(add(2))',
        ["[2]", "[1, 2]", "None", "[None, 2]"], 0,
        "Where is the list created now?",
        "With the None sentinel, a fresh list is created inside each call, so the calls don't share state.",
        topic="mutable-defaults", level=3),
    tf("A Python list of 1,000 floats stores the 1,000 float values directly next to each other in memory, like a C double array.", False,
       "Each item is a full Python object.",
       "A list stores pointers (references) to float objects that live elsewhere. That's why NumPy arrays, which store raw values contiguously, are much smaller and faster.",
       topic="internals", level=3),
    out('x = [0]\na = [x, x]\na[0].append(1)\nprint(a)',
        ["[[0, 1], [0, 1]]", "[[0, 1], [0]]", "[[0], [0], 1]", "[[0, 1]]"], 0,
        "Both slots hold a reference to the same object.",
        "a contains the same list x twice; mutating it through a[0] is visible through a[1].",
        topic="internals", level=3),

    # ---------------------------------------------------------------- level 4
    out('t = ([1],)\ntry:\n    t[0] += [2]\nexcept TypeError:\n    print("TypeError")\nprint(t)',
        ["TypeError\n([1, 2],)", "TypeError\n([1],)", "([1, 2],)", "([1],)"], 0,
        "`x += y` is two steps: call x.__iadd__(y), then assign the result back.",
        "list.__iadd__ extends the list in place first; then storing the result back into t[0] fails because tuples are immutable. So it raises AND the list is changed.",
        topic="methods", level=4),
    out('a = [1, 2, 3]\na[:0] = [0]\na[len(a):] = [4]\nprint(a)',
        ["[0, 1, 2, 3, 4]", "[[0], 1, 2, 3, [4]]", "[1, 2, 3]", "ValueError"], 0,
        "An empty slice is a position you can insert into.",
        "a[:0] is the empty slice before index 0 (prepend); a[len(a):] is the empty slice after the end (append).",
        topic="indexing-slicing", level=4,
        diagram="""
 a[:0]          a[len(a):]
   v               v
   | 1 | 2 | 3 |      <- empty slices at both ends
 -> [0, 1, 2, 3, 4]
"""),
    out('a = list(range(10))\ns = slice(1, 8, 3)\nprint(a[s], s.indices(5))',
        ["[1, 4, 7] (1, 5, 3)", "[1, 4, 7] (1, 8, 3)", "[1, 4] (1, 5, 3)", "[1, 4, 7, 10] (1, 5, 3)"], 0,
        "indices(n) clips the slice to a sequence of length n.",
        "a[1:8:3] is 1, 4, 7. slice.indices(5) clamps stop 8 to the length 5, giving (1, 5, 3).",
        topic="indexing-slicing", level=4),
    out('nums = [2, 4, 6, 8]\nfor n in nums:\n    if n % 2 == 0:\n        nums.remove(n)\nprint(nums)',
        ["[4, 8]", "[]", "[2, 4, 6, 8]", "RuntimeError"], 0,
        "The loop walks by index; removing shifts items left under it.",
        "Removing 2 shifts 4 into index 0, but the loop moves to index 1 (now 6), skipping 4. Same for 8. Iterate over a copy or build a new list.",
        topic="nested", level=4,
        diagram="""
 step 1: i=0 [2, 4, 6, 8]  remove 2 -> [4, 6, 8]
 step 2: i=1 [4, 6, 8]     sees 6 (4 was skipped!)
         remove 6 -> [4, 8]
 step 3: i=2 past the end -> loop stops
"""),
    out('rows = [[]] * 3\nrows[0].append("x")\nrows[1] = ["y"]\nprint(rows)',
        ["[['x'], ['y'], ['x']]", "[['x'], ['y'], []]", "[['x'], ['x', 'y'], ['x']]", "[['x'], ['y'], ['y']]"], 0,
        "Mutating an inner list vs replacing a slot are different things.",
        "All three slots start pointing at one shared list, so append shows 'x' everywhere. rows[1] = ['y'] rebinds only slot 1 to a new list.",
        topic="nested", level=4,
        diagram="""
 rows -> [ * , * , * ]     all three -> ['x']
 rows[1] = ['y']:
 rows -> [ * , * , * ]
           |   |   '--> ['x']
           |   '------> ['y'] (new list)
           '----------> ['x']
"""),
    out('import copy\nshared = [0]\na = [shared, shared]\nb = copy.deepcopy(a)\nb[0].append(1)\nprint(b, b[0] is b[1])',
        ["[[0, 1], [0, 1]] True", "[[0, 1], [0]] False", "[[0, 1], [0]] True", "[[0], [0]] False"], 0,
        "deepcopy keeps a memo of objects it has already copied.",
        "deepcopy copies `shared` once and reuses that copy for the second slot, preserving the shared structure (and handling cycles the same way).",
        topic="copying", level=4),
    out('a = [1, 2]\nb = [1, 2]\nprint(a == b, a is b, a[:] is a)',
        ["True False False", "True True False", "True False True", "False False False"], 0,
        "== compares contents; is compares identity.",
        "Two separately built lists are equal but different objects; a[:] always builds a new list, so it's never `is` a.",
        topic="copying", level=4),
    mcq("Why is `sum(list_of_lists, [])` a poor way to flatten 10,000 small lists?",
        ["Each step copies everything joined so far",
         "Each step flattens one more level of nesting",
         "Each step sorts the items joined so far",
         "Each step checks the type of every old item"], 0,
        "What does `acc + next_list` cost when acc is already long?",
        "sum does acc = acc + item each step, copying everything so far every time: O(n^2). Use itertools.chain.from_iterable or a comprehension.",
        topic="complexity", level=4,
        analogy='Like photocopying the whole growing pile every time you add one more page.'),
    mcq("`bisect.insort(a, x)` finds the insert position in O(log n). What's the total cost of one insort on a list?",
        ["O(n), as the insert shifts items",
         "O(log n), as the search dominates",
         "O(1) amortised, as with append",
         "O(n log n), as it sorts the list again"], 0,
        "Finding the spot and making room are two separate costs.",
        "The binary search is O(log n) but list.insert shifts the tail, which is O(n). For many sorted inserts consider a heap or a balanced structure.",
        topic="complexity", level=4,
        analogy='You find your place in a cinema queue quickly, but everyone behind you still has to step back one place.'),
    out('def f(x, acc=[]):\n    acc.append(x)\n    return acc\n\nf(1); f(2)\nprint(f.__defaults__)',
        ["([1, 2],)", "([],)", "(None,)", "[1, 2]"], 0,
        "Defaults are stored on the function object.",
        "The default list is created once at def time and kept in f.__defaults__; every call that relies on it mutates that same object.",
        topic="mutable-defaults", level=4),
    tf("This is a safe pattern: `def log(msg, when=time.time()):` gives each call the current time.", False,
       "When is the default expression evaluated?",
       "Default expressions run once when `def` executes, so `when` is frozen at import time for every call. Use when=None and compute inside.",
       topic="mutable-defaults", level=4),
    out('calls = 0\ndef key(x):\n    global calls\n    calls += 1\n    return -x\n\nsorted([5, 3, 8, 1, 9, 2], key=key)\nprint(calls)',
        ["6", "15", "12", "36"], 0,
        "When is the cheapest moment to work out each element's key?",
        "The key function is called exactly once per element (6), not once per comparison. That's why an expensive key is still cheap-ish.",
        topic="sorting", level=4),
    out('pairs = [("a", 1), ("b", 1), ("c", 0)]\nprint([p[0] for p in sorted(pairs, key=lambda p: p[1], reverse=True)])',
        ["['a', 'b', 'c']", "['b', 'a', 'c']", "['c', 'b', 'a']", "['c', 'a', 'b']"], 0,
        "Does reverse=True also reverse the order of ties?",
        "reverse=True keeps stability: equal keys stay in their original order (a before b). It is NOT the same as sorted(...)[::-1], which would give b before a.",
        topic="sorting", level=4),
    out('import sys\na = []\nsizes = []\nfor i in range(10):\n    a.append(i)\n    sizes.append(sys.getsizeof(a))\nprint(len(set(sizes)))',
        ["3", "10", "1", "5"], 0,
        "getsizeof only changes when the list's spare capacity runs out.",
        "CPython over-allocates: capacity jumps 0 -> 4 -> 8 -> 16 over these 10 appends, so only 3 distinct sizes appear. That spare room is what makes append amortised O(1).",
        topic="internals", level=4,
        diagram="""
 len:   1  2  3  4 | 5  6  7  8 | 9 10
 cap:   4  4  4  4 | 8  8  8  8 | 16 16
 size: 88 88 88 88 |120 ...     |184 184
"""),
    out('import sys\nsmall = ["a"] * 3\nbig = ["a" * 10_000] * 3\nprint(sys.getsizeof(small) == sys.getsizeof(big))',
        ["True", "False", "TypeError", "It depends on PYTHONHASHSEED"], 0,
        "What does a list actually store in each slot?",
        "getsizeof counts the list header plus its pointer array, not the objects pointed to; both lists hold 3 pointers, so they're the same size.",
        topic="internals", level=4),
    tf("When a list grows past its capacity and CPython moves its items to a bigger buffer, `id(the_list)` changes.", False,
       "Which piece of memory does id() describe?",
       "The list object (header) stays put; only its internal pointer array is reallocated. So id() and every alias stay valid.",
       topic="internals", level=4),
    mcq("Why does CPython grow a list's capacity by a proportion of its size (about 1/8 extra plus a little) instead of a fixed +10 slots?",
        ["It makes copying O(1) per append on average",
         "It lets the list shrink later without a copy",
         "It lets the OS give memory in powers of two",
         "It keeps the unused slots below ten per list"], 0,
        "Count how many times you copy everything when growing to n items.",
        "Growing by a constant means about n/10 resizes, each copying O(n) items: O(n^2) total, or O(n) per append. Geometric growth means O(log n) resizes whose copy costs sum to O(n), so each append is O(1) amortised.",
        topic="internals", level=4,
        analogy="Same reason Java's ArrayList grows by 1.5x and C++ vector by ~2x."),
    mcq("Which is a fair reason to use a tuple instead of a list for a fixed record like (lat, lon)?",
        ["It is hashable, so it can be a dict key or a set member",
         "It is indexed in O(1), while a list is indexed in O(n)",
         "It is kept in sorted order, so searching it is faster",
         "It is unlimited in size, while a list has a maximum"], 0,
        "Think about what immutability allows.",
        "Tuples can be hashed (if their items are) because they are immutable. They also signal 'fixed shape' and take slightly less memory, as they skip the over-allocation lists need. Both index in O(1).",
        topic="tuples", level=4,
        analogy='A tuple is a sealed, labelled envelope; a list is a whiteboard anyone can edit.'),
    out('a, b, *c, d = range(4)\nprint(c)\nx, y = [1, 2, 3]',
        ["[2]\nValueError", "[]\nValueError", "[2, 3]\nValueError", "[2]\nTypeError"], 0,
        "Fixed names are filled from both ends first; the starred one takes what's left. Plain unpacking must match exactly.",
        "range(4) is 0..3: a=0, b=1, d=3, so c=[2]. Then x, y = [1, 2, 3] has one value too many: ValueError (too many values to unpack).",
        topic="tuples", level=4),
    fill("`deque` is O(1) at both ends because it's implemented as a doubly-linked list of fixed-size ____ (six letters, starting with b).", "blocks",
         "It's not one big array.",
         "CPython's deque is a linked list of blocks of 64 slots each: O(1) appends/pops at either end, but indexing into the middle is O(n).",
         topic="stack-queue", level=4),

    # ================================================================ second set
    # ---------------------------------------------------------------- level 1
    out('nums = [5, 10, 15, 20]\nprint(nums[0], nums[len(nums) - 1])',
        ["5 20", "5 15", "10 20", "IndexError"], 0,
        "The last valid index is one less than the length.",
        "len(nums) is 4, so the last index is 3 and nums[3] is 20. nums[len(nums)] would be IndexError; nums[-1] is the short way to write the same thing.",
        topic="indexing-slicing", level=1),
    mcq("You want to print each item of `names` with its position (0, 1, 2...). Which loop is the Python way?",
        ["for i, name in enumerate(names):", "for i in names.index():", "for name, i in names:", "for i = 0; i < len(names); i++:"], 0,
        "There's a built-in that hands you (position, item) pairs.",
        "enumerate(names) yields (0, first), (1, second), ... so you unpack both at once. The C-style for loop doesn't exist in Python.",
        topic="iter-tools", level=1,
        analogy="Like a deli ticket machine: every item that comes through gets its number stamped on it."),
    out('nums = [4, 1, 7]\nprint(min(nums), max(nums), sum(nums))',
        ["1 7 12", "4 7 12", "1 7 3", "[1, 4, 7] 12"], 0,
        "Three built-ins, three single answers.",
        "min and max scan for the smallest and largest item; sum adds them all: 4 + 1 + 7 = 12. No loop needed.",
        topic="iter-tools", level=1),
    out('losses = []\nfor epoch in range(3):\n    losses.append(1 / (epoch + 1))\nprint(len(losses), losses[-1])',
        ["3 0.3333333333333333", "3 1.0", "2 0.5", "3 0.33"], 0,
        "epoch goes 0, 1, 2; the last value appended is 1 / 3.",
        "One value is appended per epoch, so 3 items; the last is 1/3 printed in full. Keeping a list of losses like this is how training curves are logged and plotted.",
        topic="ml-patterns", level=1),

    # ---------------------------------------------------------------- level 2
    out('names = ["amy", "bob"]\nscores = [90, 80]\nfor n, s in zip(names, scores):\n    print(n, s)',
        ["amy 90\nbob 80", "amy bob\n90 80", "('amy', 90)\n('bob', 80)", "amy 80\nbob 90"], 0,
        "zip pairs the first with the first, the second with the second.",
        "zip walks both lists in step and yields (name, score) tuples, which the loop unpacks. In ML this is how you walk features and labels together.",
        topic="iter-tools", level=2,
        analogy="A zipper: tooth 1 from the left side locks with tooth 1 from the right side, and so on.",
        diagram="""
 names:   "amy"      "bob"
            |          |
 scores:    90         80
            v          v
 zip:   ("amy", 90) ("bob", 80)
"""),
    out('print(list(zip([1, 2, 3], ["a", "b"])))',
        ["[(1, 'a'), (2, 'b')]", "[(1, 'a'), (2, 'b'), (3, None)]", "ValueError", "[(1, 'a'), (2, 'b'), 3]"], 0,
        "zip stops when the SHORTER input runs out.",
        "The 3 has no partner, so it is silently dropped. If features and labels have different lengths, zip hides the bug: pass strict=True (3.10+) to make it raise.",
        topic="iter-tools", level=2),
    out('data = list(range(7))\nbatches = [data[i:i + 3] for i in range(0, len(data), 3)]\nprint(batches)',
        ["[[0, 1, 2], [3, 4, 5], [6]]", "[[0, 1, 2], [3, 4, 5]]", "[[0, 1, 2], [3, 4, 5], [6, 0, 0]]", "IndexError"], 0,
        "range(0, 7, 3) gives the start of each batch; slices never go out of range.",
        "Starts are 0, 3, 6. The last slice data[6:9] just returns [6], a short final batch. This is what a DataLoader does with drop_last=False.",
        topic="ml-patterns", level=2,
        diagram="""
 data:   0 1 2 | 3 4 5 | 6
         -----   -----   -
 batch:    0       1     2   (short last batch)
"""),
    out('a = [3, 1, 2]\nprint(a.index(2), a.count(5))',
        ["2 0", "1 0", "2 -1", "ValueError"], 0,
        "index finds a position; count counts how many.",
        "2 sits at position 2. 5 never appears, so count gives 0 (count never raises; index would raise for a missing value).",
        topic="methods", level=2),
    out('a = [1, 2, 3, 4, 5]\nprint(a[-3:-1])',
        ["[3, 4]", "[3, 4, 5]", "[4, 5]", "[]"], 0,
        "Translate the negatives to positions first.",
        "-3 is index 2 (the 3) and -1 is index 4 (the 5), which is excluded, so you get [3, 4].",
        topic="indexing-slicing", level=2),
    fill("To loop over `items` from last to first without building a reversed copy, write `for x in ____(items):`", "reversed",
         "A built-in function, not a slice.",
         "reversed(items) returns an iterator that walks backwards. items[::-1] also works but copies the whole list first.",
         topic="iter-tools", level=2),
    out('a = [1, 2]\nb = [3, 4]\nprint(a + b, a * 2)',
        ["[1, 2, 3, 4] [1, 2, 1, 2]", "[4, 6] [2, 4]", "[1, 2, 3, 4] [2, 4]", "[4, 6] [1, 2, 1, 2]"], 0,
        "Lists are containers, not vectors.",
        "+ joins lists and * repeats them. If you expected element-wise maths ([4, 6] and [2, 4]) you need NumPy arrays: np.array(a) + np.array(b).",
        topic="ml-patterns", level=2),
    tf("`[1, 2, 3].index(4)` returns -1, like JavaScript's indexOf.", False,
       "How does Python usually report that a value isn't there?",
       "list.index raises ValueError when the value is missing. Check `if x in a:` first, or catch ValueError. (str.find returns -1, but lists have no find.)",
       topic="methods", level=2),
    out('m = [[1, 2], [3, 4], [5, 6]]\nprint([row[1] for row in m])',
        ["[2, 4, 6]", "[3, 4]", "[1, 3, 5]", "[[3, 4]]"], 0,
        "m[1] would be a row. How do you get one item from each row?",
        "The comprehension takes item 1 of every row, which is column 1. With plain lists there's no m[:, 1]; that's NumPy syntax.",
        topic="nested", level=2),
    out('a = [1, 2, 3]\nfor x in a:\n    x *= 10\nprint(a)',
        ["[1, 2, 3]", "[10, 20, 30]", "[10, 2, 3]", "TypeError"], 0,
        "x is a name for each item, not a slot in the list.",
        "x *= 10 makes a new int and rebinds x; the list still holds the old ints. To change items, write a[i] = ... with enumerate, or build a new list.",
        topic="iter-tools", level=2),
    out('runs = [{"lr": 0.1, "acc": 0.8}, {"lr": 0.01, "acc": 0.9}]\nbest = max(runs, key=lambda r: r["acc"])\nprint(best["lr"])',
        ["0.01", "0.1", "0.9", "TypeError"], 0,
        "max compares the runs by the value key= returns.",
        "key picks the accuracy to compare, but max returns the whole winning run, so you can read its lr. Handy for picking the best hyperparameters.",
        topic="ml-patterns", level=2),

    # ---------------------------------------------------------------- level 3
    out('pairs = zip([1, 2, 3], ["a", "b"], strict=True)\nprint(list(pairs))',
        ["ValueError", "[(1, 'a'), (2, 'b')]", "TypeError", "[(1, 'a'), (2, 'b'), (3, None)]"], 0,
        "strict=True turns a silent truncation into an error.",
        "With strict=True, zip raises ValueError as soon as one input runs out before the other. Use it whenever two lists must line up, e.g. predictions and labels.",
        topic="iter-tools", level=3),
    tf("A `zip` object can be looped over twice; the second loop gives the same pairs again.", False,
       "What kind of object does zip give back?",
       "Iterators are single-use: after list(z) consumes it, a second list(z) is []. Wrap it in list() once if you need it more than once.",
       topic="iter-tools", level=3),
    mcq("You shuffle training data with `random.shuffle(X)` and then `random.shuffle(y)`. What's wrong?",
        ["Each shuffle uses its own random order, so the pairs break",
         "Each shuffle returns a new list, so X and y don't change",
         "Each shuffle sorts the list first, so the order isn't random",
         "Each shuffle needs a NumPy array, so lists raise an error"], 0,
        "After both calls, which label sits at the position of the old X[0]?",
        "The pairs (X[i], y[i]) are broken, so the model trains on random labels and accuracy drops to chance. Shuffle one list of indices and apply it to both, or shuffle zipped pairs.",
        topic="ml-patterns", level=3,
        analogy="Shuffling the question cards and, separately, the answer cards: every card is still there, but the answers no longer match."),
    out('seqs = [[5, 2], [7], [1, 4, 9]]\nL = max(len(s) for s in seqs)\npadded = [s + [0] * (L - len(s)) for s in seqs]\nprint(padded)',
        ["[[5, 2, 0], [7, 0, 0], [1, 4, 9]]", "[[5, 2], [7], [1, 4, 9]]", "[[0, 5, 2], [0, 0, 7], [1, 4, 9]]", "[[5, 2, 0], [7, 0], [1, 4, 9]]"], 0,
        "Each row gets as many zeros as it is short of the longest.",
        "L is 3, so rows get 1, 2 and 0 zeros on the right. Token-id sequences are padded like this (with a pad id) so a batch becomes a rectangle a tensor can hold.",
        topic="ml-patterns", level=3,
        diagram="""
 [5 2 .]     [5 2 0]
 [7 . .]  -> [7 0 0]    pad id = 0, length = 3
 [1 4 9]     [1 4 9]
"""),
    out('import numpy as np\nnp.array([[1, 2], [3]])',
        ["ValueError", "TypeError", "Nothing is printed; it makes a 2x2 array", "IndexError"], 0,
        "What shape would this array need to have?",
        "NumPy 2 refuses ragged nested lists ('inhomogeneous shape') unless you pass dtype=object. Pad the rows first, as tokenizers do.",
        topic="ml-patterns", level=3),
    out('a = [1, 2, 3, 4, 5]\na[1:4] = []\nprint(a)',
        ["[1, 5]", "[1, [], 5]", "[1, 2, 5]", "ValueError"], 0,
        "Replacing a slice with an empty list...",
        "The three items at positions 1, 2, 3 are replaced by nothing, so the list shrinks. Same effect as del a[1:4].",
        topic="indexing-slicing", level=3),
    out('a = list(range(6))\nprint(a[4:1:-1], a[1:4:-1])',
        ["[4, 3, 2] []", "[4, 3, 2, 1] [3, 2, 1]", "[] [3, 2, 1]", "[4, 3, 2] [1, 2, 3]"], 0,
        "With a negative step, start must be to the RIGHT of stop.",
        "a[4:1:-1] walks 4, 3, 2 and stops before 1. a[1:4:-1] asks to walk backwards from 1 to 4, which is impossible, so it's empty (no error).",
        topic="indexing-slicing", level=3),
    out('a = [1, 2, 3]\nprint(a.reverse(), a[::-1], a)',
        ["None [1, 2, 3] [3, 2, 1]", "[3, 2, 1] [3, 2, 1] [3, 2, 1]", "None [3, 2, 1] [1, 2, 3]", "[3, 2, 1] [1, 2, 3] [1, 2, 3]"], 0,
        "Arguments are evaluated left to right, and reverse() works in place.",
        "a.reverse() flips a and returns None. By the time a[::-1] runs, a is [3, 2, 1], so its reversed copy is [1, 2, 3].",
        topic="methods", level=3),
    mcq("What is `a` after this code runs?",
        ["[1, 2, 3, 'y', 'x']", "[1, 2, 3, 'x', 'y']", "IndexError", "[1, 2, 'y', 3, 'x']"], 0,
        "insert never raises for a big index; a negative index means 'before that item'.",
        "insert(100, 'x') clamps to the end, so it appends. insert(-1, 'y') puts 'y' before the current last item, which is now 'x'.",
        topic="methods", level=3,
        code='a = [1, 2, 3]\na.insert(100, "x")\na.insert(-1, "y")'),
    out('def add_bias(xs):\n    xs.append(1)\n    return xs\n\nfeatures = [0.5, 0.2]\nresult = add_bias(features)\nprint(features, result is features)',
        ["[0.5, 0.2, 1] True", "[0.5, 0.2] False", "[0.5, 0.2, 1] False", "[0.5, 0.2] True"], 0,
        "The function receives the same list object, not a copy.",
        "Python passes a reference to the object. append mutates the caller's list, and the returned value is that same list. Build a new list (xs + [1]) if the caller must not see changes.",
        topic="copying", level=3,
        analogy="Same as passing an array into a JS function: arr.push() inside is visible outside."),
    out('def reset_a(xs):\n    xs = []\n\ndef reset_b(xs):\n    xs[:] = []\n\na = [1, 2]\nb = [1, 2]\nreset_a(a)\nreset_b(b)\nprint(a, b)',
        ["[1, 2] []", "[] []", "[1, 2] [1, 2]", "[] [1, 2]"], 0,
        "One rebinds a local name; the other changes the object.",
        "xs = [] only points the local name at a new list. xs[:] = [] replaces the contents of the caller's list in place.",
        topic="copying", level=3,
        diagram="""
 reset_a:  a  -----> [1, 2]   (untouched)
           xs -----> []       (new list, thrown away)
 reset_b:  b, xs --> [1, 2] -> emptied in place -> []
"""),
    mcq("Which line gives fully independent rows of a 2-D list of numbers `grid`, without importing `copy`?",
        ["new = [row[:] for row in grid]",
         "new = [row for row in grid]",
         "new = list(grid)",
         "new = grid.copy()"], 0,
        "After new[0][0] = 9, what does grid[0][0] show?",
        "The comprehension copies every row. The other three copy only the outer list, so the rows are still shared. For deeper nesting use copy.deepcopy.",
        topic="copying", level=3),
    out('m = [[1, 2], [3, 4]]\nflat = [x for row in m for x in row]\nprint(flat)',
        ["[1, 2, 3, 4]", "[1, 3, 2, 4]", "[[1, 2], [3, 4]]", "NameError"], 0,
        "Read the for clauses left to right, like nested loops.",
        "It is 'for row in m: for x in row: keep x'. The outer loop comes first, so the result goes row by row: [1, 2, 3, 4].",
        topic="nested", level=3),
    mcq("What is `m` after this code runs?",
        ["[[1, 2], [3, 4]]", "[[0, 0], [0, 0]]", "[[0, 0], [3, 4]]", "TypeError"], 0,
        "What does the name row point to before and after the assignment?",
        "row = [0, 0] just rebinds the name row. To change rows in place write row[:] = [0, 0], or m[i] = [0, 0].",
        topic="nested", level=3,
        code='m = [[1, 2], [3, 4]]\nfor row in m:\n    row = [0, 0]'),
    out('x = 1,\nprint(x, type(x).__name__)',
        ["(1,) tuple", "1 int", "SyntaxError", "[1] list"], 0,
        "Look at what follows the 1.",
        "x = 1, creates a one-item tuple. A stray trailing comma like `total = compute(),` is a classic bug: total becomes a tuple and later maths fails.",
        topic="tuples", level=3),
    mcq("You need a lightweight immutable record with named fields (`p.x`, `p.y`) that still unpacks and compares like a tuple. Which fits?",
        ["collections.namedtuple",
         "dataclass(frozen=True)",
         "types.SimpleNamespace",
         "collections.OrderedDict"], 0,
        "With which one can you write a, b = p and also test p == (1, 2)?",
        "namedtuple('P', 'x y') makes a class whose instances are tuples: p.x works, p[0] works, and P(1, 2) == (1, 2) is True. typing.NamedTuple is the same with type hints. A frozen dataclass is immutable with named fields, but it isn't a tuple, so it neither unpacks nor equals one. SimpleNamespace and OrderedDict are mutable.",
        topic="tuples", level=3),
    mcq("What does `return mean, std` in a function actually return?",
        ["One tuple, which the caller can unpack",
         "Two separate values, with no container",
         "One list, which the caller can change",
         "One value, mean, because std is ignored"], 0,
        "Remember what the comma does.",
        "The comma builds a tuple, so the function returns one object. `m, s = stats(x)` unpacks it. That's how Python 'returns multiple values'.",
        topic="tuples", level=3),
    out('import heapq\nh = [5, 1, 4]\nheapq.heapify(h)\nprint(heapq.heappop(h), heapq.heappop(h))',
        ["1 4", "5 1", "1 5", "4 1"], 0,
        "A heap always gives the smallest item first.",
        "heapify rearranges the list into a min-heap in O(n); each heappop removes the current smallest in O(log n). Used for top-k and beam search.",
        topic="stack-queue", level=3,
        analogy="A hospital triage queue: whoever has the most urgent (smallest) number is seen next, whatever their arrival order.",
        diagram="""
 heap as a tree:     1        list: [1, 5, 4]
                    / \\
                   5   4      parent <= children
"""),
    out('import heapq\nh = []\nfor x in [3, 9, 1]:\n    heapq.heappush(h, -x)\nprint(-h[0])',
        ["9", "1", "3", "-9"], 0,
        "heapq only does min-heaps; the minus sign flips the order.",
        "Storing negatives makes the largest number the smallest entry, so h[0] is -9 and -h[0] is 9. The standard trick for a max-heap in Python.",
        topic="stack-queue", level=3),
    fill("For `d = deque([1, 2, 3])`, `d.____(1)` moves the last item to the front, giving [3, 1, 2].", "rotate",
         "Think of turning a wheel by one step.",
         "rotate(n) shifts right by n (a negative n shifts left). Useful for round-robin scheduling.",
         topic="stack-queue", level=3),
    out('def ok(s):\n    st = []\n    pairs = {")": "(", "]": "["}\n    for ch in s:\n        if ch in "([":\n            st.append(ch)\n        elif not st or st.pop() != pairs[ch]:\n            return False\n    return not st\n\nprint(ok("([])"), ok("(]"), ok("(("))',
        ["True False False", "True False True", "True True False", "False False False"], 0,
        "Push openers; a closer must match the most recent opener; nothing may be left at the end.",
        "'(]' fails on the mismatch and '((' leaves openers on the stack. This stack check is a classic interview question (and how parsers check JSON nesting).",
        topic="stack-queue", level=3),
    out('print(sorted(["b", "B", "a", "A"], key=str.lower))',
        ["['a', 'A', 'b', 'B']", "['A', 'a', 'B', 'b']", "['A', 'B', 'a', 'b']", "['a', 'b', 'A', 'B']"], 0,
        "key=str.lower makes 'a' and 'A' tie. What decides the order of ties?",
        "Case is ignored for comparison, and the stable sort keeps tied items in their original order: 'a' came before 'A', and 'b' before 'B'.",
        topic="sorting", level=3),
    mcq("Why can `for i in range(len(a)): total += sum(a[i:])` be very slow on a long list?",
        ["Every pass copies and adds up the whole tail again",
         "Every pass sorts the tail before adding it up",
         "Every pass builds the full range(len(a)) again",
         "Every pass keeps its slice until the loop ends"], 0,
        "Is a list slice a window or a new list?",
        "List slices create new lists, costing O(k) for k items, and sum then walks those k items. Doing that n times is O(n^2). Keep a running total instead; replacing the slice with indexes saves the copying but still adds up every tail.",
        topic="complexity", level=3),
    tf("`len(a)` on a list is O(n) because Python counts the items each time you call it.", False,
       "Think about what happens inside the list on every append and pop.",
       "A list stores its current size, so len() just reads it: O(1). Calling len(a) in a loop condition is cheap.",
       topic="complexity", level=3),
    fill("The `bisect` module finds positions in a SORTED list in O(log n) using ____ search (one word).", "binary",
         "Halve the range each step.",
         "bisect_left / bisect_right do binary search. The list must already be sorted, otherwise the answer is meaningless.",
         topic="complexity", level=3),
    mcq("You have a list of file paths with repeats and must drop duplicates but keep the first-seen order. Which is best?",
        ["list(dict.fromkeys(paths))", "list(set(paths))", "sorted(set(paths))", "A loop doing `if p not in out: out.append(p)`"], 0,
        "Which built-in type gives you unique keys, and in what order does it keep them?",
        "dict.fromkeys keeps the first occurrence of each key, in order, in O(n). set() loses the order, sorted() changes it, and the `not in out` loop is O(n^2).",
        topic="ml-patterns", level=3),
    mcq("Which default argument is safe to use as-is?",
        ["def f(x, tags=()):", "def f(x, tags=[]):", "def f(x, tags={}):", "def f(x, tags=set()):"], 0,
        "The danger is a default that can be mutated.",
        "An empty tuple is immutable, so sharing it across calls can't leak state. The others are mutable objects created once and shared by every call.",
        topic="mutable-defaults", level=3),
    out('class Model:\n    layers = []\n    def add(self, layer):\n        self.layers.append(layer)\n\na = Model()\nb = Model()\na.add("conv")\nprint(b.layers)',
        ["['conv']", "[]", "AttributeError", "None"], 0,
        "Where does `layers` live: on each object, or on the class?",
        "layers is a class attribute: one list shared by every instance, the same trap as a mutable default. Create it in __init__ with self.layers = [].",
        topic="mutable-defaults", level=3,
        analogy="Like a static field in Java: every instance sees the same one."),
    tf("After `b = a[:]`, `a[0] is b[0]` is True: the copy holds the same element objects, not duplicates of them.", True,
       "What exactly does a slice copy?",
       "A slice copies the references into a new outer list. Every element object is shared, which is fine for immutable items and a trap for mutable ones.",
       topic="internals", level=3),
    mcq("Why is `sum(values)` over a Python list of 1 million floats much slower than `np.sum(arr)`?",
        ["Each item is a separate object that must be followed and checked",
         "Each item is converted to a NumPy float before it is added",
         "The list is sorted first, so that small floats are added first",
         "The array is summed on the GPU, while the list stays on the CPU"], 0,
        "Recall what a list slot actually stores.",
        "A list holds pointers to boxed float objects scattered in memory, so sum() follows a pointer and checks a type for every element. NumPy stores raw doubles side by side and sums them in a tight C loop.",
        topic="internals", level=3),

    # ---------------------------------------------------------------- level 4
    out('a = [0, 1, 2, 3, 4, 5]\na[1::2] = "xyz"\nprint(a)',
        ["[0, 'x', 2, 'y', 4, 'z']", "ValueError", "[0, 'xyz', 2, 4]", "TypeError"], 0,
        "Extended slices need the same number of items, and a string is iterable.",
        "a[1::2] has 3 slots (1, 3, 5) and 'xyz' supplies exactly 3 characters, so each slot gets one letter. Any iterable of the right length works.",
        topic="indexing-slicing", level=4),
    tf("Assigning `a[5:] = [9]` to a 3-item list pads positions 3 and 4 with None, then puts 9 at index 5.", False,
       "Out-of-range slice bounds are clipped first.",
       "The slice a[5:] is clipped to the empty slice at the end, so 9 is just appended: [1, 2, 3, 9]. Lists never have gaps.",
       topic="indexing-slicing", level=4),
    out('a = [1, 2, 3]\na += (4, 5)\nprint(a)\na = a + (6,)',
        ["[1, 2, 3, 4, 5]\nTypeError", "TypeError", "[1, 2, 3, (4, 5)]\nTypeError", "[1, 2, 3, 4, 5]"], 0,
        "+= and + are different methods with different rules.",
        "list += calls extend, which accepts any iterable, so the tuple works. list + requires another list and raises TypeError. Same symbol, different strictness.",
        topic="methods", level=4),
    out('a = [1, 2]\na.append(a)\nprint(a, a[2][2][0])',
        ["[1, 2, [...]] 1", "[1, 2, [1, 2]] 1", "RecursionError", "[1, 2, [1, 2, [...]]] 2"], 0,
        "The list now contains itself.",
        "a[2] is a itself, so a[2][2][0] is a[0]. repr spots the cycle and prints [...] instead of recursing forever. copy.deepcopy handles such cycles with its memo.",
        topic="copying", level=4,
        diagram="""
 a ---> [ 1 | 2 | * ]
   ^              |
   +--------------+   (slot 2 points back to a)
"""),
    out('import copy\nt = (1, 2)\nu = (1, [2])\nprint(copy.deepcopy(t) is t, copy.deepcopy(u) is u)',
        ["True False", "False False", "True True", "False True"], 0,
        "Copying something that can never change is pointless.",
        "deepcopy returns the same tuple when everything inside is immutable. If the tuple holds a list, it must build a new tuple around a copied list.",
        topic="copying", level=4),
    mcq("What is `nums` after this loop?",
        ["[1, 2, 3, 11, 12]", "[1, 2, 3]", "RuntimeError", "[1, 2, 3, 11, 12, 21, 22]"], 0,
        "A list iterator re-checks the length on every step.",
        "The loop also visits 11 and 12 (which add nothing). Lists don't raise like dicts do; if the appended items also passed the test, the loop would never end.",
        topic="nested", level=4,
        code='nums = [1, 2, 3]\nfor x in nums:\n    if x < 3:\n        nums.append(x + 10)'),
    mcq("In `[[0] * 3] * 3`, why is the inner `[0] * 3` harmless but the outer `* 3` a trap?",
        ["Sharing an immutable int is safe; sharing a mutable row is not",
         "The inner * copies its values; the outer * copies references",
         "The inner * runs at once; the outer * waits until it is used",
         "The inner * makes three new ints; the outer * reuses one row"], 0,
        "After grid[0][0] = 1, which object is different from before: the number 0 or the row?",
        "* never copies objects. grid[0][0] = 1 replaces the int in the row (ints can't change), but every outer slot points to that same row, so all rows show it.",
        topic="nested", level=4),
    out('(a, b), *rest = [(1, 2), 3, 4]\nprint(a, b, rest)',
        ["1 2 [3, 4]", "(1, 2) 3 [4]", "ValueError", "1 2 (3, 4)"], 0,
        "Unpacking patterns can be nested.",
        "The first element (1, 2) is unpacked into a and b; *rest collects the rest as a list. The same nesting works in loops: for i, (x, y) in enumerate(points).",
        topic="tuples", level=4),
    mcq("What is `x` after this code runs?",
        ["[1, 9]", "[9, 2]", "[9, 9]", "IndexError"], 0,
        "Which value does i have by the time x[i] is worked out?",
        "The right side is built first, then the targets are assigned from left to right. i becomes 1 first, and only then is x[i] worked out as a target, so x[1] = 9. Unpacking into a name and an index that uses it is a subtle bug source.",
        topic="tuples", level=4,
        code='x = [1, 2]\ni = 0\ni, x[i] = 1, 9',
        diagram="""
 right side:  (1, 9)   built first
 step 1:      i    = 1
 step 2:      x[i] = 9   -> x[1] = 9  (i is already 1)
"""),
    tf("`deque.append` and `deque.popleft` are thread-safe in CPython, but `if d: d.popleft()` run from two threads can still raise IndexError.", True,
       "What can another thread do between the check and the pop?",
       "Another thread can empty the deque between the check and the pop (a check-then-act race). Use queue.Queue for producer/consumer code, or catch IndexError.",
       topic="stack-queue", level=4,
       analogy="Two cashiers both see one item left on the shelf, and both promise it to a customer."),
    out('import heapq\nh = []\nheapq.heappush(h, (1, {"id": "a"}))\nheapq.heappush(h, (1, {"id": "b"}))',
        ["TypeError", "Nothing is printed; both are pushed", "ValueError", "KeyError"], 0,
        "When the priorities tie, what does tuple comparison compare next?",
        "Equal first items make Python compare the dicts, and dicts don't support <. The standard fix is (priority, counter, item) with an increasing counter as a tie-breaker.",
        topic="stack-queue", level=4),
    out('print(sorted([3, 1, 2], key=lambda x: x > 1))',
        ["[1, 3, 2]", "[1, 2, 3]", "[3, 2, 1]", "TypeError"], 0,
        "The keys are booleans, and False < True.",
        "Keys are True, False, True. False sorts first; the two True items keep their original order (3 before 2). A stable sort by a boolean key is a partition.",
        topic="sorting", level=4),
    out('print(sorted([3, float("nan"), 1]))',
        ["[3, nan, 1]", "[1, 3, nan]", "[nan, 1, 3]", "ValueError"], 0,
        "Every comparison with NaN is False.",
        "Sorting relies on <, and NaN breaks it silently: the result isn't sorted at all and no error is raised. Drop or fill NaN losses and metrics before sorting or ranking.",
        topic="sorting", level=4),
    out('from functools import cmp_to_key\nnums = ["3", "30", "34"]\nnums.sort(key=cmp_to_key(lambda a, b: (b + a > a + b) - (b + a < a + b)))\nprint("".join(nums))',
        ["34330", "33034", "34303", "30334"], 0,
        "The comparator puts a first when a + b makes the bigger string.",
        "This is the 'largest number' interview problem: order by concatenation, so 34, then 3, then 30. cmp_to_key adapts an old two-argument comparator to key=.",
        topic="sorting", level=4),
    mcq("What is the cost of `a.pop(i)` on a list of n items?",
        ["O(n - i): the items after i shift left",
         "O(i): the items before i shift right",
         "O(1): no other item has to be moved",
         "O(n): the list is copied without item i"], 0,
        "What moves when you take an item out of the middle?",
        "Removing index i shifts the n - i - 1 items after it. So pop() at the end is O(1), pop(0) is O(n), and the middle is in between.",
        topic="complexity", level=4),
    tf("`list.sort()` on a list that is already sorted runs in O(n), not O(n log n).", True,
       "What does CPython's sort look for before it starts merging?",
       "Timsort detects existing ascending (or strictly descending) runs and merges them, so sorted or nearly sorted data, common with timestamps, sorts in near-linear time.",
       topic="complexity", level=4),
    out('import sys\na = [0] * 10\nb = []\nfor _ in range(10):\n    b.append(0)\nprint(a == b, sys.getsizeof(a) < sys.getsizeof(b))',
        ["True True", "True False", "False True", "False False"], 0,
        "One list was sized exactly; the other grew step by step.",
        "[0] * 10 allocates exactly 10 slots. The appended list over-allocated spare capacity (16 slots) while growing. Same contents, different memory.",
        topic="internals", level=4),
    fill("A 64-bit CPython list holds 5 items and has room reserved for 8. The unused item slots take ____ bytes (a whole number).", "24",
         "What does each slot hold, and how big is that on a 64-bit build?",
         "Each slot is one pointer, 8 bytes on a 64-bit build, so the 3 spare slots take 24 bytes. CPython keeps the reserved count in a field called allocated, next to ob_size (the length) and ob_item (the pointer array). That spare room is what makes append amortised O(1), and sys.getsizeof counts it.",
         topic="internals", level=4),
    out('import numpy as np\nprint(np.array([1, 2.5, 3]).dtype, np.array([1, "2"]).dtype)',
        ["float64 <U21", "float64 int64", "object object", "int64 <U1"], 0,
        "NumPy picks ONE type that can hold every item.",
        "An int and a float upcast to float64. An int and a str upcast to a Unicode string, so 1 becomes '1' and maths will fail later. Check dtype after converting a list.",
        topic="ml-patterns", level=4),
    mcq("A PyTorch training loop does `losses.append(loss)` every step, and GPU memory keeps growing. Why?",
        ["Each loss keeps its computation graph alive",
         "Each append stores a copy of the model",
         "Each loss is stored on both CPU and GPU",
         "Each step makes a bigger loss tensor"], 0,
        "What else does a loss tensor hold on to?",
        "A loss tensor references the autograd graph that produced it, so keeping it keeps the activations too. Store loss.item() (a plain float) or loss.detach(), which drop the graph.",
        topic="ml-patterns", level=4),
    out('vals = [0.1] * 10\ntotal = 0.0\nfor v in vals:\n    total += v\nprint(total == 1.0, sum(vals) == 1.0)',
        ["False True", "True True", "False False", "True False"], 0,
        "A plain += loop rounds after every step. Does the built-in do the same (Python 3.12+)?",
        "The loop ends at 0.9999999999999999. Since Python 3.12, sum() of floats uses compensated summation, which tracks the lost bits and gives exactly 1.0. Still never compare float totals with ==; use math.isclose.",
        topic="ml-patterns", level=4),
    out('it = iter([1, 2, 3, 4])\nprint(list(zip(it, it)))',
        ["[(1, 2), (3, 4)]", "[(1, 1), (2, 2), (3, 3), (4, 4)]", "[(1, 3), (2, 4)]", "TypeError"], 0,
        "Both arguments are the SAME iterator.",
        "Each tuple pulls two values from one shared iterator, so items are grouped in pairs. A known chunking idiom (itertools.batched in 3.12 does it more readably).",
        topic="iter-tools", level=4),
    out('def add(x, acc=[]):\n    acc.append(x)\n    return acc\n\nprint(add(1, []), add(2), add(3, []), add(4))',
        ["[1] [2, 4] [3] [2, 4]", "[1] [2] [3] [4]", "[1] [2] [3] [2, 4]", "[1] [1, 2] [3] [3, 4]"], 0,
        "Which of these calls share a list, and when is its content read?",
        "Calls that pass a list are fine. add(2) and add(4) both use and return the one default list, so by print time it holds [2, 4], shown twice.",
        topic="mutable-defaults", level=4),

    # ---------------------------------------------------------------- concept checks
    mcq("`a` is a list of numbers. You want a separate list `b` you can change without touching `a`. Which line?",
        ["b = a.copy()", "b = a", "b == a", "b = a.append()"], 0,
        "One of these only gives the same list a second name.",
        "a.copy() builds a new list with the same items. b = a is just another name for the same list, == only compares, and append adds an item to a itself: with no item it raises TypeError, and with one it returns None.",
        topic="copying", level=1,
        analogy="b = a is sharing a link to the same online doc; a.copy() is downloading your own copy."),
    fill("To add every item of `more` to the end of `a` in place, call `a.____(more)`.", "extend",
         "append would add `more` as ONE item.",
         "a.extend(more) adds each item separately, like a += more. a.append(more) would nest the whole list inside.",
         topic="methods", level=2),
    mcq("Which of these is O(1) on a list of n items, no matter how big n is?",
        ["a[-1]", "x in a", "a.index(x)", "a.count(x)"], 0,
        "Which one can jump straight to a position?",
        "Indexing computes the slot's address directly from the position. The other three may have to look at every item.",
        topic="complexity", level=2,
        diagram="""
 a[-1]:   start + (n-1) * 8 bytes  -> one jump
 x in a:  [ ? ][ ? ][ ? ] ... [ ? ]  -> check one by one
"""),
    mcq("An editor's 'undo' history and a printer's job queue: which structure suits each?",
        ["Undo: a stack; print jobs: a queue",
         "Undo: a queue; print jobs: a stack",
         "Undo: a stack; print jobs: a stack",
         "Undo: a queue; print jobs: a queue"], 0,
        "In each one, which item should come out next: the newest or the oldest?",
        "Undo takes back the last action: last-in-first-out, a stack (list append/pop). A print queue serves the first job sent: first-in-first-out, a queue (deque append/popleft), and deque gives O(1) at the front where list.pop(0) is O(n).",
        topic="stack-queue", level=3,
        diagram="""
 stack (LIFO):  push -> [a, b, c] -> pop gives c
 queue (FIFO):  c -> [a, b, c] -> popleft gives a
"""),
    mcq("Why prefer `for i, x in enumerate(items):` over `for i in range(len(items)): x = items[i]`?",
        ["It also works on iterables that have no len()",
         "It also visits the last item, which range() skips",
         "It loops over a copy, so the list is protected",
         "It runs the loop body in C, so it is much faster"], 0,
        "Try both on the lines of an open file.",
        "enumerate pairs a counter with whatever the loop yields, so it works on file lines, generators and DataLoaders. Indexing needs a sequence with len() and []. It is also clearer to read; any speed difference is small.",
        topic="iter-tools", level=3),
    tf("`sorted((3, 1, 2))` returns a tuple, because its input was a tuple.", False,
       "What type does sorted give back for a tuple input?",
       "sorted(iterable) collects the items into a new list and sorts it. sorted(d) sorts a dict's keys; sorted((3, 1)) gives [1, 3], not a tuple.",
       topic="sorting", level=3),
    mcq("Why is a list of 1 million dicts (one per training row) a poor format compared with a DataFrame or NumPy arrays?",
        ["Every row repeats the keys, and maths runs in Python loops",
         "Every row is read-only, and changing one copies the list",
         "Every row must have the same keys, and gaps raise errors",
         "Every row is sorted by key, and that slows down reading"], 0,
        "Picture the memory layout of each format.",
        "Row dicts store the column names a million times and scatter values across memory. Columnar arrays store each column once, side by side, so a mean is a single C loop.",
        topic="ml-patterns", level=3,
        diagram="""
 list of dicts:  [{a:1, b:2}, {a:3, b:4}, ...]  keys repeated
 columnar:       a: [1, 3, ...]
                 b: [2, 4, ...]                 one array each
"""),
    mcq("Why can `copy.deepcopy(trainer_state)` fail or be very slow when the object holds a lock, an open file or large GPU tensors?",
        ["It follows every reference and tries to copy each object",
         "It copies only the first level and shares all the rest",
         "It writes the object to disk and then reads it back in",
         "It refuses any object that is larger than a fixed limit"], 0,
        "How far down does 'deep' go?",
        "It copies the entire object graph, following every attribute. Locks and file handles can't be copied (TypeError), and tensors are duplicated in full. Copy only the parts you need (e.g. a state_dict).",
        topic="copying", level=4),
    tf("`x in a` stops at the first match, so finding an item at index 0 costs the same however long the list is.", True,
       "What happens to the search once a match is found?",
       "Membership is a linear scan that stops early: the best case is O(1) and the worst (missing item) is O(n). Big-O usually quotes the worst case.",
       topic="complexity", level=4),
    mcq("Inside a hot loop, why is `point = (1, 2, 3)` cheaper than `point = [1, 2, 3]`?",
        ["The tuple is a stored constant; the list is rebuilt each time",
         "The tuple holds raw values; the list holds pointers to objects",
         "The tuple is freed at once; the list waits for the collector",
         "The tuple skips the bounds check; the list checks each index"], 0,
        "Which of the two could Python safely hand out again on the next pass?",
        "The compiler folds a constant tuple into a single stored object (one LOAD_CONST). A list is mutable, so a new one must be created every time the line runs.",
        topic="tuples", level=4),

    # ---- round 3: conceptual mcq/tf/fill
    mcq("What's the basic difference between a list and a tuple?",
        ["A list can be changed; a tuple can't",
         "A tuple can be changed; a list can't",
         "A list is kept sorted; a tuple isn't",
         "A tuple holds any type; a list doesn't"], 0,
        "Try to picture appending to each one.",
        "Lists are mutable (append, remove, item assignment), tuples are immutable. Both can hold any mix of types, and neither is sorted for you. Use a tuple for a fixed record like (width, height), a list for a collection that grows.",
        analogy="A list is a shopping list you keep editing; a tuple is a printed receipt.",
        topic="tuples", level=1),
    tf("The first item of a list a is a[1].", False,
       "Where does Python start counting?",
       "Indexes start at 0, so the first item is a[0] and a[1] is the second. Same as JavaScript, Java and C arrays; the off-by-one slip usually comes from counting like a human.",
       topic="indexing-slicing", level=1),
    mcq("accs holds the validation accuracy of every epoch. Which line gives the best (highest) accuracy?",
        ["max(accs)", "accs.max()", "sorted(accs)[0]", "accs[-1]"], 0,
        "There's a built-in function for the largest item.",
        "max(accs) scans the list and returns the largest value. Lists have no .max() method (that's NumPy/pandas), sorted(accs)[0] is the SMALLEST, and accs[-1] is just the last epoch, which isn't always the best.",
        topic="iter-tools", level=1),
    fill("To remove every item from the list a, keeping the same list object, call a.____().", "clear",
         "The opposite of filling it.",
         "a.clear() empties the list in place, so every other name pointing at it sees an empty list too. a = [] would only point a at a brand-new list.",
         topic="methods", level=1),
    tf("`sorted(nums)` rearranges `nums` itself and returns None.", False,
       "Compare with nums.sort().",
       "sorted() builds and returns a new list; nums keeps its order. nums.sort() is the one that rearranges the list itself and returns None.",
       topic="sorting", level=1),
    mcq("A queue (like a ticket line) serves its items in which order?",
        ["The oldest item leaves first",
         "The newest item leaves first",
         "The smallest item leaves first",
         "A random item leaves first"], 0,
        "Think of the line at a ticket counter.",
        "A queue is FIFO: items leave in the order they arrived. A stack is LIFO (newest first) and a priority queue serves the smallest first. Job queues such as Celery or SQS behave like queues.",
        analogy="The line at a bank counter: whoever arrived first is served first.",
        topic="stack-queue", level=1),
    mcq("You want to remove the item at index 2 of a list and use its value. Which call?",
        ["x = a.pop(2)", "x = a.remove(2)", "x = del a[2]", "x = a.discard(2)"], 0,
        "One of these works by position, one by value, one is a statement and one belongs to sets.",
        "pop(i) removes the item at position i and returns it. remove(2) deletes the first item EQUAL to 2 and returns None, `del a[2]` is a statement with no value (so x = del ... is a SyntaxError), and discard is a set method.",
        topic="methods", level=2),
    mcq("Which group of list methods all change the list in place and return None?",
        ["append, extend, sort, reverse", "pop, index, count, copy", "append, pop, sorted, reversed", "copy, sort, index, extend"], 0,
        "A method that returns a useful value can't be in the right group.",
        "Mutating methods return None so you don't mistake them for producing a new list. pop returns the removed item, index and count return numbers, copy returns a new list, and sorted/reversed are built-in functions, not methods.",
        topic="methods", level=2),
    tf("In a fresh script, after `doubled = [i * 2 for i in range(3)]`, the line `print(i)` prints 2.", False,
       "Where does the comprehension's loop variable live?",
       "A comprehension runs in its own scope, so i stays inside it and print(i) raises NameError. A plain for loop is different: its variable stays defined after the loop with its last value, a common source of stale-variable bugs.",
       topic="iter-tools", level=2),
    fill("To number lines from 1 instead of 0, write enumerate(lines, ____=1).", "start",
         "It's the keyword argument for where the count begins.",
         "enumerate(lines, start=1) yields (1, first), (2, second)... Handy for human-facing line numbers in error messages and logs.",
         topic="iter-tools", level=2),
    tf("max([]) returns None when the list is empty.", False,
       "Is there a sensible 'largest item' of nothing?",
       "max() of an empty list raises ValueError: max() iterable argument is empty. Pass a fallback with max(scores, default=0), e.g. when a metric list can be empty on the first epoch or for a filtered user.",
       topic="iter-tools", level=2),
    mcq("a = [3, 1, 2]. Which of these does NOT give the items of a in reverse order?",
        ["sorted(a, reverse=True)", "a[::-1]", "list(reversed(a))", "b = a.copy(); b.reverse()"], 0,
        "One of them looks at the values, not the positions.",
        "sorted(a, reverse=True) sorts largest first, giving [3, 2, 1], not the reversed order [2, 1, 3]. a[::-1] is a reversed copy, reversed(a) is a lazy iterator, and copy-then-reverse flips a copy in place. They only agree when a happens to be sorted already.",
        code="a = [3, 1, 2]\nprint(sorted(a, reverse=True), a[::-1], list(reversed(a)))",
        topic="indexing-slicing", level=2),
    mcq("Why shuffle the data before `train, val = data[:800], data[800:]`?",
        ["The rows may be ordered, so the two parts would differ",
         "The slices only work when the list is in random order",
         "The two slices would share some rows without a shuffle",
         "The slices would come out with the wrong sizes otherwise"], 0,
        "What if the CSV lists all cats first, then all dogs?",
        "A sorted file split by position can put whole classes or the latest months only in validation, and the score means nothing. Shuffle (with a fixed seed) first, or use a stratified/time-aware split. Slices never overlap either way.",
        topic="ml-patterns", level=2),
    mcq("You want the 5 longest documents in docs. Which line works?",
        ["sorted(docs, key=len, reverse=True)[:5]",
         "docs.sort(key=len, reverse=True)[:5]",
         "sorted(docs, reverse=True)[:5]",
         "sorted(docs, key=len)[:5]"], 0,
        "Decide what to compare, which direction, and whether the call returns a list.",
        "key=len compares lengths and reverse=True puts the longest first. Without key=len the sort is alphabetical, without reverse you get the SHORTEST five, and docs.sort() returns None, so slicing it raises TypeError.",
        topic="sorting", level=2),
    tf("a.copy(), a[:], list(a) and copy.copy(a) all make the same kind of copy: a new outer list that shares the same item objects.", True,
       "How many levels does each of these calls copy?",
       "All four are shallow copies. Pick a.copy() for readability. Only copy.deepcopy also copies the nested objects.",
       analogy="Like JavaScript's [...arr], arr.slice() and Array.from(arr): different spellings, same shallow copy.",
       topic="copying", level=2),
    mcq("You build a 100,000-item list in reverse order. Which is faster, and why?",
        ["Append all, then reverse() once; no item is shifted",
         "insert(0, x) each time; each item lands in its place",
         "insert(0, x) each time; reverse() would copy the list",
         "Either one; lists are linked, so both ends are fast"], 0,
        "What happens to the existing items each time you insert at the front?",
        "A list is a contiguous array, so inserting at index 0 moves all current items one slot right: O(n²) for the whole build. Appending is amortised O(1) and reverse() swaps in place in one pass, so that way is O(n) in total. If you really need both ends, use collections.deque.appendleft.",
        diagram="""
insert(0, x):  [x| a  b  c  d ...]   every item shifts ->
append(x):     [a  b  c  d ...|x]   nothing moves
""",
        topic="complexity", level=2),
    mcq("This prints {'lr': 0.001, 'layers': [64, 32, 16]}: the lr change stayed in exp, but the layers change leaked into base. Why, and what's the fix?",
        ["copy() is shallow; use copy.deepcopy(base) instead",
         "copy() makes no copy; use dict(base) instead",
         "copy() only copies floats; use list(base) instead",
         "append() edits the first list; use extend() instead"], 0,
        "Assigning a key and mutating a value inside it are different operations.",
        "Setting exp['lr'] rebinds a slot in the new dict. exp['layers'].append mutates the one list both dicts point to. Hyperparameter sweeps that start from a base config need deepcopy, or each experiment quietly edits the next one's settings. dict(base) is just as shallow.",
        code='base = {"lr": 1e-3, "layers": [64, 32]}\nexp = base.copy()\nexp["lr"] = 1e-4\nexp["layers"].append(16)\nprint(base)',
        diagram="""
base -> {lr: 0.001, layers: *}
                            \\
                             [64, 32, 16]   <- one shared list
                            /
exp  -> {lr: 0.0001, layers: *}
""",
        topic="copying", level=3),
    mcq("Some code deep-copies a config with json.loads(json.dumps(cfg)). What can go wrong?",
        ["Tuples become lists, and int keys become strings",
         "Lists become tuples, and string keys become ints",
         "Only the top level is copied, as with dict.copy()",
         "Floats are rounded, and long strings are cut short"], 0,
        "JSON only has a few types. What happens to the rest?",
        "The round trip is lossy: {'shape': (3, 4)} becomes {'shape': [3, 4]} and {1: 'a'} becomes {'1': 'a'}, which breaks code doing cfg[1]. Values JSON doesn't know (sets, datetimes, NumPy arrays) raise TypeError. copy.deepcopy keeps every type. Use the JSON trick only when the data is already plain JSON.",
        topic="copying", level=3),
    fill("A dataclass field with a list default must be written tags: list = field(____=list), because `tags: list = []` raises ValueError.", "default_factory",
         "You pass a callable that makes a fresh default.",
         "default_factory=list calls list() for every new instance, so objects never share a list. dataclasses refuses a bare [] precisely to stop the mutable-default bug; plain functions and class attributes give no such warning.",
         topic="mutable-defaults", level=3),
    mcq("A function decorated with @functools.lru_cache raises TypeError: unhashable type: 'list' when called with a list of token ids. What's the fix?",
        ["Pass tuple(ids), since the cache key must be hashable",
         "Pass sorted(ids), since the key needs a fixed order",
         "Pass deepcopy(ids), since the key must not be shared",
         "Raise maxsize, since the key must fit into the cache"], 0,
        "lru_cache stores results in a dict keyed by the arguments.",
        "Dict keys must be hashable, and a list isn't because it can change after being used as a key. A tuple of ints is hashable, so convert at the call site (or inside a thin wrapper). Same rule as using a list as a dict key directly.",
        analogy="Like a cache keyed by a request's URL: the key must not change after you've stored the response under it.",
        topic="tuples", level=3),
    mcq("A DataLoader collate function receives batch = [(x0, y0), (x1, y1), ...]. What does `xs, ys = zip(*batch)` do?",
        ["xs gets all the inputs and ys gets all the labels",
         "xs gets the first pair and ys gets the second pair",
         "xs gets all the labels and ys gets all the inputs",
         "xs and ys each get one flat list of all the values"], 0,
        "*batch passes each pair as a separate argument to zip.",
        "zip((x0, y0), (x1, y1), ...) groups the first items together and the second items together, which is the transpose. Each comes back as a tuple, so wrap in list() or torch.stack as needed. It's the inverse of zip(xs, ys).",
        code="batch = [([1, 2], 0), ([3, 4], 1)]\nxs, ys = zip(*batch)\nprint(xs, ys)",
        topic="iter-tools", level=3),
    fill("Since Python 3.12, itertools.____(data, 32) yields tuples of up to 32 items, with a shorter final batch.", "batched",
         "It's named after what you're making.",
         "itertools.batched replaces the hand-written range(0, len(data), n) slicing loop and works on any iterable, even a generator that has no len(). Like a DataLoader with drop_last=False.",
         topic="ml-patterns", level=3),
    tf("`seq[:L] + [PAD] * (L - len(seq))` handles both short and long sequences: long ones are truncated and the padding part becomes [] because a negative repeat count gives an empty list.", True,
       "What is [0] * -2?",
       "Slicing clips silently and list * n with n <= 0 is [], so one expression pads AND truncates to length L. It's the core of what a tokenizer's padding='max_length', truncation=True does.",
       topic="ml-patterns", level=3),
    mcq("Match each job to the best container: (1) a BFS frontier, (2) one million float features used in dot products, (3) file paths you read by random index.",
        ["(1) deque, (2) NumPy array, (3) list",
         "(1) deque, (2) list, (3) NumPy array",
         "(1) NumPy array, (2) deque, (3) list",
         "(1) list, (2) NumPy array, (3) deque"], 0,
        "Fast at both ends, fast at maths, fast at random access.",
        "BFS pops from the front: deque's popleft is O(1) where list.pop(0) is O(n). Dot products need contiguous raw floats and C loops: NumPy. Random indexing into Python objects is what a list is for, and deque indexing near the middle is O(n).",
        diagram="""
need                     choose
pop/push at both ends -> deque        O(1) ends
vector maths          -> np.ndarray   raw floats, C loops
random a[i], append   -> list         O(1) index
""",
        topic="stack-queue", level=3),
    mcq("You need the 10 highest-scoring items out of 10 million. Why prefer heapq.nlargest(10, items, key=score) over sorted(items, key=score, reverse=True)[:10]?",
        ["It keeps a heap of 10 items and never sorts the rest",
         "It sorts the items in place, so no new list is built",
         "It stops as soon as it has found 10 high scores",
         "It breaks ties by position, which sorted() does not do"], 0,
        "How much of the order do you actually need?",
        "You only care about the top k, so a small heap of size k is enough: each item is compared against the current 10th best. That is about O(n log k) time and O(k) extra memory, while sorting is O(n log n) and builds a 10-million-item list. For k close to n, plain sorting wins again. Same idea as a 'top-k' query in a database using an index instead of a full ORDER BY.",
        diagram="""
sorted:    n items -> full sort -> take 10   O(n log n)
nlargest:  stream n items through a 10-slot heap
           [ top-10 so far ]                 O(n log 10)
""",
        topic="complexity", level=3),
    fill("To sort rows (tuples) by their second field without a lambda, write rows.sort(key=operator.____(1)).", "itemgetter",
         "It 'gets' the item at an index.",
         "operator.itemgetter(1) returns a fast callable equivalent to lambda r: r[1]; itemgetter(2, 0) gives a tuple key for multi-field sorts. attrgetter('score') does the same for object attributes.",
         topic="sorting", level=3),
    tf("Because Python's sort is stable, ranking predictions by score keeps tied items in their original order, so the ranking is reproducible run to run.", True,
       "What does 'stable' promise about equal keys?",
       "Equal keys never swap, so ties are broken by input order, deterministically. That matters for evaluation metrics like precision@k, where a random tie-break would make scores flicker between runs.",
       topic="sorting", level=3),
    mcq("records = [{}] * 3, then records[0]['id'] = 1. Why does every record now have an id, and what's the fix?",
        ["* repeats one dict; use [{} for _ in range(3)]",
         "* repeats one dict; use [{}] + [{}] * 2 instead",
         "Dicts in one list share keys; use three lists",
         "Assignment writes to all; use records[0].update()"], 0,
        "How many dict objects did {} create?",
        "The {} literal runs once, and * copies the pointer, not the dict. Same trap as [[0] * 3] * 3 and [np.zeros(3)] * 4 with any mutable object. A comprehension evaluates {} once per item.",
        code='records = [{}] * 3\nrecords[0]["id"] = 1\nprint(records, records[0] is records[2])',
        topic="nested", level=3),
    tf("all([]) is True and any([]) is False.", True,
       "Is there any counter-example in an empty list?",
       "all asks 'is there no False item?' and any asks 'is there at least one True item?', so an empty list gives True and False. A check like `assert all(len(x) > 0 for x in batch)` therefore passes on an empty batch; check the batch isn't empty separately.",
       topic="iter-tools", level=3),
    mcq("Why can a list hold [1, 'two', 3.0] while a NumPy array needs one dtype (or falls back to dtype=object)?",
        ["A list stores pointers to objects; an array stores raw values",
         "A list stores raw values; an array stores pointers to objects",
         "A list stores raw values with type tags; an array drops the tags",
         "A list stores pointers to objects; an array stores pointers to floats"], 0,
        "What sits in each slot of each container?",
        "A list slot is just an 8-byte pointer, and the object at the other end says what it is. An array slot is the value itself, so every slot must have the same size and meaning. That trade (flexibility versus compact, C-speed maths) is why you convert to NumPy before number crunching. With dtype=object the slots hold pointers again, and the speed is lost.",
        topic="internals", level=3),
    mcq("A helper is used in an evaluation script. This prints 0.5 [0.1, 0.5, 0.9]. What's the production bug?",
        ["It sorts the caller's list in place, so preds is reordered",
         "It picks the wrong item when the list has an odd length",
         "It uses the return value of xs.sort(), so it can crash",
         "It sorts floats, so the result can change between the runs"], 0,
        "Look at preds after the call, not at the return value.",
        "xs is the caller's list, and .sort() rearranges it. Any parallel list (ids, labels) is now misaligned, and metrics computed afterwards are silently wrong. Use sorted(xs) inside: it makes a new list (O(n) extra memory), which is the price of not touching your caller's data. Same rule as not mutating props in a React component.",
        code="def median(xs):\n    xs.sort()\n    return xs[len(xs) // 2]\n\npreds = [0.9, 0.1, 0.5]\nprint(median(preds), preds)",
        analogy="Like a read-only API endpoint that quietly reorders rows in the database.",
        topic="sorting", level=4),
    mcq("This prints dev before ops, and within each department the highest salary first. Why does sorting twice work, and why in this order?",
        ["The sort is stable, so ties keep the order of the first pass",
         "The second sort undoes the first, so only one of them matters",
         "The two keys are merged, so Python compares them as a pair",
         "The first sort marks its rows, so the second one skips them"], 0,
        "Within one department, what does the second sort have to compare?",
        "Sort by the least important key first and the most important key last. Each stable pass preserves the previous order among equal keys. It's the trick for mixing directions when you can't negate a key (e.g. strings descending, numbers ascending).",
        code='rows = [("ops", 50), ("dev", 70), ("ops", 90), ("dev", 60)]\nrows.sort(key=lambda r: r[1], reverse=True)   # secondary key first\nrows.sort(key=lambda r: r[0])                 # primary key last\nprint(rows)',
        diagram="""
pass 1 (salary desc): ops90 dev70 dev60 ops50
pass 2 (dept, stable): dev70 dev60 | ops90 ops50
                       ties keep pass-1 order
""",
        topic="sorting", level=4),
    tf("With x = float('nan'), [x] == [x] is True even though x == x is False.", True,
       "Before calling ==, list comparison checks something cheaper.",
       "List equality compares items with an identity shortcut first (`is`, then `==`), so the same NaN object counts as equal to itself. Two separate NaNs, [float('nan')] == [float('nan')], give False. A test that compares metric lists can pass or fail depending on object identity.",
       code='x = float("nan")\nprint([x] == [x], x == x, [float("nan")] == [float("nan")])',
       topic="internals", level=4),
    mcq("Roughly how much memory does a list of 1,000,000 distinct ints between 1e6 and 2e6 take, compared with np.arange(10**6, 2 * 10**6) as int64?",
        ["About 36 MB versus 8 MB",
         "About 28 MB versus 8 MB",
         "About 16 MB versus 8 MB",
         "About 8 MB for each one"], 0,
        "Add up everything that one item needs in the list.",
        "Each slot is an 8-byte pointer to an int object of about 28 bytes (refcount, type, size, digits): 8 MB of pointers plus about 28 MB of objects. Only -5..256 are cached singletons. NumPy stores the raw 8-byte values. Token-id lists for a large corpus are a common way to run out of RAM.",
        diagram="""
list:   [ptr][ptr][ptr] ...  8 B each
          |    |    |
         int  int  int       ~28 B each
ndarray: [v][v][v][v] ...    8 B each, contiguous
""",
        topic="internals", level=4),
    mcq("A low-latency service appends events to a large in-memory list. Most appends take nanoseconds, but now and then one takes milliseconds. Why, and is append still O(1)?",
        ["A full list copies its pointers; append is O(1) on average",
         "A full list adds a new block; append is O(1) every time",
         "The list is sorted now and then; append is O(n log n)",
         "The list is getting longer; append is O(log n), not O(1)"], 0,
        "Amortised and worst-case are different promises.",
        "Over-allocation means most appends fill a spare slot, but a full list may have to reallocate and copy its whole pointer array (O(n)). The average stays O(1), which is what amortised means, but the worst case is not O(1) and shows up as a tail-latency spike. If that matters, preallocate ([None] * n), use a deque (block-based, no full copy) or a bounded ring buffer.",
        analogy="Like a team that moves to a bigger office now and then: on average moving is cheap, but on moving day nothing else gets done.",
        topic="complexity", level=4),
    tf("Writing t[0].extend([2]) instead of t[0] += [2], where t = ([1],), changes the inner list without raising.", True,
       "Which half of += is the one that fails?",
       "+= is mutate (list.__iadd__) plus assign back into t[0]; only the assignment into the tuple raises TypeError. Calling extend just mutates the list, which the tuple happily allows. Same lesson for any list stored inside a tuple or a frozen dataclass.",
       topic="methods", level=4),
    mcq("plugins.py holds REGISTRY = [...], and other modules did `from plugins import REGISTRY`. A reload function in plugins.py does `global REGISTRY; REGISTRY = load()`, but the other modules keep seeing the old plugins. Fix?",
        ["REGISTRY[:] = load()",
         "REGISTRY = list(load())",
         "REGISTRY = load().copy()",
         "del REGISTRY; REGISTRY = load()"], 0,
        "`from x import y` copied a reference to the object, not to the name.",
        "Each importing module has its own name bound to the original list. Rebinding plugins.REGISTRY changes only that one name. Slice assignment replaces the contents of the one shared object, so every reference sees the new plugins. (Reading plugins.REGISTRY via the module each time also works.)",
        code="registry = ['a', 'b']\nview = registry              # like `from plugins import registry`\nregistry = ['x']             # rebinding: view still sees the old list\nprint(view)",
        diagram="""
rebinding:   plugins.REGISTRY --> [new]
             app.REGISTRY     --> [old]   stale
slice set:   plugins.REGISTRY --+
             app.REGISTRY     --+--> [contents replaced]
""",
        topic="copying", level=4),
    mcq("A collate function does `xs, ys = zip(*batch)` and crashes with ValueError: not enough values to unpack (expected 2, got 0). What happened?",
        ["The batch was empty, so zip() had nothing to yield",
         "One sample had three fields, so zip() gave three",
         "One sample had one field, so zip() gave only one",
         "The samples were lists, which zip() can't unpack"], 0,
        "Read the last number in the message.",
        "zip(*[]) is zip(), an empty iterator, so unpacking into xs, ys fails. A sample with an extra field wouldn't cause this error: zip truncates to the shortest sample, which hides that bug instead. Guard against empty batches, e.g. after filtering out bad samples, before collating.",
        topic="iter-tools", level=4),
    mcq("A PyTorch Dataset keeps 10 million samples as a Python list of dicts, and with num_workers=8 the RAM of every forked worker keeps growing until the machine swaps. Why?",
        ["Reading an object changes its refcount, so pages get copied",
         "Each worker makes a deep copy of the dataset at startup",
         "The DataLoader caches every batch that it has produced",
         "The workers can't free a dict until all the others finish"], 0,
        "With fork, pages are shared until someone writes to them.",
        "Touching an object increments and decrements its refcount, which is a write to its memory page, so copy-on-write slowly copies a 'read-only' dataset into every forked worker. Store the data as NumPy arrays or tensors (a few big objects, no per-item refcounts) or in a memory-mapped file instead of millions of small Python objects.",
        topic="ml-patterns", level=4),
    mcq("To drop k bad ids from a list of n ids, the code runs `for bad in bad_ids: ids.remove(bad)`. What does it cost, and what's better?",
        ["O(n·k); filter once with a set of the bad ids",
         "O(n·k); sort the ids before calling remove",
         "O(n); nothing beats a single pass over the ids",
         "O(k); remove jumps straight to each bad value"], 0,
        "What does a single remove have to do before and after it deletes the value?",
        "Every remove is a linear search plus a shift, repeated k times. It also only deletes the FIRST match, so duplicates survive. One pass with a set lookup, [i for i in ids if i not in bad_set], is O(n + k) and removes every occurrence. With n = 100,000 and k = 50,000 that's many seconds against about ten milliseconds.",
        topic="complexity", level=4),

    # ---- round 3 pass 5: conceptual mcq/tf/fill
    mcq("A list has 5 items. What is the largest positive index you can use without an IndexError?",
        ["4", "5", "6", "There is no limit"], 0,
        "Counting starts at 0.",
        "The 5 positions are numbered 0, 1, 2, 3, 4, so the last one is len(a) - 1 = 4. a[5] is one past the end and raises IndexError. "
        "This off-by-one is the classic loop bug; a[-1] is the safe way to say 'the last item'.",
        topic="indexing-slicing", level=1),
    mcq("`labels = ['cat', 'dog', 'cat', 'cat']`. Which expression gives how many 'cat' labels there are?",
        ["labels.count('cat')",
         "labels.index('cat')",
         "len(labels)",
         "labels.find('cat')"], 0,
        "One list method is named after exactly this job.",
        "count(x) returns how many items equal x, here 3. index('cat') gives the position of the first match (0), len(labels) counts every label (4), and lists have no find() at all; that's a string method. Counting labels like this is a first check for class imbalance.",
        topic="methods", level=1),
    fill("To sort a list from largest to smallest in place, write `nums.sort(____=True)`.", "reverse",
         "The keyword argument means 'flip the order'.",
         "nums.sort(reverse=True) sorts descending in place; sorted(nums, reverse=True) does the same but returns a new list. "
         "Handy for leaderboards: scores sorted best first.",
         topic="sorting", level=1),
    mcq("`grid = [[1, 2], [3, 4]]`. Which expression gives the 4?",
        ["grid[1][1]", "grid[2][2]", "grid[1, 1]", "grid[3]"], 0,
        "First pick the row, then the item in that row.",
        "grid[1] is the second row [3, 4], and [1] picks its second item, 4. grid[2][2] is off by one (indexes start at 0), and grid[1, 1] is NumPy syntax: "
        "on a plain list it raises TypeError because the index is a tuple. A list of lists has no idea it's a grid.",
        topic="nested", level=1,
        diagram="""
              col 0  col 1
 grid[0] -> [  1  ,  2  ]
 grid[1] -> [  3  ,  4  ]     grid[1][1] == 4
"""),
    mcq("What does `zip(names, scores)` give you when you loop over it?",
        ["Pairs with the same position in both lists",
         "All the names first, and then all the scores",
         "Every name paired with every score in turn",
         "One name or score at a time, taking turns"], 0,
        "How many items come out if each list has 3?",
        "zip walks both lists side by side and yields tuples (name, score): the 1st name with the 1st score, the 2nd with the 2nd, and so on. It stops at the shorter list. Every-with-every pairing is itertools.product, and joining one list after another is names + scores.",
        topic="iter-tools", level=1,
        analogy="Like a SQL join on row number: row 1 with row 1, row 2 with row 2."),
    tf("Slicing a list, as in `a[1:3]`, never changes the original list `a`.", True,
       "Is a slice on the right of = the same operation as one on the left?",
       "A slice builds a new list with the chosen items and leaves `a` alone. Only slice ASSIGNMENT (a[1:3] = [...]) or `del a[1:3]` changes a. "
       "That's why `batch = data[i:i + 32]` is safe inside a training loop.",
       topic="indexing-slicing", level=1),
    mcq("Which of these is the best fit for a tuple rather than a list?",
        ["A fixed (height, width) image size",
         "The training losses, one added per epoch",
         "A queue of jobs that grows and shrinks",
         "A buffer that you clear after every batch"], 0,
        "Which one never changes size after it's made?",
        "Tuples suit fixed-size records where each position has a meaning: (height, width), (lat, lon), an array's .shape. "
        "Anything that grows, shrinks or gets cleared needs a list (or a deque for a queue), since a tuple can't be changed in place.",
        topic="tuples", level=1),
    mcq("Which expression gives the last 3 items of a list, or the whole list if it has fewer than 3?",
        ["a[-3:]", "a[len(a) - 3:]", "a[:-3]", "a[-3:-1]"], 0,
        "Try each one on a = [1, 2].",
        "a[-3:] starts 3 from the end, and a too-far start just clips to 0, so [1, 2] gives [1, 2]. a[len(a) - 3:] looks the same but for [1, 2] the start "
        "is -1, which means 'one from the end', giving only [2]. a[:-3] drops the last 3, and a[-3:-1] misses the final item.",
        topic="indexing-slicing", level=2),
    tf("`a.insert(100, 'x')` on a 3-item list raises IndexError.", False,
       "Does insert need the position to exist already?",
       "insert clamps the position: anything past the end just appends, so the list becomes [..., 'x']. Reading a[100] would raise IndexError, "
       "but insert, like slicing, forgives big indexes. It means a wrong index won't crash; it quietly puts the item at the end.",
       topic="methods", level=2),
    mcq("Checkpoints are named epoch_2.pt, epoch_10.pt and epoch_9.pt. `sorted(files)` puts epoch_10.pt first. What's the fix?",
        ["sorted(files, key=lambda s: int(s[6:-3]))",
         "sorted(files, key=lambda s: str(s[6:-3]))",
         "sorted(files, key=lambda s: s.lower())",
         "sorted(files, reverse=True)"], 0,
        "How do '10' and '9' compare as text?",
        "Strings are compared character by character: '1' < '2' < '9', so 'epoch_10' sorts before 'epoch_2'. Cut out the number (s[6:-3] drops 'epoch_' and '.pt') and sort on the int. key=len would happen to work here, but breaks once names differ in other ways (epoch_10 vs best_9). Zero-padding names when saving (epoch_002.pt) avoids the problem entirely.",
        topic="sorting", level=2),
    fill("You unpack (image, label) pairs but only need the label. The conventional one-character name for the ignored value is: `for ____, label in dataset:`", "_",
         "It's a valid variable name that says 'I don't care about this'.",
         "`_` is an ordinary name, but by convention it marks a value you ignore, and linters won't warn that it's unused. With star unpacking it "
         "also works for many values: `first, *_ = row`. In a REPL `_` also holds the last result, so don't rely on it there.",
         topic="tuples", level=2),
    mcq("Which deque method adds an item to the FRONT (the left end)?",
        ["appendleft", "insert(0)", "push", "prepend"], 0,
        "At the right end, the method is append.",
        "d.appendleft(x) and d.popleft() work at the left end in O(1); append/pop work at the right. A deque does have insert(i, x), but it needs both "
        "arguments and is O(n). There's no push or prepend. On a list, insert(0, x) shifts every item, which is what deque avoids.",
        topic="stack-queue", level=2),
    tf("Reading `a[999_999]` from a million-item list is as fast as reading `a[0]`.", True,
       "How does a list find item i: walk or jump?",
       "A list is an array of pointers, so a[i] is one address calculation: O(1) for any i. A linked list would have to walk, but a Python list doesn't. "
       "Contrast: finding a VALUE with `x in a` or a.index(x) is O(n) because it has to look at items one by one.",
       topic="complexity", level=2,
       analogy="Like a JS array or Java ArrayList: get(i) jumps straight to slot i, while indexOf(x) has to scan."),
    mcq("You need the position and both values while looping over two lists `xs` and `ys` in step. Which loop does it?",
        ["for i, (x, y) in enumerate(zip(xs, ys)):",
         "for i, x, y in enumerate(zip(xs, ys)):",
         "for i, x, y in enumerate(xs, ys):",
         "for (i, x), y in zip(xs, ys):"], 0,
        "enumerate gives (index, item), and here the item is itself a pair.",
        "enumerate yields (i, (x, y)), so the target needs the brackets to unpack the inner pair. Without them Python tries to unpack a 2-tuple into three "
        "names and raises ValueError. enumerate(xs, ys) passes ys as the `start` number and raises TypeError, and zip(xs, ys) has no index to unpack.",
        topic="iter-tools", level=2,
        diagram="""
 enumerate(zip(xs, ys)) yields:
   (0, (x0, y0))
   (1, (x1, y1))
    i   (x,  y)   <- the target must match this shape
"""),
    tf("A function's default argument values are evaluated once, when the `def` statement runs, not each time the function is called.", True,
       "When does Python see the default expression?",
       "Defaults are computed when the function object is created and stored in f.__defaults__. That's the root of the mutable-default trap: `def f(acc=[])` "
       "shares one list across all calls. Use None and create the list inside the function.",
       topic="mutable-defaults", level=2,
       analogy="Like a module-level constant computed at import time: every caller gets that same object, not a fresh one."),
    tf("Indexing into the middle of a deque, `d[len(d) // 2]`, is O(n), not O(1) as it is for a list.", True,
       "How is a deque laid out in memory, and what does that mean for its middle?",
       "deque is O(1) at both ends but has to walk block by block to reach the middle. On a million items, d[500_000] is hundreds of times slower than d[0]. "
       "Use a deque for queues and sliding windows; if you need random access by index, use a list.",
       topic="stack-queue", level=3),
    mcq("You log the mean loss of each batch and the last batch is smaller. Why is `sum(batch_losses) / len(batch_losses)` slightly wrong as the epoch loss, and what's right?",
        ["The short batch counts as much as a full one; weight by size",
         "The short batch is counted twice; leave it out of the mean",
         "The sum loses precision on floats; add them up in a loop",
         "The count is wrong; divide by the number of epochs instead"], 0,
        "Should 'mean loss' be an average over batches or over samples?",
        "Each batch loss is already an average over its samples, so a plain mean of them over-weights the small final batch. A size-weighted mean, sum(l * n for l, n in zip(losses, sizes)) / sum(sizes), gives the true per-sample average, which is what a full-dataset evaluation reports. (sum() itself is accurate: since 3.12 it adds floats with compensation.)",
        topic="ml-patterns", level=3),
    mcq("Two runs tie on the best accuracy. Which does each line return?",
        ["max gives the first tied run; sorted(...)[-1] the last",
         "max gives the last tied run; sorted(...)[-1] the first",
         "Both give the first tied run, as input order is kept",
         "Both give the last tied run, as later items win ties"], 0,
        "When does max replace its best so far? What does a stable sort do with ties?",
        "max only replaces its best on a strictly greater key, so it keeps the earliest of the tied runs. The stable sort keeps tied runs in input order, so the "
        "later one ends up last. Two 'equivalent' ways to pick the best model can choose different checkpoints. Break ties explicitly in the key.",
        code="runs = [('a', 0.9), ('b', 0.9), ('c', 0.5)]\nbest1 = max(runs, key=lambda r: r[1])\nbest2 = sorted(runs, key=lambda r: r[1])[-1]",
        topic="sorting", level=3),
    mcq("Why is `[f(x) for x in xs]` usually faster than a for loop that calls `out.append(f(x))`?",
        ["It skips looking up and calling out.append for each item",
         "It knows the final length and allocates the list up front",
         "It runs the calls to f in several threads at the same time",
         "It reuses the result of f for values that it has seen"], 0,
        "Run dis on both and compare what happens per item.",
        "The loop looks up `out.append` and makes a method call each time; the comprehension does one LIST_APPEND instruction. It does NOT pre-size: it can't "
        "know how many items a generator or an `if` filter will give, so it grows with the same over-allocation as append. The gain is modest, and it vanishes "
        "when f is heavy, such as a model call per item.",
        topic="internals", level=3),
    fill("To flatten a list of lists lazily, one inner list at a time, use `itertools.chain.____(list_of_lists)`.", "from_iterable",
         "It's a classmethod that takes ONE iterable of iterables.",
         "chain(*lists) needs every list unpacked as arguments up front; chain.from_iterable pulls them one by one, so it even works on a generator of batches. "
         "Wrap it in list() if you need a list. Avoid sum(lists, []): it copies the growing result every step and is quadratic.",
         topic="iter-tools", level=3),
    mcq("A linter flags `def load(path, opts={}):` even though load only reads opts today. What is the real risk?",
        ["Any later change to opts stays in the default for all calls",
         "Any read of opts is slower than reading a normal argument",
         "Any call without opts builds a new dict and wastes memory",
         "Any key missing from opts is filled in from the last call"], 0,
        "Where does that one dict live, and who else can reach it?",
        "The single dict lives in load.__defaults__. A refactor that adds `opts.setdefault('lr', 0.1)`, or a `return opts` to a caller that adds a key, "
        "changes it for every later call, and the bug shows up far from its cause. Use `opts=None` and create the dict inside, or an immutable default such as a tuple.",
        topic="mutable-defaults", level=3),
    tf("After `a[:] = b`, `a is b` is True.", False,
       "Of `a = b` and `a[:] = b`, which one rebinds the name a?",
       "a[:] = b copies b's items into a's own list object. a keeps its identity, so other names that share a see the new contents, but it stays a separate "
       "list from b: a later b.append(...) won't show up in a. Plain `a = b` is the one that makes both names point at one object.",
       topic="copying", level=3,
       diagram="""
 a = b      a --+
            b --+--> [x, y]      one shared list
 a[:] = b   a -----> [x, y]      a's own list, refilled
            b -----> [x, y]      still a different list
"""),
    mcq("A loop builds a result with `t += (x,)` on a tuple, 100,000 times. What does that cost?",
        ["O(n²): each += copies all the items so far",
         "O(n): each += adds one item in place",
         "O(n log n): each += doubles the free space",
         "None: += on a tuple raises a TypeError"], 0,
        "A tuple can't grow in place, so what does += have to do?",
        "For a tuple, t += (x,) means t = t + (x,): a new tuple one item longer, with all the old items copied in. 1 + 2 + ... + n copies is quadratic. Collect items in a list and call tuple(items) once at the end. Tuples are immutable, so a TypeError is tempting, but += works here: it just rebinds the name.",
        topic="tuples", level=3,
        analogy="Like building a Java String with += in a loop: each step copies everything so far, which is why StringBuilder exists."),
    tf("After appending 1,000,000 items to a list and then popping all but 10, CPython keeps the whole million-slot buffer allocated until the list is freed.", False,
       "What would a long-running service suffer if lists never gave memory back?",
       "CPython also shrinks: when the length drops below half the capacity, it reallocates a smaller buffer. Measured with sys.getsizeof, the list went from "
       "about 8.4 MB to under 200 bytes. Shrinking only at half-full, not on every pop, keeps pop amortised O(1) and avoids constant reallocations when the size "
       "hovers around a boundary.",
       topic="internals", level=4),
    tf("During `lst.sort(key=f)`, if f appends to `lst`, CPython raises ValueError: list modified during sort.", True,
       "What does the list look like from inside the key function?",
       "While sorting, CPython detaches the item array and leaves the list looking empty (f sees len(lst) == 0). When it finishes it checks whether anything "
       "was put into the list meanwhile and raises ValueError if so. Never mutate a list from its own key or comparison function.",
       topic="sorting", level=4),
    mcq("When is `array.array('d', ...)` a better choice than a list of floats, and when is NumPy better still?",
        ["array stores compact raw doubles; NumPy adds fast maths",
         "array does faster maths; NumPy adds more data types",
         "array holds mixed types; NumPy adds a fixed shape",
         "array only adds type checks; NumPy saves the memory"], 0,
        "A list holds pointers. What does each pointer point to?",
        "A list stores an 8-byte pointer per item, each to a separate 24-byte float object: about 32 bytes per value measured, versus 8 for array.array. "
        "But arithmetic on an array still pulls out one Python float at a time, so loops are no faster than with a list. NumPy runs the math in C over the buffer. "
        "array fits compact storage without a NumPy dependency, e.g. array.fromfile on a binary file.",
        topic="internals", level=4,
        diagram="""
 list : [ptr | ptr | ptr]  -> float obj (24 B) each
          8 B each
 array: [ 8 B | 8 B | 8 B ]  raw doubles, no objects
 numpy: same raw buffer + C loops for the math
"""),
    mcq("A loader thread produces batches and the training thread consumes them. Why use `queue.Queue(maxsize=8)` rather than a bare deque?",
        ["get() waits for a batch, and put() waits when it is full",
         "get() returns None when empty, and put() drops old batches",
         "get() and put() are faster than a deque's own methods",
         "get() and put() are thread-safe, but append() is not"], 0,
        "What should each thread do when the other one is slower?",
        "deque.append and popleft are thread-safe but never wait: the consumer has to spin or sleep when it's empty, and a fast producer can fill RAM. Queue wraps a deque with a lock and conditions: a blocking get, a bounded put that gives back-pressure (here at 8 batches), task_done/join. deque(maxlen=8) is no substitute: it silently drops the oldest batch.",
        topic="stack-queue", level=4,
        analogy="Like a bounded message queue between two services: consumers wait instead of polling, and a full queue pushes back on the producer."),
    mcq("Collecting per-step outputs with `arr = np.append(arr, out)` inside the training loop gets slower and slower. Why, and what's the standard fix?",
        ["np.append copies the array each time; use a list, then stack",
         "np.append sorts the array each time; use np.concatenate",
         "np.append moves the array to the GPU; call .cpu() first",
         "np.append slows down past a size limit; use several arrays"], 0,
        "What does NumPy have to do when a full array needs one more item?",
        "A NumPy array has a fixed-size buffer, so np.append allocates a new one and copies everything into it: O(n²) over the loop. A list only stores pointers and over-allocates, so appends are amortised O(1), and one final np.concatenate or np.stack does a single copy. The gap grows with the number of steps and the size of each output. If the final size is known, preallocate np.empty(n) and fill by index.",
        topic="ml-patterns", level=4),
    mcq("A sliding-window loop runs `for i in range(n - k + 1): w = a[i:i + k]` over a Python list. What does it cost, and how is a NumPy slice different?",
        ["O(n·k), as each slice copies k pointers; NumPy makes a view",
         "O(n·k), as each slice copies k pointers; NumPy does the same",
         "O(n), as each slice is a view; NumPy copies k raw values",
         "O(k), as only the first slice copies; NumPy copies each one"], 0,
        "Does a list slice share memory with the original?",
        "A list slice is always a new list: k pointers copied and k refcounts bumped, so n windows cost O(n·k). For a rolling mean keep a running sum or a "
        "deque(maxlen=k). In NumPy, a[i:i + k] is a view, and np.lib.stride_tricks.sliding_window_view gives every window without copying; just remember "
        "views share memory, so writing into one changes the original.",
        topic="indexing-slicing", level=4,
        diagram="""
 list  a[i:i+k] : new list, k pointers copied    O(k) each
 numpy a[i:i+k] : view = same buffer,
                  new start offset + length      O(1) each
"""),
    fill("To control what `copy.deepcopy` does with your class (say, share a huge frozen embedding table instead of copying it), define the method ____(self, memo).", "__deepcopy__",
         "It's the dunder named after the function that calls it.",
         "deepcopy calls obj.__deepcopy__(memo) if it exists. Copy the small mutable state with copy.deepcopy(part, memo) and keep a reference to the big read-only "
         "parts. Passing memo along keeps shared sub-objects shared and stops infinite recursion on cycles. __copy__ does the same for copy.copy.",
         topic="copying", level=4),
]
