from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-conditions"

TOPICS = [
    ("comparisons", "Comparison operators and chaining"),
    ("truthiness", "Truthy and falsy values"),
    ("logic-ops", "and / or / not, short-circuit"),
    ("identity", "is vs ==, None checks"),
    ("ternary", "Conditional expressions"),
    ("match-case", "Structural pattern matching"),
    ("precedence", "Operator precedence"),
    ("any-all", "any() and all()"),
    ("if-structure", "if / elif / else and guard clauses"),
    ("type-checks", "isinstance and type checks"),
    ("ml-patterns", "Conditions in ML code: thresholds, masks, early stopping"),
]

LESSONS = {
    "comparisons": lesson(
        "A comparison asks a yes/no question about two values. Every `if`, filter and threshold "
        "check is built from one, so you need to know exactly what each operator answers.",
        ["`==`, `!=`, `<`, `>`, `<=` and `>=` each give a bool, which is `True` or `False`. A single `=` is different: "
         "it stores a value in a name.",
         "Comparisons can be chained like maths: `1 < x < 5` means `1 < x and x < 5`, with `x` evaluated only once.",
         "Strings compare character by character using character codes, so capitals `A-Z` come before small `a-z`, "
         "and `\"25\" < \"3\"` is True because `\"2\"` comes before `\"3\"`.",
         "`==` never converts types: `5 == \"5\"` is False, while `5 == 5.0` is True because both are numbers of the "
         "same value. Ordering a number against a string, as in `5 < \"6\"`, raises TypeError.",
         "Floats are stored in binary and carry tiny errors, so `0.1 + 0.2 == 0.3` is False. Compare floats with "
         "`math.isclose(a, b)`."],
        example="""
import math
x = 3
print(x >= 3, x != 3)            # True False
print(0 < x < 5, 0 < x < 2)      # True False
print("upi" == "UPI")            # False
print("Delhi" < "agra")          # True
print("25" < "3", 25 < 3)        # True False
print(5 == "5", 5 == 5.0)        # False True
print(0.1 + 0.2 == 0.3)          # False
print(math.isclose(0.1 + 0.2, 0.3))  # True
""",
        trap="Comparing numbers that are still strings. `\"10\" < \"9\"` is True because `\"1\"` comes before `\"9\"`, "
             "so files named epoch_9 and epoch_10 sort in the wrong order. Convert with `int()` before comparing."),
    "truthiness": lesson(
        "`if` accepts any value, not only True or False. Knowing which values count as false lets you write "
        "`if items:` with confidence and spot the cases where it goes wrong.",
        ["A value is truthy if `if` treats it as True and falsy if `if` treats it as False; `bool(x)` shows which one "
         "it is.",
         "The falsy values are `False`, `None`, zero (`0`, `0.0`) and anything empty: `\"\"`, `[]`, `{}`, `()`, `set()`.",
         "Almost everything else is truthy, including `\"0\"`, `\"False\"`, `\" \"` and `[0]`: a non-empty string or list "
         "is truthy whatever is inside it.",
         "`if items:` is the usual way to ask 'does this list have anything in it?', and `if not name:` asks 'is this "
         "missing or empty?'.",
         "`bool` is a subclass of `int`, so `True` acts as 1 and `False` as 0 in arithmetic, which is why adding up "
         "comparisons counts how many are True."],
        example="""
for v in [0, "", [], None, "0", [0], -1]:
    print(repr(v), bool(v))
# 0 False
# '' False
# [] False
# None False
# '0' True
# [0] True
# -1 True
print(True + True + False)   # 2
""",
        trap="Using `if x:` when 0 or an empty string is a real value. A match at index 0 or a discount of 0 is "
             "treated as missing. When only None means 'no value', write `if x is not None:`."),
    "logic-ops": lesson(
        "`and`, `or` and `not` combine conditions. They also decide which parts of a line run at all, which is how "
        "one-line defaults and safe None checks work.",
        ["`a and b` is truthy only when both sides are truthy, `a or b` is truthy when at least one side is, and "
         "`not a` flips the truth value and always gives a real bool.",
         "`and` and `or` hand back one of their operands, not always a bool: `or` returns the first truthy operand "
         "(or the last one), and `and` returns the first falsy operand (or the last one).",
         "Both short-circuit, which means they stop as soon as the answer is known: when the left side decides the "
         "result, the right side is never evaluated.",
         "Short-circuiting makes guards safe: in `user is not None and user.is_active` the attribute is read only "
         "when `user` exists, so the protective check goes on the left.",
         "`name = text or \"anonymous\"` is a common default: any falsy `text` falls back to the value on the right."],
        example="""
print(True and False, True or False)  # False True
print(not 0, not "hi")                # True False
print("" or "guest")                  # guest
print("asha" or "guest")              # asha
print(2 and 9, None and 9)            # 9 None
user = None
print(user is not None and user.name) # False
""",
        trap="`x or default` also replaces real falsy values: with `batch_size = 0`, `batch_size or 32` gives 32. "
             "If only None should fall back, write `32 if batch_size is None else batch_size`."),
    "identity": lesson(
        "`==` and `is` look alike but ask different questions. Mixing them up gives bugs that show only for some "
        "values, and it is the reason None has its own way of being checked.",
        ["`a == b` asks 'do these have the same value?', while `a is b` asks 'are these two names for the very same "
         "object?'.",
         "Two lists built separately with the same items are equal but not identical: `==` gives True and `is` gives "
         "False.",
         "After `b = a` both names refer to one object, so `a is b` is True and a change made through one name shows "
         "through the other.",
         "There is only one `None` object, so the correct checks are `x is None` and `x is not None`; `is not` is a "
         "single two-word operator.",
         "Use `is` only for `None`, `True`/`False` and your own sentinel objects. For numbers, strings and lists use "
         "`==`, because two equal values may or may not be the same object."],
        example="""
a = [1, 2]
b = [1, 2]
c = a
print(a == b, a is b)      # True False
print(a is c)              # True
c.append(3)
print(a)                   # [1, 2, 3]
result = None
print(result is None)      # True
print(result is not None)  # False
""",
        trap="Writing `x is 1000` or `s is \"abc\"`. Whether two equal numbers or strings are one object depends on "
             "interpreter caching, so the result is unreliable, and Python shows a SyntaxWarning. Use `==` for values."),
    "ternary": lesson(
        "A conditional expression picks one of two values in a single line. It fits where a full `if` block cannot "
        "go: an assignment, an f-string, a list comprehension, a lambda.",
        ["The form is `a if condition else b`: it gives `a` when the condition is truthy and `b` otherwise. The "
         "condition sits in the middle and the `else` part is required.",
         "It is an expression, meaning it produces a value, so it can be used anywhere a value can: "
         "`device = \"cuda\" if has_gpu else \"cpu\"`.",
         "In a comprehension, a conditional expression before `for` decides what each item becomes; an `if` after the "
         "`for` filters items out and takes no `else`.",
         "Only the chosen branch is evaluated, so `10 / x if x else 0` never divides by zero.",
         "Use it to choose between two values. When the branches do work, or there are three or more outcomes, a "
         "normal `if`/`elif` block is easier to read."],
        example="""
marks = 64
result = "pass" if marks >= 50 else "fail"
print(result)                         # pass
n = 3
print(f"{n} file{'s' if n != 1 else ''}")  # 3 files
nums = [5, 8, 11]
print([x if x > 6 else 0 for x in nums])  # [0, 8, 11]
print([x for x in nums if x > 6])         # [8, 11]
""",
        trap="The conditional expression binds more loosely than `+`: in `\"big\" if x > 5 else \"small\" + \"!\"` the "
             "`!` is added only to the else value. Put the whole expression in brackets before adding to it."),
    "match-case": lesson(
        "`match` compares one value against a list of patterns and runs the first that fits. It reads better than a "
        "long `if`/`elif` chain when you route commands, status codes or parsed JSON.",
        ["`match value:` is followed by `case` patterns. Python (3.10 and later) tries them top to bottom and runs "
         "only the first one that matches, with no fall-through and no `break`.",
         "A literal such as `case 404:` or `case \"stop\":` matches by equality, and `|` joins alternatives: "
         "`case \"sat\" | \"sun\":`.",
         "`case _:` is the wildcard: it matches anything, so it goes last as the default. Without it, a value that "
         "matches no case is skipped silently, with no error.",
         "Patterns can check shape and pull values out: `case [\"go\", place]:` matches a two-item sequence and binds "
         "`place`, and `case {\"type\": \"click\"}:` matches a dict with that entry, extra keys allowed.",
         "A guard is an extra test after the pattern: `case [x, y] if x == y:` matches only when the condition is "
         "also truthy."],
        example="""
def handle(cmd):
    match cmd:
        case "start" | "resume":
            return "running"
        case ["load", name]:
            return f"loading {name}"
        case _:
            return "unknown"

print(handle("resume"))          # running
print(handle(["load", "iris"]))  # loading iris
print(handle("pause"))           # unknown
""",
        trap="A bare name in a `case` is not looked up as a constant. `case RED:` captures any value into a new "
             "variable `RED`, and is a SyntaxError unless it is the last case. Use a literal or a dotted name such "
             "as `Color.RED`."),
    "precedence": lesson(
        "When one line mixes `not`, `and`, `or` and comparisons, Python groups them in a fixed order. Knowing that "
        "order tells you what a condition really tests.",
        ["Precedence is the order in which operators are grouped. For conditions it runs from tightest to loosest: "
         "comparisons (`==`, `<`, `in`, `is`), then `not`, then `and`, then `or`.",
         "Comparisons bind tighter than `not`, so `not a == b` means `not (a == b)`; writing `a != b` says the same "
         "thing more clearly.",
         "`and` binds tighter than `or`, so `a or b and c` means `a or (b and c)`, much as `*` goes before `+`.",
         "Brackets override the order and cost nothing. Use them whenever `and` and `or` meet in one condition, so "
         "readers do not have to remember the rules.",
         "The bitwise `&` and `|` bind tighter than comparisons, so Pandas and NumPy masks need brackets around each "
         "part: `(df.a > 1) & (df.b < 2)`."],
        example="""
a, b = 4, 7
print(not a == b)                # True
print(not (a == b))              # True, same grouping
print(True or True and False)    # True
print((True or True) and False)  # False
x = 5
print(x == 1 or 2)               # 2
print(x in (1, 2))               # False
""",
        trap="`if x == 1 or 2:` is always true. Python reads it as `(x == 1) or 2`, and `2` on its own is truthy. "
             "Write `x == 1 or x == 2`, or better `x in (1, 2)`."),
    "any-all": lesson(
        "`any()` and `all()` answer 'does at least one item pass?' and 'does every item pass?' in a single line, "
        "replacing a loop with a flag variable.",
        ["`any(items)` is True if at least one item is truthy, and `all(items)` is True only if every item is truthy. "
         "Both always return a bool, never the item itself.",
         "The usual form passes a generator expression, which is a loop written inside the brackets: "
         "`all(k in cfg for k in required)` tests the condition for each item.",
         "Both short-circuit: `any` stops at the first truthy item and `all` at the first falsy one, so with a "
         "generator the remaining items are never computed.",
         "With nothing to check, `all` gives True (nothing failed) and `any` gives False (nothing passed).",
         "`True` counts as 1, so `sum(m >= 50 for m in marks)` counts how many items pass, where `any` and `all` only "
         "say yes or no."],
        example="""
marks = [72, 45, 88]
print(any(m < 50 for m in marks))    # True
print(all(m < 50 for m in marks))    # False
print(all(m <= 100 for m in marks))  # True
print(sum(m >= 50 for m in marks))   # 2
empty = []
print(all(m >= 50 for m in empty))   # True
print(any(m >= 50 for m in empty))   # False
""",
        trap="`all()` on an empty list is True. A check like `all(row_ok(r) for r in rows)` passes silently when "
             "`rows` is empty, so test that there is data first when an empty batch should fail."),
    "if-structure": lesson(
        "`if`, `elif` and `else` let a program choose which lines to run. Getting the order of the branches and the "
        "indentation right is most of the skill.",
        ["An `if` line ends with a colon, and the indented lines under it (usually 4 spaces) form its block, which "
         "runs only when the condition is truthy.",
         "`elif` means 'else if' and `else` catches everything left over. Both are optional, and `else` must come "
         "last.",
         "In one `if`/`elif`/`else` chain Python checks top to bottom and runs only the first branch that is true, "
         "so the strictest condition goes first.",
         "Separate `if` statements are each checked on their own, so use them for independent rules and `elif` for "
         "cases that exclude each other.",
         "A guard clause handles a bad or edge case first and leaves early with `return` (or `continue` in a loop), "
         "which keeps the main logic free of nesting."],
        example="""
def grade(marks):
    if marks < 0:
        return "invalid"      # guard clause
    if marks >= 75:
        return "distinction"
    elif marks >= 40:
        return "pass"
    else:
        return "fail"

print(grade(82), grade(55), grade(20))
# distinction pass fail
""",
        trap="Wrong branch order. In `if score >= 50: ... elif score >= 90: ...` the second branch can never run, "
             "because every score of 90 or more already passed the first test. Check `>= 90` first."),
    "type-checks": lesson(
        "Data from files, forms and JSON does not always arrive in the type you expect. A type check lets code "
        "confirm what it has before using it.",
        ["`isinstance(x, int)` asks 'is this value of that type?' and gives True or False. A digit in quotes, such as "
         "`\"7\"`, is a `str`, not an `int`.",
         "Pass a tuple to accept several types: `isinstance(x, (int, float))` is the usual 'is it a number?' check, "
         "needed because an `int` is not a kind of `float`.",
         "`isinstance` also accepts subclasses, while `type(x) == T` matches the exact class only, so `isinstance` "
         "is the normal choice.",
         "To turn text into a number, check and then convert: `s.isdigit()` is True for digit-only strings such as "
         "`\"42\"`, and False for `\"-3\"` and `\"3.5\"`.",
         "For signs and decimals, try the conversion and catch the failure: `int(s)` and `float(s)` raise ValueError "
         "for text such as `\"n/a\"`."],
        example="""
print(isinstance(7, int), isinstance("7", int))
# True False
print(isinstance(2.5, (int, float)))   # True
print(isinstance(7, float))            # False
print("42".isdigit(), "-3".isdigit())  # True False
def to_float(s):
    try:
        return float(s)
    except ValueError:
        return None
print(to_float("3.5"), to_float("n/a"))  # 3.5 None
""",
        trap="`bool` is a subclass of `int`, so `isinstance(True, int)` is True and a validator that checks for an "
             "int also accepts `True` as 1. Reject bools explicitly: "
             "`isinstance(v, int) and not isinstance(v, bool)`."),
    "ml-patterns": lesson(
        "Training and evaluation code is full of small conditions: is this the best loss so far, is the probability "
        "over the threshold, should training stop. A few patterns cover most of them.",
        ["Save-the-best check: keep the best value seen and update it when `val_loss < best`. Start `best` at "
         "`float(\"inf\")` so the first epoch always counts.",
         "The comparison direction says what 'better' means: lower for a loss, higher for accuracy, where you flip "
         "the test to `>` and start at `float(\"-inf\")`.",
         "A threshold turns a probability into a decision, and the operator decides the boundary: `p >= 0.5` accepts "
         "exactly 0.5, `p > 0.5` does not.",
         "A comparison on a NumPy array works element by element and gives an array of True/False values called a "
         "mask, for example `probs > 0.5`.",
         "`True` counts as 1, so summing comparisons counts matches: accuracy is the number of `pred == label` hits "
         "divided by the number of labels."],
        example="""
import numpy as np
best = float("inf")
for loss in [0.9, 0.6, 0.7]:
    if loss < best:
        best = loss              # new best, save here
print(best)                      # 0.6
probs = np.array([0.2, 0.7, 0.5])
print((probs >= 0.5).tolist())   # [False, True, True]
preds, labels = [1, 0, 1, 1], [1, 1, 1, 0]
hits = sum(p == y for p, y in zip(preds, labels))
print(hits / len(labels))        # 0.5
""",
        trap="A mask cannot go straight into `if`. `if probs > 0.5:` on an array with more than one element raises "
             "ValueError (RuntimeError for a PyTorch tensor), because many True/False values have no single answer. "
             "Say which you mean with `.any()` or `.all()`."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- level 1
    out('print(5 >= 5, 3 != 3)',
        ["True False", "False False", "True True", "False True"], 0,
        ">= means 'greater than OR equal'.",
        "5 >= 5 is True because they're equal; 3 != 3 ('not equal') is False.",
        topic="comparisons", level=1),
    out('age = 20\nprint(age > 18)',
        ["True", "False", "20", "age > 18"], 0,
        "A comparison is a question with a yes/no answer.",
        "Comparisons evaluate to a bool: 20 > 18 is True.",
        topic="comparisons", level=1),
    out('name = "ravi"\nprint(name == "Ravi")',
        ["False", "True", "None", "TypeError"], 0,
        "Is 'r' the same character as 'R'?",
        "String comparison is case-sensitive, so 'ravi' and 'Ravi' are different. Compare name.lower() == 'ravi' to ignore case.",
        topic="comparisons", level=1),
    mcq("Which of these values counts as False in an `if`?",
        ["0.0",
         "'0'",
         "[0]",
         "-1"], 0,
        "Try each one inside bool() in your head.",
        "Zero of any number type is falsy, 0.0 as well as 0. '0' is a string with one character, [0] is a list with one item and -1 is a non-zero number, so all three are truthy.",
        topic="truthiness", level=1),
    out('name = ""\nif name:\n    print("hi", name)\nelse:\n    print("no name")',
        ["no name", "hi", "hi ", "TypeError"], 0,
        "What is the truth value of an empty string?",
        "An empty string is falsy, so the else branch runs. `if name:` is the Python way to say 'if name is not empty'.",
        topic="truthiness", level=1,
        diagram="""
 falsy:   False  None  0  0.0  ""  []  {}  ()  set()
 truthy:  everything else, e.g. "0"  " "  [0]  -1
"""),
    out('print(bool(None), bool(42))',
        ["False True", "True True", "None 42", "False False"], 0,
        "bool() asks 'is this truthy?'",
        "None is falsy; any non-zero number is truthy.",
        topic="truthiness", level=1),
    out('is_admin = False\nprint(not is_admin)',
        ["True", "False", "None", "not False"], 0,
        "not flips the value.",
        "not False is True. Python spells it `not`, where JS and Java use `!`.",
        topic="logic-ops", level=1,
        analogy="`and` is like `&&`, `or` is like `||`, `not` is like `!` in JS/Java, just written as words."),
    out('has_ticket = True\nhas_id = False\nprint(has_ticket and has_id, has_ticket or has_id)',
        ["False True", "True True", "False False", "True False"], 0,
        "and needs both; or needs at least one.",
        "True and False -> False; True or False -> True.",
        topic="logic-ops", level=1,
        diagram="""
  a      b     | a and b | a or b
  True   True  |  True   |  True
  True   False |  False  |  True
  False  True  |  False  |  True
  False  False |  False  |  False
"""),
    out('result = None\nif result is None:\n    print("nothing yet")',
        ["nothing yet", "None", "Nothing is printed", "SyntaxError"], 0,
        "`is None` asks 'is this the None object?'",
        "result is None is True, so the message prints. `x is None` is the standard None check (like `x === null` in JS).",
        topic="identity", level=1),
    mcq("What is the recommended way to check if a variable `x` is None?",
        ["if x is None:", "if x == None:", "if x = None:", "if None(x):"], 0,
        "How many None objects exist in a running program?",
        "`is None` checks identity with the one None object. `== None` usually works but can be fooled by custom classes; `x = None` is an assignment and a SyntaxError in an if.",
        topic="identity", level=1),
    out('temp = 30\nlabel = "hot" if temp > 25 else "mild"\nprint(label)',
        ["hot", "mild", "True", "hot mild"], 0,
        "Find the condition in the middle first, then pick a side.",
        "This is Python's one-line if/else (like JS temp > 25 ? 'hot' : 'mild'). 30 > 25, so 'hot'.",
        topic="ternary", level=1),
    fill("Fill in the keyword: `status = 'pass' if score >= 50 ____ 'fail'`", "else",
         "It introduces the value used when the condition is False.",
         "A conditional expression is `a if condition else b`; the else part is required.",
         topic="ternary", level=1),
    out('marks = 72\nif marks >= 90:\n    print("A")\nelif marks >= 70:\n    print("B")\nelif marks >= 50:\n    print("C")\nelse:\n    print("F")',
        ["B", "C", "B\nC", "A"], 0,
        "Python stops at the first branch that is True.",
        "72 >= 90 is False, 72 >= 70 is True -> prints 'B' and skips the rest, even though 72 >= 50 is also True.",
        topic="if-structure", level=1,
        diagram="""
 marks >= 90? --no--> marks >= 70? --yes--> "B"  (done)
                                   (later checks are skipped)
"""),
    mcq("How does Python know which lines belong inside an `if` block?",
        ["By the indentation of the lines",
         "By curly braces around the lines",
         "By the keyword `end` after them",
         "By a semicolon after each line"], 0,
        "Python has no braces for blocks.",
        "The block is the indented lines after the colon, by convention 4 spaces deep. Wrong indentation gives an IndentationError.",
        topic="if-structure", level=1),
    tf("Python writes a second condition as `else if`, the same way JavaScript and Java do.", False,
       "Recall what sits between `if` and `else` in a three-way branch.",
       "Python uses the single keyword `elif`; writing `else if x:` is a SyntaxError. You can have as many elif branches as you need, and else is optional.",
       topic="if-structure", level=1),
    out('x = 3\nif x > 1:\n    print("a")\nif x > 2:\n    print("b")',
        ["a\nb", "a", "b", "Nothing is printed"], 0,
        "These are two separate ifs, not if/elif.",
        "Separate if statements are each checked, so both print. With elif only the first True one would run.",
        topic="if-structure", level=1,
        diagram="""
 if / if:    check 1 -> run;  check 2 -> run   (both)
 if / elif:  check 1 -> run -> skip the rest   (one)
"""),

    # ---------------------------------------------------------------- level 2
    out('x = 3\nprint(1 < x < 5, 1 < x < 2)',
        ["True False", "True True", "False False", "TypeError"], 0,
        "Python reads it like maths.",
        "1 < x < 5 means (1 < x) and (x < 5). In JS, 1 < x < 5 compares a boolean to 5 and is a classic bug; Python does it right.",
        topic="comparisons", level=2,
        diagram="""
 1 < x < 5   ==   (1 < x) and (x < 5)
             ==    True   and  True   -> True
"""),
    out('print("apple" < "banana", "Zebra" < "apple")',
        ["True True", "True False", "False True", "TypeError"], 0,
        "Strings compare character by character using character codes.",
        "'a' < 'b' so apple < banana. All uppercase letters come before lowercase ones, so 'Zebra' < 'apple' too.",
        topic="comparisons", level=2),
    out('print(3 == "3", 3 == 3.0)',
        ["False True", "True True", "False False", "TypeError"], 0,
        "Python doesn't convert strings to numbers for you.",
        "There's no type coercion: the int 3 isn't equal to the string '3' (unlike JS ==). 3 == 3.0 is True because they're the same number.",
        topic="comparisons", level=2,
        analogy="Python's == is closer to JS ===: no type conversion. 3 == 3.0 is still True because both are numbers of the same value."),
    out('print(bool("False"), bool("0"), bool([0]), bool(0.0))',
        ["True True True False", "False False False False", "False False True False", "True False True False"], 0,
        "For each one ask: is it zero or empty, or is there something in it?",
        "'False' and '0' are non-empty strings (truthy); [0] is a list with one item (truthy); 0.0 is a zero number (falsy).",
        topic="truthiness", level=2),
    out('print(True + True, True * 10)',
        ["2 10", "True True", "TypeError", "True 10"], 0,
        "bool is a subclass of int.",
        "True behaves like 1 and False like 0 in arithmetic. Handy trick: sum(x > 0 for x in nums) counts the positives.",
        topic="truthiness", level=2,
        analogy='Like a light switch wired as 1 for on and 0 for off: you can add up how many lights are on.'),
    out('print(0 or "default", "set" or "default")',
        ["default set", "False set", "True True", "default default"], 0,
        "`or` hands back one of its operands.",
        "`or` returns the first truthy operand (or the last one). 0 is falsy so you get 'default'; 'set' is truthy so you get 'set'.",
        topic="logic-ops", level=2,
        diagram="""
 0 or "default":     0 falsy -> go on -> "default"
 "set" or "default": "set" truthy -> stop -> "set"
"""),
    out('print(5 and 7, 0 and 7)',
        ["7 0", "True False", "5 0", "7 7"], 0,
        "`and` stops at the first falsy value, otherwise gives the last.",
        "5 is truthy so `and` moves on and returns 7. 0 is falsy so `and` returns 0 straight away.",
        topic="logic-ops", level=2),
    out('a = [1, 2]\nb = [1, 2]\nprint(a == b, a is b)',
        ["True False", "True True", "False False", "False True"], 0,
        "Same contents, or same object?",
        "== compares values (equal contents). is compares identity; a and b are two separate list objects.",
        topic="identity", level=2,
        analogy="Like Java: a.equals(b) vs a == b on object references."),
    out('nums = [4, 7, 10]\nprint(["even" if n % 2 == 0 else "odd" for n in nums])',
        ["['even', 'odd', 'even']", "['odd', 'even', 'odd']", "[4, 10]", "SyntaxError"], 0,
        "The ternary decides what each item becomes.",
        "For each n the expression picks 'even' or 'odd'. (A trailing `if` after the for would filter instead.)",
        topic="ternary", level=2),
    out('n = 1\nprint(f"{n} item{"s" if n != 1 else ""}")',
        ["1 item", "1 items", "SyntaxError", "1 item{}"], 0,
        "When n is 1, which string is chosen?",
        "n != 1 is False, so the empty string is added: '1 item'. Python 3.12+ allows the same quote type inside an f-string.",
        topic="ternary", level=2),
    out('def describe(code):\n    match code:\n        case 200:\n            return "OK"\n        case 404:\n            return "Not Found"\n        case _:\n            return "Other"\n\nprint(describe(404), describe(500))',
        ["Not Found Other", "Not Found Not Found", "OK Other", "Other Other"], 0,
        "_ is the catch-all case.",
        "match compares the value against each case top to bottom. 404 matches the second; 500 matches nothing specific, so `case _` runs.",
        topic="match-case", level=2,
        analogy="Like a JS switch, but no fall-through and no break needed: only the first matching case runs."),
    out('def kind(day):\n    match day:\n        case "sat" | "sun":\n            return "weekend"\n        case _:\n            return "weekday"\n\nprint(kind("sun"), kind("mon"))',
        ["weekend weekday", "weekday weekday", "weekend weekend", "SyntaxError"], 0,
        "| inside a case means 'or'.",
        "case 'sat' | 'sun' matches either string. 'mon' falls to the wildcard.",
        topic="match-case", level=2),
    out('print(not 1 == 2)',
        ["True", "False", "TypeError", "1"], 0,
        "Which runs first: == or not?",
        "== binds tighter than not, so this is not (1 == 2) -> not False -> True.",
        topic="precedence", level=2),
    out('print(True or False and False)',
        ["True", "False", "None", "SyntaxError"], 0,
        "`and` is evaluated before `or`, like * before +.",
        "It's True or (False and False) -> True or False -> True.",
        topic="precedence", level=2,
        diagram="""
 True or (False and False)
          '----+-----'
             False
 True or False -> True
"""),
    out('losses = [0.9, 0.5, 0.2]\nprint(any(l < 0.3 for l in losses), all(l < 1 for l in losses))',
        ["True True", "False True", "True False", "False False"], 0,
        "any: at least one; all: every one.",
        "0.2 < 0.3, so any() is True. All losses are below 1, so all() is True.",
        topic="any-all", level=2),
    out('files = ["a.csv", "b.csv", "c.txt"]\nprint(all(f.endswith(".csv") for f in files))',
        ["False", "True", "['a.csv', 'b.csv']", "TypeError"], 0,
        "One file breaks the rule.",
        "c.txt doesn't end with .csv, so all() is False.",
        topic="any-all", level=2),
    out('score = 95\nif score >= 50:\n    grade = "pass"\nelif score >= 90:\n    grade = "distinction"\nprint(grade)',
        ["pass", "distinction", "pass\ndistinction", "NameError"], 0,
        "The order of the branches matters.",
        "95 >= 50 is checked first and is True, so the 'distinction' branch can never run. Put the strictest condition first.",
        topic="if-structure", level=2,
        diagram="""
 95 >= 50 ? yes -> "pass"  (stop)
 95 >= 90 ?  never reached
 fix: test >= 90 first, then >= 50
"""),

    # ---------------------------------------------------------------- level 3
    out('print(0.1 + 0.2 == 0.3)\nimport math\nprint(math.isclose(0.1 + 0.2, 0.3))',
        ["False\nTrue", "True\nTrue", "False\nFalse", "True\nFalse"], 0,
        "Floats are stored in binary and can't represent 0.1 exactly.",
        "0.1 + 0.2 is 0.30000000000000004, so == fails. Compare floats with math.isclose (or a tolerance), e.g. when checking a loss value.",
        topic="comparisons", level=3,
        analogy="Like 1/3 written as 0.333 in decimal: binary can't write 0.1 exactly either, so tiny errors creep in.",
        diagram="""
 0.1 + 0.2  ->  0.30000000000000004
 0.3        ->  0.29999999999999998...
 ==  -> False      isclose -> True (tiny gap)
"""),
    out('print(3 < "4")',
        ["TypeError", "True", "False", "ValueError"], 0,
        "Can Python say which is smaller, a number or a piece of text?",
        "Ordering comparisons between unrelated types raise TypeError. (== between them is allowed and just returns False.)",
        topic="comparisons", level=3),
    out('print([1, 2, 3] < [1, 3], (1, 2) < (1, 2, 0))',
        ["True True", "False True", "True False", "TypeError"], 0,
        "Sequences compare item by item, left to right, like words in a dictionary.",
        "[1, 2, 3] vs [1, 3]: first items tie, then 2 < 3, so True. (1, 2) is a prefix of (1, 2, 0), and the shorter one is smaller.",
        topic="comparisons", level=3,
        diagram="""
 [1, 2, 3]
 [1, 3]
  =  2<3  -> decided: True (rest ignored)
"""),
    out('batch_size = 0\nbs = batch_size or 32\nprint(bs)',
        ["32", "0", "True", "None"], 0,
        "Is 0 truthy?",
        "`or` treats 0 as falsy and falls back to 32, even though 0 was a real value. If only None should fall back, write `32 if batch_size is None else batch_size`.",
        topic="truthiness", level=3,
        analogy="A form that treats 'number of children: 0' as 'field left blank' and fills in a default.",
        diagram="""
 batch_size = 0  -> falsy -> or picks 32   (wrong!)
 batch_size = None -> falsy -> or picks 32 (intended)
"""),
    out('import numpy as np\nmask = np.array([True, False])\nif mask:\n    print("yes")',
        ["ValueError", "yes", "Nothing is printed", "TypeError"], 0,
        "Is a two-element array True or False as a whole?",
        "NumPy refuses to guess: 'The truth value of an array with more than one element is ambiguous'. Use mask.any() or mask.all().",
        topic="truthiness", level=3,
        analogy="Asking 'is this class tall?': every student, any student, or the average? NumPy makes you say which.",
        diagram="""
 mask = [True, False]
 any()?  True     all()?  False
 if mask: ?  -> ambiguous -> ValueError
"""),
    out('def check():\n    print("called")\n    return True\n\nresult = False and check()\nprint(result)',
        ["False", "called\nFalse", "called\nTrue", "None"], 0,
        "Does Python need to look at both sides of this `and` to know the result?",
        "and short-circuits: False and anything is False, so check() is never called.",
        topic="logic-ops", level=3,
        analogy='A security gate that stops at the first failed check and never runs the rest.'),
    out('user = None\nname = user and user["name"]\nprint(name)',
        ["None", "TypeError", "False", "KeyError"], 0,
        "`and` returns the first falsy operand.",
        "user is None (falsy), so `and` returns None without evaluating user['name']. That's why `x and x.attr` works as a guard.",
        topic="logic-ops", level=3,
        analogy='The same idea as JS user && user.name (or user?.name).'),
    out('print([] or {} or 0, 1 and "a" and [2])',
        ["0 [2]", "False True", "[] [2]", "0 a"], 0,
        "Do `or` and `and` hand back a bool, or one of their operands?",
        "All of [], {}, 0 are falsy, so `or` returns the last: 0. All of 1, 'a', [2] are truthy, so `and` returns the last: [2].",
        topic="logic-ops", level=3),
    mcq("Why should you NOT write `if x is 1000:` or `if s is 'abc':`?",
        ["`is` asks if they are the same object, not if they are equal",
         "`is` compares the types of the two sides, not their values",
         "`is` compares the values digit by digit, so it's too slow",
         "`is` works on lists and dicts, but raises TypeError on these"], 0,
        "What question does `is` ask about its two sides?",
        "Whether two equal ints or strings are the same object depends on caching and interning, which are implementation details, so the check may pass in one run and fail in another program. Use == for values. Python even emits a SyntaxWarning for `is` with a literal.",
        topic="identity", level=3),
    tf("`x is None` and `x == None` always give the same result.", False,
       "Who decides what == means for an object?",
       "== calls the object's __eq__, which a class can define to return anything. `is` can't be overridden, which is why PEP 8 says use `is None`.",
       topic="identity", level=3),
    out('x = 5\nprint("big" if x > 3 else "small" + "!")',
        ["big", "big!", "small!", "SyntaxError"], 0,
        "The conditional expression has the lowest precedence; where does the + attach?",
        "It parses as 'big' if x > 3 else ('small' + '!'). x > 3, so just 'big'. Wrap in brackets if you want ! on both.",
        topic="ternary", level=3,
        diagram="""
 "big" if x > 3 else ("small" + "!")
                     '------ else part only'
"""),
    out('print(1 + 1 if False else 0)',
        ["0", "1", "2", "SyntaxError"], 0,
        "Does the if/else apply to 1 + 1 or just to the second 1?",
        "Arithmetic binds tighter, so it's (1 + 1) if False else 0 -> 0.",
        topic="ternary", level=3),
    out('def where(p):\n    match p:\n        case (0, 0):\n            return "origin"\n        case (0, y):\n            return f"on y-axis at {y}"\n        case (x, y):\n            return f"at {x},{y}"\n\nprint(where((0, 7)))',
        ["on y-axis at 7", "origin", "at 0,7", "SyntaxError"], 0,
        "Literals must match; names capture whatever is there.",
        "(0, 0) fails since 7 != 0. (0, y) matches: 0 is a literal and y captures 7.",
        topic="match-case", level=3,
        diagram="""
 subject:  ( 0 , 7 )
 case:     ( 0 , y )
             |   |
          must  binds
          equal y = 7
"""),
    out('def route(event):\n    match event:\n        case {"type": "click", "x": x}:\n            return f"click at {x}"\n        case {"type": "key"}:\n            return "key"\n        case _:\n            return "unknown"\n\nprint(route({"type": "click", "x": 5, "y": 9}))',
        ["click at 5", "unknown", "key", "KeyError"], 0,
        "Does a mapping pattern need ALL keys to be listed?",
        "Mapping patterns only require the listed keys; extra keys like 'y' are ignored. Great for routing JSON events or tool calls.",
        topic="match-case", level=3,
        diagram="""
 subject: {"type": "click", "x": 5, "y": 9}
 pattern: {"type": "click", "x": x}
           match      bind x=5   "y" ignored
"""),
    out('def sign(n):\n    match n:\n        case 0:\n            return "zero"\n        case x if x > 0:\n            return "positive"\n        case _:\n            return "negative"\n\nprint(sign(-3), sign(8))',
        ["negative positive", "positive positive", "zero positive", "negative negative"], 0,
        "A guard is an extra `if` the case must pass.",
        "-3 isn't 0, then `x if x > 0` captures -3 but the guard fails, so it falls to _. 8 passes the guard.",
        topic="match-case", level=3),
    out('def cmd(parts):\n    match parts:\n        case ["go", direction]:\n            return f"going {direction}"\n        case ["quit"]:\n            return "bye"\n        case [first, *rest]:\n            return f"unknown {first} +{len(rest)}"\n\nprint(cmd(["go", "north"]), "|", cmd(["jump", "a", "b"]))',
        ["going north | unknown jump +2", "going north | unknown jump +3", "going north | bye", "SyntaxError"], 0,
        "Sequence patterns match by length and position; *rest takes the leftovers.",
        "['go', 'north'] matches the first case. ['jump', 'a', 'b'] has 3 items so it skips to [first, *rest] with rest = ['a', 'b'].",
        topic="match-case", level=3),
    out('x = 5\nif x == 1 or 2:\n    print("matched")\nelse:\n    print("no")',
        ["matched", "no", "SyntaxError", "TypeError"], 0,
        "How does Python group `x == 1 or 2`?",
        "It's (x == 1) or 2. x == 1 is False, so the result is 2, which is truthy. Write `x == 1 or x == 2`, or better `x in (1, 2)`.",
        topic="precedence", level=3,
        analogy="Asking 'is it red or blue?' and the computer hears 'is it red?' OR 'blue', and 'blue' on its own counts as yes.",
        diagram="""
 x == 1 or 2
   = (x == 1) or 2
   =  False   or 2  -> 2 (truthy) -> branch runs
"""),
    out('print(not True and False, not (True and False))',
        ["False True", "True True", "False False", "True False"], 0,
        "not binds tighter than and.",
        "(not True) and False -> False and False -> False. With brackets, not (False) -> True.",
        topic="precedence", level=3),
    out('print(all([]), any([]))',
        ["True False", "False False", "True True", "False True"], 0,
        "all asks 'is there any item that fails?'; any asks 'is there any item that passes?'",
        "With no items, nothing fails (all is True) and nothing passes (any is False). An empty batch silently passes an all() validation check.",
        topic="any-all", level=3,
        analogy="'Every student in an empty class passed' is technically true: nobody failed.",
        diagram="""
 all(items): stop at first falsy  -> none found -> True
 any(items): stop at first truthy -> none found -> False
"""),
    out('print(all([[], [1]]), any([0, "", None, [0]]))',
        ["False True", "True True", "False False", "True False"], 0,
        "Each item's own truthiness is what counts.",
        "[] is falsy, so all() is False. [0] is a non-empty list (truthy), so any() is True.",
        topic="any-all", level=3),
    out('def price(cart):\n    if not cart:\n        return 0\n    if len(cart) > 100:\n        return -1\n    return sum(cart)\n\nprint(price([]), price([10, 20]))',
        ["0 30", "None 30", "0 0", "-1 30"], 0,
        "The edge cases return early.",
        "This is the guard-clause style: handle empty and too-big carts first, then the main logic sits un-nested at the end.",
        topic="if-structure", level=3,
        diagram="""
 price(cart)
  |-- empty?    -> return 0
  |-- too big?  -> return -1
  '-- main path:   return sum(cart)
""",
        analogy="Like validating a request at the top of an API handler and returning 400 early, before the real work."),

    # ---------------------------------------------------------------- level 4
    out('print(False == False in [False])\nprint((False == False) in [False])',
        ["True\nFalse", "False\nFalse", "True\nTrue", "False\nTrue"], 0,
        "`in` is a comparison operator too, so it chains with ==.",
        "Chained: (False == False) and (False in [False]) -> True and True -> True. With brackets: True in [False] -> False.",
        topic="comparisons", level=4,
        diagram="""
 False == False in [False]
   = (False == False) and (False in [False])
   =      True        and      True       -> True
"""),
    out('def mid():\n    print("mid")\n    return 3\n\nprint(1 < mid() < 5)',
        ["mid\nTrue", "mid\nmid\nTrue", "True", "mid\nFalse"], 0,
        "How many times is the middle operand evaluated in a chain?",
        "a < b < c evaluates b only once, unlike the hand-written (1 < mid()) and (mid() < 5), which would call it twice.",
        topic="comparisons", level=4,
        diagram="""
 1 < mid() < 5
 tmp = mid()          (called once)
 (1 < tmp) and (tmp < 5)
"""),
    out('class Batch:\n    def __init__(self, items):\n        self.items = items\n    def __len__(self):\n        return len(self.items)\n\nprint(bool(Batch([])), bool(Batch([1])), bool(object()))',
        ["False True True", "True True True", "False True False", "TypeError"], 0,
        "With no __bool__, Python falls back to something else.",
        "Truth testing calls __bool__ if defined, else __len__ (0 means falsy). Objects with neither are always truthy.",
        topic="truthiness", level=4,
        diagram="""
 bool(obj):  has __bool__? -> use it
             else __len__? -> len != 0
             else          -> True
"""),
    out('class AlwaysEqual:\n    def __eq__(self, other):\n        return True\n\nobj = AlwaysEqual()\nprint(obj == None, obj is None)',
        ["True False", "False False", "True True", "TypeError"], 0,
        "One of these operators can be overridden by the class.",
        "obj == None calls obj.__eq__ and gets True. `is` checks identity and can't be faked, which is why `is None` is the safe check.",
        topic="identity", level=4,
        analogy="Someone who says 'yes' to every 'are you X?' question; `is` checks their ID card instead of asking."),
    out('x = float("nan")\nprint(x == x, x in [x], float("nan") in [x])',
        ["False True False", "False False False", "True True True", "False True True"], 0,
        "Containers check identity before equality.",
        "NaN is never equal to anything, even itself. But `in` (and list.count, dict lookup) tries `is` first, so the same object is found; a different NaN isn't.",
        topic="identity", level=4),
    out('def a():\n    print("a")\n    return 0\n\ndef b():\n    print("b")\n    return 1\n\nprint(a() if b() else b())',
        ["b\na\n0", "a\n0", "b\nb\n1", "a\nb\n0"], 0,
        "The condition is evaluated first, then only ONE branch.",
        "b() runs first as the condition (prints b, returns 1, truthy), then only a() runs. The else branch is never evaluated.",
        topic="ternary", level=4),
    out('n = 0\nprint("neg" if n < 0 else "zero" if n == 0 else "pos")',
        ["zero", "neg", "pos", "SyntaxError"], 0,
        "Nested conditional expressions group to the right.",
        "It's 'neg' if n < 0 else ('zero' if n == 0 else 'pos'). Readable for two levels; beyond that use if/elif.",
        topic="ternary", level=4),
    out('code = """\nmatch color:\n    case RED:\n        print("red")\n    case _:\n        print("other")\n"""\ncompile(code, "<demo>", "exec")',
        ["SyntaxError", "Nothing is printed", "NameError", "red"], 0,
        "A bare name in a case is not a constant lookup.",
        "`case RED:` is a capture pattern that matches anything and binds it to RED, so the next case is unreachable: SyntaxError 'name capture makes remaining patterns unreachable'. Use a dotted name like Color.RED.",
        topic="match-case", level=4,
        analogy='Like a route /:color in a web router: a bare name is a placeholder that captures anything, not a fixed value.'),
    out('def f(x):\n    match x:\n        case [a, b]:\n            return f"pair {a}{b}"\n        case str():\n            return "string"\n\nprint(f("hi"), f(("h", "i")))',
        ["string pair hi", "pair hi pair hi", "string string", "pair hi string"], 0,
        "Is a two-character string a sequence pattern match?",
        "Sequence patterns deliberately do NOT match str/bytes, so 'hi' goes to the class pattern str(). The tuple ('h', 'i') is a sequence of length 2.",
        topic="match-case", level=4),
    out('from dataclasses import dataclass\n\n@dataclass\nclass Point:\n    x: int\n    y: int\n\ndef where(p):\n    match p:\n        case Point(x=0, y=0):\n            return "origin"\n        case Point(x=0):\n            return "y-axis"\n        case Point(x=x, y=y) if x == y:\n            return "diagonal"\n        case _:\n            return "elsewhere"\n\nprint(where(Point(0, 4)), where(Point(3, 3)))',
        ["y-axis diagonal", "origin diagonal", "y-axis elsewhere", "TypeError"], 0,
        "Class patterns check type, then the named attributes you list.",
        "Point(0, 4) fails origin but matches Point(x=0). Point(3, 3) binds x and y, and the guard x == y passes.",
        topic="match-case", level=4),
    out('import pandas as pd\ndf = pd.DataFrame({"a": [1, 5, 9], "b": [2, 1, 0]})\ntry:\n    df[(df.a > 1) and (df.b < 2)]\nexcept ValueError:\n    print("ValueError")\nprint(len(df[(df.a > 1) & (df.b < 2)]))',
        ["ValueError\n2", "2", "ValueError\n1", "TypeError\n2"], 0,
        "`and` needs ONE truth value; a Series has many.",
        "`and` calls bool() on the Series, which is ambiguous -> ValueError. Element-wise masks need & (and brackets, because & binds tighter than >).",
        topic="precedence", level=4),
    out('print(not 1 in [2], not None is None)',
        ["True False", "False True", "True True", "SyntaxError"], 0,
        "`in` and `is` are comparisons, so they bind tighter than not.",
        "not (1 in [2]) -> not False -> True. not (None is None) -> not True -> False. PEP 8 prefers `not in` / `is not` for clarity.",
        topic="precedence", level=4),
    out('def gen():\n    for x in [1, 2, 3, 4]:\n        print("check", x)\n        yield x > 1\n\nprint(any(gen()))',
        ["check 1\ncheck 2\nTrue", "check 1\ncheck 2\ncheck 3\ncheck 4\nTrue", "True", "check 1\nTrue"], 0,
        "any() can stop as soon as it knows the answer.",
        "any() short-circuits on the first truthy item, so the generator is only advanced twice. Passing a list comprehension instead would compute all 4 first.",
        topic="any-all", level=4,
        analogy='Interviewing candidates one at a time and stopping at the first good one, instead of interviewing everyone first.',
        diagram="""
 item:    1      2      3   4
 value:  False  True
 any:    keep   STOP -> True  (3, 4 never made)
"""),
    out('print(any(["", 0, "x"]), any([0, 5]) == 5)',
        ["True False", "x True", "True True", "x False"], 0,
        "What type of value does any() return?",
        "any() and all() always return a bool (True/False), not the first truthy item. To get the item, use next((v for v in items if v), None).",
        topic="any-all", level=4),
    out('data = [3, 8, 1, 9]\nif (n := len(data)) > 3:\n    print(f"too long: {n}")',
        ["too long: 4", "too long: True", "SyntaxError", "Nothing is printed"], 0,
        "The walrus := assigns and returns the value in one step.",
        "(n := len(data)) stores 4 in n and evaluates to 4, so 4 > 3 is True and n is usable in the body. The brackets matter: without them n would get the bool.",
        topic="if-structure", level=4),
    out('if True:\n    pass\nelse:\n    print("never")\nprint("done")',
        ["done", "never\ndone", "IndentationError", "Nothing is printed"], 0,
        "pass is a statement that does nothing.",
        "A block can't be empty, so `pass` is the placeholder. The if-branch runs (doing nothing), else is skipped, then 'done'.",
        topic="if-structure", level=4),
    mcq("A reviewer flags `if flag == True:` and `if len(items) > 0:` in your PR. What's the idiomatic replacement and why?",
        ["`if flag:` and `if items:`, as truthiness covers both",
         "`if flag is True:` and `if items != []:`, as it's more explicit",
         "`if bool(flag):` and `if bool(items):`, as `if` needs a bool",
         "`if flag:` and `if any(items):`, as empty lists need any()"], 0,
        "PEP 8 has an opinion on comparing to True.",
        "PEP 8: don't compare booleans to True with == (it calls `is True` even worse), and use the fact that empty sequences are falsy, which works for lists, tuples, strings and dicts alike. any(items) asks something else: it is False for [0]. Exception: when None and 0/'' mean different things, check `is None` explicitly.",
        topic="truthiness", level=4),

    # ================================================================ second set
    # ---------------------------------------------------------------- level 1
    out('password = "abc123"\nprint(len(password) >= 8)',
        ["False", "True", "6", "abc123"], 0,
        "How many characters are there?",
        "len('abc123') is 6, and 6 >= 8 is False. A comparison can use any expression on either side, such as a function call.",
        topic="comparisons", level=1),
    mcq("Python reports a SyntaxError on the line `if x > 5`. What's missing?",
        ["A colon after the condition",
         "Brackets around the condition",
         "A brace after the condition",
         "The word `then` at the end"], 0,
        "How do the def and for lines you've written end?",
        "if, elif, else, for, while, def and class lines all end with a colon. Brackets around the condition are optional in Python.",
        topic="if-structure", level=1,
        analogy="The colon plays the role of the opening { in JS or Java; the indentation replaces the closing }."),
    tf("`if items:` runs its block only when the list `items` has at least one item.", True,
       "What is the truth value of an empty list?",
       "An empty list is falsy and a non-empty one is truthy, so `if items:` means 'if the list is not empty'. No len() needed.",
       topic="truthiness", level=1),
    out('val_loss = 0.42\nbest = 0.40\nif val_loss < best:\n    print("save model")\nelse:\n    print("no improvement")',
        ["no improvement", "save model", "save model\nno improvement", "Nothing is printed"], 0,
        "Lower loss is better. Is 0.42 lower than 0.40?",
        "0.42 < 0.40 is False, so the else branch runs. Training loops use exactly this check to decide whether to save a new best checkpoint.",
        topic="ml-patterns", level=1),
    out('print(isinstance(5, int), isinstance("5", int))',
        ["True False", "True True", "False False", "int str"], 0,
        "Quotes make a string, whatever is inside them.",
        "isinstance(value, type) asks 'is this value of that type?'. 5 is an int; '5' is a str that happens to contain a digit.",
        topic="type-checks", level=1),
    fill("The comparison operator that means 'not equal to' is ____.", "!=",
         "An exclamation mark is involved.",
         "!= gives True when the two sides differ: 3 != 4 is True. Python has no !== or <> (that one was removed in Python 3).",
         topic="comparisons", level=1),

    # ---------------------------------------------------------------- level 2
    out('print(isinstance(3.0, (int, float)), type(3.0) == int)',
        ["True False", "False False", "True True", "TypeError"], 0,
        "isinstance accepts a tuple of types.",
        "isinstance(x, (int, float)) is True if x is either type: a handy 'is it a number?' check. 3.0 is a float, so type(3.0) == int is False.",
        topic="type-checks", level=2),
    out('value = "42"\nif value.isdigit():\n    value = int(value)\nprint(value + 1)',
        ["43", "421", "TypeError", "42"], 0,
        "The string is converted before the maths.",
        "isdigit() is True for '42', so value becomes the int 42 and 42 + 1 is 43. Without the conversion, '42' + 1 would raise TypeError.",
        topic="type-checks", level=2),
    out('print(not [], not [0])',
        ["True False", "False True", "True True", "False False"], 0,
        "An empty list is falsy; a list holding a zero is not empty.",
        "not [] is True. [0] has one item, so it's truthy and not [0] is False.",
        topic="logic-ops", level=2),
    out('print("10" < "9", 10 < 9)',
        ["True False", "False False", "True True", "TypeError"], 0,
        "Strings compare character by character, not by numeric value.",
        "'1' comes before '9', so '10' < '9' is True. That's why files named epoch_10, epoch_9 sort in the wrong order; compare numbers as ints, or zero-pad the names.",
        topic="comparisons", level=2,
        analogy="Like a phone book: 'Ab...' comes before 'B' no matter how long the name is."),
    mcq("Which checks that `x` is between 0 and 1 inclusive, in idiomatic Python?",
        ["0 <= x <= 1",
         "0 < x < 1",
         "x in range(0, 1)",
         "x >= 0 or x <= 1"], 0,
        "Test each one with x = 0.5 and then x = 2.",
        "0 <= x <= 1 means 0 <= x and x <= 1. With < on both sides the ends 0 and 1 are left out, range(0, 1) only contains the int 0, and `or` would accept every number.",
        topic="comparisons", level=2),
    out('x = -4\nprint(x if x >= 0 else -x)',
        ["4", "-4", "True", "SyntaxError"], 0,
        "Which branch runs for a negative x?",
        "x >= 0 is False, so the expression gives -x, which is 4. That's absolute value written as a conditional expression (abs(x) does the same).",
        topic="ternary", level=2),
    out('def run(cmd):\n    match cmd:\n        case "start":\n            return "go"\n        case "stop":\n            return "halt"\n\nprint(run("stop"), run("pause"))',
        ["halt None", "halt halt", "halt MatchError", "go None"], 0,
        "What happens when no case matches?",
        "If no case matches, match does nothing (no error), so the function falls off the end and returns None. Add `case _:` when you need a default.",
        topic="match-case", level=2),
    tf("In match/case, if two cases both match, both of their blocks run, top to bottom.", False,
       "What happens after the first matching case has run?",
       "Only the first matching case runs; there is no fall-through and no break. Put the most specific cases first.",
       topic="match-case", level=2),
    out('scores = [55, 72, 40]\nprint(any(s < 50 for s in scores), sum(s >= 50 for s in scores))',
        ["True 2", "False 2", "True 1", "True [55, 72]"], 0,
        "Booleans add up as 1s and 0s.",
        "40 < 50, so any() is True. Summing the boolean generator counts the True values: 55 and 72 pass, giving 2.",
        topic="any-all", level=2),
    out('rows = [{"id": 1}, {"id": 2, "label": "x"}]\nprint(all("label" in r for r in rows))',
        ["False", "True", "KeyError", "[False, True]"], 0,
        "Does every row have the key?",
        "The first row has no 'label', so all() is False. A one-line check before training that every example is labelled.",
        topic="any-all", level=2),
    out('age, has_id = 20, False\nif age >= 18:\n    if has_id:\n        print("enter")\n    else:\n        print("show id")\nelse:\n    print("too young")',
        ["show id", "enter", "too young", "show id\ntoo young"], 0,
        "Follow the outer if first, then the inner one.",
        "age >= 18 is True, so we go inside; has_id is False, so the inner else runs. Each else belongs to the if at the same indentation.",
        topic="if-structure", level=2),
    tf("`x is not None` and `not x is None` give the same result, but `is not` is the preferred style.", True,
       "`is` binds tighter than `not`.",
       "not x is None parses as not (x is None), so both agree. PEP 8 recommends `is not` because it reads as one operator and can't be misread.",
       topic="identity", level=2),
    out('labels = [1, 0, 1]\npreds = [1, 1, 1]\nacc = sum(p == y for p, y in zip(preds, labels)) / len(labels)\nprint(round(acc, 2))',
        ["0.67", "0.33", "2", "1.0"], 0,
        "Each comparison is True (1) or False (0).",
        "Two of the three predictions match, so the sum is 2 and accuracy is 2/3, about 0.67. Comparisons that sum to counts are behind most metric code.",
        topic="ml-patterns", level=2),

    # ---------------------------------------------------------------- level 3
    out('accs = [0.70, 0.75, 0.74, 0.73]\npatience, bad = 2, 0\nbest = accs[0]\nfor a in accs[1:]:\n    if a > best:\n        best, bad = a, 0\n    else:\n        bad += 1\n    if bad >= patience:\n        print("stop at", a)\n        break',
        ["stop at 0.73", "stop at 0.74", "Nothing is printed", "stop at 0.75"], 0,
        "Count epochs without improvement; reset on improvement.",
        "0.75 improves (bad = 0); 0.74 and 0.73 don't (bad = 1, then 2), so the loop stops at 0.73. This is early stopping with patience = 2.",
        topic="ml-patterns", level=3,
        diagram="""
 acc:   0.70  0.75  0.74  0.73
 best:  0.70  0.75  0.75  0.75
 bad:    -     0     1     2   -> 2 >= patience: stop
"""),
    out('x = 5\nprint(x > 3 == True)',
        ["False", "True", "TypeError", "SyntaxError"], 0,
        "== is a comparison too, so this is a chain.",
        "It means (x > 3) and (3 == True). 3 == True is False, so the result is False. Another reason never to write `== True`.",
        topic="comparisons", level=3,
        diagram="""
 x > 3 == True
   =  (x > 3) and (3 == True)
   =   True   and  False
   =  False
"""),
    out('print(round(2.675, 2) == 2.68, round(2.675, 2))',
        ["False 2.67", "True 2.68", "False 2.68", "True 2.67"], 0,
        "2.675 can't be stored exactly in binary.",
        "The float is really 2.67499999..., so it rounds down to 2.67. Rounding doesn't fix float comparisons; use math.isclose with a tolerance.",
        topic="comparisons", level=3),
    out('print(None == 0)\nprint(None < 1)',
        ["False\nTypeError", "True\nFalse", "False\nTrue", "False\nFalse"], 0,
        "Does every pair of types support ==? And <?",
        "None equals nothing but itself, so == is False. Ordering None against an int raises TypeError, e.g. when a metric is missing and you sort or compare it.",
        topic="comparisons", level=3),
    out('print([1, 2] == (1, 2), [1, 2] == list((1, 2)))',
        ["False True", "True True", "False False", "TypeError"], 0,
        "== between a list and a tuple...",
        "A list never equals a tuple, even with the same items. Convert one side first. A common surprise after JSON round trips turn tuples into lists.",
        topic="comparisons", level=3),
    out('import numpy as np\na = np.array([0.5])\nif a:\n    print("ok")',
        ["ok", "ValueError", "Nothing is printed", "TypeError"], 0,
        "How many elements does this array have, and does that matter?",
        "A one-element array has a single clear truth value, so this works. That's what makes the bug sneaky: the same code crashes later when the array has 2 elements.",
        topic="truthiness", level=3),
    out('import pandas as pd\ndf = pd.DataFrame({"a": []})\nprint(df.empty, len(df) == 0)',
        ["True True", "False True", "ValueError", "True False"], 0,
        "A DataFrame can't be used in `if df:`, so Pandas gives you an attribute.",
        "`if df:` raises ValueError (ambiguous). Use df.empty or len(df) == 0 to check for an empty table, e.g. after a filter removes every row.",
        topic="ml-patterns", level=3),
    out('print(bool(" "), bool(" ".strip()))',
        ["True False", "False False", "True True", "False True"], 0,
        "A space is still a character.",
        "' ' is a non-empty string, so it's truthy and `if name:` lets it through. Strip user input first, then test it.",
        topic="truthiness", level=3),
    out('x = []\nprint(x and x[0])',
        ["[]", "None", "IndexError", "False"], 0,
        "`and` returns its first falsy operand as it is.",
        "x is falsy, so `and` returns x itself ([]) and never evaluates x[0]. The guard avoids the IndexError but hands back [] rather than None.",
        topic="logic-ops", level=3),
    out('x = 0\nprint(x == 0 or 1 / x > 1)',
        ["True", "ZeroDivisionError", "False", "1"], 0,
        "Work out the left side first. Does `or` still need the other one?",
        "x == 0 is True, so `or` stops and 1 / x never runs. Put the cheap or protective check on the left.",
        topic="logic-ops", level=3),
    mcq("Python has no `??` operator. Which expression uses `timeout` unless it is None, keeping a real value of 0?",
        ["30 if timeout is None else timeout",
         "timeout or 30",
         "timeout if timeout else 30",
         "timeout if timeout != 0 else 30"], 0,
        "Try each one with timeout = 0 and with timeout = None.",
        "`or` and `if timeout` both treat 0 as missing, and `!= 0` replaces a real 0 while letting None through. The explicit `is None` test is Python's version of JS/C# `timeout ?? 30`.",
        topic="logic-ops", level=3),
    tf("`True is 1` is False, even though `True == 1` is True.", True,
       "What does `is` look at that == doesn't?",
       "True and 1 are equal (bool is a subclass of int), but they are distinct objects, so `is` says False. Python also warns about `is` with a literal.",
       topic="identity", level=3),
    out('x = 0\nresult = 10 / x if x else 0\nprint(result)',
        ["0", "ZeroDivisionError", "10", "None"], 0,
        "Only one branch of a conditional expression is evaluated.",
        "x is 0 (falsy), so the else branch gives 0 and 10 / x never runs. A safe-division one-liner.",
        topic="ternary", level=3),
    out('print([n for n in range(5) if n % 2 else 0])',
        ["SyntaxError", "[0, 1, 0, 3, 0]", "[1, 3]", "[0, 0, 0]"], 0,
        "Where does this `if` sit: is it filtering items or choosing a value?",
        "A trailing `if` filters and takes no else. To map values write the conditional expression first: [n if n % 2 else 0 for n in range(5)] -> [0, 1, 0, 3, 0].",
        topic="ternary", level=3),
    out('def kind(v):\n    match v:\n        case bool():\n            return "bool"\n        case int() | float():\n            return "number"\n        case str():\n            return "text"\n        case _:\n            return "other"\n\nprint(kind(True), kind(3.5), kind(None))',
        ["bool number other", "number number other", "bool number text", "bool float other"], 0,
        "Class patterns use isinstance, and order matters.",
        "bool() is checked first, so True is 'bool' (otherwise it would match int()). 3.5 matches float(); None matches nothing until _.",
        topic="match-case", level=3),
    out('match [1, 2]:\n    case [1, *_] as whole:\n        print(whole)',
        ["[1, 2]", "1", "[2]", "SyntaxError"], 0,
        "`as` binds the whole matched value.",
        "[1, *_] matches any sequence starting with 1, and `as whole` captures the entire subject, so you can check the shape and still use the full value.",
        topic="match-case", level=3),
    out('match {"type": "msg", "text": "hi", "id": 7}:\n    case {"type": "msg", **rest}:\n        print(rest)',
        ["{'text': 'hi', 'id': 7}", "{'type': 'msg', 'text': 'hi', 'id': 7}", "{}", "SyntaxError"], 0,
        "**rest in a mapping pattern collects the keys you didn't list.",
        "'type' is matched and the remaining pairs go into rest. Useful for routing a message by type and passing the payload on.",
        topic="match-case", level=3),
    out('print(-2 ** 2, (-2) ** 2)',
        ["-4 4", "4 4", "-4 -4", "4 -4"], 0,
        "Which binds tighter: the minus sign or **?",
        "** binds tighter than unary minus, so -2 ** 2 is -(2 ** 2) = -4. Brackets make the minus part of the base.",
        topic="precedence", level=3),
    out('import numpy as np\na = np.array([0.1, 0.9])\nprint((a > 0.5).any(), (a > 0.5).all(), np.all([]))',
        ["True False True", "True True False", "False False True", "ValueError"], 0,
        "Build the mask first. Then ask what 'all' should say about no items.",
        "a > 0.5 gives [False, True]: some (any) but not all. np.all([]) is True, the same vacuous truth as Python's all([]).",
        topic="any-all", level=3),
    out('print(all("abc"), all(["a", ""]), any(""))',
        ["True False False", "False False False", "True True True", "True False True"], 0,
        "A string is iterated character by character.",
        "Every character in 'abc' is a non-empty (truthy) string. [\"a\", \"\"] contains an empty string. The empty string has no characters, so any() is False.",
        topic="any-all", level=3),
    out('def grade(s):\n    if s >= 50:\n        return "pass"\n\nprint(grade(30))',
        ["None", "fail", "pass", "SyntaxError"], 0,
        "What does a function return if no return statement runs?",
        "For 30 the if is False and the function ends without a return, so it returns None. Make sure every branch returns something, or add a final return.",
        topic="if-structure", level=3),
    mcq("You have a 12-branch `if/elif` chain that maps status codes to messages. What's usually cleaner?",
        ["A dict lookup with a default message",
         "A while loop over a list of the codes",
         "Nested ifs grouped by the first digit",
         "A try/except block around each branch"], 0,
        "What differs from branch to branch: the logic, or only the data?",
        "When each branch only returns a value, a dict is a lookup table: MESSAGES.get(code, 'Unknown') is one line, O(1), and easy to extend. Keep if/elif (or match) for real logic.",
        topic="if-structure", level=3,
        analogy="Like a routing table in a web framework instead of a giant switch statement."),
    out('print(isinstance(True, int), type(True) == int)',
        ["True False", "False False", "True True", "False True"], 0,
        "bool is a subclass of int.",
        "isinstance accepts subclasses, so True counts as an int. type(True) is exactly bool, so the == check says no. A validator using isinstance(x, int) lets True through.",
        topic="type-checks", level=3),
    mcq("Why is `isinstance(cfg, dict)` usually preferred over `type(cfg) == dict`?",
        ["It also accepts subclasses such as defaultdict",
         "It also accepts any class with a .get() method",
         "It also checks the types of the keys and values",
         "It also works on None, where type() would fail"], 0,
        "type(x) == dict demands one exact class. When is that too narrow?",
        "type(x) == dict is an exact match, so a defaultdict fails it even though it is a dict. Use type() only when you really need the exact class.",
        topic="type-checks", level=3),
    fill("In Python 3.10+, `isinstance(x, list ____ tuple)` checks for either type in one expression.", "|",
         "The same symbol as a type-hint union.",
         "list | tuple builds a union type that isinstance understands, equal to passing (list, tuple).",
         topic="type-checks", level=3),
    out('import numpy as np\nprobs = np.array([0.2, 0.7, 0.5])\nprint(np.where(probs >= 0.5, 1, 0).tolist())',
        ["[0, 1, 1]", "[0, 1, 0]", "[1]", "ValueError"], 0,
        "np.where(condition, if_true, if_false) works item by item.",
        "Each probability is compared with 0.5 separately: 0.5 >= 0.5 is True. This is how you turn classifier probabilities into labels without a Python loop.",
        topic="ml-patterns", level=3,
        diagram="""
 probs:     0.2    0.7    0.5
 >= 0.5:    F      T      T
 where:     0      1      1
"""),
    out('import torch\nt = torch.tensor([1.0, 2.0])\nif t > 1:\n    print("big")',
        ["RuntimeError", "big", "ValueError", "Nothing is printed"], 0,
        "How many truth values does `t > 1` hold, and who has to reduce them to one?",
        "t > 1 is a 2-element bool tensor, and 'Boolean value of Tensor with more than one value is ambiguous' is a RuntimeError. Use (t > 1).any() or .all().",
        topic="ml-patterns", level=3),
    mcq("Why do early-stopping checks often use `if val_loss < best - min_delta:` instead of `if val_loss < best:`?",
        ["So noise-sized improvements don't keep resetting patience",
         "So rounding in the float comparison doesn't raise an error",
         "So training carries on for longer once the loss is flat",
         "So the best loss is stored as a slightly smaller number"], 0,
        "Picture a loss that goes 0.40000, 0.39999, 0.39998. Should training carry on?",
        "Without a minimum improvement, random noise keeps resetting patience and training never stops. min_delta sets how much better counts as better.",
        topic="ml-patterns", level=3),
    mcq('A config sets `"lr": 0.0` on purpose. Which check correctly reports a MISSING lr without flagging the 0.0?',
        ['if "lr" not in cfg:', 'if not cfg.get("lr"):', 'if cfg["lr"] is None:', 'if cfg.get("lr") == False:'], 0,
        "Run each check on {'lr': 0.0}, then on {}.",
        "not cfg.get('lr') and == False are both triggered by 0.0. cfg['lr'] raises KeyError when it's truly missing. `in` checks only whether the key exists.",
        topic="ml-patterns", level=3),
    out('import torch\nt = torch.tensor(0.0)\nprint("truthy" if t else "falsy", bool(torch.tensor([2.0])))',
        ["falsy True", "truthy True", "RuntimeError", "falsy RuntimeError"], 0,
        "One-element tensors have a single truth value.",
        "A tensor with exactly one value can be used in `if` (it works like that number). That's why `if loss < best:` works on a scalar loss but fails on a batch of losses.",
        topic="ml-patterns", level=3),

    # ---------------------------------------------------------------- level 4
    out('def add(item, bucket=None):\n    bucket = bucket or []\n    bucket.append(item)\n    return bucket\n\nmine = []\nadd(1, mine)\nprint(mine)',
        ["[]", "[1]", "None", "TypeError"], 0,
        "Is the empty list the caller passed truthy?",
        "mine is [] (falsy), so `bucket or []` swaps in a NEW list and the caller's list never gets the item. Write `if bucket is None: bucket = []` instead.",
        topic="logic-ops", level=4,
        diagram="""
 caller:   mine ---> []          (falsy!)
 inside:   bucket = mine or []
           bucket ---> [] (new) -> append(1) -> [1]
 result:   mine is still []
"""),
    out('_MISSING = object()\n\ndef get(d, k, default=_MISSING):\n    if k in d:\n        return d[k]\n    if default is _MISSING:\n        raise KeyError(k)\n    return default\n\nprint(get({}, "a", None))',
        ["None", "KeyError", "_MISSING", "<object object>"], 0,
        "Which value did `default` get in this call, and is it the sentinel?",
        "A private sentinel object lets the function tell 'no default given' apart from 'default is None'. `is` is the right test because only that one object is _MISSING.",
        topic="identity", level=4,
        analogy="Like JS telling undefined (argument not passed) apart from null (passed, but empty)."),
    out('import pandas as pd\ndf = pd.DataFrame({"a": [1, 5], "b": [0, 1]})\ndf[df.a > 1 & df.b < 2]',
        ["ValueError", "TypeError", "Nothing is printed; it selects one row", "KeyError"], 0,
        "& binds tighter than > and <.",
        "It parses as df.a > (1 & df.b) < 2, a chained comparison of Series, which needs bool() of a Series: ValueError. Always bracket each condition: (df.a > 1) & (df.b < 2).",
        topic="precedence", level=4),
    out('import numpy as np\nx = np.int64(5)\nprint(isinstance(x, int), isinstance(x, (int, np.integer)))',
        ["False True", "True True", "False False", "True False"], 0,
        "NumPy has its own integer types.",
        "np.int64 is not a subclass of Python int (unlike np.float64, which subclasses float). Validators that check isinstance(x, int) reject values read from arrays; also accept np.integer, or convert with int(x).",
        topic="type-checks", level=4),
    out('import numpy as np\na = np.array([1, 2])\nb = np.array([1, 2])\nprint(np.array_equal(a, b))\nif a == b:\n    print("same")',
        ["True\nValueError", "True\nsame", "False\nValueError", "ValueError"], 0,
        "a == b compares element by element.",
        "a == b gives array([True, True]), and `if` on a 2-element array is ambiguous. np.array_equal (or (a == b).all()) gives one answer.",
        topic="ml-patterns", level=4),
    out('import math\nloss = float("nan")\nprint(bool(loss), loss > 10, loss < 10, math.isnan(loss))',
        ["True False False True", "False False False True", "True True False True", "False False True True"], 0,
        "NaN is a non-zero float, and every comparison with it is False.",
        "NaN is truthy, and both loss > 10 and loss < 10 are False, so `if loss > 10: stop()` never catches a diverged run. Test math.isnan(loss) (or torch.isnan) explicitly.",
        topic="ml-patterns", level=4),
    out('print([1, "a"] < [2, "b"])\nprint([1, "a"] < [1, 2])',
        ["True\nTypeError", "TypeError", "True\nFalse", "False\nTypeError"], 0,
        "Sequence comparison stops at the first position that differs.",
        "First: 1 < 2 decides it and 'a' is never compared. Second: the 1s tie, so Python compares 'a' with 2 and raises TypeError. Mixed-type lists fail only on some inputs.",
        topic="comparisons", level=4,
        diagram="""
 [1, "a"] vs [2, "b"]:  1 < 2 -> decided (True)
 [1, "a"] vs [1, 2]:    1 == 1 -> next: "a" vs 2 -> TypeError
"""),
    out('class X:\n    def __bool__(self):\n        return 1\n\nbool(X())',
        ["TypeError", "Nothing is printed; it's True", "ValueError", "Nothing is printed; it's False"], 0,
        "What type must __bool__ hand back?",
        "__bool__ must return an actual bool; returning 1 raises TypeError ('__bool__ should return bool, returned int'). __len__, in contrast, must return a non-negative int.",
        topic="truthiness", level=4),
    out('class Y:\n    def __len__(self):\n        return 0\n    def __bool__(self):\n        return True\n\nprint(bool(Y()), len(Y()))',
        ["True 0", "False 0", "TypeError", "True True"], 0,
        "When both are defined, which one does truth testing use?",
        "__bool__ wins; __len__ is only the fallback. So an object can have length 0 and still be truthy, which is why `if obj:` and `if len(obj):` can disagree.",
        topic="truthiness", level=4),
    out('x = None\nprint(x is None is True)',
        ["False", "True", "SyntaxError", "TypeError"], 0,
        "`is` is a comparison operator, so it chains like <.",
        "It means (x is None) and (None is True). The second part is False. Chaining with `is` or `==` almost never does what the author meant.",
        topic="identity", level=4),
    out('def a():\n    print("A")\n    return "a"\n\ndef b():\n    print("B")\n    return "b"\n\nprint((b(), a())[True])',
        ["B\nA\na", "A\na", "B\nA\nb", "B\nb"], 0,
        "Building a tuple evaluates every item.",
        "The old (if_false, if_true)[cond] trick runs BOTH functions before indexing; True is 1, so it picks 'a'. A real conditional expression runs only the chosen branch.",
        topic="ternary", level=4,
        analogy="Cooking both meals and then throwing one away, instead of asking first which one the guest wants."),
    out('from enum import Enum\n\nclass Color(Enum):\n    RED = 1\n    BLUE = 2\n\ndef f(c):\n    match c:\n        case Color.RED:\n            return "r"\n        case _:\n            return "other"\n\nprint(f(Color.RED), f(1))',
        ["r other", "r r", "other other", "SyntaxError"], 0,
        "A dotted name is a value pattern, compared with ==.",
        "Color.RED is looked up and compared with ==. Color.RED == 1 is False for a plain Enum, so f(1) falls to _. (An IntEnum would compare equal to 1.)",
        topic="match-case", level=4),
    out('match True:\n    case 1:\n        print("one")\n    case True:\n        print("true")',
        ["one", "true", "one\ntrue", "SyntaxError"], 0,
        "The literal 1 is compared with ==. What is True == 1?",
        "Number literals match by ==, and True == 1, so the first case wins. (The literals True, False and None themselves match by `is`.) Put case True: first if you need to tell them apart.",
        topic="match-case", level=4),
    out('code = "match p:\\n    case [x, x]:\\n        pass\\n"\ncompile(code, "<demo>", "exec")',
        ["SyntaxError", "Nothing is printed; it compiles", "NameError", "ValueError"], 0,
        "Can one pattern bind the same name twice?",
        "A pattern may bind each name only once ('multiple assignments to name x in pattern'). To check two items are equal, bind different names and add a guard: case [x, y] if x == y.",
        topic="match-case", level=4),
    out('def handle(call):\n    match call:\n        case {"name": "search", "args": {"q": str(q)}}:\n            return f"search {q}"\n        case {"name": name}:\n            return f"unknown tool {name}"\n\nprint(handle({"name": "search", "args": {"q": 42}}))',
        ["unknown tool search", "search 42", "TypeError", "None"], 0,
        "str(q) inside a pattern is a type check, not a conversion.",
        "q is 42, not a str, so the first case fails and the general case catches it. One pattern validates the shape AND the types of a tool-call payload from an LLM.",
        topic="match-case", level=4,
        diagram="""
 {"name": "search", "args": {"q": 42}}
 case {"name": "search", "args": {"q": str(q)}}
            ok                     42 is not str -> fail
 case {"name": name}  -> name = "search"
"""),
    out('x = 2\nprint(x & 1 == 0)',
        ["True", "False", "0", "TypeError"], 0,
        "In Python, & binds tighter than ==. (In C and JS it's the other way round.)",
        "Python reads it as (x & 1) == 0 -> 0 == 0 -> True: an even-number test. The same expression in JavaScript means x & (1 == 0) and gives 0.",
        topic="precedence", level=4,
        diagram="""
 higher  **
         * / // %
         + -
         &  ^  |          <- bitwise
         == != < > in is  <- comparisons
         not, and, or
 lower   x if c else y
"""),
    out('g = (x for x in [0, 3, 0, 5])\nprint(any(g), list(g))',
        ["True [0, 5]", "True [0, 3, 0, 5]", "True []", "False [0, 5]"], 0,
        "any() stops at the first truthy item, and a generator remembers where it stopped.",
        "any() pulls 0 and 3, then stops. The generator now continues from the item after 3, so list(g) gives [0, 5]. Don't reuse a generator after any()/all().",
        topic="any-all", level=4),
    out('data = [3, 8, 1]\nprint([y for x in data if (y := x * 2) > 5])',
        ["[6, 16]", "[16]", "[3, 8]", "SyntaxError"], 0,
        "The walrus computes once in the filter, and the result is reused.",
        "y := x * 2 stores 6, 16, 2; only 6 and 16 pass > 5. Without the walrus you'd compute x * 2 twice, once to filter and once to keep.",
        topic="if-structure", level=4),
    out('for x in [1, 3, 5]:\n    if x % 2 == 0:\n        print("found even")\n        break\nelse:\n    print("no even")',
        ["no even", "found even", "Nothing is printed", "no even\nno even\nno even"], 0,
        "A loop's else runs only if the loop was NOT ended by break.",
        "No even number is found, so break never runs and the loop's else block runs once. It's the built-in 'searched everything, found nothing' branch.",
        topic="if-structure", level=4),
    out('from collections.abc import Mapping\nfrom collections import OrderedDict\nprint(isinstance({}, Mapping), isinstance(OrderedDict(), dict), isinstance([], Mapping))',
        ["True True False", "False True False", "True False False", "TypeError"], 0,
        "Abstract base classes describe behaviour, not one concrete class.",
        "dict and every dict-like class count as a Mapping; OrderedDict subclasses dict; a list is not a mapping. Checking against Mapping accepts any dict-like config object.",
        topic="type-checks", level=4),
    mcq("A config validator checks `isinstance(v, int)` for `epochs`. A user passes `epochs=True`. What happens, and what's the fix?",
        ["It passes as 1, since bool subclasses int; reject bools too",
         "It raises TypeError, since True isn't an int; catch the error",
         "It passes as 0, since True is only a flag; test for float",
         "It is rejected, since True isn't an int; convert it with int()"], 0,
        "What does True + True give in Python?",
        "isinstance(True, int) is True, so the validator silently accepts a boolean. The fix is isinstance(v, int) and not isinstance(v, bool). Libraries like pydantic have strict modes for exactly this.",
        topic="type-checks", level=4),

    # ---------------------------------------------------------------- concept checks
    mcq("Which condition is True only when a user is logged in AND is an admin?",
        ["logged_in and is_admin", "logged_in or is_admin", "not logged_in and is_admin", "logged_in = is_admin"], 0,
        "Both things must be true at once.",
        "`and` is True only if both sides are True. `or` would let in any logged-in user, and = is assignment (a SyntaxError inside a condition).",
        topic="logic-ops", level=1,
        analogy="A door with two locks: you need both keys to get in. `or` is a door with two separate doors."),
    tf("Every `if` statement needs an `else` branch, even if that branch only holds `pass`.", False,
       "Picture a check that only logs a warning. What would the other branch do?",
       "else (and elif) are optional. Without else, a False condition just skips the block and the program carries on, so there is nothing to fill with `pass`.",
       topic="if-structure", level=1),
    mcq("Which values should you compare with `is` rather than `==`?",
        ["None and your own sentinel objects",
         "Numbers that you read from a file",
         "Strings that a user has typed in",
         "Lists that hold the same items"], 0,
        "`is` asks 'the very same object?'",
        "Use `is` for singletons, where there's only ever one object. None is one; a sentinel is another: a unique marker you create yourself, such as MISSING = object(), to mean 'no value was passed'. For values (numbers, strings, lists) use ==, because equal values can be different objects.",
        topic="identity", level=2),
    mcq("Which one-liner is equivalent to:\n`if ok:` `msg = 'yes'` / `else:` `msg = 'no'`?",
        ['msg = "yes" if ok else "no"', 'msg = ok ? "yes" : "no"', 'msg = if ok "yes" else "no"', 'msg = "yes" else "no" if ok'], 0,
        "Read each one aloud as an English sentence.",
        "The conditional expression reads 'value if condition else other'. The ?: form is JS/Java/C syntax and is a SyntaxError in Python.",
        topic="ternary", level=2),
    mcq("When is `match/case` clearly better than an `if/elif` chain?",
        ["When you branch on the shape of data and unpack it",
         "When you have more than two branches to choose from",
         "When you compare one variable with two fixed numbers",
         "When you test a different variable in every branch"], 0,
        "Think about what patterns can do that == can't.",
        "Patterns check structure, types and values and bind variables at once, which suits parsed JSON, commands and tool calls. For a couple of plain value checks, or unrelated conditions, if/elif is simpler.",
        topic="match-case", level=3,
        analogy="Like route matching in a web framework (/users/:id): the pattern both selects the handler and pulls out the parameters."),
    tf("`any([expensive(x) for x in data])` short-circuits, so `expensive` stops being called after the first True result.", False,
       "Look at the brackets.",
       "The square brackets build the whole list first, calling expensive on every item; only then does any() look at it. Drop the brackets to pass a lazy generator.",
       topic="any-all", level=3),
    fill("To compare two floats safely with a tolerance, use `math.____(a, b)`.", "isclose",
         "It asks 'are these close enough?'",
         "math.isclose uses a relative tolerance (1e-9 by default); pass abs_tol for values near zero. NumPy's version for arrays is np.isclose / np.allclose.",
         topic="comparisons", level=3),
    mcq("Why does NumPy refuse `if arr:` for an array of several elements, when a Python list happily allows `if lst:`?",
        ["An array's truth could mean any true, all true or not empty",
         "An array has no length, so there is no way to see if it's empty",
         "An array is always truthy, so the check would tell you nothing",
         "An array holds numbers, and numbers can't be used as conditions"], 0,
        "A list's truthiness is about its length. What might an array's be about?",
        "For element-wise data, length-based truthiness would be a trap (np.array([0, 0]) is 'non-empty' but all zeros). So for an array with more than one element NumPy raises ValueError and makes you say which you mean: .any(), .all() or .size > 0.",
        topic="truthiness", level=4),
    mcq("Before Python had `x if c else y`, people wrote `c and x or y`. Why was that unreliable?",
        ["When x is falsy you get y, even if c is True",
         "When y is falsy you get x, even if c is False",
         "When c is falsy you get c itself, and not y",
         "When x is truthy you get True, and not x itself"], 0,
        "Work through c = True, x = 0.",
        "True and 0 gives 0, and 0 or y gives y: the wrong branch. You may still see it in old code; the conditional expression has no such hole.",
        topic="logic-ops", level=4),
    tf("For a NumPy array `arr`, `arr == None` gives an element-wise boolean array, so `if arr == None:` is a bug; `arr is None` is correct.", True,
       "What does == do between an array and a single value?",
       "arr == None compares every element with None and returns an array, which `if` then refuses. `is None` checks whether the variable holds no array at all.",
       topic="identity", level=4),

    # ---- round 3: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("A function receives `config`. Which value makes `if config:` skip its block?",
        ["{}",
         "\"{}\"",
         "[{}]",
         "-1"], 0,
        "Does truthiness look at what a container holds, or at how much?",
        "{} is an empty dict, which is falsy, so the block is skipped. '{}' in quotes is a two-character string, [{}] is a list with one item and -1 is a non-zero number: all truthy. Truthiness asks whether the container is empty, not what's inside it, so {'lr': 0} is truthy too. In an API handler, `if not payload:` is the quick 'empty body' check.",
        topic="truthiness", level=1),
    tf("Inside a condition, `if x = 5:` compares x with 5, the same as `if x == 5:`.", False,
       "One equals sign or two: do they do the same job?",
       "= is assignment and == is a comparison that gives True or False. Writing `if x = 5:` is a SyntaxError in Python, which protects you from the classic C/JS bug of assigning by accident inside a condition.",
       topic="comparisons", level=1),
    mcq("In one `if / elif / elif / else` chain, how many of the branches run?",
        ["Exactly one of them",
         "All the True ones",
         "The if and the else",
         "One for each elif"], 0,
        "What does the 'el' in elif say about the checks before it?",
        "Python checks the conditions top to bottom, runs the first True branch and skips the rest; if none is True, else runs. "
        "With an else exactly one branch runs (without else, at most one). If several checks should all fire, use separate ifs.",
        topic="if-structure", level=1,
        diagram="""
 if c1:    --True--> run A ---+
   | False                    |
 elif c2:  --True--> run B ---+--> carry on
   | False                    |
 else:     --------> run C ---+
"""),
    mcq("A spam model outputs a probability `p` between 0 and 1. Which line flags an email as spam using a 0.5 threshold?",
        ["if p >= 0.5:", "if p = 0.5:", "if p => 0.5:", "if 0.5:"], 0,
        "Read each symbol: does it compare, assign, or not exist?",
        "p >= 0.5 is True for 0.5 and above. `=` assigns (a SyntaxError in an if), `=>` isn't a Python operator, and `if 0.5:` is always True because 0.5 is non-zero. "
        "Choosing the threshold is a product decision: a higher one means fewer false alarms but more missed spam.",
        topic="ml-patterns", level=1),
    fill("The keyword that turns True into False (and False into True) is ____.", "not",
         "JS and Java write it as !.",
         "`not x` gives the opposite truth value, always as a real bool: not 0 is True, not 'hi' is False. "
         "Python spells all three logic operators as words: and, or, not.",
         topic="logic-ops", level=1),
    tf("`if not x:` runs its block when `x` is None, but not when `x` is 0.", False,
       "What truth value do None and 0 each have?",
       "None, 0, '' and [] are all falsy, so `not x` is True for each of them. That's handy when you mean 'missing or empty', "
       "and a bug when 0 is a real value (a 0% discount, a dropout of 0). Then write `if x is None:`.",
       topic="truthiness", level=1),

    # ---------------------------------------------------------------- level 2
    mcq("`user` may be None. Which condition can never raise AttributeError?",
        ["user is not None and user.is_active",
         "user.is_active and user is not None",
         "user.is_active or user is None",
         "(user is not None) & user.is_active"], 0,
        "`and` stops as soon as its left side is falsy.",
        "With the None check on the left, `and` short-circuits and never reads user.is_active when user is None. Swapping the order reads the attribute first and crashes. "
        "`&` is a bitwise operator, so both sides are always evaluated. Put the protective check first.",
        topic="logic-ops", level=2,
        analogy="The same guard as JS `user && user.isActive`, or `user?.isActive`.",
        diagram="""
 user = None
 user is not None  -> False -> stop: result False
 user.is_active    -> never evaluated
"""),
    mcq("A reviewer flags the second line. What's the best change?",
        ["Rewrite it as an if/elif/else block",
         "Put brackets around each comparison",
         "Swap it for the `and`/`or` idiom",
         "Swap the order of the two thresholds"], 0,
        "Code is read far more often than it's written.",
        "It works (nested conditional expressions group to the right), but three outcomes squeezed into one line are hard to scan and easy to break when a fourth band is added. One condition per line, in a block or a small function, is clearer. Brackets or a new order still leave everything on one line, and the and/or trick is the old idiom that breaks when the middle value is falsy.",
        topic="ternary", level=2,
        code='p = 0.42\nlabel = "pos" if p > 0.7 else "neg" if p < 0.3 else "unsure"\nprint(label)'),
    fill("Structural pattern matching (`match` / `case`) was added in Python 3.____.", "10",
         "It was released in October 2021.",
         "Python 3.10 (PEP 634). On older interpreters a match statement is a SyntaxError, so check the Python version of your servers or notebook image. "
         "`match` and `case` are soft keywords, so old code that uses them as variable names still runs.",
         topic="match-case", level=2),
    mcq("`if is_admin or is_owner and not is_locked:` is valid Python. Why do reviewers still ask for brackets?",
        ["Brackets show readers which grouping the author meant",
         "Brackets stop Python from grouping it from left to right",
         "Brackets let Python skip checks it would otherwise run",
         "Brackets are required before `not` can follow an `and`"], 0,
        "Read the line aloud to a colleague and ask: does a locked admin get in?",
        "`and` binds tighter than `or`, so Python reads it as is_admin or (is_owner and not is_locked), and a locked admin still gets in. If the author meant (is_admin or is_owner) and not is_locked, that's a permissions bug that looks correct in review. Brackets cost nothing and document the intent.",
        topic="precedence", level=2),
    tf("`any()` stops as soon as it finds a truthy item, without looking at the rest.", True,
       "What is any() trying to find out, and when does it know?",
       "any() short-circuits on the first truthy item and all() on the first falsy one. With a generator, the remaining items aren't even computed, "
       "so `any(is_spam(m) for m in inbox)` can skip most of the work. A list comprehension inside the call would build everything first.",
       topic="any-all", level=2),
    mcq("An order gets a discount if the user is a member, AND free shipping if the total is over 500. Why should these be two separate `if`s rather than `if / elif`?",
        ["The rules are independent, so both may apply to one order",
         "The rules use different types, and elif needs matching types",
         "The rules have no else, and elif needs one to end the chain",
         "The rules run in order, and elif may change that order"], 0,
        "Try a member whose order totals 600.",
        "elif means 'only if every earlier check failed'. A member with a 600 total should get both perks, but `if member: ... elif total > 500: ...` gives only the discount. "
        "Use elif for mutually exclusive cases (grade bands, status codes) and separate ifs for independent rules.",
        topic="if-structure", level=2,
        analogy="elif is a menu where you pick one dish; separate ifs are a checklist where every ticked box applies."),
    tf("After `b = a` where `a` is a list, `a.append(1)` leaves `b` unchanged, because `b` is a copy.", False,
       "Does `=` build a new list, or attach a second name?",
       "b = a gives the same object a second name, so `a is b` is True and a change through either name is visible through both. For an independent list use a.copy() or list(a).",
       topic="identity", level=2),
    mcq("A JSON field `qty` may arrive as `\"42\"`, `42` or `\"-3\"`. Which approach accepts all three as ints and rejects `\"abc\"`?",
        ["Call int(v), and catch TypeError and ValueError",
         "Call int(v) if v.isdigit(), else return None",
         "Call int(v) if isinstance(v, int), else return None",
         "Call int(v) after v.strip('-'), and catch ValueError"], 0,
        "What does '-3'.isdigit() return?",
        "isdigit() is False for '-3' (the minus isn't a digit) and raises AttributeError on the int 42. isinstance(v, int) rejects '42'. Stripping the minus turns -3 into 3, and an int has no strip(). Trying the conversion and catching the failure handles every case, and it's what validation libraries such as pydantic do for you. Note int(4.9) gives 4, so reject floats separately if that matters.",
        topic="type-checks", level=2,
        diagram="""
 def parse_qty(v):
     try:
         return int(v)
     except (TypeError, ValueError):
         return None
 "42" -> 42   42 -> 42   "-3" -> -3   "abc" -> None
""",
        analogy="Like server-side form validation: try to parse the field, and return a 400 if it doesn't parse."),
    fill("For `if val_loss < best_loss:` to count the very first epoch as an improvement, start with `best_loss = float(\"____\")` (a three-letter string).", "inf",
         "Every real loss must be smaller than it.",
         "float('inf') is bigger than any finite loss, so the first comparison is always True. Starting at 0 means nothing ever improves; "
         "starting at None makes < raise TypeError. For a metric you maximise, such as accuracy, start at float('-inf').",
         topic="ml-patterns", level=2),
    tf("For built-in types such as int and str, `a != b` always gives the same result as `not (a == b)`.", True,
       "Which method does each operator call, and can the two disagree for a built-in?",
       "For built-ins, != is exactly the negation of ==; even NaN agrees (nan != nan is True, nan == nan is False). "
       "A custom class can define __ne__ separately (by default it inverts __eq__), one more reason to keep __eq__ simple.",
       topic="comparisons", level=2),

    # ---------------------------------------------------------------- level 3
    mcq("`search(q)` returns `[]` when it ran and found nothing, and `None` when the search service failed. Which check alerts only on failure?",
        ["if results is None:", "if not results:", "if results == []:", "if len(results) == 0:"], 0,
        "Two empty-looking values mean two different things.",
        "`not results` is True for both [] and None, so every empty search would page someone. `is None` separates 'failed' from 'found nothing'. "
        "== [] and len() miss the failure (len(None) even raises TypeError). When a function's empty result and its error result are both falsy, test for the one you mean.",
        topic="truthiness", level=3,
        diagram="""
 value   not value   value is None
 []      True        False   <- ran, found nothing
 None    True        True    <- service failed
"""),
    mcq("This 'boolean' helper feeds a JSON API response. What's wrong with it?",
        ["It can return None or '' instead of False",
         "It raises KeyError when 'name' is missing",
         "It returns True when the name is too short",
         "It returns the name itself instead of True"], 0,
        "What does `and` return when its left side is falsy?",
        "`and` returns the first falsy operand itself, so the function hands back None (missing key) or '' (empty name), not False. "
        "json.dumps writes those as null and \"\", and a typed client breaks. Wrap the first part in bool(...) or write an explicit if. There's no KeyError: len() is never reached when the name is missing.",
        topic="logic-ops", level=3,
        code='def has_name(cfg):\n    return cfg.get("name") and len(cfg["name"]) > 2\n\nprint(repr(has_name({})), repr(has_name({"name": ""})))'),
    fill('`sorted(runs)` on a list of result dicts raises TypeError (\'<\' not supported). Fix it with `sorted(runs, ____=lambda r: r["acc"])`.', "key",
         "The keyword argument that tells sorted what to compare.",
         "Dicts have no ordering, so sorting them directly fails. key= turns each dict into something comparable, here its accuracy. "
         "Add reverse=True for best-first, or use max(runs, key=...) if you only need the winner.",
         topic="comparisons", level=3),
    tf("`float('inf') > 10**400` is True, even though 10**400 is too big to convert to a float.", True,
       "Does Python need to turn the int into a float before comparing?",
       "Mixed int/float comparisons are exact: the int isn't squeezed into a float (float(10**400) would raise OverflowError). Infinity is bigger than every finite number. "
       "That's why float('inf') is a safe 'nothing seen yet' starting value when you search for a minimum.",
       topic="comparisons", level=3),
    tf("`x is not None` means `x is (not None)`, so it compares x with True.", False,
       "Try x = 5: what should a None check say, and what would `x is True` say?",
       "`is not` and `not in` are operators in their own right. If it meant x is (not None), it would compare x with True, a completely different test. "
       "That's why `x is not None` is both correct and the PEP 8 style.",
       topic="identity", level=3),
    mcq("Which of these is valid Python?",
        ['key = lambda r: r["acc"] if r["acc"] is not None else 0.0',
         'key = lambda r: if r["acc"]: r["acc"] else: 0.0',
         'key = lambda r: return r["acc"] or 0.0',
         'key = lambda r: {if r["acc"] r["acc"] else 0.0}'], 0,
        "A lambda body must be a single expression.",
        "if blocks and return are statements, which a lambda can't contain. `a if c else b` IS an expression, so it fits in lambdas, comprehensions, default arguments and f-strings. "
        "That's the main reason the conditional expression exists.",
        topic="ternary", level=3),
    mcq("Tool calls that include a query never reach the second case. Why, and what's the fix?",
        ["The first case ignores extra keys, so put the specific case first",
         "The first case compares whole dicts, so add `**rest` to the second",
         "The first case reads one key per dict, so put the query key first",
         "The second case has no guard, so add `if q` at the end of its line"], 0,
        "Does {'tool': 'search'} require the dict to have ONLY that key?",
        "A mapping pattern succeeds when the listed keys are present; extra keys are ignored. So the general pattern swallows the specific one, and Python gives no warning "
        "(it only rejects an unreachable case after a bare-name capture). Order cases from most specific to most general.",
        topic="match-case", level=3,
        code='def route(msg):\n    match msg:\n        case {"tool": "search"}:\n            return "generic search"\n        case {"tool": "search", "query": q}:\n            return f"search {q}"\n    return "unknown"\n\nprint(route({"tool": "search", "query": "gpu"}))',
        analogy="Like registering a catch-all /users/* route before /users/:id/settings in a web router: the catch-all wins first.",
        diagram="""
 msg: {"tool": "search", "query": "gpu"}
 case {"tool": "search"}              -> match (extra key ok)
 case {"tool": "search", "query": q}  -> never tried
"""),
    mcq("A payment webhook does `match event[\"type\"]:` with cases for 'paid' and 'refunded' and no `case _:`. A new type 'disputed' starts arriving. What happens?",
        ["No case runs and no error appears, so the event is lost",
         "Python raises MatchError, so the webhook request fails",
         "The last case runs as a default, so it's treated as refunded",
         "Python raises SyntaxError, so the webhook never starts"], 0,
        "Think of an if/elif chain that has no else.",
        "Unlike exhaustive matches in Rust or Scala, a Python match with no matching case simply does nothing. In a payment webhook that's silent data loss. "
        "A final `case _: raise ValueError(f'unknown event {t}')` (or a logged warning) turns the surprise into a visible error.",
        topic="match-case", level=3,
        analogy="Like an API router with no 404 handler that quietly returns an empty 200 for unknown paths."),
    fill("Of `not`, `and` and `or`, the one that binds most tightly (is applied first) is ____.", "not",
         "It's the one that takes a single operand.",
         "The order is not, then and, then or (like unary minus, then *, then +). So `not a and b or c` means ((not a) and b) or c. "
         "All three bind looser than comparisons, which is why `not x == y` means not (x == y).",
         topic="precedence", level=3),
    mcq("You want to reject a batch of losses if it contains any NaN. Which check is right?",
        ["any(math.isnan(x) for x in batch)",
         "not all(batch)",
         'float("nan") in batch',
         'any(x == float("nan") for x in batch)'], 0,
        "Try each check on [0.0], and then on [float('nan')].",
        "all(batch) is False here only because of the 0.0; NaN itself is truthy, so that check flags valid zero losses and misses NaN. "
        "`float('nan') in batch` builds a new NaN object, and NaN == NaN is False, so it's never found; == float('nan') fails the same way. "
        "math.isnan (or torch.isnan(t).any() for tensors) is the reliable test.",
        topic="any-all", level=3,
        code='import math\nbatch = [0.4, float("nan"), 0.0]'),
    mcq("How would most reviewers restructure this handler?",
        ["Return early on each failure, then process",
         "Wrap the whole body in a single try/except",
         "Turn every else into an elif at that depth",
         "Fold all the checks into one long expression"], 0,
        "What makes it hard to read: the checks, or how deep they sit?",
        "These early returns are called guard clauses: if req is None: return 'no request'; if not req.get('user'): return 'no user'; ... then return 'process', un-nested at the end. Each rule sits next to its error result, and adding a new check doesn't push the main logic further right. It's the same early-return validation you'd write in an Express or FastAPI handler.",
        topic="if-structure", level=3,
        code='def handle(req):\n    if req is not None:\n        if req.get("user"):\n            if req.get("items"):\n                return "process"\n            else:\n                return "no items"\n        else:\n            return "no user"\n    else:\n        return "no request"\n\nprint(handle({"user": "a", "items": [1]}))',
        diagram="""
 nested ("arrow code"):     guard clauses:
 if a:                      if not a: return E1
     if b:                  if not b: return E2
         if c:              if not c: return E3
             work()         work()
"""),
    mcq("`add_tags(tags)` should accept one tag string or a list of tags. Why can't `isinstance(tags, Iterable)` tell the two apart?",
        ["A str is iterable too, one character at a time",
         "A str is Iterable only when it holds separators",
         "A list isn't Iterable until a loop has started",
         "An abstract class like Iterable accepts any object"], 0,
        "What does looping over 'gpu' give you?",
        "Strings are iterable, so 'gpu' passes the Iterable check and would be stored as three tags: 'g', 'p', 'u'. "
        "The standard pattern is `if isinstance(tags, str): tags = [tags]` before treating it as a collection. Pattern matching builds the same rule in: sequence patterns refuse str.",
        topic="type-checks", level=3,
        code='from collections.abc import Iterable\nprint(isinstance("gpu", Iterable), list("gpu"))'),
    mcq("Epochs are numbered from 0. You want to validate after every 5th epoch (the 5th, 10th, 15th...). Which condition is right?",
        ["(epoch + 1) % 5 == 0",
         "(epoch - 1) % 5 == 0",
         "epoch % 5 == 0",
         "epoch // 5 == 0"], 0,
        "In a 0-based loop, what is the number of the 5th epoch?",
        "The 5th epoch is epoch 4, so add 1 before the modulo. epoch % 5 == 0 fires at epochs 0, 5, 10, which are the 1st, 6th and 11th: once almost at the start, then always one epoch late. The same off-by-one shifts when checkpoints get saved.",
        topic="ml-patterns", level=3,
        diagram="""
 epoch:           0  1  2  3  4  5  6  7  8  9
 (epoch+1)%5==0:              Y              Y
 epoch%5==0:      Y              Y
"""),
    mcq("Early-stopping code written for loss (`if metric < best: best = metric; save()`) is reused to monitor validation accuracy. What happens?",
        ["It keeps the worst checkpoint, as each drop looks like progress",
         "It raises TypeError, as accuracy and loss have different types",
         "It works as before, as both metrics are ordinary float values",
         "It stops after one epoch, as accuracy starts out below 1.0"], 0,
        "Is a smaller accuracy better?",
        "The comparison direction encodes what 'better' means. For loss lower is better; for accuracy, F1 or AUC higher is better, so flip it to `metric > best`. Keras and PyTorch Lightning callbacks take mode='min' / 'max' for exactly this reason, and best must then start at float('-inf') instead of float('inf').",
        topic="ml-patterns", level=3),

    # ---------------------------------------------------------------- level 4
    mcq("Why is this 'sorted' list not sorted at all, with no error raised?",
        ["Both < and > are False with NaN, so the order breaks down",
         "NaN counts as 0 in comparisons, so it is moved to the front",
         "NaN is removed before sorting, then put back where it was",
         "Only strings are checked for order; floats are left as they are"], 0,
        "Is nan < 1? Is 1 < nan?",
        "Sorting assumes that for any a and b, either a < b, b < a, or they're equivalent. NaN looks 'equivalent' to everything, yet 1 < 3, so the algorithm makes inconsistent decisions: "
        "here the output is [3, nan, 1, 2]. A NaN metric can scramble a leaderboard without a crash. Filter with math.isnan first, or sort with key=lambda x: (math.isnan(x), x) to push NaNs to the end.",
        topic="comparisons", level=4,
        code='vals = [3, float("nan"), 1, 2]\nprint(sorted(vals))',
        diagram="""
 3 < nan? False   nan < 3? False   -> "equivalent"
 1 < nan? False   nan < 1? False   -> "equivalent"
 but 1 < 3 is True -> no consistent order exists
"""),
    tf("If a class defines only `__lt__`, then `b > a` raises TypeError for two of its instances.", False,
       "What does Python try when the left operand can't answer?",
       "For b > a Python first tries b.__gt__(a); the inherited default returns NotImplemented, so it tries the reflection a.__lt__(b). That's why __lt__ alone is enough for sorted() and max(). "
       "It does NOT give you <= or >= (those raise TypeError): use functools.total_ordering to fill in the rest.",
       topic="comparisons", level=4),
    mcq("Why does this print True even though `b.__bool__` returns False?",
        ["bool() looks for __bool__ on the class, not on the instance",
         "bool() calls __bool__ only if the class has __len__ as well",
         "bool() gives up without an error if __bool__ takes no self",
         "bool() keeps the answer it had when the object was created"], 0,
        "Compare writing __bool__ in the class body with attaching it to b afterwards.",
        "Implicit calls such as bool(x), len(x), x + y and hash(x) look the dunder up on type(x) and skip the instance dict. That's faster and keeps every instance of a class consistent. "
        "To change truthiness, define __bool__ (or __len__) in the class body. The same rule is why monkey-patching obj.__len__ on one object does nothing.",
        topic="truthiness", level=4,
        code='class Batch:\n    pass\n\nb = Batch()\nb.__bool__ = lambda: False\nprint(bool(b))',
        diagram="""
 bool(b)
   -> type(b).__bool__ ?   not on Batch
   -> type(b).__len__  ?   not on Batch
   -> True (default)
 b.__dict__["__bool__"]    never consulted
"""),
    mcq("A helper checks `if ok is True:` and silently skips every result computed with NumPy. Why?",
        ["The result is a NumPy bool, not Python's own True object",
         "The result is the string 'True', which is never a bool",
         "The result is a one-item array, which can't equal True",
         "The result is falsy, whatever the two numbers may be"], 0,
        "Two things can print the same text. What more does `is` ask for?",
        "np.True_ prints as True (and in NumPy 2 its class is even named 'bool'), but it isn't the Python singleton True, so `is True` is False. Plain truthiness and == True both work. The same goes for values from pandas and PyTorch: `is` is only safe for None and your own sentinels. Write `if ok:` or `if bool(ok):` instead.",
        topic="identity", level=4,
        code='import numpy as np\nscores = np.array([0.9, 0.4])\nok = scores[0] > 0.5\nprint(ok, type(ok).__name__, ok is True)',
        analogy="Like two passports with the same name and photo issued by different countries: equal for most purposes, but not the same document."),
    mcq("This works, but changing the case to `case Point(0, y):` raises TypeError when the match runs. What makes positional sub-patterns work?",
        ["A `__match_args__` tuple on the class",
         "An `__eq__` method written on the class",
         "A `tuple` base class above the class",
         "A `__slots__` tuple on the class"], 0,
        "How would Python know that position 0 means .x?",
        "Keyword sub-patterns just read attributes. Positional ones need the class to declare an order: `__match_args__ = ('x', 'y')`. Without it you get "
        "'Point() accepts 0 positional sub-patterns (2 given)'. @dataclass and namedtuple set __match_args__ from their fields, which is why they work out of the box.",
        topic="match-case", level=4,
        code='class Point:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n\ndef where(p):\n    match p:\n        case Point(x=0, y=y):\n            return f"y-axis {y}"\n    return "other"\n\nprint(where(Point(0, 5)))'),
    tf("The pattern `case {}:` matches only an empty dict.", False,
       "A mapping pattern checks that the keys it lists are present.",
       "With no keys listed there's nothing to check, so `case {}:` matches every mapping, empty or not. To match only an empty dict add a guard, "
       "e.g. `case {} if len(event) == 0:`. Easy to miss when routing JSON payloads, because the 'empty' case quietly catches everything below it.",
       topic="match-case", level=4),
    mcq("How does Python group the last assignment?",
        ["(cached or compute()) if use_cache else None",
         "cached or (compute() if use_cache else None)",
         "(cached or compute() if use_cache) else None",
         "It's a SyntaxError without brackets"], 0,
        "Which sits lower in the precedence table: `or`, or `if ... else`?",
        "`a if c else b` is the loosest operator apart from lambda and :=, so the whole `or` on its left becomes the 'true' branch. use_cache is False, so value is None even though cached holds 'hit'; grouping it as `cached or (...)` would give 'hit'. Add brackets whenever a conditional expression meets and/or.",
        topic="precedence", level=4,
        code='cached, use_cache = "hit", False\n\ndef compute():\n    return 5\n\nvalue = cached or compute() if use_cache else None\nprint(value)',
        diagram="""
 cached or compute() if use_cache else None
 '-- true branch --'    '- test -'    '-else-'
 = (cached or compute()) if use_cache else None
"""),
    tf("For a 2-D NumPy array `m`, the built-in `any(m)` checks every element, just like `m.any()`.", False,
       "What does iterating over a 2-D array give you?",
       "Built-in any() iterates the first axis, so it receives whole rows and calls bool(row), which raises ValueError for rows with more than one element. "
       "m.any() (or np.any(m)) reduces over every element in C. On arrays, prefer the array method over Python's any/all: correct for any shape and much faster.",
       topic="any-all", level=4),
    mcq("A validator runs `isinstance(value, list[int])` to check a list of ids. What happens?",
        ["It raises TypeError, as list[int] isn't accepted",
         "It returns True only if every item is an int",
         "It returns True for any list, whatever it holds",
         "It returns False for any list, whatever it holds"], 0,
        "Type hints and runtime checks live in different worlds.",
        "list[int] is a hint for static type checkers; at runtime isinstance raises 'argument 2 cannot be a parameterized generic'. "
        "Write isinstance(value, list) and all(isinstance(i, int) and not isinstance(i, bool) for i in value), or let pydantic validate against the annotation.",
        topic="type-checks", level=4,
        analogy="Like TypeScript types: they guide the compiler but vanish at runtime, so the server still has to validate the JSON it receives."),
    mcq("A model-serving endpoint must reject invalid probabilities. Which guard also rejects NaN?",
        ["if not 0 <= p <= 1: raise ValueError(...)",
         "if p < 0 or p > 1: raise ValueError(...)",
         "if p is None: raise ValueError(...)",
         "if not p: raise ValueError(...)"], 0,
        "What does any < or <= with NaN give? Put that into each guard.",
        "Every <, <=, > or >= with NaN is False. 'p < 0 or p > 1' asks 'is it invalid?', NaN answers no, and it gets through. 'not (0 <= p <= 1)' asks 'is it valid?', NaN answers no, and it's rejected. Describe the valid range (an allow-list) and add math.isnan when you want a clearer error. `not p` misses NaN because NaN is truthy.",
        topic="ml-patterns", level=4,
        diagram="""
 p = nan
 p < 0 or p > 1     -> False or False -> passes  (bad)
 not (0 <= p <= 1)  -> not False      -> rejected (good)
"""),

    # ---- round 3 pass 2: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("What type of value does a comparison such as `3 > 2` produce?",
        ["bool (True or False)", "int (1 or 0)", "str ('True' or 'False')", "None, because it only checks"], 0,
        "It's the type of value an `if` is happiest with.",
        "Every comparison gives a bool: True or False. bool happens to be a subclass of int, which is why True + True is 2, "
        "but type(3 > 2) is bool, not int. Knowing this helps when you store a check in a variable, e.g. `is_better = val_loss < best`.",
        topic="comparisons", level=1),
    tf("An empty dict `{}` is falsy, so `if {}:` skips its block.", True,
       "How does Python decide the truth value of a container?",
       "Empty dicts, lists, tuples, sets and strings are all falsy. That's why `if config:` is a quick way to check that a loaded config isn't empty. "
       "The catch: a dict like {'debug': False} is truthy, because it has one key, even though the value inside is False.",
       topic="truthiness", level=1,
       analogy="Like checking whether a box has anything in it, not whether the thing in it is worth anything."),
    mcq("Training should stop when the epoch count reaches `max_epochs` OR the loss drops below 0.01. Which line is right?",
        ["if epoch >= max_epochs or loss < 0.01:",
         "if epoch >= max_epochs and loss < 0.01:",
         "if epoch >= max_epochs || loss < 0.01:",
         "if (epoch >= max_epochs, loss < 0.01):"], 0,
        "Either reason is enough on its own.",
        "`or` is True when at least one side is True, so either condition stops training. `and` would wait for both, so a run that never "
        "reaches 0.01 keeps training past max_epochs. `||` is JS/Java syntax and a SyntaxError in Python; a tuple of two bools is always truthy.",
        topic="logic-ops", level=1),
    mcq("In an `if / elif / else` chain, when does the `else` block run?",
        ["Only when none of the conditions above it were True",
         "Always, after the if block has run",
         "When the last elif is False, even if an earlier one was True",
         "Only when the if condition raises an error"], 0,
        "Say the whole chain aloud with 'otherwise' in place of else.",
        "Python checks the if, then each elif, and runs the first True one. else runs only when every one of them was False. "
        "It is not a 'finally' that always runs, and it has nothing to do with errors (that's try/except).",
        topic="if-structure", level=1,
        diagram="""
 if A:    -> A true?            run, done
 elif B:  -> A false, B true?   run, done
 else:    -> A false, B false   run
"""),
    tf("You can put an `elif` after the `else` in the same if-chain.", False,
       "Read an if-chain from the top: when does `else` get its turn?",
       "else must come last: it already catches every remaining case, so an elif after it could never run, and Python reports a SyntaxError. "
       "The order is always: one if, any number of elif, then at most one else.",
       topic="if-structure", level=1),
    fill("To run a block only when `x` holds a real value (not None), write `if x is ____ None:`.", "not",
         "Two words that work as one operator.",
         "`is not` is a single operator meaning 'is a different object from'. `x is not None` is the PEP 8 spelling; it reads better than `not x is None` "
         "and, unlike `if x:`, it still lets 0 and empty strings through.",
         topic="identity", level=1),
    tf("`if accuracy >= 0.9:` skips its block when accuracy is exactly 0.9.", False,
       "Read >= aloud.",
       ">= means 'greater than or equal to', so the exact threshold value passes. With > it would not. Whether the boundary passes is a real decision "
       "in ML code: a 'must beat 0.9' rule and an 'at least 0.9' rule treat a 0.9 run differently, so say which you mean.",
       topic="ml-patterns", level=1),
    mcq("Which line checks whether `x` is a string?",
        ["isinstance(x, str)",
         "isinstance(str, x)",
         "x.isinstance(str)",
         "type(x) = str"], 0,
        "A check should not assign anything. And which comes first, value or type?",
        "isinstance(value, type) is the standard check: the value first, then the type. Swapped, isinstance(str, x) raises TypeError when x is a string. It's a built-in function, not a method of x, and `type(x) = str` is an assignment (SyntaxError).",
        topic="type-checks", level=1,
        analogy="Like `typeof x === 'string'` in JavaScript, but it also accepts subclasses of str."),
    fill("`____(score > 0.9 for score in scores)` is True if at least one score is above 0.9.", "any",
         "'Is there at least one?' in three letters.",
         "any() returns True as soon as it sees one truthy item; all() needs every item to be truthy. "
         "So any(...) answers 'did any run beat 0.9?' and all(...) answers 'did every run beat 0.9?'.",
         topic="any-all", level=1),
    mcq("In a `match` statement, what does `case _:` do?",
        ["Matches any value not matched so far",
         "Matches None or a missing value",
         "Matches an empty string or list",
         "Leaves the match without a result"], 0,
        "What does the name _ usually tell a reader about a value?",
        "`_` matches anything and binds nothing, so as the last case it works like `default:` in a JS or Java switch. "
        "Without it, a value that matches no case is silently ignored, with no error.",
        topic="match-case", level=1),

    # ---------------------------------------------------------------- level 2
    mcq("Which is the clearest way to write `x == 1 or x == 2 or x == 3`?",
        ["x in (1, 2, 3)", "x == (1 or 2 or 3)", "x == 1 or 2 or 3", "x in range(3)"], 0,
        "Test each one with x = 3, x = 0 and x = 7.",
        "`in` checks membership in one step. `1 or 2 or 3` evaluates to 1, so x == (1 or 2 or 3) only tests 1. `x == 1 or 2 or 3` is always truthy, "
        "because the bare 2 counts as True. range(3) is 0, 1, 2, so it misses 3 and accepts 0.",
        topic="comparisons", level=2,
        diagram="""
 x == (1 or 2 or 3)  ->  x == 1          (or returns 1)
 x == 1 or 2 or 3    ->  False or 2 -> 2 (always truthy)
 x in (1, 2, 3)      ->  checks each     (what you meant)
"""),
    mcq("`find_index(items, target)` returns the position of a match (which can be 0) or None if there is none. Which caller check is correct?",
        ["if idx is not None:", "if idx:", "if idx > 0:", "if idx != False:"], 0,
        "What happens when the match is the very first item?",
        "A match at position 0 gives idx = 0, which is falsy, so `if idx:` and `idx > 0` both treat a real match as 'not found'. "
        "`idx != False` is also wrong, because 0 == False. Only `is not None` separates 'found at 0' from 'not found'. str.find avoids this by returning -1 instead.",
        topic="truthiness", level=2),
    mcq("`name = user_input or 'anonymous'`. When does `name` become 'anonymous'?",
        ["When user_input is any falsy value",
         "When user_input is None, but not ''",
         "When user_input is an undefined name",
         "When user_input is not a string"], 0,
        "`or` hands back one of its two operands.",
        "`a or b` returns a if a is truthy, otherwise b. So any falsy input (None, '', 0, []) falls back to the default, and an undefined name still raises NameError. That's fine for names, but wrong for values where 0 or '' are legitimate; use `x if x is not None else default` there.",
        topic="logic-ops", level=2,
        diagram="""
 user_input  -> truthy?  yes -> name = user_input
                         no  -> name = 'anonymous'
 falsy: None  ''  0  0.0  []  {}
"""),
    mcq("What is a conditional expression (`a if cond else b`) best used for?",
        ["Choosing between two values in an assignment",
         "Running one of two blocks of several statements",
         "Shortening a long if/elif chain to save lines",
         "Repeating a step until a condition turns False"], 0,
        "How does an expression differ from a statement?",
        "It produces a value, so use it when the only difference between the branches is the value, in an assignment or an argument, e.g. `device = 'cuda' if has_gpu else 'cpu'`. Statements (loops, multiple assignments, raising) belong in a normal if block, and nested one-liners for long chains are harder to read than elif.",
        topic="ternary", level=2,
        analogy="Like `cond ? a : b` in JS or Java: great inside an expression, painful when stretched to do real work."),
    tf("`match` can only compare a value against int and string literals, like a C `switch`.", False,
       "Think about the shapes of data a case pattern might describe.",
       "Structural pattern matching also destructures: sequence patterns like [x, *rest], mapping patterns like {'type': 'click'}, "
       "class patterns like Point(x=0), plus | alternatives and `if` guards. That's what makes it useful for routing JSON events, not just status codes.",
       topic="match-case", level=2),
    fill("`not a == b` works, but the clearer spelling of the same test is `a ____ b`.", "!=",
         "There's a dedicated 'not equal' operator.",
         "== binds tighter than not, so `not a == b` is `not (a == b)`. a != b says the same thing directly, and readers don't have to "
         "think about precedence. For None, the equivalent is `x is not None`.",
         topic="precedence", level=2),
    mcq("Before training, you want to check that every key in `REQUIRED = ['lr', 'epochs', 'batch_size']` is present in `cfg`. Which line does that?",
        ["all(k in cfg for k in REQUIRED)",
         "any(k in cfg for k in REQUIRED)",
         "REQUIRED in cfg",
         "all(cfg)"], 0,
        "Every required key, not just some of them.",
        "all() over a generator checks each key and stops at the first missing one. any() passes if just one key is there. `REQUIRED in cfg` asks whether the "
        "list itself is a key, which raises TypeError because lists are unhashable. all(cfg) checks the keys' truthiness. set(REQUIRED) <= cfg.keys() also works.",
        topic="any-all", level=2),
    mcq("What does `continue` do here?",
        ["Skips to the next batch in the loop",
         "Ends the loop at the first None",
         "Restarts the loop from the first batch",
         "Goes on to the print line, like pass"], 0,
        "What should happen to [3], the batch after the None?",
        "`continue` jumps straight to the next iteration, so bad batches are skipped and training goes on. `break` would end the loop and `pass` would do nothing, "
        "letting the None batch reach the training code. Guard + continue keeps the main path un-nested.",
        topic="if-structure", level=2,
        code='batches = [[1, 2], None, [3]]\nfor batch in batches:\n    if batch is None:\n        continue\n    print("train on", batch)',
        diagram="""
 batch [1, 2] -> guard no  -> train
 batch None   -> guard yes -> continue (skip)
 batch [3]    -> guard no  -> train
"""),
    mcq("A string from a CSV, such as '3.5', '-2' or 'n/a', should become a float when it can. Which check handles all of these?",
        ["Call float(s) and catch ValueError",
         "Call float(s) if s.isdigit() is True",
         "Call float(s) if s contains a dot",
         "Call float(s) if s is a float already"], 0,
        "Run each check on '-2' and on '3.5'.",
        "isdigit() is False for '3.5' and '-2' (the dot and minus aren't digits), looking for a dot misses '-2', and isinstance(s, float) is False because s is a str. Trying the conversion and catching ValueError is the reliable test, and it's the Python 'easier to ask forgiveness' style.",
        topic="type-checks", level=2,
        analogy="Like calling an API and handling a 400 response, instead of re-implementing all of the server's validation rules on the client."),
    tf("`probs > 0.5` on a NumPy array gives a single True or False for the whole array.", False,
       "What would you need in order to pick out only the rows above 0.5?",
       "Comparisons on arrays are vectorised: np.array([0.2, 0.7]) > 0.5 gives array([False, True]). That mask can pick rows, be summed to count "
       "positives, or be turned into labels with .astype(int). What it can't do is sit directly in an `if`, which needs a single True/False.",
       topic="ml-patterns", level=2),

    # ---------------------------------------------------------------- level 3
    mcq("Rank experiment runs by highest accuracy, breaking ties by lowest loss. Which sort key does it?",
        ["sorted(runs, key=lambda r: (-r['acc'], r['loss']))",
         "sorted(runs, key=lambda r: (r['acc'], r['loss']), reverse=True)",
         "sorted(runs, key=lambda r: r['acc'] - r['loss'])",
         "sorted(runs, key=lambda r: (r['loss'], -r['acc']))"], 0,
        "Tuples compare element by element, and reverse=True flips every element.",
        "A tuple key compares acc first and only looks at loss on a tie. Negating acc gives 'highest first' while loss stays 'lowest first'. reverse=True flips both, so ties end up with the HIGHEST loss first. Subtracting mixes two scales into one number, and putting loss first in the tuple ranks by loss.",
        topic="comparisons", level=3,
        diagram="""
 key = (-acc, loss)
 run A: (-0.91, 0.30)
 run B: (-0.91, 0.25)   tie on -acc -> compare loss
 run C: (-0.88, 0.10)
 order: B, A, C
"""),
    tf("`1 == 1.0 == True` evaluates to True.", True,
       "Expand the chain into two comparisons joined by `and`.",
       "The chain means (1 == 1.0) and (1.0 == True). int, float and bool compare by numeric value, and True is 1, so both parts are True. "
       "It's also why 1, 1.0 and True collide as the same dict key or set member.",
       topic="comparisons", level=3),
    mcq("Which condition is equivalent to `not (is_valid and is_ready)`?",
        ["not is_valid or not is_ready",
         "not is_valid and not is_ready",
         "is_valid or is_ready",
         "not is_valid and is_ready"], 0,
        "If 'both' is false, what is the least that must have gone wrong?",
        "'Not both' is True when at least one is missing: not (a and b) == (not a) or (not b). The tempting `not a and not b` means 'neither', "
        "which is stricter. Getting this wrong in a guard clause lets half-ready jobs run, or blocks jobs that are almost ready.",
        topic="logic-ops", level=3,
        diagram="""
 a  b  | not(a and b) | not a or not b | not a and not b
 T  T  |     F        |      F         |      F
 T  F  |     T        |      T         |      F   <- differs
 F  T  |     T        |      T         |      F   <- differs
 F  F  |     T        |      T         |      T
"""),
    fill("An `__eq__` that doesn't know how to compare with the other object's type should return ____, so Python can try the other operand instead.", "NotImplemented",
         "A built-in constant, not an exception.",
         "Returning NotImplemented (not raising NotImplementedError, and not returning False) tells Python to try other.__eq__(self). "
         "If both sides give up, == falls back to identity. Returning False directly blocks the other class from ever answering.",
         topic="comparisons", level=3),
    mcq("A reviewer flags `print('saved') if ok else print('skipped')`. Why?",
        ["It uses an expression just for its side effects",
         "It puts print in an expression, a SyntaxError",
         "It runs both print calls, whatever ok holds",
         "It prints None as well, after the message"], 0,
        "It works. The problem is what it's for.",
        "The code runs and only one print fires, but the expression builds a value (None) that's thrown away. A conditional expression is for choosing a value; when each branch does something, a two-line if/else says so more clearly and is easier to debug and extend.",
        topic="ternary", level=3,
        analogy="Like using a JS ternary as a statement: `ok ? save() : skip();`. Linters flag it there too."),
    mcq("What is the difference between `case [x, y]:` and `case (x, y):`?",
        ["They are the same: each matches a 2-item list or tuple",
         "The first matches a list only, the second a tuple only",
         "The first needs exactly 2 items, the second at least 2",
         "The first binds x and y, the second compares with them"], 0,
        "Do brackets in a pattern name a type, the way list(...) does?",
        "Square and round brackets mean the same in patterns: a sequence of that length (str and bytes excluded). To insist on a type, use a class pattern: "
        "`case list([x, y]):` or `case tuple((x, y)):`. Easy to trip on when JSON turns tuples into lists, which still match either way.",
        topic="match-case", level=3,
        code='def kind(p):\n    match p:\n        case [x, y]:\n            return "square"\n        case (x, y):\n            return "round"\n    return "no match"\n\nprint(kind((1, 2)))'),
    tf("In `case 'a' | 'b' as letter:`, the name `letter` is bound to whichever alternative matched.", True,
       "What does `as` give a name to here?",
       "The | alternatives are tried left to right, and `as` captures the subject value that matched, so letter is 'a' or 'b'. "
       "Handy when routing a few aliases to one branch and still needing to know which one came in.",
       topic="match-case", level=3,
       code='match "b":\n    case "a" | "b" as letter:\n        print(letter)'),
    mcq("`scores` may be an empty list. Which threshold check never raises?",
        ["any(s > 0.9 for s in scores)",
         "max(scores) > 0.9",
         "sorted(scores)[-1] > 0.9",
         "scores[0] > 0.9 or max(scores[1:]) > 0.9"], 0,
        "What does max() do with nothing to compare?",
        "max([]) raises ValueError and indexing an empty list raises IndexError. any() over an empty iterable just returns False. If you do want max, "
        "pass a default: max(scores, default=0.0) > 0.9. An evaluation step that crashes on an empty validation split is a common late-night bug.",
        topic="any-all", level=3),
    mcq("When can nested `if a:` / `    if b:` / `        do()` be safely merged into `if a and b:` / `    do()`?",
        ["When there is no elif or else, and no code between the ifs",
         "When a and b are both bools, and neither calls a function",
         "When a is cheaper to test than b, so it should come first",
         "When b doesn't depend on a, so the order makes no difference"], 0,
        "Picture where an else would attach in each version.",
        "With no else branches, both forms run do() only when a and b are true, and `and` short-circuits just like the nested if. "
        "An else on the inner if (a true, b false) or code between the two ifs has nowhere to go after the merge, so check for those first.",
        topic="if-structure", level=3,
        diagram="""
 if a:              if a and b:
     if b:              do()
         do()
     else:          <- 'a but not b' path
         log()         has nowhere to go
"""),
    tf("`isinstance(np.float64(1.0), float)` is True, but `isinstance(np.float32(1.0), float)` is False.", True,
       "How is each NumPy float type related to Python's float class?",
       "np.float64 subclasses Python's float (both are 64-bit doubles); np.float32 doesn't. A validator using isinstance(x, float) accepts one and rejects "
       "the other, which bites when a model switches to float32. Accept both with isinstance(x, (float, np.floating)), or convert with float(x) first.",
       topic="type-checks", level=3,
       code='import numpy as np\nprint(isinstance(np.float64(1.0), float), isinstance(np.float32(1.0), float))'),
    mcq("A training loop must stop when the loss is NaN or infinite. Which guard catches both?",
        ["if not math.isfinite(loss): stop()",
         "if math.isnan(loss): stop()",
         "if abs(loss) == math.inf: stop()",
         "if loss > 1e9: stop()"], 0,
        "List the odd values a broken loss can take, then test each guard on them.",
        "math.isfinite is False for nan, inf and -inf. isnan only catches NaN (like the `loss != loss` trick), `abs(loss) == math.inf` only catches the infinities, and `loss > 1e9` misses NaN (<, > and == with NaN are all False) and -inf. Exploding losses usually go inf first and NaN a step later, so isfinite stops the run earlier.",
        topic="ml-patterns", level=3,
        analogy="Like a health check that fails on both 'no response' and 'response time is infinite', not just one of them."),

    # ---------------------------------------------------------------- level 4
    mcq("Both classes' `__eq__` return NotImplemented. What do `a == b` and `a < b` do?",
        ["a == b is False; a < b raises TypeError",
         "a == b raises TypeError; a < b is False",
         "a == b is NotImplemented; a < b is False",
         "a == b raises TypeError; so does a < b"], 0,
        "Equality and ordering have different last resorts.",
        "For ==, Python tries a.__eq__(b), then the reflected b.__eq__(a); if both return NotImplemented it falls back to `a is b`. "
        "Ordering has no sensible default, so after __lt__ and the reflected __gt__ both give up you get TypeError. That's why `x == y` never fails "
        "between unrelated types but sorting a mixed list does.",
        topic="comparisons", level=4,
        code='class A:\n    def __eq__(self, other):\n        return NotImplemented\n\nclass B:\n    def __eq__(self, other):\n        return NotImplemented\n\na, b = A(), B()\nprint(a == b, a == a)',
        diagram="""
 a == b:  a.__eq__(b) -> NotImplemented
          b.__eq__(a) -> NotImplemented
          fallback: a is b -> False
 a < b:   a.__lt__(b) -> NotImplemented
          b.__gt__(a) -> NotImplemented
          fallback: none -> TypeError
"""),
    mcq("Both objects count their `__bool__` calls. After `if a and b: pass`, how many times was each called?",
        ["a once, b once",
         "a once, b twice",
         "a twice, b once",
         "a once, b never"], 0,
        "Does the `if` need the value of `a and b`, or just where to jump next?",
        "In an if, CPython never builds the value of `a and b`: it compiles to two conditional jumps, so it tests a, jumps away if false, then tests b. Each __bool__ runs exactly once. In `x = a and b` it would be different: b is returned untested, and a later `if x:` tests it. This matters when __bool__ is costly, e.g. a lazy result that has to query a database or sync a GPU to answer.",
        topic="logic-ops", level=4,
        code='calls = {"a": 0, "b": 0}\n\nclass C:\n    def __init__(self, k):\n        self.k = k\n    def __bool__(self):\n        calls[self.k] += 1\n        return True\n\na, b = C("a"), C("b")\nif a and b:\n    pass\nprint(calls)'),
    tf("In CPython, `tuple() is tuple()` is True.", True,
       "`is` asks about one object. Does CPython need to build a new empty tuple each time?",
       "CPython keeps a single empty tuple and hands it out every time, so both calls return the same object. It's an implementation detail, like small-int "
       "caching: other interpreters may differ, and code should compare tuples with ==. Interviewers use it to check you know `is` tests identity, not value.",
       topic="identity", level=4),
    tf("Matching `case {'x': v}:` against a `defaultdict(int)` that has no key 'x' quietly inserts 'x' with the value 0.", False,
       "How would a mapping pattern read a key from the object?",
       "Mapping patterns use the mapping's get() method, which never calls defaultdict's default_factory, so the pattern simply fails and the dict stays "
       "empty. By contrast `if d['x'] == 0:` would insert the key. Good news for routing over defaultdict-based configs: matching has no side effects.",
       topic="match-case", level=4,
       code='from collections import defaultdict\n\nd = defaultdict(int)\nmatch d:\n    case {"x": v}:\n        print("matched", v)\n    case _:\n        print("no match", dict(d))'),
    mcq("Why is `if flag == not other:` a SyntaxError?",
        ["`not` binds more loosely than ==, so it can't follow == directly",
         "`not` is a function, so its argument has to be put in brackets",
         "`==` compares values, so it can't have a bool on its right side",
         "`==` and `not` have equal precedence, so Python can't pick one"], 0,
        "Where does `not` sit in the precedence table compared with comparisons?",
        "The grammar puts `not` below the comparison operators, so after == the parser expects an operand with higher precedence and finds `not`. Brackets fix it: `flag == (not other)`. For two real bools, `flag != other` is the cleaner form; with truthy non-bool values the two aren't the same, so be explicit.",
        topic="precedence", level=4),
    fill("any() and all() always return a bool. To get the first truthy item itself, write `____((v for v in items if v), None)`.", "next",
         "The built-in that pulls one item out of an iterator.",
         "next(generator, default) returns the first item the generator produces, or the default if it's empty, and stops there: the same short-circuit as any(). "
         "`or` chains also return the item, but only for a fixed number of operands.",
         topic="any-all", level=4),
    mcq("Inside a GPU training loop, `if loss < best_loss:` works but makes each step noticeably slower. Why?",
        ["Python has to wait for the GPU to finish to get a bool",
         "Python has to copy all the model's weights to the CPU",
         "Python has to run a second backward pass for the loss",
         "Python has to turn both tensors into strings to compare"], 0,
        "What is the GPU still doing when Python reaches the `if`?",
        "CUDA kernels are queued and run in the background, and Python races ahead. An `if` needs a real True/False, so bool(tensor) blocks until the loss is "
        "computed and copied back: a sync point every step. Compare less often (e.g. once per epoch), or keep the bookkeeping on the GPU with torch.minimum and check it later.",
        topic="ml-patterns", level=4,
        analogy="Like awaiting every network call inside a loop instead of firing them all and awaiting once at the end.",
        diagram="""
 CPU: launch fwd | launch bwd | if loss < best: WAIT......| next
 GPU:   [ fwd ........ ][ bwd ........ ]   -> value ready
                                     sync point ^
"""),
    fill("`isinstance(model, Predictor)` raises TypeError for a plain typing.Protocol. Decorating the protocol with `@typing.____` makes the check work.", "runtime_checkable",
         "The decorator name says when the check can happen.",
         "Protocols are for static type checkers; @runtime_checkable adds an isinstance check. It only tests that the methods exist, not their signatures, "
         "so an object with predict(self) passes a protocol that declares predict(self, x). Treat it as a duck-typing hint, not full validation.",
         topic="type-checks", level=4),
    mcq("Why shouldn't an API handler validate user input with `assert payload['k'] > 0`?",
        ["Running Python with -O removes it, so the check is gone",
         "It runs only in test files, so the API module skips it",
         "It accepts only bools, so a comparison raises TypeError",
         "It returns False on failure, so the handler carries on"], 0,
        "Asserts are a debugging aid. What could follow from that in production?",
        "`python -O` sets __debug__ to False and strips every assert statement, so the guard never runs. Use an explicit `if not ...: raise ValueError(...)` "
        "(or HTTP 400) for input checks, and keep assert for internal invariants that should never fail, such as tensor shapes in your own code.",
        topic="if-structure", level=4,
        analogy="Like validation that only exists in the dev build: production traffic goes straight past it."),

    # ---- round 3 pass 5: conceptual mcq/tf/fill
    mcq("Which operator means 'less than or equal to'?",
        ["<=", "=<", "<==", "<>"], 0,
        "It follows the same pattern as the operator for 'greater than or equal to'.",
        "Python writes the symbols in the order you say them: `<=` and `>=`. `=<` is a SyntaxError, and `<>` was Python 2's old spelling of `!=`, "
        "removed in Python 3. You'll meet `<=` in checks such as `if epoch <= warmup_epochs:`.",
        topic="comparisons", level=1),
    tf("An `if` condition doesn't have to be True or False: Python also accepts a number, a string or a list and decides by whether it is truthy.", True,
       "What does `if` do with the value you give it?",
       "`if` calls bool() on whatever it gets. 0, '', [], {} and None count as False; most other values count as True. "
       "That's why `if losses:` is the normal way to ask 'did we record any losses yet?'. No cast or `.length` check is needed.",
       topic="truthiness", level=1,
       analogy="Like JavaScript's `if (value)` habit, with one twist: in JS an empty array `[]` is truthy, in Python an empty list is falsy."),
    mcq("A pixel value `x` must be rejected if it is outside 0..255. Which condition is True for the bad values?",
        ["x < 0 or x > 255", "x < 0 and x > 255", "0 <= x <= 255", "not x < 0 or x > 255"], 0,
        "Can one number be below 0 and above 255 at the same time?",
        "A bad value is too small OR too big. With `and`, both would have to hold at once, which no number can do, so nothing is ever rejected. `0 <= x <= 255` is the opposite test: it is True for the good values. `not x < 0 or x > 255` reads as `(not x < 0) or x > 255`, which is True for every x from 0 up.",
        topic="logic-ops", level=1,
        diagram="""
   bad    |        good         |    bad
 <--------0=====================255-------->
  x < 0      0 <= x <= 255          x > 255
"""),
    fill("A block can't be empty. To leave an `if` block with nothing in it for now, write the keyword ____ inside it.", "pass",
         "It tells Python 'nothing to do here, move on'.",
         "`if debug:` followed by an indented `pass` is valid; a block with nothing in it is an IndentationError. A comment alone doesn't count, "
         "because comments aren't statements. Handy while sketching code, e.g. a TODO branch in a training loop.",
         topic="if-structure", level=1),
    fill("In a `match command:` statement, each pattern to try starts with the keyword ____.", "case",
         "It's the same word a C or JS switch uses for its branches.",
         "`match` names the value and each `case` gives a pattern. Python tries them top to bottom and runs only the first one that matches, "
         "so there is no `break` to forget like in a C or JS switch.",
         topic="match-case", level=1),
    tf("`a == b` asks whether two values are equal, while `a is b` asks whether both names refer to the very same object.", True,
       "Two separate lists can hold the same numbers.",
       "Two separate lists [1, 2] are equal (`==` is True) but are two objects (`is` is False). Use `==` for values and `is` mainly for None. "
       "Mixing them up gives bugs that appear only for some values, because CPython happens to share small ints and short strings.",
       topic="identity", level=1,
       diagram="""
 a --> [1, 2]        a == b  -> True   same contents
 b --> [1, 2]        a is b  -> False  two objects

 c --> [1, 2] <-- d  c is d  -> True   one object
"""),
    mcq("`all(acc > 0.7 for acc in fold_accs)` is True when...",
        ["every fold's accuracy is above 0.7",
         "at least one fold's accuracy is above 0.7",
         "the average accuracy is above 0.7",
         "the last fold's accuracy is above 0.7"], 0,
        "How does all() differ from any()?",
        "all() is True only if every item passes; any() needs just one. Neither looks at the average: folds of 0.95 and 0.6 average 0.775 "
        "but fail this all() check. That's a stricter bar for a cross-validated model, which catches one fold that went badly.",
        topic="any-all", level=1),
    mcq("`a < b > c` is valid Python. What does it test?",
        ["a < b and b > c",
         "(a < b) > c",
         "a < b or b > c",
         "a < c and b > c"], 0,
        "How does Python read 0 < x < 10? Apply the same rule.",
        "Any chain `a op1 b op2 c` means `a op1 b and b op2 c`, with b evaluated only once. So `a < b > c` says b is bigger than both, and says "
        "nothing about a versus c. `(a < b) > c` would compare a bool with c. It's legal but confusing; reviewers prefer `b > max(a, c)`.",
        topic="comparisons", level=2,
        diagram="""
  a  <  b  >  c
  \\____/ \\____/
  a < b  and  b > c      (b evaluated once)
"""),
    tf("`if x:` and `if x is not None:` behave the same for every value of `x`.", False,
       "Try x = 0 or x = ''.",
       "`if x:` also skips 0, 0.0, '', [] and {}. When 0 is a real answer (an index, a dropout of 0.0, a count of 0 errors), `if x:` treats it as missing. "
       "Use `is not None` when None means 'no value' and the falsy values are valid.",
       topic="truthiness", level=2),
    mcq("Which expression always gives exactly True or False, whatever kind of values `x` and `y` hold?",
        ["not x", "x or y", "x and y", "x or False"], 0,
        "Two of the operators hand back one of their operands.",
        "`not` always returns a bool. `and` / `or` return one of their operands: `'' or 'n/a'` is 'n/a', and `x or False` gives x itself when x is truthy, "
        "e.g. a list. When you need a real bool, such as a JSON flag or a metrics field, wrap it: bool(x or y).",
        topic="logic-ops", level=2),
    fill("To add an extra condition to a case, write `case [x, y] ____ x == y:`.", "if",
         "It's the same keyword you'd use in a comprehension filter.",
         "This is a guard: the pattern must match first (binding x and y), then the condition must be truthy, or Python moves on to the next case. "
         "Guards check things pattern syntax can't express, such as `case {'loss': l} if l > 10:`.",
         topic="match-case", level=2),
    tf("`if loss < best: best = loss` written on a single line is valid Python.", True,
       "Can one simple statement sit right after the colon?",
       "A block made of simple statements can follow the colon on the same line. It's legal, but PEP 8 discourages it because the branch is easy to miss "
       "when reading and in diffs. A nested compound statement can't go there: `if a: if b: pass` is a SyntaxError.",
       topic="if-structure", level=2),
    mcq("A helper should accept any real number, but `isinstance(x, float)` rejects `3`. Why, and what's a fix?",
        ["int isn't a subclass of float, so test for both types",
         "float is a subclass of int, so test for int instead",
         "3 is read as the string '3', so convert it to int first",
         "isinstance skips built-in types, so use type(x) == float"], 0,
        "isinstance follows the class tree. Where do int and float sit in it?",
        "int and float are separate types, so isinstance(3, float) is False even though 3 == 3.0. Accept both with a tuple, isinstance(x, (int, float)), or use numbers.Real, which NumPy's scalar types also pass. Watch out: bool is a subclass of int, so True passes both checks.",
        topic="type-checks", level=2),
    mcq("A 3-class model outputs probs = [0.40, 0.35, 0.25]. Why is checking `p > 0.5` for each class the wrong way to pick the label?",
        ["With three classes, the top one can be under 0.5",
         "With three classes, the threshold should be 1.0",
         "The probabilities have to be sorted before the test",
         "A float can't be compared reliably with exactly 0.5"], 0,
        "Run the check on the three numbers given. Which label comes out?",
        "The probabilities add up to 1, so with softmax over 3+ classes the top class can sit well under 0.5, and then no label gets chosen. For one label per sample pick the largest with argmax (np.argmax(probs)). Per-class thresholds are right for multi-label problems, where each class has its own sigmoid score.",
        topic="ml-patterns", level=2,
        diagram="""
 class :   0      1      2
 prob  :  0.40   0.35   0.25    (sums to 1)
 > 0.5?    no     no     no     -> no label at all
 argmax :  ^ class 0
"""),
    mcq("Which is the same as `not any(x < 0 for x in xs)`?",
        ["all(x >= 0 for x in xs)", "all(x < 0 for x in xs)", "any(x >= 0 for x in xs)", "not all(x < 0 for x in xs)"], 0,
        "'Not one of them is negative' means...",
        "'Not any negative' is 'all non-negative': De Morgan's law for any/all. Both forms are True for an empty list too. "
        "`any(x >= 0 ...)` only needs one non-negative value, so [-1, 5] would wrongly pass it.",
        topic="any-all", level=2),
    mcq("Which of these raises TypeError?",
        ["{'a': 1} < {'a': 2}", "[1, 2] < [1, 3]", "(1, 'x') < (2, 'a')", "{1} < {1, 2}"], 0,
        "One built-in container has no ordering at all.",
        "Dicts support == but not <, so ordering them raises TypeError; sort a list of dicts with key=. Lists and tuples compare item by item and stop at the "
        "first difference, so 'x' vs 'a' is never reached. For sets, < means 'proper subset', so {1} < {1, 2} is True, a surprise of its own.",
        topic="comparisons", level=3),
    tf("An object of a class that defines neither `__bool__` nor `__len__` is always falsy.", False,
       "What can Python fall back on when neither method exists?",
       "With no __bool__ and no __len__, Python treats every instance as True. So a custom Result whose `.ok` is False still passes `if result:`, "
       "and an 'empty' dataset wrapper passes `if dataset:`. Define __len__ (or __bool__) if truthiness should mean something.",
       topic="truthiness", level=3),
    mcq("Python has no `xor` keyword. Which test is True when exactly one of the bool flags `use_gpu` and `use_tpu` is set?",
        ["use_gpu != use_tpu", "use_gpu or use_tpu", "use_gpu and not use_tpu", "not (use_gpu and use_tpu)"], 0,
        "Write out all four combinations of the two flags.",
        "For two bools, != is exclusive or: True only when they differ (`^` also works on bools). `or` also accepts both set, and `not (a and b)` also accepts "
        "neither set. If the values may not be real bools, such as a device string or None, compare bool(a) != bool(b): 'cuda' != 'tpu' is True even with both set.",
        topic="logic-ops", level=3),
    tf("Two different objects can report the same `id()` value during one program run.", True,
       "What happens to an object's memory once it's freed?",
       "id() is unique only among objects alive at the same time. In CPython it's the memory address, so once an object is freed a new one can reuse the slot. "
       "A cache keyed on id(batch) can therefore return stale results for a brand-new batch. Keep a reference alive or use a real key.",
       topic="identity", level=3),
    mcq("Which value does `case [first, *rest]:` NOT match?",
        ["\"ab\" (a str)",
         "(1, 2) (a tuple)",
         "range(3) (a range)",
         "[1] (a list)"], 0,
        "Sequence patterns make one deliberate exception.",
        "Sequence patterns match any Sequence (list, tuple, range...) except str, bytes and bytearray, which are left out on purpose so a string isn't "
        "split into characters. [1] matches with rest = []. Iterators and generators don't match either, since matching must not consume them.",
        topic="match-case", level=3),
    mcq("This prints True instead of 4. Why, and what's the fix?",
        ["`>` runs before `:=`; write `(n := len(data)) > 3`",
         "`:=` runs before `>`; write `n := (len(data) > 3)`",
         "len() gives True for a full list; write `sum(data)`",
         "print shows 4 as True in an if; write `print(int(n))`"], 0,
        "Which runs first: the comparison or the assignment?",
        "The walrus has almost the lowest precedence, so the comparison runs first and n gets its result. Bracket the assignment. "
        "The same trap hits reading loops: `while chunk := f.read(n) != b''` stores a bool in chunk, not the bytes.",
        code="data = [1, 2, 3, 4]\nif n := len(data) > 3:\n    print(n)",
        topic="precedence", level=3),
    mcq("A fraud model flags a payment when `p >= threshold`. Raising the threshold from 0.5 to 0.8 usually...",
        ["raises precision and lowers recall",
         "lowers precision and raises recall",
         "raises both precision and recall",
         "lowers both precision and recall"], 0,
        "Follow the payments that score between 0.5 and 0.8.",
        "Only the payments the model is surest about stay above 0.8, so a flag is more often right (precision up), but more real fraud slips under the bar "
        "(recall down). Pick the threshold on a validation set from the cost of each kind of error, not 0.5 by habit.",
        topic="ml-patterns", level=3,
        diagram="""
 0.0 ------------ 0.5 --------- 0.8 -------- 1.0
                   |<---- flagged at 0.5 ---->|
                                 |<- at 0.8 ->|
 higher threshold: fewer flags, more precise, more misses
"""),
    tf("If a class's `__len__` returns -1, `bool(obj)` raises ValueError instead of returning True.", True,
       "Which method does bool() use here, and what values make sense for a length?",
       "With no __bool__, bool() uses __len__ and validates the result: a negative value raises ValueError ('__len__() should return >= 0'), and a float "
       "raises TypeError. A lazy dataset that returns -1 for 'unknown length' breaks both `if ds:` and len(ds); leave __len__ out for streams of unknown size.",
       topic="truthiness", level=4),
    tf("In Python 3.13, `if NotImplemented:` emits a DeprecationWarning.", True,
       "NotImplemented is meant to be returned, not tested.",
       "NotImplemented is the value __eq__ or __add__ return so Python tries the other operand. Testing it for truth is almost always a bug, e.g. a wrapper "
       "doing `if self.__eq__(other):`, which treated NotImplemented as True and called unrelated objects equal. It has warned since 3.9, and Python 3.14 makes it a TypeError.",
       topic="truthiness", level=4),
    mcq("`(lo < x) & (x < hi)` works on a NumPy array `x`, but `lo < x < hi` raises ValueError. Why?",
        ["A chain uses `and`, which needs one bool, not a whole array",
         "A chain compares lo with hi first, which leaves the array out",
         "A chain works on ints, and the array may be holding floats",
         "A chain broadcasts both tests, and their shapes don't match"], 0,
        "Rewrite the chain the way Python does.",
        "A chained comparison is sugar for `and`, which needs one truth value, so it calls bool() on a boolean array: 'truth value of an array ... is ambiguous'. "
        "Element-wise logic uses `&` with brackets, or np.logical_and. In pandas the same fix applies: df[(df.a > 0) & (df.a < 5)], or df.a.between(0, 5).",
        topic="comparisons", level=4,
        diagram="""
 lo < x < hi
   == (lo < x) and (x < hi)
          |
          v   bool(array([True, False, ...]))  -> ValueError
 fix: (lo < x) & (x < hi)    element-wise, no bool()
"""),
    mcq("In CPython 3.13, how does a `match` with many literal cases (`case 1:`, `case 2:`, ... `case 200:`) find the right branch?",
        ["It tests the cases one by one, from top to bottom",
         "It jumps straight to the case with a jump table",
         "It hashes the value and looks it up in a hidden dict",
         "It sorts the cases and runs a binary search on them"], 0,
        "What kind of instructions would dis show for each case?",
        "The bytecode is one compare-and-jump per case, so a value that matches case 200 costs 200 comparisons. match is built for taking structure apart, "
        "not for speed. For a large value-to-handler table, a dict lookup is O(1) and keeps the mapping as data.",
        topic="match-case", level=4,
        analogy="A C or Java switch over dense ints often becomes a jump table; Python's match is closer to a long chain of `else if`."),
    mcq("An eval script checks `all(p == y for p, y in zip(preds, labels))` and reports a perfect score. What's the hidden bug?",
        ["zip stops at the shorter list, so missing items go unseen",
         "zip pads the shorter list with None, which equals any label",
         "all() stops at the first match, so later pairs go unchecked",
         "all() skips pairs that differ, so only the matches count"], 0,
        "What if preds has 900 items and labels has 1,000?",
        "zip silently drops the 100 labels with no prediction, and all() still says True. zip(..., strict=True) (3.10+) raises ValueError on a length mismatch, "
        "and for two lists `preds == labels` checks the length too. all() of an empty zip is also True, so a model that produced nothing would 'pass'.",
        topic="any-all", level=4,
        analogy="Like a test that loops over the items in an API response: an empty or truncated response passes every assertion."),
    fill("Define `__eq__` and `__lt__`, then decorate the class with `@functools.____` to get `<=`, `>` and `>=` for free.", "total_ordering",
         "The decorator's name promises a full ordering.",
         "total_ordering derives the missing rich comparisons from one of __lt__/__le__/__gt__/__ge__ plus __eq__. The derived methods are slower, "
         "since each adds extra Python calls, so for a hot sort define them all or sort with key=. @dataclass(order=True) is another route: it compares fields as a tuple.",
         topic="comparisons", level=4),
    mcq("Inside a model's forward(), why write 'zero out negative scores' as `torch.where(x > 0, x, 0)` instead of `if x > 0:`?",
        ["`if` needs one bool; torch.where handles every element",
         "`if` is not allowed in forward(); torch.where is allowed",
         "`if` runs on the GPU; torch.where runs faster on the CPU",
         "`if` changes x in place; torch.where leaves x unchanged"], 0,
        "What is the truth value of a tensor with 64 elements?",
        "`if tensor:` on more than one element raises RuntimeError. On a one-element GPU tensor it forces the CPU to wait for the GPU, and under torch.compile "
        "a data-dependent `if` splits the graph. A mask keeps the whole batch on the device in one vectorised kernel and works for any batch size.",
        topic="ml-patterns", level=4),
    mcq("On Windows, a training script that builds a DataLoader with num_workers=4 at module level crashes with a RuntimeError about the bootstrapping phase. What's the fix?",
        ["Put the training code under `if __name__ == '__main__':`",
         "Put the DataLoader in a try block that catches RuntimeError",
         "Put the imports below the line that builds the DataLoader",
         "Pass num_workers=-1 so PyTorch picks the number of workers"], 0,
        "How does a spawned worker get your functions and classes?",
        "Windows (and macOS by default) starts workers with spawn: each one imports your script fresh, under the name '__mp_main__'. Without the guard that import "
        "runs the training code again and tries to start more workers, which multiprocessing stops with this error. The guard runs the block only in the real program.",
        topic="if-structure", level=4,
        analogy="Python's version of Node's `if (require.main === module)`: top-level code should not run just because the file was imported.",
        diagram="""
 python train.py      __name__ == '__main__'    -> train()
   |-- worker 1: import train   '__mp_main__'   -> skip
   |-- worker 2: import train   '__mp_main__'   -> skip
 no guard: every worker calls train() -> RuntimeError
"""),
]
