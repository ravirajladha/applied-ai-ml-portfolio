from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-loops"

TOPICS = [
    ("for-basics", "for over lists, strings, dicts"),
    ("range", "range()"),
    ("while", "while loops"),
    ("break-continue", "break and continue"),
    ("loop-else", "for-else / while-else"),
    ("enumerate-zip", "enumerate and zip"),
    ("nested", "Nested loops"),
    ("mutating", "Modifying while iterating"),
    ("iterators", "Iterables vs iterators"),
    ("generators", "Generators and yield"),
    ("itertools", "itertools basics"),
    ("scope-perf", "Loop variable leakage and performance"),
    ("ml-loops", "Training, batching and early-stopping loops"),
]

LESSONS = {
    "for-basics": lesson(
        "A `for` loop runs the same lines once for every item in a collection. It is how you go through "
        "rows, words, files and batches without writing the code again and again.",
        ["`for item in things:` binds the name `item` to the next element on each pass, and the indented "
         "lines under it are the body that repeats.",
         "The header needs the colon, and the first line back at the outer indentation runs once, after the loop.",
         "A list, tuple, string or dict can be looped directly: a string gives one character at a time.",
         "Looping over a dict gives its keys in insertion order; use `.values()` for values and `.items()` "
         "for (key, value) pairs.",
         "To add things up, start a variable at 0 before the loop and update it inside: this is the "
         "accumulator pattern."],
        example="""
fare = {"auto": 60, "metro": 35}
for mode in fare:
    print(mode)               # auto, then metro
total = 0
for mode, rupees in fare.items():
    total += rupees           # accumulator
print(total)                  # 95
nums = [1, 2, 3]
for x in nums:
    x = x + 100               # new value for x only
print(nums)                   # [1, 2, 3]
""",
        trap="Assigning to the loop variable does not change the list, and it does not change the next pass "
             "either: the next value always comes from the collection. To change a list, assign `nums[i]` "
             "or build a new list."),
    "range": lesson(
        "`range` hands out whole numbers in order. It is the usual way to repeat something a fixed number "
        "of times or to walk through index positions.",
        ["`range(n)` gives 0, 1, ..., n - 1: that is n numbers, and n itself is left out.",
         "`range(start, stop)` begins at `start` and ends just before `stop`, so 1 to 10 inclusive is `range(1, 11)`.",
         "A third argument is the step: `range(0, 10, 2)` jumps by 2, and a negative step counts down.",
         "If the start is already at or past the stop for the step direction, the range is empty and the "
         "loop body never runs.",
         "A range is lazy: it stores only start, stop and step and makes numbers on demand, so "
         "`range(10**9)` takes almost no memory, and `len()` and indexing still work."],
        example="""
print(list(range(4)))          # [0, 1, 2, 3]
print(list(range(2, 6)))       # [2, 3, 4, 5]
print(list(range(1, 10, 3)))   # [1, 4, 7]
print(list(range(6, 0, -2)))   # [6, 4, 2]
print(list(range(3, 1)))       # []
print(len(range(0, 12, 4)))    # 3
""",
        trap="Reading the stop as the last number is the classic off-by-one bug: `range(1, 5)` ends at 4, and "
             "`range(5, 1, -1)` ends at 2. The stop value is never produced, in either direction."),
    "while": lesson(
        "A `while` loop repeats as long as a condition stays true. Use it when you cannot say in advance "
        "how many passes you need, such as retrying until an input is valid.",
        ["The condition is checked before every pass, including the first; when it is false the loop ends "
         "and the code after it runs.",
         "Something in the body must move the condition towards false (for example `n -= 1`), otherwise "
         "the loop never stops.",
         "Use `for` when there is a collection or a fixed count to go through, and `while` when the stopping "
         "point depends on what happens during the loop.",
         "`while True:` loops until a `break` inside the body runs, which is handy when the exit test sits "
         "in the middle of the body.",
         "Any value can be the condition: an empty list, 0, `None` and `\"\"` count as false, so "
         "`while queue:` means \"until the queue is empty\"."],
        example="""
balance = 500              # rupees in a wallet
rides = 0
while balance >= 120:      # checked before each pass
    balance -= 120
    rides += 1
print(rides, balance)      # 4 20
todo = ["pay", "book"]
while todo:                # empty list is false
    print(todo.pop())      # book, then pay
""",
        trap="A float counter may never hit an exact value: `while x != 1.0: x += 0.1` runs forever because "
             "ten additions of 0.1 give 0.9999999999999999. Compare with `<` or use a small tolerance."),
    "break-continue": lesson(
        "`break` and `continue` let you change the flow from inside a loop: stop early once you have what "
        "you need, or skip the items you do not care about.",
        ["`break` leaves the loop at once; the remaining items are never visited and the code after the "
         "loop runs next.",
         "`continue` skips the rest of the current pass and moves on to the next item; the loop itself keeps going.",
         "`pass` is different from both: it does nothing, so the lines after it in the body still run.",
         "Both keywords are allowed only inside a `for` or `while` loop; anywhere else Python reports a "
         "`SyntaxError` before the code runs.",
         "In nested loops, `break` and `continue` act only on the innermost loop that contains them."],
        example="""
total = 0
for runs in [4, 0, 6, -1, 2]:
    if runs == 0:
        continue          # skip this pass only
    if runs < 0:
        break             # leave the loop
    total += runs
    print(runs)           # 4, then 6
print(total)              # 10
""",
        trap="Mixing the two up changes the result quietly: `continue` where you meant `break` keeps scanning "
             "the whole list, and `break` where you meant `continue` drops every item after the first skip."),
    "loop-else": lesson(
        "A loop can have an `else` block. It answers one question, \"did the loop finish without `break`?\", "
        "which saves you a separate found flag in search loops.",
        ["The `else` belongs to the loop, not to an `if`: it is written at the same indentation as the "
         "`for` or `while` line.",
         "It runs once, after the loop, when the loop ended normally: the items ran out, or the `while` "
         "condition became false.",
         "If the loop was left by `break`, the `else` block is skipped.",
         "A loop over an empty collection also ends normally, so its `else` runs too.",
         "`continue` does not cancel the `else`; only `break` does (a `return` or an exception also leaves "
         "without running it)."],
        example="""
def check(pnrs, wanted):
    for p in pnrs:
        if p == wanted:
            print("found", p)
            break
    else:
        print("not found")

check([11, 42, 7], 42)    # found 42
check([11, 7], 42)        # not found
check([], 42)             # not found
""",
        trap="The loop `else` does not mean \"if the loop was empty\" or \"if the test failed\". It means "
             "\"no `break` happened\", so it also runs after a loop that did plenty of passes."),
    "enumerate-zip": lesson(
        "`enumerate` gives you a counter along with each item, and `zip` lets you walk two or more "
        "collections side by side. Together they replace most index juggling.",
        ["`enumerate(items)` yields (index, item) pairs with the counter first, so you write "
         "`for i, item in enumerate(items):`.",
         "`enumerate(items, start=1)` only shifts the counter to begin at 1; every item is still produced.",
         "`zip(a, b)` yields pairs: the first items together, then the second items, and so on.",
         "`zip` stops as soon as the shortest input runs out, and it does so without any error.",
         "`zip(a, b, strict=True)` raises `ValueError` when the lengths differ, which is the safe choice "
         "when they must match."],
        example="""
names = ["Asha", "Kabir", "Meena"]
marks = [81, 67]
for i, name in enumerate(names, start=1):
    print(i, name)       # 1 Asha, 2 Kabir, 3 Meena
for name, m in zip(names, marks):
    print(name, m)       # Asha 81, Kabir 67
pairs = list(zip("ab", [1, 2]))
print(pairs)             # [('a', 1), ('b', 2)]
""",
        trap="`zip` silently drops the extra items of the longer input. If features and labels differ in "
             "length you lose data without any error, unless you pass `strict=True`."),
    "nested": lesson(
        "A loop inside another loop handles tables, grids and every pairing of two lists. It is also the "
        "quickest way to write slow code, so you should be able to count its passes.",
        ["For every single pass of the outer loop, the inner loop starts again from the beginning and "
         "runs all the way through.",
         "The inner body runs (outer passes) x (inner passes) times: 3 outer and 4 inner give 12.",
         "The inner loop may depend on the outer variable: with `for j in range(i)` the inner pass count "
         "is 0, then 1, then 2, so you add the counts up.",
         "Two nested loops over the same n items cost about n x n steps, so 10 times more data means "
         "about 100 times more work.",
         "A `break` in the inner loop ends only the inner loop; the outer loop carries on with its next item."],
        example="""
count = 0
for size in ["S", "M"]:
    for colour in ["red", "blue", "green"]:
        count += 1
        print(size, colour)   # S red, S blue, S green,
print(count)                  # M red, M blue, M green; 6
tri = 0
for i in range(4):
    for j in range(i):        # 0, 1, 2, 3 passes
        tri += 1
print(tri)                    # 6
""",
        trap="A `break` inside the inner loop does not stop the outer loop. To leave both, use a flag that "
             "the outer loop checks, or put the loops in a function and `return`."),
    "mutating": lesson(
        "Adding or removing items from a collection while you loop over it gives wrong results or an "
        "error. Knowing why lets you clean lists and dicts safely.",
        ["A `for` loop over a list keeps an internal position that moves forward by one on every pass.",
         "Removing an item shifts the later items one place left, so the item that slides into the current "
         "slot is never visited.",
         "Changing a value in place with `nums[i] = ...` is safe, because the length of the list stays the same.",
         "The safe ways to filter are to build a new list, `[x for x in nums if keep(x)]`, or to loop over "
         "a copy such as `nums[:]`.",
         "Adding or deleting keys of a dict while looping over it raises `RuntimeError`; loop over "
         "`list(d)` if you must delete."],
        example="""
temps = [31, -1, -2, 28]
for t in temps:
    if t < 0:
        temps.remove(t)
print(temps)                # [31, -2, 28]  -2 was skipped
temps = [31, -1, -2, 28]
kept = [t for t in temps if t >= 0]
print(kept)                 # [31, 28]
for i in range(len(kept)):
    kept[i] += 1            # same length: safe
print(kept)                 # [32, 29]
""",
        trap="Removing from a list inside a loop over that list raises no error; it silently skips the item "
             "right after each removal, so some matches survive. Appending inside the loop is also risky: "
             "the new items get visited too."),
    "iterators": lesson(
        "Some things can be looped many times and others only once. Telling an iterable from an iterator "
        "explains why a second pass over your data sometimes comes back empty.",
        ["An iterable is anything a `for` loop can go through, such as a list, string, dict or range; you "
         "can loop over these again and again.",
         "An iterator is the object that hands out the items one by one and remembers its position; "
         "`iter(x)` makes one and `next(it)` takes the next item.",
         "An iterator is single-use: once its items are taken it stays empty, and `next(it)` then raises "
         "`StopIteration`.",
         "`map`, `zip`, `filter`, generators and open files are iterators, so they give their items only once.",
         "To use such data twice, store it once with `list(...)` and loop over that list."],
        example="""
nums = [1, 2, 3]
it = iter(nums)
print(next(it))          # 1
print(list(it))          # [2, 3]  what is left
print(list(it))          # []      used up
doubled = map(lambda x: x * 2, nums)
print(max(doubled))      # 6
print(list(doubled))     # []      second pass is empty
print(list(nums))        # [1, 2, 3]  a list can repeat
""",
        trap="Looping twice over a `map`, `zip` or generator gives nothing the second time, with no error, so "
             "a second metric computed from it comes out as 0 or empty. Also, `next([1, 2])` is a "
             "`TypeError`: a list is not an iterator."),
    "generators": lesson(
        "A generator produces values one at a time, only when asked. That lets you stream a huge file or "
        "dataset without holding all of it in memory.",
        ["A function that contains `yield` is a generator function; calling it runs none of its body and "
         "just returns a generator object.",
         "Each `next()` call, or each pass of a `for` loop, runs the body until the next `yield`, hands "
         "that value out and pauses there.",
         "`yield` pauses the function and keeps its local variables; `return`, or reaching the end, "
         "finishes the generator.",
         "A generator is an iterator, so it is single-use: after one full pass it is empty.",
         "`(x * x for x in data)` with round brackets is a generator expression: it computes lazily, while "
         "the square-bracket version builds the whole list at once."],
        example="""
def halves(n):
    print("start")
    while n > 1:
        n = n // 2
        yield n

g = halves(20)         # prints nothing yet
print(next(g))         # start, then 10
print(list(g))         # [5, 2, 1]
print(list(g))         # []
print(sum(x * x for x in [1, 2, 3]))   # 14
""",
        trap="Calling a generator function does not run it. `halves(20)` alone prints nothing and computes "
             "nothing; the body starts only when something asks for a value with `next()`, a `for` loop, "
             "`list()` or `sum()`."),
    "itertools": lesson(
        "The `itertools` module in the standard library has ready-made building blocks for loops: joining, "
        "slicing, counting and grouping, all lazy.",
        ["`chain(a, b, ...)` yields every item of the first iterable, then the second, and so on, without "
         "building a combined list.",
         "`count(start, step)` counts up forever, so it must be cut off by a `break`, by `islice`, or by "
         "`zip` with something finite.",
         "`islice(it, n)` takes just the first n items from any iterable, even an endless one, where normal "
         "`[:n]` slicing would not work.",
         "`zip_longest(a, b, fillvalue=0)` carries on until the longest input ends and fills the gaps, "
         "unlike `zip`, which stops at the shortest.",
         "`groupby` groups only neighbouring items with equal keys, so sort the data by that key first."],
        example="""
from itertools import chain, count, islice
from itertools import zip_longest, groupby
print(list(chain([1, 2], "ab")))      # [1, 2, 'a', 'b']
print(list(islice(count(5, 10), 3)))  # [5, 15, 25]
print(list(zip_longest("xy", [7])))
# [('x', 7), ('y', None)]
print([k for k, g in groupby("aabba")])  # ['a', 'b', 'a']
""",
        trap="`groupby` on unsorted data does not collect all equal keys together. It starts a new group every "
             "time the key changes, so the same key can show up in several groups."),
    "scope-perf": lesson(
        "Two things surprise people about Python loops: the loop variable is still there after the loop, "
        "and a plain loop over numbers is slow. Both matter in notebooks and data work.",
        ["A loop does not create its own scope: after `for i in range(3):` finishes, `i` still exists and "
         "holds the last value, 2.",
         "If the loop ran zero times, the variable was never assigned, so using it afterwards raises "
         "`NameError` (unless it existed before).",
         "Every pass of a Python loop goes through the interpreter, so looping over numbers is often 10 to "
         "100 times slower than one NumPy operation on the whole array.",
         "Built-ins such as `sum`, `max` and `\"\".join(parts)` do their looping in C, so they are faster "
         "and shorter than a hand-written loop.",
         "Building a long string with `s += part` in a loop can copy the growing string many times; "
         "collect the parts in a list and join once."],
        example="""
import numpy as np
for i in range(3):
    pass
print(i)                     # 2
try:
    for item in []:
        pass
    print(item)
except NameError:
    print("item not defined")    # item not defined
a = np.arange(1, 5)
print(int((a * a).sum()))    # 30, no Python loop
""",
        trap="The loop variable is not cleaned up when the loop ends. In a notebook, a leftover `i` or `row` "
             "from an earlier loop can be picked up by later code by mistake and give a wrong result "
             "with no error."),
    "ml-loops": lesson(
        "Training a model is two nested loops: an outer loop over epochs and an inner loop over batches. "
        "Reading and writing that pattern is the base of every training script.",
        ["An epoch is one complete pass over the training data, so 5 epochs means every example is used 5 times.",
         "A batch is a small group of examples, say 32, that goes through the model together before the "
         "weights are updated once.",
         "`for i in range(0, n, size):` with `data[i:i + size]` cuts the data into batches; a slice that "
         "runs past the end just returns what is left.",
         "With N examples and batch size B there are ceil(N / B) batches, and the last one is smaller "
         "when B does not divide N.",
         "`itertools.batched(data, size)` (Python 3.12+) does the same cutting, and PyTorch's `DataLoader` "
         "keeps the small last batch unless `drop_last=True`."],
        example="""
import math
data = list(range(7))            # 7 examples
size = 3
for epoch in range(2):           # 2 epochs
    for i in range(0, len(data), size):
        batch = data[i:i + size]
        print(epoch, batch)
# 0 [0, 1, 2]   0 [3, 4, 5]   0 [6]
# 1 [0, 1, 2]   1 [3, 4, 5]   1 [6]
print(math.ceil(7 / 3))          # 3 batches per epoch
""",
        trap="Counting batches as `N // B` forgets the smaller last batch: 7 examples with batch size 3 make "
             "3 batches, not 2. Code that assumes every batch has exactly B items breaks on that last one."),
}

QUESTIONS = [
    # ---------------- Level 1: amateur ----------------
    out('for letter in "cat":\n    print(letter)',
        ["c\na\nt", "cat", "c a t", "TypeError"], 0,
        "What does a for loop pull out of a string on each pass?",
        "Looping over a string gives one character per iteration, and print puts each on its own line.",
        topic="for-basics", level=1),
    mcq("In `for item in basket:`, what is `item`?",
        ["The current element of the basket",
         "The index of the current element",
         "A copy of the whole basket",
         "A keyword reserved by Python"], 0,
        "It changes every time round the loop.",
        "The loop variable is just a name. On each pass Python binds it to the next element of basket.",
        analogy="Like `for (const item of basket)` in JavaScript.", topic="for-basics", level=1),
    mcq("How does Python know which lines are inside the loop body?",
        ["By the indentation under the `for` line",
         "By the curly braces around the body",
         "By the keyword `end` after the body",
         "By the next blank line after the `for`"], 0,
        "Python has no braces for blocks.",
        "The body is every line indented under `for ...:`. The first line back at the outer indentation is after the loop.",
        topic="for-basics", level=1),
    out('for n in [10, 20]:\n    print(n)\nprint("done")',
        ["10\n20\ndone", "10\ndone\n20\ndone", "done", "10\n20"], 0,
        "Which lines are indented?",
        "print(\"done\") is not indented, so it runs once after the loop finishes.",
        topic="for-basics", level=1),
    out('print(list(range(1, 5)))',
        ["[1, 2, 3, 4]", "[1, 2, 3, 4, 5]", "[0, 1, 2, 3, 4]", "[2, 3, 4, 5]"], 0,
        "Check which of the start and the stop appear in the result.",
        "range(1, 5) starts at 1 and stops BEFORE 5. A very common off-by-one trap.",
        diagram="""
 range(1, 5)
 1  2  3  4  | 5   <- stop is excluded
""",
        topic="range", level=1),
    fill("To loop with i = 0, 1, 2, 3, write `for i in range(____):`",
         "4",
         "With one argument, is it the last value you want, or something else?",
         "range(4) gives 0, 1, 2, 3: four numbers, starting at 0 and stopping before 4.",
         topic="range", level=1),
    mcq("What is the key difference between `for` and `while`?",
        ["for goes through items; while repeats on a condition",
         "for repeats on a condition; while goes through items",
         "for runs at least once; while may not run at all",
         "for goes through numbers; while goes through strings"], 0,
        "What do you write after each of the two keywords?",
        "Use for when you have things to go through; use while when you repeat until some condition changes.",
        topic="while", level=1),
    out('count = 0\nwhile count < 3:\n    count += 1\nprint(count)',
        ["3", "2", "4", "0"], 0,
        "The check happens before each pass.",
        "count goes 1, 2, 3; then 3 < 3 is False and the loop stops. count is 3.",
        topic="while", level=1),
    tf("A `while` loop whose condition stays True, and whose body has no `break`, `return` or exception, runs forever.", True,
       "With all of those ruled out, what is left that could end it?",
       "Nothing else ends it: the condition is checked before each pass, and only break, return or an exception can leave early. Forgetting `n -= 1` is the classic infinite loop.",
       topic="while", level=1),
    out('for i in range(5):\n    if i == 2:\n        continue\n    print(i)',
        ["0\n1\n3\n4", "0\n1", "0\n1\n2\n3\n4", "2"], 0,
        "What does `continue` skip: this pass, or the whole loop?",
        "When i is 2, continue jumps straight to the next pass, so 2 is never printed. The loop carries on.",
        topic="break-continue", level=1),
    mcq("What does `break` do inside a loop?",
        ["Ends the loop and goes on to the code after it",
         "Ends this pass and goes on to the next item",
         "Pauses the loop until the program resumes it",
         "Restarts the whole loop from its first item"], 0,
        "What do you want to happen once a search has found its item?",
        "break leaves the loop entirely. continue is the one that skips to the next iteration.",
        topic="break-continue", level=1),
    out('for i, c in enumerate("hi", start=1):\n    print(i, c)',
        ["1 h\n2 i", "0 h\n1 i", "1 i", "2 h\n3 i"], 0,
        "Does `start=` change which items you get, or only the numbers beside them?",
        "enumerate(..., start=1) counts from 1 but still gives every item. It does not skip the first one.",
        topic="enumerate-zip", level=1),
    out('names = ["Ana", "Bo"]\nages = [30, 25]\nfor n, a in zip(names, ages):\n    print(n, a)',
        ["Ana 30\nBo 25", "Ana Bo\n30 25", "Ana 25\nBo 30", "TypeError"], 0,
        "How does zip decide which name goes with which age?",
        "zip walks both lists side by side: (\"Ana\", 30), then (\"Bo\", 25).",
        analogy="A zipper: tooth 1 from the left meets tooth 1 from the right.",
        topic="enumerate-zip", level=1),
    out('for row in range(2):\n    for col in range(3):\n        print(row, col)',
        ["0 0\n0 1\n0 2\n1 0\n1 1\n1 2", "0 0\n1 1", "0 0\n1 0\n0 1\n1 1\n0 2\n1 2", "0 0\n0 1\n1 0\n1 1"], 0,
        "Which of the two variables changes faster?",
        "For row 0 the inner loop runs col 0, 1, 2; then row 1 does the same. Like reading a table row by row.",
        diagram="""
 row 0: col 0 -> col 1 -> col 2
 row 1: col 0 -> col 1 -> col 2
""",
        topic="nested", level=1),
    out('for i in range(3):\n    pass\nprint(i)',
        ["2", "3", "0", "NameError"], 0,
        "Does `i` still exist after the loop, and if so, with what value?",
        "The loop variable keeps its last value, 2. Unlike `let` in a JS for loop, it is not block-scoped.",
        topic="scope-perf", level=1),
    out('scores = {"math": 90, "art": 75}\nfor subject in scores:\n    print(subject)',
        ["math\nart", "90\n75", "('math', 90)\n('art', 75)", "math 90\nart 75"], 0,
        "What does a dict hand out when you loop over it directly?",
        "Looping over a dict gives its keys, in insertion order. Use .items() for pairs or .values() for values.",
        topic="for-basics", level=1),
    tf("`range(5)` includes the number 5.", False,
       "Count how many numbers range(5) gives.",
       "range(5) is 0, 1, 2, 3, 4: five numbers, but 5 itself is excluded.",
       topic="range", level=1),

    # ---------------- Level 2: intermediate ----------------
    out('nums = [1, 2, 3]\nfor x in nums:\n    x = x * 10\nprint(nums)',
        ["[1, 2, 3]", "[10, 20, 30]", "[10, 2, 3]", "None"], 0,
        "x is a name pointing at the item; reassigning the name changes what?",
        "x = x * 10 just points x at a new number. The list still holds 1, 2, 3. To change it, build a new list or assign nums[i].",
        topic="for-basics", level=2),
    out('prices = {"tea": 2, "cake": 5}\nfor item, p in prices.items():\n    print(f"{item}={p}")',
        ["tea=2\ncake=5", "tea\ncake", "2\n5", "('tea', 2)=None"], 0,
        "What does each pass of `.items()` unpack into the two names?",
        "Each pair is unpacked into item and p, so you get both the key and the value.",
        topic="for-basics", level=2),
    out('print(list(range(10, 0, -3)))',
        ["[10, 7, 4, 1]", "[10, 7, 4, 1, -2]", "[10, 7, 4]", "[]"], 0,
        "Count down from the start, and check whether the stop itself is reached.",
        "Start 10, subtract 3 each time, stop before reaching 0: 10, 7, 4, 1.",
        topic="range", level=2),
    out('print(list(range(5, 1)))',
        ["[]", "[5, 4, 3, 2]", "[1, 2, 3, 4, 5]", "ValueError"], 0,
        "The default step is +1. Can you count up from 5 to 1?",
        "With step +1 and start >= stop, range is empty. You need range(5, 1, -1) to count down.",
        topic="range", level=2),
    out('print(len(range(0, 20, 5)))',
        ["4", "5", "20", "3"], 0,
        "List the values: 0, 5, ...",
        "range(0, 20, 5) is 0, 5, 10, 15: four numbers. 20 is excluded.",
        topic="range", level=2),
    out('n = 0\nwhile True:\n    n += 2\n    if n > 5:\n        break\nprint(n)',
        ["6", "5", "4", "Runs forever"], 0,
        "while True only stops on break.",
        "n goes 2, 4, 6. At 6 the test n > 5 is True, so break exits with n = 6.",
        topic="while", level=2),
    out('queue = [3, 1, 2]\nwhile queue:\n    print(queue.pop())',
        ["2\n1\n3", "3\n1\n2", "3\n2\n1", "Runs forever"], 0,
        "Which end does pop() take from when you give it no index?",
        "pop() removes the LAST item each time: 2, 1, 3. When the list is empty, `while queue` is False.",
        topic="while", level=2),
    out('total = 0\nfor n in range(1, 8):\n    if n % 2 == 0:\n        continue\n    if n > 5:\n        break\n    total += n\nprint(total)',
        ["9", "16", "4", "12"], 0,
        "Take n one value at a time: which `if` fires first for each?",
        "Odd values reached: 1, 3, 5 are added (total 9). At 7, n > 5 triggers break before adding.",
        topic="break-continue", level=2),
    out('for n in [3, 5, 7]:\n    if n % 2 == 0:\n        print("found even")\n        break\nelse:\n    print("no even")',
        ["no even", "found even", "found even\nno even", "Nothing is printed"], 0,
        "Check whether `break` ever runs, then ask what the loop's `else` is for.",
        "No even number, so break never runs. The loop ends normally and the else block runs.",
        topic="loop-else", level=2),
    out('for n in [3, 4, 7]:\n    if n % 2 == 0:\n        print("found", n)\n        break\nelse:\n    print("no even")',
        ["found 4", "found 4\nno even", "no even", "found 4\nfound 7"], 0,
        "What happens to the else when break fires?",
        "break exits at 4, and a loop that ended by break skips its else.",
        topic="loop-else", level=2),
    out('print(list(zip([1, 2, 3], "ab")))',
        ["[(1, 'a'), (2, 'b')]", "[(1, 'a'), (2, 'b'), (3, None)]", "ValueError", "[(1, 2, 3), ('a', 'b')]"], 0,
        "The two inputs have different lengths. What does zip do about that?",
        "zip silently drops the extra 3. No error and no padding; use strict=True if lengths must match.",
        topic="enumerate-zip", level=2),
    mcq("Which loop is the most Pythonic way to get both the index and the value of `items`?",
        ["for i, x in enumerate(items):", "for i in range(len(items)): x = items[i]",
         "for x in items: i = items.index(x)", "for i, x in items:"], 0,
        "There's a built-in made for exactly this.",
        "enumerate is clear and fast. items.index(x) is slow and wrong with duplicates; `for i, x in items` tries to unpack each item.",
        topic="enumerate-zip", level=2),
    out('pairs = 0\nfor i in range(3):\n    for j in range(i):\n        pairs += 1\nprint(pairs)',
        ["3", "9", "6", "2"], 0,
        "How long is the inner range on each outer pass?",
        "Inner loop runs 0 + 1 + 2 = 3 times in total.",
        topic="nested", level=2),
    out('nums = [1, 2, 2, 3]\nfor n in nums:\n    if n == 2:\n        nums.remove(n)\nprint(nums)',
        ["[1, 2, 3]", "[1, 3]", "[1, 2, 2, 3]", "RuntimeError"], 0,
        "Follow the loop's position index while the list gets shorter.",
        "Removing the first 2 shifts the second 2 into the slot already visited, so it's skipped. Lists don't raise; they silently skip.",
        diagram="""
 index:  0  1  2  3
 before [1, 2, 2, 3]   loop at index 1 -> remove 2
 after  [1, 2, 3]      loop moves to index 2 -> sees 3
""",
        topic="mutating", level=2),
    out('it = iter([1, 2, 3])\nprint(next(it))\nprint(list(it))',
        ["1\n[2, 3]", "1\n[1, 2, 3]", "[1, 2, 3]\n[]", "1\n[]"], 0,
        "An iterator remembers how far it has got.",
        "next(it) takes 1. list(it) collects whatever is left: [2, 3].",
        topic="iterators", level=2),
    out('squares = map(lambda x: x * x, [1, 2, 3])\nprint(sum(squares))\nprint(sum(squares))',
        ["14\n0", "14\n14", "14\n28", "TypeError"], 0,
        "What is left inside `squares` after the first sum?",
        "The first sum uses up the iterator. The second sees nothing and returns 0. Wrap in list() if you need it twice.",
        topic="iterators", level=2),
    out('def countdown(n):\n    while n > 0:\n        yield n\n        n -= 1\n\nprint(list(countdown(3)))',
        ["[3, 2, 1]", "[3, 2, 1, 0]", "3", "None"], 0,
        "yield hands out one value and pauses.",
        "countdown is a generator function. list() keeps asking for values: 3, 2, 1, then the function ends.",
        topic="generators", level=2),
    mcq("What does calling a function that contains `yield` return?",
        ["A generator object, before any of the body runs",
         "The first yielded value, after running up to it",
         "A list of all the values that the body yields",
         "None, because the body has no return statement"], 0,
        "Picture a print on the first line of the body: when would it show?",
        "Calling a generator function only creates a generator. Code runs when next() (or a for loop) asks for a value.",
        topic="generators", level=2),
    out('from itertools import chain\nprint(list(chain([1, 2], (3,), "ab")))',
        ["[1, 2, 3, 'a', 'b']", "[[1, 2], (3,), 'ab']", "[1, 2, 3, 'ab']", "TypeError"], 0,
        "chain glues iterables end to end.",
        "chain yields every item of the first, then the second, then the third. The string contributes its characters.",
        topic="itertools", level=2),
    out('from itertools import count, islice\nprint(list(islice(count(10, 5), 3)))',
        ["[10, 15, 20]", "[10, 11, 12]", "[0, 5, 10]", "Runs forever"], 0,
        "count is infinite; islice takes just the first few.",
        "count(10, 5) yields 10, 15, 20, ... forever. islice(..., 3) stops after three items.",
        topic="itertools", level=2),
    out('for x in []:\n    pass\nprint(x)',
        ["NameError", "None", "[]", "0"], 0,
        "Did the loop ever assign x?",
        "An empty loop never binds x, so x doesn't exist (assuming no earlier x). The variable only leaks when the loop ran at least once.",
        topic="scope-perf", level=2),
    tf("`for k in my_dict:` gives you (key, value) pairs.", False,
       "What does a dict's iterator produce?",
       "It gives keys only. Use my_dict.items() for pairs.",
       topic="for-basics", level=2),

    # ---------------- Level 3: advanced ----------------
    out('r = range(0, 10, 2)\nprint(r[-1], 7 in r, list(r) == list(r))',
        ["8 False True", "10 False True", "8 True False", "TypeError"], 0,
        "Write the numbers out. Is 7 among them, and can a range be walked twice?",
        "The last element is 8; 7 isn't on the even grid; range can be looped any number of times (unlike an iterator).",
        topic="range", level=3),
    tf("`10**12 in range(10**15)` takes about as long as `5 in range(10)`.", True,
       "Does range need to walk its values to answer `in` for an int?",
       "range checks integer membership with arithmetic (start, stop, step), so it's O(1) and builds no list.",
       topic="range", level=3),
    out('print(next(range(3)))',
        ["TypeError", "0", "StopIteration", "range(0, 3)"], 0,
        "Is a range an iterator or an iterable?",
        "range is iterable but not an iterator, so it has no __next__. next(iter(range(3))) would give 0.",
        topic="iterators", level=3),
    mcq("`x = 0.0` then `while x != 1.0: x += 0.1`. What happens?",
        ["It loops forever, as x is never exactly 1.0",
         "It stops after 10 passes, as x reaches 1.0",
         "It stops after 11 passes, as x goes past 1.0",
         "It raises an error, as != needs two ints"], 0,
        "Try 0.1 + 0.2 == 0.3 in your head.",
        "Floats can't represent 0.1 exactly; after ten additions x is 0.9999999999999999, then jumps past 1.0. Use `while x < 1.0` or loop over a count.",
        topic="while", level=3),
    out('tries = 0\nwhile True:\n    tries += 1\n    value = tries * 3\n    if value % 4 == 0:\n        break\nprint(tries, value)',
        ["4 12", "3 9", "4 16", "1 3"], 0,
        "This is a 'do-while': the body always runs at least once.",
        "values: 3, 6, 9, 12. 12 is the first multiple of 4, reached on try 4.",
        topic="while", level=3),
    out('for i in range(3):\n    for j in range(3):\n        if j == 1:\n            break\n        print(i, j)',
        ["0 0\n1 0\n2 0", "0 0", "0 0\n0 1\n1 0\n1 1\n2 0\n2 1", "0 0\n1 1\n2 2"], 0,
        "Which loop does break leave?",
        "break only exits the inner loop. The outer loop carries on, so each i prints only j = 0.",
        topic="break-continue", level=3),
    mcq("You need to stop BOTH loops as soon as a target is found in a 2D grid. Which approach is cleanest?",
        ["Put the loops in a function and `return`",
         "Write `break` twice on the same line",
         "Use `continue` in the inner loop",
         "Set both loop variables to None"], 0,
        "Python has no labelled break like Java's `break outer;`.",
        "return exits every loop in the function at once. A found-flag checked by the outer loop also works but is noisier. The first of two breaks already leaves the inner loop, so the second never runs, and changing a loop variable doesn't stop a for loop.",
        analogy="Java's labelled `break outer;` does not exist in Python.",
        topic="nested", level=3),
    out('for i in range(3):\n    for j in range(3):\n        if i * j == 2:\n            break\n    else:\n        continue\n    break\nprint(i, j)',
        ["1 2", "2 1", "2 2", "0 0"], 0,
        "The inner else runs only when the inner loop didn't break.",
        "If the inner loop finishes, `continue` moves the outer on; if it breaks, the outer `break` runs. First i*j == 2 is i=1, j=2.",
        topic="loop-else", level=3),
    out('for x in []:\n    break\nelse:\n    print("else ran")',
        ["else ran", "Nothing is printed", "SyntaxError", "NameError"], 0,
        "Did a break happen?",
        "A loop with zero iterations never breaks, so else runs. else means 'no break', not 'loop was empty'.",
        topic="loop-else", level=3),
    out('print(list(zip([1, 2, 3], "ab", strict=True)))',
        ["ValueError", "[(1, 'a'), (2, 'b')]", "[(1, 'a'), (2, 'b'), (3, None)]", "TypeError"], 0,
        "strict=True changes the shortest-wins rule.",
        "With strict=True (Python 3.10+), zip raises ValueError when lengths differ. Great for catching misaligned features and labels.",
        topic="enumerate-zip", level=3),
    out('pairs = [("a", 1), ("b", 2), ("c", 3)]\nletters, nums = zip(*pairs)\nprint(letters, nums)',
        ["('a', 'b', 'c') (1, 2, 3)", "['a', 'b', 'c'] [1, 2, 3]", "('a', 1) ('b', 2)", "ValueError"], 0,
        "*pairs passes each pair as a separate argument to zip.",
        "zip(*pairs) is zip(('a',1), ('b',2), ('c',3)), which transposes rows into columns. zip gives tuples.",
        topic="enumerate-zip", level=3),
    out('nums = [1, 2, 2, 3]\nfor n in nums[:]:\n    if n == 2:\n        nums.remove(n)\nprint(nums)',
        ["[1, 3]", "[1, 2, 3]", "[1, 2, 2, 3]", "RuntimeError"], 0,
        "Which list is the loop walking, and which one is being changed?",
        "Looping over a copy means removals don't disturb the iteration. Even simpler: nums = [n for n in nums if n != 2].",
        topic="mutating", level=3),
    out('d = {"a": 1, "b": 2}\nfor k in d:\n    d[k + "!"] = 0\nprint(d)',
        ["RuntimeError", "{'a': 1, 'b': 2, 'a!': 0, 'b!': 0}", "{'a!': 0, 'b!': 0}", "Runs forever"], 0,
        "The dict grows while it is being looped over. Do dicts allow that?",
        "Adding keys while iterating raises 'dictionary changed size during iteration'. Loop over list(d) instead.",
        topic="mutating", level=3),
    tf("Changing the VALUES of existing keys while looping over a dict is safe.", True,
       "Which change breaks iteration: size or values?",
       "d[k] = new_value for an existing key doesn't change the key set, so iteration is fine. Adding or deleting keys is what raises.",
       code='d = {"a": 1, "b": 2}\nfor k in d:\n    d[k] *= 10\nprint(d)',
       topic="mutating", level=3),
    out('g = (n for n in range(10))\nprint(5 in g)\nprint(list(g))',
        ["True\n[6, 7, 8, 9]", "True\n[0, 1, 2, 3, 4, 5, 6, 7, 8, 9]", "True\n[]", "False\n[]"], 0,
        "What happens to a generator while `in` searches it?",
        "Checking 5 in g consumes 0..5. Only 6..9 are left.",
        topic="iterators", level=3),
    out('it = iter([7])\nprint(next(it))\nprint(next(it, "done"))',
        ["7\ndone", "7\nStopIteration", "7\n7", "7\nNone"], 0,
        "next() takes an optional second argument.",
        "When the iterator is exhausted, next(it, default) returns the default instead of raising StopIteration.",
        topic="iterators", level=3),
    out('def gen():\n    print("start")\n    yield 1\n    print("end")\n\ng = gen()\nprint("created")\nprint(next(g))',
        ["created\nstart\n1", "start\ncreated\n1", "start\nend\ncreated\n1", "created\nstart\n1\nend"], 0,
        "When does the body begin running?",
        "gen() only builds the generator. next(g) runs up to the first yield. \"end\" isn't printed because nobody asked for a second value.",
        topic="generators", level=3),
    mcq("You need the sum of squares of 100 million numbers. Why prefer `sum(x*x for x in range(N))` over `sum([x*x for x in range(N)])`?",
        ["It keeps one value in memory at a time",
         "It splits the work across the CPU cores",
         "It runs the squaring in compiled C code",
         "It gives a more accurate total for ints"], 0,
        "Think about what has to exist in RAM at once.",
        "The list version builds the whole list first (gigabytes). The generator streams values with O(1) memory.",
        analogy="Streaming a video vs downloading the whole file first.",
        topic="generators", level=3),
    out('from itertools import groupby\nprint([(k, len(list(g))) for k, g in groupby("aabaa")])',
        ["[('a', 2), ('b', 1), ('a', 2)]", "[('a', 4), ('b', 1)]", "[('a', 2), ('b', 1)]", "[('a', 5)]"], 0,
        "Does groupby gather the whole input first, or work one stretch at a time?",
        "groupby only groups CONSECUTIVE equal keys, like Unix `uniq`. Sort first to group all equal keys together.",
        topic="itertools", level=3),
    out('from itertools import product, accumulate\nprint(len(list(product("ab", repeat=3))), list(accumulate([1, 2, 3, 4])))',
        ["8 [1, 3, 6, 10]", "6 [1, 3, 6, 10]", "8 [1, 2, 3, 4]", "9 [10]"], 0,
        "product with repeat=3 is like three nested loops; accumulate is a running total.",
        "2 choices ^ 3 positions = 8 combinations. accumulate gives running sums 1, 3, 6, 10.",
        topic="itertools", level=3),
    mcq("You have two NumPy arrays `a` and `b` of 10 million floats. Which is fastest to get the element-wise sum?",
        ["a + b on the whole arrays",
         "a comprehension over zip(a, b)",
         "a for loop that appends x + y",
         "map() with a lambda, then list()"], 0,
        "Which one never runs Python code per element?",
        "a + b runs one C loop over contiguous memory. The others execute interpreter code 10 million times, roughly 50-100x slower.",
        topic="scope-perf", level=3),
    mcq("Building a long string inside a loop, which is the recommended pattern?",
        ["Collect the pieces in a list, then ''.join them",
         "Add each piece to the end with s += piece",
         "Add each piece to the front, then reverse s",
         "Add each piece with s = s + piece instead of +="], 0,
        "Strings are immutable.",
        "Each s += piece may create a new string and copy the old one, which can be O(n^2) overall. join builds it once.",
        analogy="Like StringBuilder in Java vs String concatenation in a loop.",
        topic="scope-perf", level=3),

    # ---------------- Level 4: expert ----------------
    mcq("Which code is what `for x in obj: body` actually does?",
        ["it = iter(obj); x = next(it) each pass, until StopIteration",
         "it = list(obj); x = it.pop() each pass, until it is empty",
         "n = len(obj); x = obj[i] each pass, until i reaches n",
         "it = iter(obj); x = next(it) each pass, until x is None"], 0,
        "How can a for loop read a file, which has no len() and no [i]?",
        "for calls iter(obj) once, then next() each pass, and stops on StopIteration. That's why any object with __iter__ works, even ones with no len().",
        diagram="""
 it = iter(obj)
 while True:
     try:    x = next(it)
     except StopIteration: break
     body
""",
        topic="iterators", level=4),
    out('class Seq:\n    def __getitem__(self, i):\n        if i >= 3:\n            raise IndexError\n        return i * 10\n\nprint(list(Seq()))',
        ["[0, 10, 20]", "TypeError", "[]", "IndexError"], 0,
        "There's an older iteration protocol than __iter__.",
        "If a class has no __iter__ but has __getitem__, iter() calls it with 0, 1, 2, ... until IndexError. This legacy sequence protocol still works.",
        topic="iterators", level=4),
    out('it = iter([1, 2, 3, 4])\nfor a in it:\n    for b in it:\n        print(a, b)\n        break',
        ["1 2\n3 4", "1 1\n2 2\n3 3\n4 4", "1 2\n2 3\n3 4", "1 2"], 0,
        "Ask where the inner loop gets its items from.",
        "Outer takes 1, inner takes 2 and breaks; outer takes 3, inner takes 4; then it's exhausted. Iterating over iter(x) is not like iterating over x.",
        topic="iterators", level=4),
    out('it = iter(range(6))\nprint(list(zip(it, it)))',
        ["[(0, 1), (2, 3), (4, 5)]", "[(0, 0), (1, 1), (2, 2), (3, 3), (4, 5), (5, 5)]", "[(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5)]", "[]"], 0,
        "How many different iterators is zip reading from?",
        "Each tuple takes two consecutive items from one shared iterator: a well-known chunking idiom (itertools.batched in 3.12+ does it directly).",
        topic="enumerate-zip", level=4),
    out('def g():\n    next(iter([]))\n    yield 1\n\nprint(list(g()))',
        ["RuntimeError", "[]", "[1]", "StopIteration"], 0,
        "What does next() on an empty iterator raise, and where does that exception end up here?",
        "Since PEP 479 (Python 3.7), a StopIteration raised inside a generator is turned into RuntimeError, so bugs don't look like a normal end.",
        topic="generators", level=4),
    out('def inner():\n    yield 1\n    return "result"\n\ndef outer():\n    r = yield from inner()\n    yield r\n\nprint(list(outer()))',
        ["[1, 'result']", "[1]", "[1, None]", "['result']"], 0,
        "What value does the expression `yield from inner()` have?",
        "yield from forwards inner's 1, then evaluates to inner's return value. outer yields it, giving [1, 'result'].",
        topic="generators", level=4),
    out('from itertools import groupby\ngroups = [(k, g) for k, g in groupby("aabb")]\nprint([(k, list(g)) for k, g in groups])',
        ["[('a', []), ('b', [])]", "[('a', ['a', 'a']), ('b', ['b', 'b'])]", "[('a', ['a']), ('b', ['b'])]", "TypeError"], 0,
        "The groups are read only after groupby has moved past them. Does that matter?",
        "When groupby advances to the next key, the previous group's iterator is invalidated. Consume each group (list(g)) before moving on.",
        topic="itertools", level=4),
    out('d = {"a": 1, "b": 2}\nfor k in d:\n    del d[k]\n    d[k + "x"] = 1\nprint(d)',
        ["RuntimeError", "{'ax': 1, 'bx': 1}", "{'ax': 1, 'b': 2}", "Runs forever"], 0,
        "The size never changes here. Is that enough?",
        "Modern Python also tracks key changes: it raises 'dictionary keys changed during iteration' even though the size stayed the same.",
        topic="mutating", level=4),
    mcq("Why does `for x in lst: lst.remove(x)` silently skip items, while doing the same to a dict raises an error?",
        ["The list iterator keeps only an index; the dict one checks the size",
         "The list iterator works on a copy; the dict one uses the original",
         "The list iterator reads one item ahead; the dict one never does",
         "The list iterator starts over; the dict one has no order to follow"], 0,
        "What state does each iterator keep?",
        "A list iterator only knows 'next index = i'; it can't tell the list shifted. The dict iterator records the size it started with and raises if it changes.",
        topic="mutating", level=4),
    out('a = [0, 0, 0]\nfor a[0] in range(1, 4):\n    pass\nprint(a)',
        ["[3, 0, 0]", "[0, 0, 0]", "[1, 2, 3]", "SyntaxError"], 0,
        "The loop target can be anything you could put left of `=`.",
        "Each pass does a[0] = next value, so a[0] ends at 3. The for target is a general assignment target (names, subscripts, attributes, tuples).",
        topic="for-basics", level=4),
    mcq("Why is a pure-Python `for` loop summing 10 million floats much slower than `np.sum` on an array?",
        ["Each pass runs bytecode on float objects; np.sum runs one C loop",
         "Each pass copies the whole list; np.sum works on the original data",
         "Each pass waits for a lock; np.sum spreads the work over many cores",
         "Each pass stays on the CPU; np.sum moves the data to the GPU"], 0,
        "Think about what one `total += x` costs in CPython.",
        "Every += dispatches bytecode, looks up types, allocates a new float object and adjusts reference counts. NumPy checks the type once and runs tight C (often SIMD) over one contiguous buffer of raw doubles.",
        topic="scope-perf", level=4),
    tf("Replacing a Python loop with NumPy always makes it faster, even for a 5-element array called once.", False,
       "Is there any cost in a NumPy call that does not depend on the array's size?",
       "Each NumPy call has overhead (argument parsing, array creation). For tiny inputs a plain loop or built-in can win; vectorise when n is large or the code is hot.",
       topic="scope-perf", level=4),
]


# ---------------- Expansion: more questions per topic ----------------
QUESTIONS += [
    # ---------------- Level 1: amateur ----------------
    mcq("In machine learning, what does one 'epoch' mean?",
        ["One full pass over the whole training set",
         "One pass over a single batch of samples",
         "One update of all of the model's weights",
         "One prediction for each sample in the test set"], 0,
        "The outer loop of a training script usually counts these.",
        "An epoch is one complete pass over the training data. Training for 10 epochs means the outer loop runs 10 times, and each pass loops over all batches.",
        analogy="Like re-reading a whole textbook once: each re-read is an epoch, each chapter is a batch.",
        topic="ml-loops", level=1),
    out('batches = [[1, 2], [3, 4], [5]]\nfor b in batches:\n    print(len(b))',
        ["2\n2\n1", "3", "5", "[1, 2]\n[3, 4]\n[5]"], 0,
        "What is `b` on each pass?",
        "Looping over a list of lists hands you one inner list (one batch) per pass. The last batch is smaller, which is normal when the data doesn't divide evenly.",
        diagram="""
 batches = [ [1, 2], [3, 4], [5] ]
 pass 1: b = [1, 2]  -> 2
 pass 2: b = [3, 4]  -> 2
 pass 3: b = [5]     -> 1
""",
        topic="ml-loops", level=1),
    fill("What does this print? Type the exact output.",
         '3',
         "Count the a's by hand.",
         "This is the accumulator pattern: start a counter at 0 and add 1 each time the condition is True. 'banana' has three a's.",
         code='word = "banana"\ncount = 0\nfor ch in word:\n    if ch == "a":\n        count += 1\nprint(count)',
        topic="for-basics",
        level=1),
    fill("To loop over 1, 2, ..., 10 (including 10), write `for i in range(1, ____):`",
         "11",
         "The stop value is never included.",
         "range(1, 11) gives 1 to 10. Writing range(1, 10) stops at 9, the classic off-by-one bug.",
         topic="range", level=1),
    fill("What does this print? Type the exact output.",
         '1',
         "// is whole-number division. Trace 10, 5, ...",
         "n goes 10 -> 5 -> 2 -> 1. Then 1 > 1 is False, so the loop stops with n = 1.",
         code='n = 10\nwhile n > 1:\n    n = n // 2\nprint(n)',
        topic="while",
        level=1),
    mcq("Which keyword skips the rest of the current pass and jumps to the next one?",
        ["continue",
         "break",
         "finally",
         "return"], 0,
        "What does each one do to the passes that are left?",
        "continue jumps to the next iteration. break leaves the loop, return leaves the whole function, and finally belongs to a try statement. pass is different again: it does nothing at all.",
        topic="break-continue", level=1),
    out('for a in "xy":\n    for b in "12":\n        print(a + b)',
        ["x1\nx2\ny1\ny2", "x1\ny2", "x1\ny1\nx2\ny2", "xy12"], 0,
        "Which of the two loops finishes first?",
        "The inner loop restarts from the beginning for every outer item: x pairs with 1 and 2, then y pairs with 1 and 2.",
        topic="nested", level=1),
    tf("`enumerate(items)` gives the item first, then its index.", False,
       "Think of the two names you normally write before `in enumerate(...)`.",
       "enumerate yields (index, item) pairs: the counter comes first. Writing `for x, i in enumerate(items)` swaps the names and is a sneaky bug.",
       topic="enumerate-zip", level=1),
    tf("A for loop can loop directly over a list, a string, a tuple or a dict.", True,
       "What do they have in common?",
       "They are all iterables. A for loop works on anything that can hand out its items one at a time.",
       topic="for-basics", level=1),

    # ---------------- Level 2: intermediate ----------------
    mcq('This prints 0, 1 and 2, even though the body sets i = 10. Why?',
        ["Each pass takes a new value from range, not from i + 1",
         "Python ignores assignments made inside a loop body",
         "The name i is read-only while the for loop is running",
         "range notices the change and puts the old value back"], 0,
        "Where does the next value of i come from?",
        "Each pass takes the next value from range, not from i + 1. Setting i = 10 is thrown away. This differs from a C/Java `for (i = 0; ...; i++)` loop, where changing i changes the loop.",
        code='for i in range(3):\n    print(i)\n    i = 10',
        analogy="The loop is a dealer handing out cards: writing on your card doesn't change which card comes next.",
        topic="for-basics",
        level=2,
        diagram="""
 range iterator: 0 ----> 1 ----> 2
 pass 1: i = 0, print, i = 10 (lost)
 pass 2: i = 1  <- fresh value from the iterator
"""),
    tf('This code prints `5`.', True,
        ".values() gives just the values.",
        "Looping over stock.values() hands out 3, 0, 2. sum(stock.values()) does the same in one call.",
        code='stock = {"pen": 3, "ink": 0, "pad": 2}\ntotal = 0\nfor q in stock.values():\n    total += q\nprint(total)',
        topic="for-basics",
        level=2),
    out('best = None\nfor x in [4, 9, 2]:\n    if best is None or x > best:\n        best = x\nprint(best)',
        ["9", "4", "2", "None"], 0,
        "Follow `best` through all three passes.",
        "The None start plus `best is None or ...` handles the first item. It's the hand-written version of max(), and the same pattern tracks the best validation loss.",
        topic="for-basics", level=2),
    out('data = list(range(10))\nfor i in range(0, len(data), 4):\n    print(data[i:i + 4])',
        ["[0, 1, 2, 3]\n[4, 5, 6, 7]\n[8, 9]", "[0, 1, 2, 3]\n[4, 5, 6, 7]", "[0, 4, 8]", "IndexError"], 0,
        "What values does i take, and what does a slice past the end give back?",
        "i is 0, 4, 8. data[8:12] just returns what's left, [8, 9], with no error. This is how hand-written mini-batching works.",
        diagram="""
 data: 0 1 2 3 | 4 5 6 7 | 8 9
       batch 0   batch 1   batch 2 (partial)
 i:    0         4         8
""",
        topic="ml-loops", level=2),
    mcq("You have 1000 training samples and a batch size of 64. How many batches make one epoch?",
        ["16: 15 full batches and one of 40",
         "16: every batch has exactly 64",
         "15: full batches with none left over",
         "17: 16 full batches and one of 40"], 0,
        "1000 / 64 = 15.6..., and you can't have a fraction of a batch.",
        "15 * 64 = 960, leaving 40 samples for a 16th, smaller batch. Loaders like PyTorch's DataLoader keep it by default; drop_last=True throws it away.",
        diagram="""
 1000 samples, batch 64
 |64|64|64| ... |64|40|
  15 full batches   + 1 partial = 16
""",
        topic="ml-loops", level=2),
    out('for w in ["ok", "", "go", "stop", "x"]:\n    if not w:\n        continue\n    if w == "stop":\n        break\n    print(w)',
        ["ok\ngo", "ok\n\ngo", "ok\ngo\nx", "ok"], 0,
        "An empty string is falsy.",
        "The empty string is skipped by continue; 'stop' triggers break, so 'x' is never reached.",
        topic="break-continue", level=2),
    out('n = 3\nwhile n > 0:\n    n -= 1\nelse:\n    print("done", n)',
        ["done 0", "done 3", "Nothing is printed", "SyntaxError"], 0,
        "How does this loop end: by its condition, or by a break?",
        "The while condition became False without any break, so the else block runs once, after the loop.",
        topic="loop-else", level=2),
    out('for i, (a, b) in enumerate(zip("xy", [1, 2])):\n    print(i, a, b)',
        ["0 x 1\n1 y 2", "0 ('x', 1)\n1 ('y', 2)", "ValueError", "1 x 1\n2 y 2"], 0,
        "What shape is each item that enumerate hands to the loop?",
        "The pattern i, (a, b) unpacks the index and the inner pair in one go. Very common when looping over features and labels with a step counter.",
        diagram="""
 zip:       ('x', 1)       ('y', 2)
 enumerate: (0, ('x', 1))  (1, ('y', 2))
 target:     i,  (a, b)
""",
        topic="enumerate-zip", level=2),
    tf("You can loop over a list as many times as you like, but a zip object only once.", True,
       "Is zip a container or an iterator?",
       "zip, map, filter and generators are iterators: one pass, then empty. Lists, tuples, strings and range can be re-looped.",
       topic="iterators", level=2),
    fill("What does this print? Type the exact output.",
         '12',
         "List what evens(7) yields first.",
         "It yields 0, 2, 4, 6, and sum() pulls each one as it's needed. Nothing is stored in a list.",
         code='def evens(n):\n    for i in range(n):\n        if i % 2 == 0:\n            yield i\n\nprint(sum(evens(7)))',
        topic="generators",
        level=2),
    fill("The keyword that makes a function hand out values one at a time (and pause between them) is ____.",
         "yield",
         "It looks a bit like `return`, but the function carries on later.",
         "Any def that contains yield becomes a generator function. return ends a function; yield pauses it.",
         topic="generators", level=2),
    out('from itertools import zip_longest\nprint(list(zip_longest("ab", [1], fillvalue=0)))',
        ["[('a', 1), ('b', 0)]", "[('a', 1)]", "[('a', 1), ('b', None)]", "ValueError"], 0,
        "How does this differ from plain zip when one input runs out?",
        "zip_longest keeps going until the longest input ends and fills the gaps with fillvalue (None by default).",
        analogy='Like a SQL FULL OUTER JOIN on position: missing partners get a filler value.',
        topic="itertools", level=2),
    tf('This code prints `[0, -2, -4, -6]`.', False,
        "Write the numbers out and test each one against the stop.",
        "0, -2, -4. The next value, -6, is past the stop of -5.",
        code='print(list(range(0, -5, -2)))',
        topic="range",
        level=2,
        diagram="""
 0 -> -2 -> -4 -> (-6 is past the stop -5)
"""),
    tf("`for i in range(10**9):` builds a list of a billion integers before the loop starts.", False,
       "How much memory does range(10**9) take?",
       "range produces its numbers on demand and is a tiny object of about 48 bytes. Python 2's range built a list; Python 3's range is lazy.",
       analogy='range is a recipe for numbers, not a box of numbers: like a paginated API rather than one giant download.',
        topic="range", level=2),
    out('nums = [1, 2, 3, 4]\nfor i in range(len(nums)):\n    nums[i] *= 2\nprint(nums)',
        ["[2, 4, 6, 8]", "[1, 2, 3, 4]", "RuntimeError", "[2, 2, 6, 4]"], 0,
        "What is on the left of `*=`: a loop variable, or a slot in the list?",
        "Assigning nums[i] changes the list itself, and it doesn't change the list's length, so it's safe. (A comprehension that builds a new list is usually cleaner.)",
        topic="mutating", level=2),
    mcq("What does `while items:` test, when items is a list?",
        ["Whether the list has at least one element",
         "Whether the name items has been defined",
         "Whether every element of the list is truthy",
         "Whether the list changed in the last pass"], 0,
        "What does bool() give for a list?",
        "An empty list is False and a non-empty list is True, so `while items:` is the idiom for 'keep going until the work queue is empty'.",
        analogy='A worker draining a job queue: keep pulling jobs until the queue is empty.',
        topic="while", level=2),
    out('from itertools import batched\nprint(list(batched(range(7), 3)))',
        ["[(0, 1, 2), (3, 4, 5), (6,)]", "[(0, 1, 2), (3, 4, 5)]", "[[0, 1, 2], [3, 4, 5], [6]]", "ImportError"], 0,
        "What type is each batch, and what happens to the leftover item?",
        "itertools.batched yields tuples of size n, and the last one may be shorter. It works on any iterable, even a stream that has no len().",
        analogy='Like paging an API: fixed-size pages, and the last page may be short.',
        topic="ml-loops", level=2),

    # ---------------- Level 3: advanced ----------------
    out('for name, (x, y) in [("a", (1, 2)), ("b", (3, 4))]:\n    print(name, x + y)',
        ["a 3\nb 7", "a (1, 2)\nb (3, 4)", "ValueError", "a 1\nb 3"], 0,
        "The loop target can mirror the shape of each item.",
        "Each item is ('a', (1, 2)), and the target name, (x, y) unpacks it at both levels. If the shapes don't match you get a ValueError.",
        topic="for-basics", level=3),
    out('for first, *rest in [[1, 2, 3], [4]]:\n    print(first, rest)',
        ["1 [2, 3]\n4 []", "1 (2, 3)\n4 ()", "ValueError", "1 [2, 3]\n4 None"], 0,
        "*rest collects whatever is left over.",
        "Starred unpacking also works in loop targets. rest is always a list, and it's empty when there's nothing left.",
        topic="for-basics", level=3),
    mcq("Why do code reviewers flag `for i in range(len(items)): print(items[i])`?",
        ["Direct iteration is clearer and doesn't need an index",
         "Direct iteration is safer, as this skips the last item",
         "Direct iteration is required, as this is a SyntaxError",
         "Direct iteration is O(n), while this loop is O(n^2)"], 0,
        "It works, so the complaint is about style and generality.",
        "Direct iteration is shorter, has no off-by-one risk, and works on sets, generators and files, which have no [i]. Use enumerate when you really need the index.",
        topic="for-basics", level=3),
    out('r = range(10)[2:8:2]\nprint(r, list(r))',
        ["range(2, 8, 2) [2, 4, 6]", "[2, 4, 6] [2, 4, 6]", "TypeError", "range(0, 10) [2, 4, 6]"], 0,
        "What type does slicing a range give back?",
        "Slicing a range gives another lazy range, computed with arithmetic only. No list is ever built.",
        topic="range", level=3),
    fill("What does this print? Type the exact output.",
         'True',
         "Write out both sequences.",
         "Both are 0, 3, 6, 9. Ranges compare equal when they produce the same sequence, even if their stop values differ.",
         code='print(range(0, 10, 3) == range(0, 12, 3))',
        topic="range",
        level=3),
    tf("`range(0.0, 1.0, 0.1)` gives ten float steps.", False,
       "What types does range accept?",
       "range only takes integers and raises TypeError for floats. For float grids (learning rates, thresholds) use numpy.arange or, better, numpy.linspace.",
       topic="range", level=3),
    fill("What does this print? Type the exact output.",
         '10',
         "Halve 1.0 again and again until it is 0.001 or smaller, counting as you go.",
         "Comparing against a tolerance (not with ==) is how convergence loops are written. 0.5**9 = 0.00195 is still above 1e-3, and 0.5**10 = 0.000977 is below, so the loop takes 10 steps.",
         code='x = 1.0\nsteps = 0\nwhile abs(x) > 1e-3:\n    x *= 0.5\n    steps += 1\nprint(steps)',
        topic="while",
        level=3,
        diagram="""
 step:  0     1     2    ...   9        10
 x:     1.0   0.5   0.25 ...   0.00195  0.00098
 > 1e-3?  yes   yes   yes        yes      no -> stop
"""),
    mcq("Why does 'cleanup 1' print even though continue ran?",
        ["finally runs however control leaves the try block",
         "finally runs before the body of the try block",
         "continue is ignored when it's inside a try block",
         "continue takes effect after the next print call"], 0,
        "Would you still expect the cleanup if `continue` were a `return`?",
        "finally always runs, even when continue (or break, or return) leaves the try. That's why cleanup such as closing files or freeing GPU memory belongs in finally or a with block.",
        code='for i in range(3):\n    try:\n        if i == 1:\n            continue\n        print("body", i)\n    finally:\n        print("cleanup", i)',
        topic="break-continue",
        level=3),
    out('primes = []\nfor n in range(2, 10):\n    for d in range(2, n):\n        if n % d == 0:\n            break\n    else:\n        primes.append(n)\nprint(primes)',
        ["[2, 3, 5, 7]", "[3, 5, 7, 9]", "[2, 3, 5, 7, 9]", "[4, 6, 8, 9]"], 0,
        "Which loop does the `else` line up with?",
        "For each n, the inner loop looks for a divisor. If it never breaks, n is prime and the else adds it. 2 has an empty inner loop, so its else runs too.",
        diagram="""
 n = 9: d=2 no, d=3 yes -> break -> else skipped
 n = 7: d=2..6 none     -> no break -> else: append
""",
        topic="loop-else", level=3),
    out('def find(xs, target):\n    for i, x in enumerate(xs):\n        if x == target:\n            return i\n    else:\n        return -1\n\nprint(find([5, 6], 6), find([], 1))',
        ["1 -1", "1 None", "-1 -1", "0 -1"], 0,
        "Trace each call: does the function return before the loop ends?",
        "Found: return 1 straight away. Empty list: the loop never breaks, so else returns -1. Inside a function, a plain `return -1` after the loop is clearer than for-else.",
        topic="loop-else", level=3),
    tf('This code prints `else ran`.', True,
        "Is continue the same as break?",
        "continue only skips the rest of one pass. The loop still finishes normally, so the else runs. Only break (or return/raise) cancels it.",
        code='for x in [1, 2]:\n    if x == 2:\n        continue\nelse:\n    print("else ran")',
        topic="loop-else",
        level=3),
    tf("This code prints `{'a': 1, 'b': 2}`.", False,
        "What happens when a dict gets the same key twice?",
        "The later value overwrites the earlier one, but the key keeps its first position. Duplicate IDs in a column can silently lose data this way.",
        code='keys = ["a", "b", "a"]\nvals = [1, 2, 3]\nprint(dict(zip(keys, vals)))',
        topic="enumerate-zip",
        level=3,
        diagram="""
 zip pairs:  ('a', 1)  ('b', 2)  ('a', 3)
 dict:       a -> 1    b -> 2    a -> 3 (overwrites 1)
 result:     {'a': 3, 'b': 2}   'a' keeps its first slot
"""),
    out('e = enumerate("abc")\nnext(e)\nprint(list(e))',
        ["[(1, 'b'), (2, 'c')]", "[(0, 'a'), (1, 'b'), (2, 'c')]", "[(0, 'b'), (1, 'c')]", "TypeError"], 0,
        "Is enumerate a list or an iterator?",
        "enumerate returns an iterator, so next() uses up the first pair. The counter keeps going from where it was.",
        topic="enumerate-zip", level=3),
    out('m = [[1, 2, 3], [4, 5]]\nprint(list(zip(*m)))',
        ["[(1, 4), (2, 5)]", "[(1, 4), (2, 5), (3, None)]", "ValueError", "[(1, 2, 3), (4, 5)]"], 0,
        "zip(*m) transposes, but the rows have different lengths.",
        "Transposing ragged rows with zip silently drops the 3. Add strict=True to catch it, or use itertools.zip_longest to pad.",
        diagram="""
 row 0: 1  2  3
 row 1: 4  5  .
 zip:  (1,4) (2,5)   column 3 is incomplete -> dropped
""",
        topic="enumerate-zip", level=3),
    out('grid = [[1, 2], [3, 4]]\nfound = None\nfor r, row in enumerate(grid):\n    for c, v in enumerate(row):\n        if v == 3:\n            found = (r, c)\n            break\n    if found:\n        break\nprint(found)',
        ["(1, 0)", "(0, 2)", "None", "(1, 1)"], 0,
        "One break per loop, controlled by a flag.",
        "The inner break exits the row loop; the outer loop checks the flag and breaks too. Wrapping the search in a function and using return is usually cleaner.",
        topic="nested", level=3),
    mcq("You compare every pair of 10,000 sentence embeddings with two nested Python loops (all ordered pairs). About how many similarity computations is that?",
        ["About 100 million",
         "About 50 million",
         "About 1 million",
         "About 20,000"], 0,
        "Each of the n outer items meets all n inner items.",
        "10,000 x 10,000 = 10^8: n x n grows quadratically. (Unordered pairs would be about half of that.) At roughly 1 microsecond each in pure Python that's minutes; one matrix multiply (E @ E.T) in NumPy does it in well under a second.",
        diagram="""
 outer: n items
   inner: n items each
 total work = n * n   (10^4 * 10^4 = 10^8)
""",
        topic="nested", level=3),
    out('for i in range(3):\n    for j in range(3):\n        if j == 1:\n            continue\n        if i == 1:\n            break\n        print(i, j)',
        ["0 0\n0 2\n2 0\n2 2", "0 0\n0 2", "0 0\n2 0", "0 0\n0 2\n1 0\n2 0\n2 2"], 0,
        "Trace each i: which j values survive, and when does break fire?",
        "j = 1 is always skipped. When i is 1, break fires at j = 0 and leaves only the inner loop, so nothing prints for i = 1 and the outer loop goes on to i = 2.",
        topic="break-continue", level=3),
    mcq('Why does this loop also visit the 11 and 12 it appends?',
        ["The iterator checks the list's current length on each step",
         "The loop makes a copy of the list, then reads the copy too",
         "The append call sends the loop back to the first item",
         "The loop is run a second time if the list has changed"], 0,
        "When does the iterator decide that it has reached the end?",
        "A list iterator compares its next index with the length the list has right now, so items appended during the loop are visited too (11 and 12 are checked but not re-appended). With a condition that's always true, this would loop forever.",
        code='nums = [1, 2, 3]\nfor n in nums:\n    if n < 3:\n        nums.append(n + 10)\nprint(nums)',
        topic="mutating",
        level=3,
        diagram="""
 start: [1, 2, 3]            index 0 -> 1, append 11
        [1, 2, 3, 11]        index 1 -> 2, append 12
        [1, 2, 3, 11, 12]    index 2, 3, 4 -> no appends
"""),
    out('s = {1, 2, 3}\nfor x in s:\n    s.add(x * 10)',
        ["RuntimeError", "Nothing is printed and s has 6 items", "Runs forever", "TypeError"], 0,
        "Sets are hash tables, like dicts.",
        "Like dicts, sets raise RuntimeError: Set changed size during iteration. Loop over a copy (list(s)) or collect the new items and add them afterwards.",
        topic="mutating", level=3),
    mcq('Why is deleting while walking the indexes backwards safe here?',
        ["Each deletion moves only items already visited",
         "Each deletion is held back until the loop ends",
         "reversed() walks over its own copy of the list",
         "del moves the loop's index along with the items"], 0,
        "Which items change position when you delete index 2?",
        "Walking the indexes backwards means each deletion only shifts items you've already checked. It's the in-place alternative when you can't build a new list.",
        code='nums = [1, 2, 2, 3]\nfor i in reversed(range(len(nums))):\n    if nums[i] == 2:\n        del nums[i]\nprint(nums)',
        topic="mutating",
        level=3,
        diagram="""
 i=3: [1, 2, 2, 3]  keep 3
 i=2: [1, 2, 2, 3]  del -> [1, 2, 3]   (only index 2+ moved)
 i=1: [1, 2, 3]     del -> [1, 3]
 i=0: keep 1
"""),
    out('f = iter(["a", "b", "c"])\nfor x in f:\n    print(x, next(f, "-"))',
        ["a b\nc -", "a b\nb c\nc -", "a a\nb b\nc c", "StopIteration"], 0,
        "How many items does one pass of the loop use up?",
        "Each pass takes one item in the loop and one more with next(). This 'peek the next line' trick is used when parsing files where records span two lines.",
        diagram="""
 pass 1: for -> 'a', next -> 'b'
 pass 2: for -> 'c', next -> '-' (default)
""",
        topic="iterators", level=3),
    tf("For any iterator `it`, `iter(it) is it` is True.", True,
       "What should calling iter() on something that is already an iterator return?",
       "An iterator's __iter__ returns itself. That's why a for loop over a generator or file doesn't restart it: it keeps going from where it is.",
       code='it = iter([1, 2])\nassert iter(it) is it\ng = (x for x in "ab")\nassert iter(g) is g',
       topic="iterators", level=3),
    tf("Looping over an open file object a second time (without seek(0)) gives no lines.", True,
       "Is a file object a container or an iterator?",
       "A file object is its own iterator and remembers its read position. After one full pass it's at the end of the file, so the next loop is empty.",
       topic="iterators", level=3),
    mcq('This prints `[1, 2] [] [1, 2]`. Why is the last list full again?',
        ["gen() was called again, giving a new generator",
         "list() rewinds a generator before reading it",
         "g starts again after it has been read to its end",
         "print() resets every generator that it is given"], 0,
        "How many generator objects does this code create?",
        "One generator object is single-use, but calling the function again gives a fresh one. That's why a data loader re-creates its iterator every epoch.",
        code='def gen():\n    yield 1\n    yield 2\n\ng = gen()\nprint(list(g), list(g), list(gen()))',
        topic="generators",
        level=3),
    mcq('In what order do the prints happen, and why?',
        ["read 1, double 1, got 2, then the same for 2: one item at a time",
         "read 1, read 2, then both doubles, then both gots: stage by stage",
         "got 2, got 4, then both doubles, then both reads: last stage first",
         "read 1, read 2, then double and got in turns: read() runs ahead"], 0,
        "What has to run before the for loop can get its first y?",
        "Each next() pulls one value through the whole chain, so each item flows through the pipeline before the next one is read, and only one item is in memory at a time. That's how streaming data pipelines handle files bigger than RAM.",
        code='def read():\n    for x in [1, 2]:\n        print("read", x)\n        yield x\n\ndef double(xs):\n    for x in xs:\n        print("double", x)\n        yield x * 2\n\nfor y in double(read()):\n    print("got", y)',
        diagram="""
 read() --1--> double() --2--> loop body
 read() --2--> double() --4--> loop body
 (one item travels the whole chain at a time)
""",
        analogy="An assembly line: each part moves through every station before the next part starts.",
        topic="generators",
        level=3),
    out('def batches(data, size):\n    for i in range(0, len(data), size):\n        yield data[i:i + size]\n\nprint(list(batches("abcdefg", 3)))',
        ["['abc', 'def', 'g']", "['abc', 'def']", "[('a', 'b', 'c'), ('d', 'e', 'f'), ('g',)]", "['a', 'b', 'c']"], 0,
        "What type is `data[i:i + size]` when data is a string?",
        "The generator yields one slice per batch, and the last batch is short. A small version of what a DataLoader does.",
        topic="generators", level=3),
    out('from itertools import groupby\ndata = sorted(["b1", "a1", "b2"])\nprint([(k, list(g)) for k, g in groupby(data, key=lambda s: s[0])])',
        ["[('a', ['a1']), ('b', ['b1', 'b2'])]", "[('b', ['b1']), ('a', ['a1']), ('b', ['b2'])]", "[('a', ['a1', 'b1', 'b2'])]", "TypeError"], 0,
        "After sorting, equal first letters are next to each other.",
        "Sorting first makes equal keys adjacent, so groupby gives one group per key. Sort by the same key you group by.",
        diagram="""
 unsorted: b1 a1 b2  -> groups: b | a | b
 sorted:   a1 b1 b2  -> groups: a | b b
""",
        analogy='Like Unix `sort | uniq -c`: uniq only merges neighbours, so you sort first.',
        topic="itertools", level=3),
    out('from itertools import pairwise\nprint([b - a for a, b in pairwise([1, 4, 9, 16])])',
        ["[3, 5, 7]", "[1, 4, 9]", "[(1, 4), (4, 9), (9, 16)]", "[3, 5, 7, 0]"], 0,
        "Which pairs does pairwise make from a list of four numbers?",
        "pairwise (Python 3.10+) is the clean way to compute step-to-step differences, such as how much the loss changed per epoch.",
        topic="itertools", level=3),
    out('from itertools import accumulate\nprint(list(accumulate([3, 1, 4, 1, 5], max)))',
        ["[3, 3, 4, 4, 5]", "[3, 4, 8, 9, 14]", "[5]", "[3, 1, 4, 1, 5]"], 0,
        "accumulate takes an optional function instead of +.",
        "With max, accumulate gives the running best value so far, which is exactly the 'best score so far' curve you plot during a hyperparameter search.",
        diagram="""
 input:     3  1  4  1  5
 best so far 3  3  4  4  5
""",
        topic="itertools", level=3),
    out('from itertools import islice\nit = iter(range(10))\nfirst = list(islice(it, 3))\nprint(first, next(it))',
        ["[0, 1, 2] 3", "[0, 1, 2] 0", "[0, 1, 2] 4", "[0, 1, 2] StopIteration"], 0,
        "Where is `it` positioned after islice has finished?",
        "islice took 0, 1, 2 from it, so the next item is 3. That's how you 'take the first k' from a stream and carry on reading the rest.",
        diagram="""
 it:     0 1 2 | 3 4 5 6 7 8 9
         islice  next(it) gets 3
""",
        topic="itertools", level=3),
    mcq("Why is `sum(nums)` faster than `total = 0` then `for x in nums: total += x`?",
        ["sum runs its loop in C, not in bytecode",
         "sum spreads its loop over all CPU cores",
         "sum sorts the numbers before adding them",
         "sum adds the numbers in pairs, not in turn"], 0,
        "Where does the loop body run in each case?",
        "Built-ins like sum, min, max, any and sorted run their loop inside the interpreter's C code, so they skip the bytecode and name lookups for each item. Same algorithm, much less overhead per item, often 3-10x faster.",
        analogy='Like running one SQL SUM() in the database instead of fetching rows and adding them in app code.',
        topic="scope-perf", level=3),
    mcq('With patience = 3, at which epoch does this loop stop, and what does it miss?',
        ["It stops at epoch 4 and misses the 0.6",
         "It stops at epoch 5 and misses nothing",
         "It stops at epoch 2 and misses the 0.71",
         "It stops at epoch 3 and misses the 0.73"], 0,
        "Count how many epochs in a row fail to beat the best.",
        "This is early stopping with patience = 3: epochs 2, 3 and 4 don't improve on 0.7, so the loop breaks at epoch 4 and never sees the 0.6. The patience value decides how much you might miss.",
        code='losses = [0.9, 0.7, 0.72, 0.71, 0.73, 0.6]\nbest = float("inf")\nbad = 0\nfor epoch, loss in enumerate(losses):\n    if loss < best:\n        best, bad = loss, 0\n    else:\n        bad += 1\n        if bad == 3:\n            break\nprint(epoch, best)',
        topic="ml-loops",
        level=3,
        diagram="""
 epoch: 0    1    2     3     4     5
 loss:  0.9  0.7  0.72  0.71  0.73  0.6
 bad:   0    0    1     2     3 -> break (0.6 never seen)
""",
        analogy='Like a deploy pipeline that stops retrying after 3 failures in a row.'),
    fill("What does this print? Type the exact output.",
         '3.0',
         "Apply the update line once for each of the three losses.",
         "This running-mean update gives the true average without storing every value. Training loops use it to log the average loss over an epoch.",
         code='losses = [4.0, 2.0, 3.0]\navg = 0.0\nfor i, loss in enumerate(losses, start=1):\n    avg += (loss - avg) / i\nprint(avg)',
        topic="ml-loops",
        level=3,
        analogy='Like a metrics dashboard keeping a live average without storing every request.'),
    mcq('What does seeding rng once, before the epoch loop, give you?',
        ["New orders each epoch, but the same in every run",
         "New orders each epoch, and different in every run",
         "One order for all epochs, the same in every run",
         "One order for all epochs, but different in every run"], 0,
        "One seeded generator, called once per epoch.",
        "Each epoch gets a new order, but the seed makes the whole sequence reproducible from run to run. shuffle works in place and never loses items.",
        code='import random\nrng = random.Random(0)\ndata = [1, 2, 3, 4]\norders = []\nfor epoch in range(2):\n    rng.shuffle(data)\n    orders.append(tuple(data))\nprint(orders[0] == orders[1], sorted(data))',
        topic="ml-loops",
        level=3,
        analogy='Like seeding a test-data generator (Faker.seed): random-looking but identical on every run.'),

    # ---------------- Level 4: expert ----------------
    mcq('Why is the second list(c) empty?',
        ["Both calls share one iterator, which is used up",
         "The first call deletes each item once it is read",
         "The first StopIteration is stored on the class",
         "The class has no __len__, so list() gives up"], 0,
        "What is self.n when the first list(c) has finished?",
        "__iter__ returns self, and nothing sets self.n back, so the second call starts where the first one ended. An object that is its own iterator is single-use, like a generator. To be re-iterable, __iter__ must return a NEW iterator each time.",
        code='class Countdown:\n    def __init__(self, n):\n        self.n = n\n    def __iter__(self):\n        return self\n    def __next__(self):\n        if self.n == 0:\n            raise StopIteration\n        self.n -= 1\n        return self.n + 1\nc = Countdown(2)\nprint(list(c), list(c))',
        topic="iterators",
        level=4,
        diagram="""
 list(c) #1: iter(c) -> c  n: 2 -> 1 -> 0  StopIteration
 list(c) #2: iter(c) -> c  n is already 0  -> []
""",
        analogy="A one-time password: once used, it's spent."),
    out('class Batches:\n    def __init__(self, data):\n        self.data = data\n    def __iter__(self):\n        yield from self.data\n\nb = Batches([1, 2])\nprint(list(b), list(b))',
        ["[1, 2] [1, 2]", "[1, 2] []", "TypeError", "[[1, 2]] [[1, 2]]"], 0,
        "What does each `list(b)` call on the object, and what comes back?",
        "Every for loop calls iter(b), which builds a fresh generator, so the object can be looped over many times. That's the iterable-vs-iterator design behind re-usable Dataset/DataLoader objects.",
        analogy="The iterable is a playlist; each iter() call starts a new play-through with its own cursor.",
        diagram="""
 b (iterable) --iter()--> generator #1 -> 1, 2
              --iter()--> generator #2 -> 1, 2
""",
        topic="iterators", level=4),
    mcq('This prints `[(1, 10)] [3]`. Where did the 2 go?',
        ["zip took 2 from it, then found [10] was used up",
         "zip skips an item each time it starts a round",
         "zip paired 2 with None, then dropped that pair",
         "list(it) starts one item after the one it is on"], 0,
        "In each round, zip asks its arguments for items from left to right.",
        "Round 2: zip takes 2 from it, then finds [10] exhausted and stops, so 2 is lost. Put the shorter or re-iterable argument first, or use islice when you plan to keep reading.",
        code='it = iter([1, 2, 3])\nprint(list(zip(it, [10])), list(it))',
        topic="iterators",
        level=4,
        diagram="""
 round 1: next(it) -> 1, next([10]) -> 10  => (1, 10)
 round 2: next(it) -> 2, next([10]) -> STOP => 2 lost
 left in it: [3]
"""),
    fill("What does this print? Type the exact output.",
         '8',
         "send(v) resumes the generator and makes the paused yield evaluate to v.",
         "next(g) runs to the first yield (giving 0). send(5) sets x = 5, total becomes 5, and it yields 5. send(3) makes total 8, which is yielded. Coroutine-style generators were the basis of asyncio.",
         code='def acc():\n    total = 0\n    while True:\n        x = yield total\n        total += x\n\ng = acc()\nnext(g)\ng.send(5)\nprint(g.send(3))',
        topic="generators",
        level=4,
        diagram="""
 next(g)    -> runs to yield, gives total = 0
 g.send(5)  -> x = 5, total = 5, yields 5
 g.send(3)  -> x = 3, total = 8, yields 8
"""),
    out('g = (x for x in range(3))\ng.send(1)',
        ["TypeError", "StopIteration", "Nothing is printed", "ValueError"], 0,
        "Where is the generator paused before anyone has called next() on it?",
        "There's no yield waiting for a value yet, so Python raises TypeError: can't send non-None value to a just-started generator. Prime it with next(g) or send(None).",
        topic="generators", level=4),
    mcq("Why does 'cleanup' print before 'after'?",
        ["break drops the generator, and CPython closes it at once",
         "break runs every finally block that the program has open",
         "break lets the generator run on to its end beforehand",
         "print holds 'after' back until the loop has cleaned up"], 0,
        "What happens to a paused generator that nobody references any more?",
        "After break, the generator is garbage-collected right away in CPython. That calls close(), which raises GeneratorExit at the paused yield and runs the finally. Other Python implementations may run it later, so use a with block for important cleanup.",
        code='def gen():\n    try:\n        yield 1\n        yield 2\n    finally:\n        print("cleanup")\n\nfor x in gen():\n    print(x)\n    break\nprint("after")',
        topic="generators",
        level=4),
    tf("This code prints `[(1, 'a'), (1, 'b')]`.", False,
        "Does product read the iterator once up front, or again on every pass?",
        "product turns each input into a tuple first, so iterators work like lists here. A hand-written nested loop over an inner iterator would run out after the first outer pass.",
        code='from itertools import product\nit = iter([1, 2])\nprint(list(product(it, "ab")))',
        topic="itertools",
        level=4,
        analogy='Like SQL CROSS JOIN: every row of one table with every row of the other.'),
    mcq("`a, b = itertools.tee(stream, 2)` gives two independent iterators. What's the catch?",
        ["tee stores each item until both copies have read it",
         "tee reads the whole stream into memory at the start",
         "tee shares one cursor, so reading a also moves b",
         "tee accepts lists, but not files or generators"], 0,
        "Where do items live between the two readers?",
        "tee buffers the gap between the fastest and slowest reader, so it can grow to O(n) memory. Reading the original stream directly skips items for both copies. If one copy will read everything first, list() is simpler.",
        analogy="Like two consumers of one message queue: the broker must keep every message the slower one hasn't read.",
        topic="itertools", level=4),
    out('for x in [1]:\n    try:\n        break\n    finally:\n        print("finally")\nelse:\n    print("else")\nprint("end")',
        ["finally\nend", "finally\nelse\nend", "else\nend", "end"], 0,
        "Two questions: does `finally` still run, and has the loop been broken out of?",
        "break inside try still runs the finally block, and since the loop ended with break, the loop's else is skipped.",
        topic="loop-else", level=4),
    out('it = iter(["a", "", "b"])\nwhile (line := next(it, None)) is not None:\n    print(repr(line))',
        ["'a'\n''\n'b'", "'a'", "'a'\n'b'", "SyntaxError"], 0,
        "Which single value is the loop test looking for?",
        "The walrus reads and tests in one line. Comparing against None keeps the empty string; `while (line := next(it, None)):` would stop at '' and silently drop 'b'.",
        topic="while", level=4),
    mcq('Why is 1 printed twice?',
        ["The insert moves 1 to index 1, which is read next",
         "The insert sends the loop back to the first item",
         "The insert makes print run twice in the same pass",
         "The insert changes a copy, which is read afterwards"], 0,
        "What does the list look like just before the second pass?",
        "Inserting at the front pushes the 1 you just saw into index 1, so the loop visits it again. A list iterator can't notice inserts, so it repeats or skips items without any error.",
        code='nums = [1, 2, 3]\nfor n in nums:\n    print(n)\n    if len(nums) < 4:\n        nums.insert(0, 0)',
        diagram="""
 step 1: index 0 -> [1, 2, 3]     prints 1, inserts 0
 step 2: index 1 -> [0, 1, 2, 3]  prints 1 again
 step 3: index 2 -> 2;  step 4: index 3 -> 3
""",
        topic="mutating",
        level=4),
    mcq('When does strict=True raise in this code?',
        ["After two pairs, when 'ab' runs out",
         "When zip() is called, before any pair",
         "On the first pair, as it sees both lengths",
         "After three pairs, when the list runs out"], 0,
        "zip is lazy. When can it find out the lengths differ?",
        "strict=True can only detect the mismatch when one input runs out, so the earlier pairs have already been processed. If those had side effects (writes, updates), they've happened.",
        code='pairs = zip([1, 2, 3], "ab", strict=True)\nout = []\ntry:\n    for p in pairs:\n        out.append(p)\nexcept ValueError:\n    print("error after", out)',
        topic="enumerate-zip",
        level=4,
        analogy='Like a streaming CSV import that fails at row 3: rows 1 and 2 are already written.'),
    out('r = range(10**20)\nprint(r[-1] == 10**20 - 1)\nprint(len(r))',
        ["True\nOverflowError", "True\n100000000000000000000", "MemoryError", "OverflowError"], 0,
        "Two different operations on a huge range. Do both have the same limits?",
        "range handles huge bounds lazily, so r[-1] works. But len() has to return a machine-sized integer (sys.maxsize), so it raises OverflowError for 10**20 items.",
        topic="range", level=4),
    mcq("In a PyTorch loop, why write `running += loss.item()` instead of `running += loss`?",
        ["loss carries its autograd graph, so memory grows each step",
         "loss is an integer tensor, so the total is rounded each step",
         "loss is on the GPU, so adding it to a float is a TypeError",
         "loss keeps its gradient, so backward() would count it twice"], 0,
        "Is loss just a number? Think about what loss.backward() needs.",
        "Summing graph-attached tensors chains them into one ever-growing graph, which is a classic slow memory leak in training loops. .item() gives a plain Python float with no graph, so use it (or .detach()) for logging and accumulating.",
        analogy='Like keeping every full receipt (with the whole order history attached) when you only needed the total.',
        topic="ml-loops", level=4),
    mcq("A hot loop calls `math.sqrt(x)` and `results.append(...)` 10 million times. Why does binding `sqrt = math.sqrt` and `append = results.append` to local names before the loop speed it up?",
        ["Local names skip the global and attribute lookups on each pass",
         "Local names are compiled to C, so that each call costs less",
         "Local names pause the garbage collector for the whole loop",
         "Local names cache the results, so a repeated x costs nothing"], 0,
        "How does Python find `math.sqrt` each time the line runs?",
        "Each `math.sqrt` is a global dict lookup plus an attribute lookup; a local name is a direct slot read. Since Python 3.11 the interpreter caches such lookups, so the gain is often only a few percent. Do it only in tight loops you have measured; NumPy vectorisation usually beats it by far more.",
        analogy='Like caching document.getElementById(...) in a variable before a loop instead of looking it up on every pass.',
        topic="scope-perf", level=4),
    mcq('Why is nothing printed for x = 2?',
        ["Iterator b was used up while x was 1",
         "Iterator a skips its second item, the 2",
         "The outer loop ends with the inner one",
         "The name b is deleted after its first loop"], 0,
        "What is left in b when the outer loop moves on to 2?",
        "The inner loop uses up iterator b during the first outer pass. For x = 2 it's already empty. Use a list for the inner loop, or itertools.product, which stores its inputs.",
        code='a = iter([1, 2])\nb = iter("xy")\nfor x in a:\n    for y in b:\n        print(x, y)',
        topic="nested",
        level=4,
        diagram="""
 x = 1: b gives 'x', 'y', then is empty
 x = 2: b is empty -> inner loop runs 0 times
"""),

    # ---- round 3: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("Which line correctly starts a loop over the list `names`?",
        ["for name in names:", "for name in names", "for (name in names):", "foreach name in names:"], 0,
        "Python block headers end with a special character.",
        "A for header is `for <name> in <iterable>:` and the colon is required; leaving it out is a SyntaxError. "
        "Python has no brackets around the header (unlike JS `for (const n of names)`) and no foreach keyword (unlike C# or PHP).",
        topic="for-basics", level=1),
    tf("`range(3)` and `range(0, 3)` give exactly the same numbers.", True,
       "What is the default start value?",
       "With one argument, range starts at 0, so both give 0, 1, 2. You only need the two-argument form when you want to start somewhere else, "
       "such as range(1, 4) for 1, 2, 3.",
       topic="range", level=1),
    mcq("Which call gives exactly 2, 4, 6, 8?",
        ["range(2, 10, 2)", "range(2, 8, 2)", "range(2, 9)", "range(0, 8, 2)"], 0,
        "Is the stop value itself part of a range?",
        "range(2, 10, 2) starts at 2, steps by 2 and stops before 10. range(2, 8, 2) stops before 8 and gives only 2, 4, 6, the off-by-one people write when they "
        "think of stop as 'the last number'. range(2, 9) steps by 1, and range(0, 8, 2) starts at 0.",
        topic="range", level=1,
        diagram="""
 range(2, 10, 2)
 2 . 4 . 6 . 8 . | 10   <- stop, excluded
 range(2, 8, 2)
 2 . 4 . 6 . | 8        <- 8 is the stop, so it's lost
"""),
    fill("A loop that keeps repeating as long as a condition stays True starts with the keyword ____.", "while",
         "It's not `for`: there is no collection to walk through.",
         "`while condition:` checks the condition before every pass and stops once it is False. "
         "Use it when you don't know the number of passes in advance, such as 'keep asking until the input is valid'.",
         topic="while", level=1),
    tf("Writing `break` or `continue` outside any loop is a SyntaxError.", True,
       "What would they break out of, or continue to?",
       "Both only make sense inside a for or while loop, and Python rejects them anywhere else before the code even runs. "
       "To leave a function early use return; to leave a script use sys.exit().",
       topic="break-continue", level=1),
    mcq("`n = 3` then `while n > 0: print(n)` prints 3 forever. Which change makes it print 3, 2, 1 and stop?",
        ["Add `n -= 1` inside the loop body", "Add `break` right after the print", "Change `while` to `for`", "Add `else:` after the loop"], 0,
        "What would have to change for `n > 0` to become False?",
        "The condition depends on n, but nothing in the body changes n, so it stays True forever. n -= 1 counts down until n > 0 is False. "
        "A break after print would stop it, but after printing only 3. Forgetting to update the loop variable is the classic infinite loop.",
        topic="while", level=1),
    mcq("You want to print `1. Ana` and `2. Bo` from `names = [\"Ana\", \"Bo\"]`. Which loop header fits?",
        ["for i, name in enumerate(names, start=1):", "for i, name in enumerate(names):",
         "for i, name in names:", "for name, i in enumerate(names, start=1):"], 0,
        "What does enumerate give first, the counter or the item? And where does it begin?",
        "enumerate yields (counter, item) pairs and start=1 makes the counter begin at 1. Without start the list would read 0. Ana. "
        "`for i, name in names` tries to unpack each string, and swapping the names puts the item in i.",
        topic="enumerate-zip", level=1),
    tf("In a nested loop with no `break`, the inner loop runs from start to finish on every pass of the outer loop.", True,
       "Picture reading a table row by row.",
       "For each outer value, the inner loop starts again from the beginning and runs to the end. That's why 3 outer passes times 4 inner passes "
       "gives 12 runs of the inner body, and why nested loops get slow quickly as the inputs grow.",
       topic="nested", level=1,
       diagram="""
 outer 1: inner a -> b -> c
 outer 2: inner a -> b -> c
 outer 3: inner a -> b -> c   (3 x 3 = 9 inner runs)
"""),
    mcq("In a training loop, what is a 'batch'?",
        ["A small group of samples processed in one step",
         "One complete pass over all the training samples",
         "The whole training set, loaded into memory",
         "One sample, picked at random from the data"], 0,
        "What does batch_size=32 count?",
        "A batch is a slice of the data, say 32 samples, that goes through the model together before the weights are updated once. "
        "An epoch is a full pass over every batch. Batching keeps memory bounded and lets the GPU work on many samples in parallel.",
        topic="ml-loops", level=1,
        analogy="Like a paginated API: you fetch page by page instead of the whole table at once."),
    fill("To loop over a dict's (key, value) pairs, write `for k, v in d.____():`", "items",
         "Looping over d alone gives only the keys.",
         "d.items() hands out (key, value) tuples, and `k, v` unpacks each one. d.keys() gives keys and d.values() gives values. "
         "It's the Python version of JS `Object.entries(obj)`.",
         topic="for-basics", level=1),
    tf("Training for 3 epochs on the full training set means each training example is used 3 times, once per epoch.", True,
       "What is one epoch?",
       "One epoch is one complete pass over the data, so 3 epochs means 3 passes and each example is seen 3 times (in a new shuffled order each time). "
       "Too few epochs and the model underfits; too many and it starts memorising the training set.",
       topic="ml-loops", level=1),
    mcq("You scan a list of numbers and want to stop as soon as you find the first negative one. Which keyword ends the loop?",
        ["break", "continue", "pass", "else"], 0,
        "You don't want the rest of the list at all.",
        "break leaves the loop at once, so no time is wasted on the remaining items. continue would only skip the current item and keep scanning, "
        "pass does nothing, and else is not a statement you can use inside the body.",
        topic="break-continue", level=1),

    # ---------------------------------------------------------------- level 2
    mcq("You want a NEW list with every number in `nums` doubled. Which is the clean Pythonic way?",
        ["[x * 2 for x in nums]", "for x in nums: x *= 2", "nums * 2", "map(nums, lambda x: x * 2)"], 0,
        "One of these repeats the list instead of doubling the numbers.",
        "A list comprehension builds the new list in one readable line. `x *= 2` only rebinds the loop variable and leaves nums untouched. "
        "nums * 2 repeats the list ([1, 2, 1, 2]), and map takes the function first and returns a lazy iterator, not a list.",
        topic="for-basics", level=2,
        analogy="The comprehension is JS `nums.map(x => x * 2)`."),
    mcq("Which call counts down 5, 4, 3, 2, 1?",
        ["range(5, 0, -1)", "range(5, 1, -1)", "reversed(range(5))", "range(5, 0)"], 0,
        "Counting down still stops BEFORE the stop value.",
        "With step -1 the stop must be one below the last number you want, so 0. range(5, 1, -1) stops at 2. reversed(range(5)) gives 4, 3, 2, 1, 0 "
        "because range(5) itself is 0 to 4. range(5, 0) uses step +1 and is empty.",
        topic="range", level=2,
        diagram="""
 range(5, 0, -1):  5 4 3 2 1 | 0  <- stop, excluded
 reversed(range(5)): 4 3 2 1 0    <- range(5) never had 5
"""),
    mcq("When is a `while` loop a better fit than a `for` loop?",
        ["When you can't tell in advance how many passes you need",
         "When you have a list and want to handle each item in it",
         "When you need the loop to run faster than a for loop",
         "When you need the index of each item as well as the item"], 0,
        "Which one would you use to retry a call until it succeeds?",
        "Use for when there is a collection or a fixed count to go through, and while when the stopping point depends on something that happens during the loop, such as retrying until a call succeeds or draining a queue. A while loop over a list with a manual index is slower and easier to get wrong, and enumerate is the tool for indexes.",
        topic="while", level=2,
        analogy="A retry loop around a flaky HTTP call: you don't know if it takes 1 attempt or 4."),
    tf("Inside a loop, `pass` and `continue` do the same thing.", False,
       "Does anything after the statement still run?",
       "pass does nothing and the rest of the body still runs. continue jumps straight to the next pass and skips the rest of the body. "
       "They only look the same when they are the last line of the body.",
       code='for x in [1, 2]:\n    if x == 1:\n        pass\n    print("pass ->", x)\nfor x in [1, 2]:\n    if x == 1:\n        continue\n    print("continue ->", x)',
       topic="break-continue", level=2),
    mcq("When does the `else` block attached to a `for` loop run?",
        ["Whenever the loop ends without a break",
         "Only when the loop body ran zero times",
         "Only when a break has ended the loop",
         "Whenever one pass of the loop has ended"], 0,
        "Picture a search loop: when would you print 'not found'?",
        "The loop's else runs after the loop has used up its iterable normally, including when it was empty. A break skips it. "
        "Reading it as 'if empty' is the common mistake. Many people mentally rename it `nobreak:`.",
        topic="loop-else", level=2,
        analogy="A search party's report: else is the 'searched everywhere, found nothing' line, written only if nobody shouted 'found it'."),
    fill("`enumerate(items, ____=1)` makes the counter start at 1 instead of 0.", "start",
         "It's a keyword argument whose name says where counting begins.",
         "enumerate(items, start=1) is handy for human-friendly numbering such as 'Epoch 1/10'. It only shifts the counter: "
         "every item is still produced, starting from the first.",
         topic="enumerate-zip", level=2),
    fill("How many times does print run in `for i in range(4):` with an inner `for j in range(5): print(i, j)`? Type a number.", "20",
         "The inner loop runs fully for each outer value.",
         "4 outer passes x 5 inner passes = 20. Nested loop work multiplies, which is why two nested loops over n items cost n x n.",
         topic="nested", level=2),
    mcq("You need to drop every empty string from `words`. Which approach is safe and correct?",
        ["Build a new list that keeps only the non-empty words",
         "Loop over words and call words.remove(w) on empty ones",
         "Loop over the indexes and del words[i] if it's empty",
         "Loop over words and run `del w` when w is empty"], 0,
        "What happens to the later indexes when an item is removed mid-loop?",
        "words = [w for w in words if w] keeps the non-empty strings and builds a new list. Removing inside the loop skips the item after each removal, deleting by index skips items too and can run past the end of the shrunk list (IndexError), and `del w` only deletes the name w.",
        topic="mutating", level=2),
    tf("Wrapping a `map` object in `list()` once gives you something you can loop over again and again.", True,
       "Which one is single-use: the map or the list?",
       "map is a one-pass iterator, but list(m) copies its items into a real list that can be looped any number of times. "
       "After that, m itself is empty. If you need the data twice (say, for two metrics), materialise it once and keep the list.",
       code='m = map(str, [1, 2])\nsaved = list(m)\nprint(saved, saved, list(m))',
       topic="iterators", level=2),
    mcq("What is the difference between `[x * x for x in data]` and `(x * x for x in data)`?",
        ["The first builds the whole list now; the second makes values lazily",
         "The first makes values lazily; the second builds the whole list now",
         "The first builds a whole list; the second builds a whole tuple",
         "The first keeps the order of data; the second may change the order"], 0,
        "Python has no tuple comprehension.",
        "Square brackets give a list comprehension: every value is computed and stored now. Parentheses give a generator expression: nothing runs until you "
        "iterate, values are produced one at a time and it can be used only once. For a tuple, write tuple(x * x for x in data).",
        topic="generators", level=2,
        analogy="Downloading a whole video file vs streaming it."),
    tf("`itertools.count()` stops by itself after a default limit.", False,
       "Read the name: count to what?",
       "count() counts 0, 1, 2, ... forever. Looping over it needs a break, or a cap such as islice(count(), 10) or zip with a finite iterable. "
       "It's useful for step counters in loops that end on a condition, like 'train until the loss is good enough'.",
       topic="itertools", level=2),
    fill("In PyTorch, `DataLoader(ds, batch_size=64, drop_last=____)` throws away the smaller final batch.", "True",
         "The default keeps the partial batch.",
         "drop_last=True skips the last batch when the dataset size isn't a multiple of the batch size. People use it when every batch must be the same size, "
         "for example with batch norm on a tiny last batch. The default (False) keeps it, so every sample is used each epoch.",
         topic="ml-loops", level=2,
         diagram="""
 1000 samples, batch_size=64
 |64|64| ... |64|40|
 drop_last=False -> 16 batches (40 kept)
 drop_last=True  -> 15 batches (40 dropped)
"""),

    # ---------------------------------------------------------------- level 3
    tf("`range(5) == [0, 1, 2, 3, 4]` is True.", False,
       "Are a range and a list the same type?",
       "Equality between a range and a list is always False, even when they hold the same numbers. Ranges compare equal only to other ranges with the same values. "
       "Compare list(range(5)) == [0, 1, 2, 3, 4] instead. It's similar to how [1] == (1,) is False.",
       topic="range", level=3),
    mcq("A gradient-descent loop should stop once the loss stops changing. Which loop condition is the robust one?",
        ["while abs(prev - loss) > tol and step < max_steps:",
         "while loss != prev and not math.isnan(loss):",
         "while abs(prev - loss) > 0 and loss > 0:",
         "while loss > tol or step < max_steps:"], 0,
        "Run each one in your head on a loss that bounces between 0.301 and 0.302.",
        "Comparing the change against a small tolerance (say tol = 1e-6) handles float noise, and the max_steps cap guarantees the loop ends even if the loss oscillates. `loss != prev` and `abs(prev - loss) > 0` may never become False, and with `or` the loop runs on past max_steps while the loss is above tol. Production training loops always keep a step budget.",
        topic="while", level=3,
        diagram="""
 loss: 0.90 0.50 0.31 0.3001 0.30009
 |change|:  0.4  0.19 0.0099 0.00001 ... < tol -> stop
 step cap: stop anyway at max_steps
"""),
    tf("If `break` leaves a loop from inside a `with` block, the context manager still runs its cleanup.", True,
       "What happens to a context manager when control leaves its block early?",
       "Leaving a with block by any route (normal end, break, continue, return or an exception) calls the manager's __exit__, "
       "so files are closed and locks released. The snippet prints closed before after.",
       code='from contextlib import contextmanager\n\n@contextmanager\ndef resource():\n    try:\n        yield\n    finally:\n        print("closed")\n\nfor i in range(3):\n    with resource():\n        break\nprint("after")',
       topic="break-continue", level=3),
    mcq("In a search loop, what pattern does for-else replace?",
        ["A `found` flag that is checked after the loop",
         "A try/except that is wrapped around the loop",
         "An if/else that is placed inside the loop body",
         "A second loop that runs when the list is empty"], 0,
        "What would you write in Java or JS to know whether the loop found something?",
        "Without for-else you set a flag inside the loop and test it afterwards. With for-else the break itself is the signal: "
        "the else runs only when no break happened, meaning nothing was found. It is not an if/else on the body, and it also runs for an empty list.",
        topic="loop-else", level=3,
        diagram="""
 found = False                for x in xs:
 for x in xs:                     if match(x):
     if match(x):                     break
         found = True; break  else:
 if not found: not_found()        not_found()
"""),
    mcq("Features `X` and labels `y` come from two files, and one file may have lost a row. Which loop turns that into an immediate error instead of silent misalignment?",
        ["for x, label in zip(X, y, strict=True):",
         "for x, label in zip(X, y):",
         "for x, label in itertools.zip_longest(X, y):",
         "for i in range(len(y)): x, label = X[i], y[i]"], 0,
        "Plain zip stops at the shortest input without a word.",
        "strict=True raises ValueError when one input runs out before the other. Plain zip silently drops the extra rows, zip_longest pads with None "
        "and fails somewhere far away, and indexing by len(y) quietly ignores extra rows in X. Silent truncation means training on fewer, possibly shifted, pairs.",
        topic="enumerate-zip", level=3),
    fill("A for loop knows an iterator is finished when next() raises the ____ exception.", "StopIteration",
         "It is an exception, and the for loop catches it for you without saying so.",
         "Under the hood the for loop calls next() each pass and quietly catches StopIteration to end. You only see it when you call next() yourself "
         "with no default. JS iterators signal the end with { done: true } instead of an exception.",
         topic="iterators", level=3),
    mcq("You stream a 50 GB CSV with `def rows(path):` that opens the file and does `for line in f: yield parse(line)`. Roughly how much memory do the rows take while you loop?",
        ["About one line, as each row is read when needed",
         "About 50 GB, as yield keeps each row it returns",
         "About 25 GB, as rows are packed in binary form",
         "Very little at first, then 50 GB by the last row"], 0,
        "A generator pauses after each yield; what does it keep?",
        "The file object reads in buffered chunks and the generator holds only the current line and its local state, so memory stays flat as the file grows. "
        "Nothing is stored unless the caller collects it, for example with list(rows(path)), which brings back the 50 GB problem. Open the file with a with block inside the generator so it closes.",
        topic="generators", level=3,
        analogy="Like reading a database cursor row by row instead of SELECT * into an array."),
    mcq("You want to try every combination of `lrs = [0.1, 0.01]` and `batch_sizes = [32, 64, 128]`. Which itertools call gives all 6 pairs?",
        ["itertools.product(lrs, batch_sizes)", "zip(lrs, batch_sizes)",
         "itertools.combinations(lrs + batch_sizes, 2)", "itertools.chain(lrs, batch_sizes)"], 0,
        "A grid search needs every lr with every batch size.",
        "product is the nested loop `for lr in lrs: for bs in batch_sizes:` in one call, giving 2 x 3 = 6 pairs. zip pairs by position and stops after 2. "
        "combinations mixes learning rates with batch sizes and even pairs two lrs together, and chain just glues the lists end to end.",
        topic="itertools", level=3),
    mcq("Why does this print `[2, 2, 2]` instead of `[0, 1, 2]`?",
        ["Each lambda looks up i when called, and i is 2 by then",
         "Each lambda copies i when made, but append keeps the last",
         "Each lambda runs range(3) again and takes its last value",
         "Each lambda gets 2 by default, as it can't see the loop's i"], 0,
        "Does the lambda store a value or the name i?",
        "Closures capture the variable, not its value at the time. All three lambdas share the one i, which the loop leaves at 2. "
        "Fix it with a default argument, `lambda i=i: i`, which copies the current value. This is the same bug as JS closures in a `var` loop; JS fixed it with `let`.",
        code='fns = []\nfor i in range(3):\n    fns.append(lambda: i)\nprint([f() for f in fns])',
        topic="scope-perf", level=3,
        diagram="""
 fns[0] --\\
 fns[1] ----> name i  --> 2 (after the loop)
 fns[2] --/
"""),

    # ---------------------------------------------------------------- level 4
    tf("In a generator, `return 5` makes `list(gen())` end with the value 5.", False,
       "Where does a generator's return value go?",
       "A generator's return value is attached to the StopIteration that ends it (as e.value). for loops and list() swallow that exception, so the 5 is lost "
       "and the snippet prints [1] and then 5. Only `yield from` or catching StopIteration yourself gets the value.",
       code='def g():\n    yield 1\n    return 5\n\nprint(list(g()))\nit = g()\nnext(it)\ntry:\n    next(it)\nexcept StopIteration as e:\n    print(e.value)',
       topic="generators", level=4),
    mcq("What does the two-argument form `iter(func, sentinel)` do in this loop?",
        ["Calls func() on each pass until it returns the sentinel",
         "Calls func() on each pass and skips any sentinel it gets",
         "Calls func() once and loops over the bytes it returned",
         "Calls func() forever, giving the sentinel at end of file"], 0,
        "What does f.read(3) return at the end of the file?",
        "iter(callable, sentinel) builds an iterator that calls the function each pass and stops when it returns the sentinel, which here is the empty bytes "
        "read() gives at end of file. It turns 'read fixed-size chunks until EOF' into a plain for loop, the way you'd read a large model file in blocks for hashing.",
        code='import io\nf = io.BytesIO(b"abcdefg")\nfor chunk in iter(lambda: f.read(3), b""):\n    print(chunk)',
        topic="iterators", level=4,
        diagram="""
 f.read(3) -> b'abc'  yield
 f.read(3) -> b'def'  yield
 f.read(3) -> b'g'    yield
 f.read(3) -> b''     == sentinel -> stop
"""),
    tf("After running `[x for x in range(3)]` at the top of a script, the name `x` is bound to 2, just as after a for loop.", False,
       "Do comprehensions share the loop variable with the surrounding code?",
       "In Python 3 a comprehension's variable stays inside the comprehension, so x is undefined afterwards (NameError if nothing else set it). "
       "Python 3.12 inlined comprehensions for speed (PEP 709) but kept this isolation. A plain for loop does leak its variable, and Python 2 comprehensions did too.",
       topic="scope-perf", level=4),
    mcq("An early-stopping loop does `if val_loss < best: best_state = model.state_dict()` and loads best_state after the loop breaks. Why do the restored weights end up being the LAST epoch's?",
        ["state_dict() holds the live tensors; keep a deepcopy of it instead",
         "load_state_dict() reads the newest file; pass it the best epoch",
         "break discards variables set in the loop; save after the loop",
         "state_dict() is filled when training ends; call it after the loop"], 0,
        "Print one weight from best_state right after saving it, and again an epoch later.",
        "The dict holds tensors that share storage with the model's parameters, so every optimizer.step() changes 'best_state' too. "
        "Deep-copy it (or save it to disk) at each new best. It's the same trap as keeping a reference to a mutable object in JS and expecting it to stay frozen.",
        topic="ml-loops", level=4,
        analogy="Bookmarking a live document instead of downloading a copy: the bookmark always shows the latest edit."),
    tf("Calling `model.eval()` before a PyTorch validation loop is enough to stop autograd from building computation graphs.", False,
       "eval() changes how some layers behave. Does it touch gradient tracking?",
       "model.eval() only switches layers like dropout and batch norm into inference mode. Graphs are still recorded unless you wrap the loop in torch.no_grad() "
       "or torch.inference_mode(), so validation silently uses more memory and time. Use both: eval() for layer behaviour, no_grad() for gradients.",
       topic="ml-loops", level=4),
    fill("The special method a for loop calls on an iterator to get each next item is ____.", "__next__",
         "An iterator has two special methods. One is `__iter__`; what is its partner?",
         "for calls iter(obj), which uses obj.__iter__(), once, then __next__() on the returned iterator every pass until it raises StopIteration. "
         "A class needs both methods to be an iterator; an iterable only needs __iter__ (or the legacy __getitem__).",
         topic="iterators", level=4),
    mcq("`while (line := next(it, None)):` can stop early at an empty string. Is `while (chunk := f.read(4096)):` on a binary file safe with plain truthiness?",
        ["Yes: read() returns b'' only at the end of the file",
         "Yes: := compares each value it stores with None",
         "No: read() may return b'' in the middle of a file",
         "No: := isn't allowed in the condition of a while"], 0,
        "When can read(n) return an empty result on a regular file?",
        "For a regular file, read(n) returns empty bytes only at EOF, so 'falsy means done' is exactly right. The next(it, None) case is different because a real "
        "item can be falsy ('' or 0), so you must compare with `is not None`. Pick the test from what the producer can legitimately return.",
        topic="while", level=4),
]
