from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-variables"

TOPICS = [
    ("binding", "Names and binding"),
    ("core-types", "int, float, str, bool, None"),
    ("conversion", "Type conversion"),
    ("dynamic-typing", "Dynamic vs strong typing"),
    ("identity", "Mutability and identity: is, ==, id"),
    ("caching", "Small-int caching"),
    ("floats", "Float precision"),
    ("unpacking", "Multiple assignment and unpacking"),
    ("naming", "Naming rules and conventions"),
    ("scope", "Scope basics"),
    ("lifetime", "Object lifetime: reference counting and garbage collection"),
    ("ml-precision", "Number types in ML code: float32, float16, NumPy scalars"),
]

LESSONS = {
    "binding": lesson(
        "A variable is a name tied to an object, not a box that holds a value. Knowing this explains why "
        "a list sometimes changes \"by itself\" and why a number never does.",
        ["`score = 90` uses the assignment operator `=` to make the name `score` refer to the value 90. "
         "It binds a name to an object; it never copies.",
         "The right side is worked out once and the result is stored, not the formula: after `b = a * 2`, "
         "changing `a` later does not change `b`.",
         "`b = a` gives one object two names. If the object is a list, a change made through one name, "
         "such as `b.append(3)`, shows through the other.",
         "Rebinding is different: `a = [9]`, or `x += 1` on an int or a str, builds a new object and moves "
         "only that name to it. Other names keep the old object.",
         "For an independent list, copy it with `list(a)` or `a.copy()`. `del a` removes the name `a`, "
         "not necessarily the object."],
        example="""
a = [1, 2]
b = a              # one list, two names
b.append(3)
print(a)           # [1, 2, 3]
snap = list(a)     # a separate copy
a.append(4)
print(snap)        # [1, 2, 3]
x = 5
y = x
x += 1             # x moves to a new int
print(x, y)        # 6 5
""",
        trap="A default such as `def add(item, bucket=[])` is created once, when `def` runs, so every call "
             "that omits `bucket` shares one list. Use `bucket=None` and create the list inside. "
             "`x = y = []` is also one list with two names."),
    "core-types": lesson(
        "Every value in Python has a type, and the type decides what you can do with it. Five built-in "
        "types cover most everyday code: `int`, `float`, `str`, `bool` and `None`.",
        ["`int` is a whole number such as `10`, `float` is a number with a decimal point such as `3.0` or "
         "`0.001`, and `str` is text in quotes, so `\"42\"` is a str, not a number.",
         "`bool` has exactly two values, `True` and `False`, written with a capital first letter. `None` "
         "means \"no value here\" and its type is `NoneType`.",
         "`type(x)` tells you the type of any value: `type(3.0)` is `<class 'float'>`.",
         "Arithmetic that mixes an int and a float gives a float: `5 + 2.0` is `7.0`. `/` always gives a "
         "float, while `//` on two ints gives an int.",
         "`bool` is a kind of int: `True` counts as 1 and `False` as 0, so `True + True` is 2 and `sum` "
         "over a list of bools counts the `True` values."],
        example="""
print(type(10), type(0.001))
# <class 'int'> <class 'float'>
print(type("42"), type(True))
# <class 'str'> <class 'bool'>
print(type(None))                 # <class 'NoneType'>
print(5 + 2.0, 7 // 2, 7 / 2)     # 7.0 3 3.5
hits = [True, False, True, True]
print(sum(hits) / len(hits))      # 0.75
""",
        trap="A number in quotes is text: `\"42\" * 2` is `\"4242\"`, not 84. And because `True == 1`, "
             "the dict `{1: \"a\", True: \"b\"}` ends up with a single key: `{1: 'b'}`."),
    "conversion": lesson(
        "Data from files, forms and `input()` arrives as text. Turning it into numbers, and numbers back "
        "into text, is the first step of most data work.",
        ["`int(\"42\")` gives the int 42, `float(\"2.5\")` gives 2.5 and `str(7)` gives the text `\"7\"`. "
         "`float(3)` is `3.0`.",
         "`int()` on a float cuts off the decimal part (it truncates toward zero): `int(3.9)` is 3 and "
         "`int(-3.9)` is -3. Use `round()` when you want rounding.",
         "`int()` on text accepts only a whole number, with optional spaces around it: `int(\"  42 \")` "
         "works, `int(\"3.5\")` raises `ValueError`. `float()` also reads `\"1e-3\"` as 0.001.",
         "`bool(x)` is `False` only for empty or zero values: `0`, `0.0`, `\"\"`, `[]`, `{}`, `None` and "
         "`False`. Everything else is `True`, including `\" \"` and `[0]`.",
         "`str(10) + \"5\"` is `\"105\"`: when both sides are text, `+` joins them instead of adding."],
        example="""
print(int("42") + 1, float("2.5") * 2)   # 43 5.0
print(int(3.9), int(-3.9), round(3.9))   # 3 -3 4
print(int(float("3.5")))                 # 3
print(str(10) + "5")                     # 105
print(bool(""), bool(" "), bool([0]))    # False True True
flag = "False"
print(bool(flag), flag == "True")        # True False
""",
        trap="`bool(\"False\")` is `True`, because any non-empty string is truthy. To read a flag stored "
             "as text, compare it: `value == \"True\"`. And `int(\"3.5\")` raises `ValueError`; "
             "write `int(float(\"3.5\"))`."),
    "dynamic-typing": lesson(
        "Python never asks you to declare a type, yet it refuses to mix types silently. Knowing both "
        "halves tells you which mistakes Python catches and which it lets through.",
        ["The type belongs to the value, not to the name, so you write `x = 5` with no declaration. "
         "This is called dynamic typing.",
         "A name can later be bound to a value of another type: after `x = 5`, the line `x = \"five\"` "
         "moves the name to a str. The int 5 itself is not changed.",
         "Python is also strongly typed: it does not convert unrelated types behind your back, so "
         "`\"1\" + 1` raises `TypeError`. Convert on purpose with `int(\"1\") + 1` or `\"1\" + str(1)`.",
         "`isinstance(x, int)` checks whether a value belongs to a class or one of its subclasses. "
         "It is the usual way to test a type.",
         "Duck typing means code works with any object that supports the operations it uses, whatever "
         "its type: `v + v` works for an int, a str and a list."],
        example="""
x = 5
x = "five"                  # same name, new type
print(type(x).__name__)     # str
print(isinstance(5, int), isinstance(5, float))
# True False
def twice(v):
    return v + v
print(twice(3), twice("ha"), twice([0]))
# 6 haha [0, 0]
lr: float = "fast"          # the hint is not enforced
print(lr)                   # fast
""",
        trap="Type hints are not checked when the program runs: `lr: float = \"fast\"` gives no error. "
             "Hints help readers and tools such as editors and mypy. Also, `isinstance(True, int)` is "
             "`True`, because bool is a subclass of int."),
    "identity": lesson(
        "Two questions sound alike but differ: do these have equal values, and are these the very same "
        "object? Mixing them up causes bugs with lists, `None` and shared data.",
        ["`a == b` asks whether the values are equal. `5 == 5.0` is `True`, and two separate lists with "
         "the same items are equal.",
         "`a is b` asks whether both names refer to the very same object. Two lists built separately are "
         "equal but are not the same object.",
         "`id(x)` returns an object's identity number (its memory address in CPython). For two live "
         "objects, `a is b` is true exactly when `id(a) == id(b)`.",
         "Mutable objects can be changed in place: list, dict and set. Immutable ones cannot: int, float, "
         "str, bool, tuple and `None`.",
         "A string method such as `name.upper()` returns a new string and leaves `name` as it was, so "
         "keep the result: `name = name.upper()`."],
        example="""
a = [1, 2]
b = [1, 2]
c = a
print(a == b, a is b, a is c)   # True False True
c.append(3)                     # lists change in place
print(a)                        # [1, 2, 3]
name = "asha"
name.upper()                    # result thrown away
print(name)                     # asha
x = None
print(x is None)                # True
""",
        trap="Use `is` for `None` (write `if x is None:`), not for numbers or strings, where two equal "
             "values can be different objects. And a tuple cannot change, but a list inside it can: "
             "with `t = (1, [2])`, `t[1].append(3)` works."),
    "caching": lesson(
        "CPython keeps one shared copy of each small integer to save time and memory. This is why `is` "
        "sometimes seems to work on numbers, and why you must not rely on it.",
        ["CPython, the standard Python interpreter, creates the integers from -5 to 256 once and reuses "
         "them, because counters, indexes and lengths need them all the time.",
         "So two names holding 100 refer to one shared object, while two separately computed values of "
         "1000 are usually two different objects that are still equal.",
         "The cache is an implementation detail, not a language rule. The result of `is` on numbers can "
         "differ between a script, the interactive prompt and other interpreters.",
         "Equal constants compiled together, as in one `.py` file, may also be shared. So `a = 257` and "
         "`b = 257` can give `a is b` as `True` in a file but `False` when typed line by line.",
         "Strings are similar: two equal strings built at run time are usually separate objects, though "
         "`sys.intern(s)` returns one shared copy. Compare numbers and strings with `==`."],
        example="""
a = int("256");  b = int("256")
a == b   ->  True
a is b   ->  True    (256 is in the cache)

a = int("257");  b = int("257")
a == b   ->  True
a is b   ->  False   (two separate objects)

Rule: == for values, is only for None.
""",
        lang="text",
        trap="`assert status is 200` can pass on your machine and still be a bug: it works only because "
             "200 happens to be cached. With 1000, or a string read from a request, `is` is usually "
             "`False` although the values are equal. Use `==`."),
    "floats": lesson(
        "A float is stored in binary with about 15 to 17 significant digits, so most decimal fractions "
        "are held only approximately. That is why losses, metrics and prices rarely compare exactly equal.",
        ["Numbers like 0.1 and 0.2 have no exact binary form, so tiny rounding errors appear: "
         "`0.1 + 0.2` prints `0.30000000000000004`, and `0.1 + 0.2 == 0.3` is `False`.",
         "Do not compare computed floats with `==`. Use `math.isclose(a, b)`, or round first, as in "
         "`round(a, 2) == round(b, 2)`.",
         "To show a tidy number, format it when printing, as in `f\"{acc:.2f}\"`. The stored value is "
         "unchanged; only the displayed text is shorter.",
         "For money, where sums must be exact, count whole paise in an `int` or use `decimal.Decimal` "
         "built from strings, such as `Decimal(\"0.10\")`.",
         "`float(\"nan\")` (not a number) is not equal to anything, not even itself. Test for it with "
         "`math.isnan(x)`."],
        example="""
import math
from decimal import Decimal
total = 0.1 + 0.2
print(total)                      # 0.30000000000000004
print(total == 0.3)               # False
print(math.isclose(total, 0.3))   # True
print(round(total, 2) == 0.3)     # True
print(f"{total:.2f}")             # 0.30
print(Decimal("0.10") + Decimal("0.20"))   # 0.30
nan = float("nan")
print(nan == nan, math.isnan(nan))         # False True
""",
        trap="`math.isclose(x, 0.0)` is `False` for every non-zero `x`, because the default tolerance is "
             "relative to the size of the numbers. When comparing with zero, pass `abs_tol`, as in "
             "`math.isclose(x, 0.0, abs_tol=1e-9)`."),
    "unpacking": lesson(
        "Python can assign several names in one line. It makes swapping values, reading rows and using "
        "functions that return several results short and clear.",
        ["`a, b = 1, 2` assigns by position: the first value goes to `a`, the second to `b`. "
         "`x = y = 0` gives both names the same value.",
         "The right side is fully built first, so `a, b = b, a` swaps two values with no temporary "
         "variable.",
         "Any sequence can be unpacked, such as a list, a tuple or a string: `x, y = \"ab\"` gives "
         "`x = \"a\"` and `y = \"b\"`.",
         "The number of names must match the number of items, or you get `ValueError`. One starred name, "
         "as in `first, *rest = items`, collects all the leftover items into a list.",
         "`_` is an ordinary name used by convention for a value you do not need, as in "
         "`_, label = pair`. `*_` ignores any number of items."],
        example="""
a, b = 1, 2
a, b = b, a
print(a, b)                  # 2 1
first, *rest = [10, 20, 30, 40]
print(first, rest)           # 10 [20, 30, 40]
row = ("Asha", "Pune", 91, "pass")
name, *_ = row
print(name)                  # Asha
head, *mid, last = "abcd"
print(head, mid, last)       # a ['b', 'c'] d
""",
        trap="`a, b = [1, 2, 3]` raises `ValueError: too many values to unpack`. Python does not drop the "
             "extra item for you. Add a starred name, as in `a, b, *_ = [1, 2, 3]`, to ignore the rest."),
    "naming": lesson(
        "Good names make code readable, and a few hard rules decide which names Python accepts at all.",
        ["A name may use letters, digits and underscores, and must not start with a digit. Spaces and "
         "dashes are not allowed: `user-name` reads as `user` minus `name`.",
         "Names are case-sensitive, so `Age` and `age` are two different variables. A name may start "
         "with an underscore, as in `_total`.",
         "By convention (the PEP 8 style guide), variables and functions use snake_case like "
         "`learning_rate`, constants use UPPER_CASE like `MAX_SEQ_LEN`, and classes use PascalCase.",
         "Keywords such as `for`, `class`, `if` and `lambda` are reserved and can never be variable "
         "names. A trailing underscore, as in `class_`, is the usual way around a clash.",
         "Built-in names like `list`, `str`, `input` and `sum` are not reserved: you can assign to them, "
         "but that hides (shadows) the built-in."],
        example="""
import keyword
print(keyword.iskeyword("for"))       # True
print(keyword.iskeyword("list"))      # False
print("user_name".isidentifier())     # True
print("2users".isidentifier())        # False
print("user-name".isidentifier())     # False
MAX_SEQ_LEN = 512                     # a constant
learning_rate = 0.01                  # a variable
class_ = "cat"                        # avoids the keyword
""",
        trap="After `list = [1, 2]`, calling `list(\"ab\")` raises `TypeError`, because `list` now names "
             "your data and not the built-in. In a notebook the shadowing lasts until you run `del list` "
             "or restart the kernel."),
    "scope": lesson(
        "Scope is the part of a program where a name can be seen. It explains why a variable inside a "
        "function does not clash with one outside, and why a notebook function can pick up a stale value.",
        ["A name assigned inside a function is local: it exists only while that function runs, and using "
         "it outside raises `NameError`.",
         "A name assigned at the top level of a script or a notebook cell is global. A function can read "
         "a global without any extra step.",
         "Assigning to a name inside a function creates a new local, even if a global has the same name, "
         "so the global stays unchanged. Write `global total` first if you mean to update the global.",
         "Functions and comprehensions make a new scope; `if` and `for` blocks do not. A name set inside "
         "such a block, including the loop variable, is still there afterwards.",
         "A function looks a global up when it is called, not when it is defined, so in a notebook it "
         "uses whatever value the global has at that moment. Passing values as parameters is safer."],
        example="""
x = 10
def f():
    x = 5              # a new local x
    return x
print(f(), x)          # 5 10
for i in range(3):
    last = i * 2
print(i, last)         # 2 4
sq = [x * x for x in range(3)]
print(x)               # 10
""",
        trap="`count += 1` inside a function, with `count` defined outside, raises `UnboundLocalError`. "
             "The assignment makes `count` local for the whole function, so it is read before it has a "
             "value. Declare `global count` or pass it in."),
    "lifetime": lesson(
        "Python frees memory for you, but only when nothing refers to an object any more. Knowing the "
        "rule helps when a notebook or a GPU runs out of memory.",
        ["Every object keeps a reference count: the number of names, containers and attributes that "
         "refer to it. `y = x` adds one, and `del x` or rebinding `x` removes one.",
         "CPython frees an object the moment its count reaches zero. `del x` removes only the name, so "
         "the object lives on while any other reference remains.",
         "If a class defines `__del__`, that method runs when the object is about to be freed. That is "
         "when the last reference goes, not at the first `del`.",
         "Two objects that refer to each other form a reference cycle, and their counts never reach "
         "zero. A separate cycle collector, the `gc` module, finds and frees them; `gc.collect()` runs "
         "it now.",
         "A weak reference, `weakref.ref(obj)`, reaches an object without keeping it alive: calling it "
         "returns the object, or `None` once the object is gone."],
        example="""
import weakref
class Model:
    pass
m = Model()
n = m                  # second reference
r = weakref.ref(m)     # does not keep it alive
del m
print(r() is n)        # True: still alive through n
del n                  # last reference gone
print(r())             # None
""",
        trap="`del model` in a notebook often frees nothing: the optimizer, another variable or the "
             "notebook's output history (`_`, `Out`) may still refer to the model. Even once it is freed, "
             "PyTorch keeps the GPU memory cached until `torch.cuda.empty_cache()`."),
    "ml-precision": lesson(
        "Model weights and data are stored as floats of a fixed size. The size you pick sets how much "
        "memory a model needs and how exact its numbers are.",
        ["A neural network's weights are floating-point numbers, usually 32-bit (`float32`), which keeps "
         "about 7 significant decimal digits.",
         "Python's own `float` is 64-bit, the same format as NumPy's `float64`, with about 15 to 17 "
         "significant digits. NumPy builds `float64` arrays from Python floats by default.",
         "PyTorch defaults to `float32` for floats, so `torch.tensor(0.5)` is float32, while a tensor "
         "made from Python ints is `int64`.",
         "Each value takes 8 bytes as float64, 4 as float32 and 2 as float16, so converting weights from "
         "float32 to float16 halves the memory they need.",
         "float32 is the usual choice because it is precise enough for training, takes half the memory "
         "of float64 and is well supported on GPUs."],
        example="""
import numpy as np
import torch
print(np.array([0.5]).dtype)          # float64
print(torch.tensor([0.5]).dtype)      # torch.float32
print(torch.tensor([1, 2]).dtype)     # torch.int64
w = np.zeros(1000, dtype=np.float32)
print(w.nbytes)                       # 4000
print(w.astype(np.float16).nbytes)    # 2000
print(float(np.float32(0.1)))         # 0.10000000149011612
""",
        trap="float16 is small in range as well as in size: its largest value is 65504, so anything "
             "bigger becomes `inf`. Also, a NumPy scalar such as `np.float32(0.5)` is not a Python float "
             "and `json.dumps` rejects it; call `.item()` first."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ L1
    mcq("Which of these is a valid Python variable name?",
        ["user_name", "2users", "user-name", "class"], 0,
        "Names can't start with a digit, can't contain a dash, and can't be a reserved word.",
        "user_name uses letters and an underscore. 2users starts with a digit, user-name reads as 'user minus name', and class is a keyword.",
        topic="naming", level=1),
    tf("In Python, `Age` and `age` are the same variable, because capital letters in names don't matter.", False,
       "Would JavaScript or Java treat the two names as one?",
       "Names are case-sensitive, just like in JavaScript and Java. By convention, variables are all lowercase.",
       topic="naming", level=1),
    mcq("Which naming style does the Python style guide (PEP 8) use for ordinary variables?",
        ["snake_case, e.g. learning_rate", "camelCase, e.g. learningRate",
         "PascalCase, e.g. LearningRate", "UPPER_CASE, e.g. LEARNING_RATE"], 0,
        "Python code usually looks a bit different from JavaScript here.",
        "Variables and functions use snake_case. PascalCase is for classes and UPPER_CASE for constants. camelCase works but looks out of place.",
        topic="naming", level=1),
    out('x = 10\ny = x\nx = 20\nprint(y)',
        ["10", "20", "30", "NameError"], 0,
        "y = x made y point at the value x had at that moment.",
        "y was bound to 10. Rebinding x to 20 moves only the x label; y still points at 10.",
        diagram="""
y = x       x --> [10] <-- y
x = 20      x --> [20]
                  [10] <-- y
""",
        topic="binding", level=1),
    out('x = y = 0\nprint(x, y)',
        ["0 0", "0", "None 0", "SyntaxError"], 0,
        "You can chain = to give one value several names.",
        "x = y = 0 binds both names to 0 in one line.",
        topic="binding", level=1),
    out('print(type(True))',
        ["<class 'bool'>", "<class 'str'>", "<class 'int'>", "<class 'boolean'>"], 0,
        "True has no quotes around it.",
        "True and False are the two values of type bool. Note the type is called bool, not boolean.",
        topic="core-types", level=1),
    out('print(type(None))',
        ["<class 'NoneType'>", "<class 'None'>", "<class 'null'>", "None"], 0,
        "None is the only value of its type.",
        "None is Python's 'no value' (like null). Its type is NoneType.",
        topic="core-types", level=1),
    out('print(type("42"))',
        ["<class 'str'>", "<class 'int'>", "<class 'float'>", "<class 'number'>"], 0,
        "Look at the quotes.",
        "Anything in quotes is a string, even if it looks like a number.",
        topic="core-types", level=1),
    fill("The built-in function that tells you what kind of value something is (int, float, str...) is ____.", "type",
         "It returns something like <class 'float'>.",
         "type(3.5) returns <class 'float'>. It's like typeof in JavaScript, but it returns the actual class.",
         topic="core-types", level=1),
    out('print(float(3))',
        ["3.0", "3", "3.00", "TypeError"], 0,
        "float() turns a value into a decimal number.",
        "float(3) converts the int 3 into the float 3.0.",
        topic="conversion", level=1),
    out('print(str(10) + "5")',
        ["105", "15", "TypeError", "10 5"], 0,
        "After str(10), what type is the left side?",
        "str(10) is the text '10'; '10' + '5' joins the two strings into '105'.",
        topic="conversion", level=1),
    out('print(int(3.9))',
        ["3", "4", "3.9", "ValueError"], 0,
        "int() doesn't round, it chops.",
        "int() drops everything after the decimal point, so 3.9 becomes 3. Use round(3.9) to get 4.",
        topic="conversion", level=1),
    tf("Before using a variable in Python you must declare its type, as in `int x = 5;`.", False,
       "What does a line that creates a variable look like in Python?",
       "Python has no type declarations. `x = 5` creates the name x; Python works out the type from the value.",
       analogy="Like `let x = 5` in JavaScript, not `int x = 5;` in Java.",
       topic="dynamic-typing", level=1),
    out('x = 5\nx = "five"\nprint(x)',
        ["five", "5", "TypeError", "5five"], 0,
        "Can a name point at a different type of value later?",
        "A name can be rebound to any type. The value now attached to x is the string 'five'.",
        topic="dynamic-typing", level=1),
    mcq("What does `a == b` check?",
        ["Whether a and b have equal values",
         "Whether a and b are the same object",
         "Whether a and b have the same type",
         "Nothing: it assigns the value of b to a"], 0,
        "Two equals signs compare; one equals sign assigns.",
        "== compares values. A single = is assignment. 'Same object' is a different check (`is`), covered later.",
        topic="identity", level=1),
    out('a, b = 1, 2\nprint(a, b)',
        ["1 2", "(1, 2)", "2 1", "SyntaxError"], 0,
        "The values on the right are handed out to the names on the left, in order.",
        "Multiple assignment: a gets 1, b gets 2.",
        topic="unpacking", level=1),
    out('print(0.1 + 0.2)',
        ["0.30000000000000004", "0.3", "0.30", "0.2999999999999999"], 0,
        "Computers store decimals in binary, which can't hold 0.1 exactly.",
        "0.1 and 0.2 are each stored as a tiny bit off, so the sum is 0.30000000000000004. Same in JavaScript and Java: it's how floating point works.",
        topic="floats", level=1),
    mcq("A variable is created inside a function. Where can you use it?",
        ["Only inside that function",
         "Anywhere in the same file",
         "Anywhere, after the first call",
         "Only in functions it calls"], 0,
        "Would two functions that both use a variable called total clash with each other?",
        "Names assigned inside a function are local: they exist while the function runs and can't be seen from outside.",
        topic="scope", level=1),

    # ------------------------------------------------------------------ L2
    out('a = [1, 2]\nb = a\nb.append(3)\nprint(a)',
        ["[1, 2, 3]", "[1, 2]", "[3]", "None"], 0,
        "How many lists exist here?",
        "b = a doesn't copy; both names point at ONE list. Appending through b changes the list a sees. Use a.copy() for a separate list.",
        diagram="""
a --+
    +--> [1, 2, 3]
b --+
""",
        analogy="Two variables holding the same object reference in Java or JS.",
        topic="binding", level=2),
    out('s = "hi"\nt = s\ns += "!"\nprint(t)',
        ["hi", "hi!", "!", "None"], 0,
        "Strings can't be changed, so += must make something new.",
        "Strings are immutable: s += '!' builds a new string and rebinds s. t still points at the original 'hi'.",
        topic="binding", level=2),
    out('a = [1, 2]\nb = [1, 2]\nprint(a == b, a is b)',
        ["True False", "True True", "False False", "False True"], 0,
        "Same contents, but were they created separately?",
        "== compares contents (equal). `is` asks whether they're the same object; two list literals create two separate lists.",
        topic="identity", level=2),
    tf("`if x == None:` is the recommended way to test for None, because == is safer than `is`.", False,
       "None is a singleton: there is only ever one None object.",
       "`x is None` is the recommended form. It checks identity with the one None object, so it can't be fooled by a class that overrides ==, and it's faster. With a NumPy array, `x == None` even compares element by element.",
       topic="identity", level=2),
    mcq("Which of these types is mutable (can be changed in place)?",
        ["list", "int", "str", "tuple"], 0,
        "Which one has methods like append?",
        "Lists (and dicts, sets) are mutable. int, float, str, bool and tuple are immutable: 'changing' them creates a new object.",
        topic="identity", level=2),
    fill("The built-in that returns an object's unique identity number (its memory address in CPython) is ____.", "id",
         "Two letters.",
         "id(x) returns an integer unique to the object while it lives. `a is b` is the same as id(a) == id(b).",
         topic="identity", level=2),
    out('print(type(5 + 2.0))',
        ["<class 'float'>", "<class 'int'>", "<class 'str'>", "TypeError"], 0,
        "When you mix an int and a float, which type can hold the answer without losing information?",
        "Python widens int to float in mixed arithmetic, so 5 + 2.0 is 7.0, a float.",
        topic="core-types", level=2),
    out('print(True + True)',
        ["2", "True", "TrueTrue", "TypeError"], 0,
        "In Python, bool is a subclass of int.",
        "True behaves like 1 and False like 0, so True + True == 2. Handy for counting: sum(x > 0 for x in values).",
        topic="core-types", level=2),
    out('print(int("3.5"))',
        ["ValueError", "3", "3.5", "4"], 0,
        "int() on a string wants a whole-number string.",
        "int('3.5') raises ValueError because '3.5' isn't an integer literal. Use int(float('3.5')) to get 3.",
        topic="conversion", level=2),
    out('print(bool("False"), bool(""), bool(0))',
        ["True False False", "False False False", "False True False", "True True False"], 0,
        "bool() of a string only checks whether it is empty.",
        "Any non-empty string is True, including 'False'. Empty string and 0 are False.",
        topic="conversion", level=2),
    out('print(int("  42 ") + 1)',
        ["43", "ValueError", "  42 1", "421"], 0,
        "int() is forgiving about one particular kind of character.",
        "int() ignores leading and trailing whitespace, so '  42 ' becomes 42. Useful when reading values from files.",
        topic="conversion", level=2),
    tf("Python is dynamically typed but also strongly typed: `\"1\" + 1` raises a TypeError instead of quietly converting.", True,
       "Compare with JavaScript, where '1' + 1 is '11'.",
       "Dynamic: types are checked at runtime and belong to values, not names. Strong: Python won't silently mix str and int; you convert explicitly.",
       topic="dynamic-typing", level=2),
    out('x = 5\nprint(isinstance(x, int), type(x) == float)',
        ["True False", "True True", "False False", "False True"], 0,
        "isinstance asks 'is x an int (or a subclass)?'.",
        "x is an int, so isinstance(x, int) is True and its type is not float. isinstance is the usual way to check types.",
        topic="dynamic-typing", level=2),
    out('a, b = 1, 2\na, b = b, a\nprint(a, b)',
        ["2 1", "1 2", "2 2", "1 1"], 0,
        "The right side is fully evaluated before anything is assigned.",
        "b, a is built as the tuple (2, 1) first, then unpacked into a and b. No temp variable needed.",
        topic="unpacking", level=2),
    out('first, *rest = [1, 2, 3, 4]\nprint(first, rest)',
        ["1 [2, 3, 4]", "1 (2, 3, 4)", "[1] [2, 3, 4]", "1 2"], 0,
        "The star collects whatever is left over.",
        "first takes 1 and *rest gathers the remaining items into a list.",
        analogy="Like JavaScript's const [first, ...rest] = arr.",
        topic="unpacking", level=2),
    out('a, b = [1, 2, 3]\nprint(a, b)',
        ["ValueError", "1 2", "1 [2, 3]", "TypeError"], 0,
        "Count the names and the values.",
        "Two names but three values: ValueError: too many values to unpack. Use a, *b = ... to collect the extras.",
        topic="unpacking", level=2),
    mcq("Which of these can NOT be used as a variable name at all?",
        ["for",
         "max",
         "_n",
         "T2"], 0,
        "One of them is part of Python's grammar.",
        "for is a reserved keyword, so it's a SyntaxError. max is allowed but a bad idea: it hides the built-in max(). A leading underscore, capitals and a digit that isn't first are all fine.",
        topic="naming", level=2),
    out('list = [1, 2]\nprint(list("ab"))',
        ["TypeError", "['a', 'b']", "[1, 2]", "SyntaxError"], 0,
        "What does the name list refer to after line 1?",
        "Line 1 shadows the built-in list with a list object, and calling a list raises TypeError: 'list' object is not callable. Avoid names like list, str, dict, input, sum.",
        topic="naming", level=2),
    out('x = 10\n\ndef f():\n    x = 5\n\nf()\nprint(x)',
        ["10", "5", "None", "UnboundLocalError"], 0,
        "Assigning inside a function creates a new, local name.",
        "x = 5 inside f creates a local x that disappears when f returns. The global x is untouched.",
        topic="scope", level=2),
    out('def f():\n    y = 1\n\nf()\nprint(y)',
        ["NameError", "1", "None", "0"], 0,
        "Where does y live?",
        "y is local to f, so it doesn't exist at the top level: NameError.",
        topic="scope", level=2),
    out('print(round(0.1 + 0.2, 2) == 0.3)',
        ["True", "False", "0.3", "TypeError"], 0,
        "Rounding hides the tiny error at the end.",
        "round(0.30000000000000004, 2) is 0.3, which equals the float literal 0.3. Fine for display; for comparisons prefer math.isclose.",
        topic="floats", level=2),

    # ------------------------------------------------------------------ L3
    out('a = [1]\nb = a\ndel a\nprint(b)',
        ["[1]", "NameError", "[]", "None"], 0,
        "del removes a name, not necessarily the object.",
        "del a removes the label a. The list still has another name (b) pointing at it, so it stays alive. It's freed only when no references remain.",
        topic="binding", level=3),
    out('def f(a, b):\n    a = a + [1]\n    b.append(1)\n\nx, y = [], []\nf(x, y)\nprint(x, y)',
        ["[] [1]", "[1] [1]", "[] []", "[1] []"], 0,
        "One line rebinds a local name, the other mutates the shared object.",
        "Python passes object references ('call by sharing'). a = a + [1] makes a new list for the local name only; b.append(1) changes the caller's list.",
        topic="binding", level=3),
    out('print(bool(None), None == 0, None is None)',
        ["False False True", "False True True", "True False True", "False False False"], 0,
        "None is falsy, but is it equal to zero?",
        "bool(None) is False, None is not equal to 0 (unlike some languages' null), and there's only one None, so None is None is True.",
        topic="core-types", level=3),
    out('print(int("0x1A", 16), int("101", 2), int("1_000"))',
        ["26 5 1000", "ValueError", "26 101 1000", "1A 5 1_000"], 0,
        "The second argument to int() is the number base.",
        "Base 16: 0x1A = 26. Base 2: 101 = 5. int() also accepts underscores between digits, like the literal 1_000.",
        topic="conversion", level=3),
    out('print(int(-3.7), round(-3.7), -7 // 2)',
        ["-3 -4 -4", "-4 -4 -4", "-3 -3 -3", "-4 -3 -4"], 0,
        "One of these chops toward zero, the others don't.",
        "int() truncates toward zero (-3); round() goes to the nearest (-4); // floors toward minus infinity (-4).",
        topic="conversion", level=3),
    out('x: int = "hello"\nprint(x)',
        ["hello", "TypeError", "0", "SyntaxError"], 0,
        "Does Python check type hints when the code runs?",
        "Type hints are just annotations; CPython ignores them at runtime. Tools like mypy or Pyright check them separately, like running tsc on TypeScript.",
        topic="dynamic-typing", level=3),
    out('a = [1]\nb = a\na += [2]\nprint(b)',
        ["[1, 2]", "[1]", "[2]", "TypeError"], 0,
        "For a list, += changes the list itself.",
        "list += calls extend in place, so b (the same list) sees [1, 2].",
        topic="identity", level=3),
    out('a = [1]\nb = a\na = a + [2]\nprint(b)',
        ["[1]", "[1, 2]", "[2]", "TypeError"], 0,
        "a + [2] builds a brand-new list.",
        "a + [2] creates a new list and rebinds a to it; b still points at the original [1]. With a += [2] the list itself would grow, and b would show [1, 2].",
        topic="identity", level=3),
    out('t = (1, [2])\nt[1].append(3)\nprint(t)',
        ["(1, [2, 3])", "TypeError", "(1, [2])", "(1, [2], 3)"], 0,
        "The tuple holds a reference to the list. Which object is being changed?",
        "A tuple can't change which objects it holds, but the list inside it is still mutable. That's also why such a tuple can't be a dict key.",
        topic="identity", level=3),
    tf("In CPython, two objects whose lifetimes don't overlap can end up with the same id().", True,
       "id() is the memory address in CPython. What happens to freed memory?",
       "id is only unique among objects alive at the same time. Once an object is freed, its address can be reused, so storing id()s of temporary objects is unreliable.",
       topic="identity", level=3),
    out('print(int("256") is int("256"), int("257") is int("257"))',
        ["True False", "True True", "False False", "False True"], 0,
        "CPython keeps a ready-made set of small integers.",
        "CPython pre-creates ints from -5 to 256 and always reuses them. 257 built at runtime gives two separate objects, so `is` is False even though == is True.",
        diagram="""
small-int cache: [-5 ... 0 ... 256]   shared
int("256") ---> same cached object
int("257") ---> new object each time
""",
        topic="caching", level=3),
    mcq("Which range of integers does CPython pre-create and share ('small-int cache')?",
        ["-5 to 256", "0 to 255", "-128 to 127", "0 to 1000"], 0,
        "Which whole numbers do small programs use most: are negatives as common as positives?",
        "CPython caches -5..256. Java caches Integer -128..127 by default, so that range is easy to mix up with this one. Neither is something your code should rely on.",
        topic="caching", level=3),
    tf("You should compare numbers with `is` when you know they are small, because it's faster than ==.", False,
       "What happens the day a value goes above 256?",
       "`is` on numbers depends on a CPython implementation detail. Always use == for values; keep `is` for None, True, False and sentinel objects. Python 3.8+ even warns about `x is 5`.",
       topic="caching", level=3),
    out('import math\nprint(0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3))',
        ["False True", "True True", "False False", "True False"], 0,
        "One comparison demands every bit match; the other allows a tiny tolerance.",
        "Exact == fails because of the rounding error. math.isclose compares with a relative tolerance (1e-9 by default). NumPy's equivalent is np.isclose / np.allclose.",
        topic="floats", level=3),
    out('print(1e16 + 1 == 1e16)',
        ["True", "False", "OverflowError", "1e16"], 0,
        "A float has about 15-16 significant decimal digits.",
        "At 1e16 the gap between neighbouring floats is 2, so adding 1 rounds back to 1e16. Big + small loses the small part.",
        topic="floats", level=3),
    out('x = float("nan")\nprint(x == x, x != x)',
        ["False True", "True False", "True True", "False False"], 0,
        "NaN means 'not a number'. Is an unknown equal to an unknown?",
        "By the IEEE 754 rules, NaN is not equal to anything, including itself. Use math.isnan(x) to test for it (pandas uses isna()).",
        topic="floats", level=3),
    out('print(round(2.675, 2))',
        ["2.67", "2.68", "2.7", "2.675"], 0,
        "What is 2.675 actually stored as in binary?",
        "2.675 is stored as 2.67499999999999982236431605997495353221893310546875, so it rounds down to 2.67. Not a bug: the decimal you typed isn't the number stored.",
        topic="floats", level=3),
    mcq("What does a single leading underscore, as in `_cache = {}`, mean in Python?",
        ["It's internal by convention, but not enforced",
         "It's private, and outside access raises an error",
         "It's a constant, and reassigning it is an error",
         "It's temporary, and is deleted after its first use"], 0,
        "What happens if another module reads mod._cache?",
        "One leading underscore says 'don't use this from outside', but it is only a hint to other developers (and `from mod import *` skips such names). Nothing stops access.",
        topic="naming", level=3),
    out('x = 10\n\ndef f():\n    print(x)\n    x = 5\n\nf()',
        ["UnboundLocalError", "10", "5", "10\n5"], 0,
        "Python decides which names are local by scanning the whole function body before running it.",
        "Because x is assigned somewhere in f, x is local throughout f. The print reads the local x before it has a value: UnboundLocalError (a subclass of NameError).",
        topic="scope", level=3),
    out('count = 0\n\ndef inc():\n    global count\n    count += 1\n\ninc()\ninc()\nprint(count)',
        ["2", "0", "1", "UnboundLocalError"], 0,
        "The global statement changes where count lives for this function.",
        "`global count` makes the assignment update the module-level count. Without it, count += 1 would raise UnboundLocalError.",
        topic="scope", level=3),
    out('x = 10\n\ndef f():\n    return x\n\nx = 20\nprint(f())',
        ["20", "10", "NameError", "None"], 0,
        "When is the name x looked up: when f is defined or when it is called?",
        "Global names are looked up when the function runs, not when it's defined. By then x is 20.",
        topic="scope", level=3),
    fill("The keyword that lets a nested function rebind a variable of its enclosing (outer, non-global) function is ____.", "nonlocal",
         "`global` would reach too far out. This one stops at the enclosing function.",
         "nonlocal x points the name at the nearest enclosing function's x. global is for module-level names.",
         topic="scope", level=3),

    # ------------------------------------------------------------------ L4
    out('a = 257\nb = 257\nprint(a is b)',
        ["True", "False", "SyntaxError", "None"], 0,
        "This whole snippet is compiled as one unit. What does the compiler do with equal constants?",
        "257 is outside the small-int cache, but both literals are in the same code object and the compiler stores equal constants once. So a and b share one object. Typed on two separate REPL lines it would be False.",
        topic="caching", level=4),
    mcq("In the REPL, `a = 1000` then (on a new line) `b = 1000` then `a is b` gives False, but the same three lines in a .py file give True. Why?",
        ["Each REPL line is compiled on its own, a file as one unit",
         "The REPL turns off the small-int cache, a file leaves it on",
         "A file is run by a JIT that merges values, the REPL isn't",
         "The REPL stores numbers as text, a file stores them as ints"], 0,
        "What does Python do with source code before running it, and how much at a time?",
        "Constants are shared within one code object. A module compiles as one unit, so both names get the same 1000; the REPL compiles each statement on its own, so there are two separate 1000 objects. This is exactly why `is` on numbers is unreliable.",
        topic="caching", level=4),
    out('print({1: "a", True: "b", 1.0: "c"})',
        ["{1: 'c'}", "{1: 'a', True: 'b', 1.0: 'c'}", "{True: 'c'}", "{1: 'a', True: 'b'}"], 0,
        "Dict keys are matched by hash and ==.",
        "1, True and 1.0 are equal and have the same hash, so they're one key. The first key object (1) is kept and the value is overwritten each time, ending as 'c'.",
        topic="core-types", level=4),
    out('i = 0\nx = [0, 0]\ni, x[i] = 1, 5\nprint(x)',
        ["[0, 5]", "[5, 0]", "[0, 0]", "IndexError"], 0,
        "The right side is evaluated first; then the targets are assigned left to right.",
        "First i = 1, THEN x[i] = 5 using the new i, so x[1] becomes 5. Swaps that index with a name being reassigned in the same statement are a classic subtle bug.",
        topic="unpacking", level=4),
    out('print(0.1 + 0.2 + 0.3 == 0.3 + 0.2 + 0.1)',
        ["False", "True", "0.6", "TypeError"], 0,
        "Each + rounds its result. Does the order of rounding matter?",
        "Float addition isn't associative: (0.1+0.2)+0.3 = 0.6000000000000001 but (0.3+0.2)+0.1 = 0.6. That's why summing the same numbers in a different order (e.g. on a GPU) gives slightly different results.",
        topic="floats", level=4),
    out('n = 2 ** 53 + 1\nprint(n == float(n), float(n) == n - 1)',
        ["False True", "True True", "True False", "False False"], 0,
        "A float has 53 bits of mantissa. Python's int-to-float comparison is exact.",
        "float(2**53 + 1) rounds to 2**53. Python compares int and float exactly (it doesn't convert the int to float first), so n != float(n), but float(n) equals 2**53.",
        topic="floats", level=4),
    out('from decimal import Decimal\nprint(Decimal(0.1) == Decimal("0.1"))',
        ["False", "True", "TypeError", "0.1"], 0,
        "What value does the float 0.1 really hold?",
        "Decimal(0.1) captures the float's exact binary value (0.1000000000000000055511151231257827...). Decimal('0.1') is exactly one tenth. Build Decimals from strings.",
        topic="floats", level=4),
    out('x = float("nan")\nprint(x == x, [x] == [x])',
        ["False True", "False False", "True True", "True False"], 0,
        "List comparison takes a shortcut when two elements are the very same object.",
        "Container comparisons check identity first (`is`) before calling ==. The same NaN object is identical to itself, so [x] == [x] is True even though x == x is False.",
        topic="identity", level=4),
    out('x = 1\n\ndef outer():\n    x = 2\n    def inner():\n        nonlocal x\n        x += 1\n    inner()\n    return x\n\nprint(outer(), x)',
        ["3 1", "2 1", "3 3", "2 2"], 0,
        "nonlocal reaches the nearest enclosing FUNCTION scope, not the global.",
        "inner's nonlocal x refers to outer's x (2), which becomes 3. The global x is never touched and stays 1.",
        diagram="""
global   x = 1          <- untouched
 outer   x = 2 -> 3     <- nonlocal target
  inner  x += 1
""",
        topic="scope", level=4),
    mcq("In what order does Python look up a plain name like `len` inside a nested function?",
        ["Local, Enclosing, Global, Built-in",
         "Global, Local, Enclosing, Built-in",
         "Built-in, Global, Enclosing, Local",
         "Local, Global, Enclosing, Built-in"], 0,
        "The rule is usually remembered as four letters.",
        "LEGB: Local, then Enclosing functions, then Global (the module), then Built-in. The first scope that has the name wins. That's why defining a global called len shadows the built-in for the whole module.",
        topic="scope", level=4),
    mcq("An interviewer asks: 'Is Python pass-by-value or pass-by-reference?' Which answer is most accurate?",
        ["By sharing: the parameter is a new name for the same object",
         "By reference: the parameter is an alias of the caller's variable",
         "By value: the parameter is bound to a fresh copy of the object",
         "By value for ints and strings, by reference for lists and dicts"], 0,
        "What happens if the function does `param = something_else`?",
        "Neither classic term fits: Python passes object references by value ('call by sharing'). So mutating an argument is visible to the caller, but rebinding the parameter is not. That ints and lists are passed differently is a common myth: they are passed the same way; ints just can't be mutated.",
        analogy="Same as Java object references: you can call setters on the object, but reassigning the parameter doesn't affect the caller.",
        topic="binding", level=4),
    tf("Running `x = []` a second time leaves x pointing at the same empty list object as before.", False,
       "Does a list literal create an object each time it runs?",
       "Every evaluation of [] creates a fresh mutable list. (Immutable constants like 257 or 'abc' can be shared, mutable ones never are.)",
       topic="identity", level=3),

    # ------------------------------------------------------------------ conceptual mix
    fill("To convert the text '42' into a whole number you write ____('42').", "int",
         "The converter has the same name as the type. What does type(42) show?",
         "int('42') gives the number 42. float('42') would give 42.0 and str(42) goes back to text.",
         topic="conversion", level=1),
    tf("True and False must be written with a capital first letter in Python.", True,
       "How does Python print the result of 1 < 2?",
       "Python's booleans are True and False. Lowercase true is just an undefined name and raises NameError.",
       topic="core-types", level=1),
    mcq("After `x = 5` and then `x = \"five\"`, what actually changed?",
        ["x now points at a different object; the 5 wasn't changed",
         "The object 5 was converted in place into the string 'five'",
         "The declared type of x was changed from int to str",
         "x kept its int type, so 'five' was stored as a number"], 0,
        "Does a type belong to the name or to the value?",
        "Rebinding moves the label x to a new object. The type belongs to the object, which is what 'dynamically typed' means.",
        topic="dynamic-typing", level=2),
    mcq("You're storing prices in rupees and paise and need exact sums. What's the right choice?",
        ["Decimal built from strings, or ints counting paise",
         "float, rounded to 2 decimals after each operation",
         "float, which is exact up to 2 decimal places",
         "str, converted to float only when adding up"], 0,
        "Which types avoid binary rounding error?",
        "Binary floats can't hold most decimal fractions exactly. Decimal('19.99') or integer paise (1999) keep money exact. For ML metrics floats are fine; compare with a tolerance. Rounding a float after every step still stores only the nearest binary value, and one forgotten round lets the error through.",
        topic="floats", level=2),
    tf("`float('nan')` raises a ValueError, because the text is not a number.", False,
       "Does the float format have room for special values?",
       "float() accepts 'nan', 'inf' and '-inf' and returns the special values of the IEEE 754 format. So checking user input with try/except float(...) lets 'nan' through: test with math.isfinite too. You'll see inf and nan in ML when a loss explodes.",
       topic="conversion", level=3),

    # ------------------------------------------------------------------ L1 (extra)
    out('a = 3\nb = a * 2\na = 100\nprint(b)',
        ["6", "200", "100", "NameError"], 0,
        "b was calculated once, at the moment line 2 ran.",
        "b = a * 2 stores the result 6, not the formula. Changing a afterwards doesn't recompute b.",
        analogy="Not like a spreadsheet cell with a formula: more like pasting the value.",
        topic="binding", level=1),
    mcq("A training script has `lr = 0.001`, `epochs = 10`, `model_name = \"bert\"` and `use_gpu = True`. What are their types, in order?",
        ["float, int, str, bool", "int, int, str, str", "float, float, str, bool", "decimal, int, text, boolean"], 0,
        "A dot makes a float; quotes make a str; True has no quotes.",
        "0.001 is a float, 10 is an int, 'bert' is a str and True is a bool. Python works these out from the values; you never write the types yourself.",
        topic="core-types", level=1),
    tf("A variable name can contain a space, as in `learning rate = 0.01`.", False,
       "How would Python know where the name ends?",
       "Names can't contain spaces. Use snake_case instead: learning_rate = 0.01.",
       topic="naming", level=1),
    out('print(float("2.5") * 2)',
        ["5.0", "2.52.5", "5", "TypeError"], 0,
        "After float(), is it still text?",
        "float('2.5') turns the text into the number 2.5, and 2.5 * 2 is 5.0. Without the conversion, '2.5' * 2 would repeat the text: '2.52.5'.",
        topic="conversion", level=1),
    mcq("What kind of numbers are a neural network's weights usually stored as?",
        ["Floating-point numbers",
         "Whole numbers (integers)",
         "Strings of digits (text)",
         "True/False values (bools)"], 0,
        "Training nudges each weight by a tiny amount. Which type can hold the result?",
        "Weights need fractions, so they're floats. Frameworks use 32-bit floats by default, and often 16-bit floats to save memory on big models.",
        topic="ml-precision", level=1),

    # ------------------------------------------------------------------ L2 (extra)
    out('x, y = "ab"\nprint(y, x)',
        ["b a", "a b", "ab", "ValueError"], 0,
        "A string is a sequence too.",
        "Unpacking works on any iterable with the right number of items. 'ab' has two characters, so x = 'a' and y = 'b'.",
        topic="unpacking", level=2),
    mcq('What does the `_` on the left-hand side mean here?',
        ["An ordinary name, by convention for an unused value",
         "A keyword that discards the value without storing it",
         "A wildcard that matches any number of values",
         "A shortcut for the last result, as in the REPL"], 0,
        "Could you write print(_) on the next line?",
        "_ is a normal variable: it takes the file name and label takes 'cat'. Writing _ tells readers (and linters) the value is deliberately ignored. Only the REPL also uses _ for the last result.",
        code='_, label = ("img_001.png", "cat")\nprint(label)',
        analogy='Like skipping a slot in JavaScript destructuring: const [, label] = pair.',
        topic='unpacking', level=2),
    out('print(type(True + 1).__name__, type(10 * 2.0).__name__, type(7 // 2).__name__)',
        ["int float int", "bool float int", "int float float", "int int int"], 0,
        "bool behaves like int; any float in the mix makes a float.",
        "True + 1 is the int 2, 10 * 2.0 is the float 20.0, and int // int stays an int (3).",
        topic="core-types", level=2),
    out('print(float("1e-3"), int(True), str(None))',
        ["0.001 1 None", "1e-3 1 None", "ValueError", "0.001 True ''"], 0,
        "float() understands scientific notation, the way learning rates are often written.",
        "float('1e-3') is 0.001, int(True) is 1, and str(None) is the text 'None' (not an empty string). Config files often store learning rates as '1e-3'.",
        topic="conversion", level=2),
    out('print(bool([]), bool([0]), bool(0.0), bool(" "))',
        ["False True False True", "False False False False", "True True False True", "False True False False"], 0,
        "bool() asks 'is it empty or zero?', not 'what's inside?'.",
        "An empty list is False, but [0] has one item, so it's True. 0.0 is False, and ' ' is a non-empty string (a space), so it's True.",
        topic="conversion", level=2),
    fill("The statement that removes a name (not necessarily the object) is ____ x.", "del",
         "SQL and JavaScript spell this word out in full; Python shortens it.",
         "del x unbinds the name x. The object is only freed once nothing else refers to it.",
         topic="binding", level=2),
    mcq('This prints 8 abab [1, 1]. What idea does it show?',
        ["Duck typing: any object that supports * 2 will do",
         "Overloading: Python made three versions of double",
         "Coercion: Python turned each argument into a number",
         "Generics: double declares a type parameter for x"], 0,
        "What does Python check about x before it runs x * 2?",
        "Python runs whatever * means for the object it gets: number multiply, string repeat, list repeat. This is 'duck typing'.",
        code='def double(x):\n    return x * 2\n\nprint(double(4), double("ab"), double([1]))',
        analogy="'If it walks like a duck and quacks like a duck, it's a duck': behaviour matters, not declared type.",
        topic='dynamic-typing', level=2),
    tf("A variable assigned at the top level of a notebook cell is a global, so a function defined later can read it.", True,
       "Notebook cells all run in one module namespace.",
       "Top-level names in a notebook are globals. A function can read them, which is handy but also how a function quietly depends on a variable you later change or delete.",
       topic="scope", level=2),
    out('if True:\n    msg = "hi"\nfor i in range(3):\n    pass\nprint(msg, i)',
        ["hi 2", "NameError", "hi 3", "hi None"], 0,
        "Do if blocks and for loops create their own scope in Python?",
        "Only functions (and classes, modules, comprehensions) create scopes. msg and the loop variable i are still alive after the blocks; i keeps its last value, 2.",
        analogy="Like JavaScript's var, not let: no block scope.",
        topic="scope", level=2),
    mcq("Which name follows the Python convention for a constant such as the maximum sequence length?",
        ["MAX_SEQ_LEN", "maxSeqLen", "max_seq_len", "MaxSeqLen"], 0,
        "Constants are 'shouted'.",
        "UPPER_SNAKE_CASE signals 'don't change this'. Python doesn't enforce it: it's a convention, like a code review rule.",
        topic="naming", level=2),
    out('import torch\nprint(torch.tensor(0.1).dtype, torch.tensor([1, 2]).dtype)',
        ["torch.float32 torch.int64", "torch.float64 torch.int64", "torch.float32 torch.int32", "torch.float64 torch.int32"], 0,
        "PyTorch picks a default float type that is smaller than Python's float.",
        "A Python float becomes float32 in PyTorch (Python itself uses 64-bit floats), and Python ints become int64. NumPy, by contrast, defaults to float64.",
        topic="ml-precision", level=2),
    tf("Python's built-in float is a 32-bit number, so it keeps fewer digits than NumPy's float64.", False,
       "About how many significant digits does a plain Python float keep?",
       "Python has a single float type: a 64-bit IEEE 754 double with about 15-16 significant digits, the same format as NumPy's float64. NumPy and PyTorch add smaller types like float32 and float16.",
       topic="ml-precision", level=2),

    # ------------------------------------------------------------------ L3 (extra)
    out('base = {"lr": 0.1, "layers": [64]}\nexp = base.copy()\nexp["lr"] = 0.01\nexp["layers"].append(32)\nprint(base)',
        ["{'lr': 0.1, 'layers': [64, 32]}", "{'lr': 0.1, 'layers': [64]}",
         "{'lr': 0.01, 'layers': [64, 32]}", "{'lr': 0.01, 'layers': [64]}"], 0,
        ".copy() makes a new dict, but what about the list inside it?",
        "A shallow copy has its own keys, so changing exp['lr'] is safe. But both dicts point at the SAME inner list, so append shows up in base. Use copy.deepcopy for nested experiment configs.",
        diagram="""
base --> {'lr': 0.1,  'layers': --+
exp  --> {'lr': 0.01, 'layers': --+--> [64, 32]
          own values             shared list
""",
        topic="binding", level=3),
    out('x = y = []\nx.append(1)\nprint(y)',
        ["[1]", "[]", "None", "SyntaxError"], 0,
        "How many lists does `x = y = []` create?",
        "Chained assignment evaluates [] once and binds both names to that one list. With numbers it seems harmless because ints can't be mutated; with lists it's an aliasing bug. Write x, y = [], [] for two lists.",
        diagram="""
x = y = []      x --+
                    +--> [1]
                y --+
""",
        topic="binding", level=3),
    out('print(isinstance(True, int), type(True) == int)',
        ["True False", "False False", "True True", "False True"], 0,
        "isinstance accepts subclasses; type() == doesn't.",
        "bool is a subclass of int, so isinstance(True, int) is True, but its exact type is bool. A JSON validator that checks isinstance(v, int) will accept True as a number.",
        topic="core-types", level=3),
    mcq('What is z in this snippet?',
        ["A complex number: the imaginary unit",
         "An integer: 1 with a unit label j",
         "A float: 1.0 in engineering notation",
         "An error: the name j isn't defined"], 0,
        "In maths, which number gives -1 when you square it?",
        'Python has a built-in complex type: 1j squared is -1, shown as (-1+0j). You meet it in signal processing and FFTs (np.fft returns complex arrays).',
        code='z = 1j\nprint(type(z).__name__, z ** 2)',
        topic='core-types', level=3),
    out('preds = [1, 0, 1, 1]\nlabels = [1, 1, 1, 0]\ncorrect = [p == y for p, y in zip(preds, labels)]\nprint(sum(correct) / len(correct))',
        ["0.5", "2", "[True, False, True, False]", "TypeError"], 0,
        "What does sum() do with True and False?",
        "Each comparison gives a bool, and bools add like 1 and 0. Two of four predictions match, so the accuracy is 2 / 4 = 0.5. NumPy does the same with (preds == labels).mean().",
        topic="core-types", level=3),
    out('print(float("1e3"), int("1e3"))',
        ["ValueError", "1000.0 1000", "1000.0 1e3", "1e3 1000"], 0,
        "Python evaluates every argument before print shows anything.",
        "float() accepts scientific notation but int() does not, so int('1e3') raises ValueError and nothing is printed. Use int(float('1e3')) for values like '1e3' from a config.",
        topic="conversion", level=3),
    out('print(bin(10), hex(255), oct(8))',
        ["0b1010 0xff 0o10", "1010 ff 10", "0b1010 0xFF 0o8", "10 255 8"], 0,
        "These return strings with a prefix that names the base.",
        "bin, hex and oct return strings like '0b1010'. To go back, int('0xff', 16) or int('ff', 16) both give 255.",
        topic="conversion", level=3),
    out('import json\nprint(json.dumps({"ok": True, "missing": None}))',
        ['{"ok": true, "missing": null}', "{'ok': True, 'missing': None}",
         '{"ok": True, "missing": None}', "TypeError"], 0,
        "JSON has its own spelling for booleans and 'nothing'.",
        "json.dumps converts True -> true, None -> null and uses double quotes. That's the text an API or an LLM tool call expects; print(dict) is NOT valid JSON.",
        analogy="Python's JSON.stringify.",
        topic="conversion", level=3),
    mcq("scale('ab') returns 'abab' even though n is hinted as int. What does this show?",
        ["Hints are stored but not enforced at runtime",
         "Hints make Python convert the argument first",
         "Hints are enforced for return values only",
         "Hints are enforced only under python -O"], 0,
        "Did anything complain when a str arrived?",
        "Python keeps the hints in __annotations__ (that's what FastAPI and Pydantic read to validate data), but calling with a str runs fine: 'ab' * 2 = 'abab'. Checking is the job of mypy or a library.",
        code='def scale(n: int) -> int:\n    return n * 2\n\nprint(scale("ab"), scale.__annotations__)',
        analogy='Like TypeScript types, which are erased before the JavaScript runs.',
        topic='dynamic-typing', level=3),
    mcq("A data validator accepts a field if `isinstance(v, (int, float))`. Which unexpected value also passes?",
        ["True, because bool is a subclass of int",
         "'3', because its text is a valid number",
         "None, because it counts as zero",
         "[1], because its only item is an int"], 0,
        "Take each value's type and ask which classes it inherits from.",
        "isinstance(True, int) is True, so booleans sneak through number checks. Reject them explicitly: `isinstance(v, (int, float)) and not isinstance(v, bool)`.",
        topic="dynamic-typing", level=3),
    out('d = {}\nd[[1, 2]] = "x"',
        ["TypeError", "ValueError", "KeyError", "Nothing: d becomes {[1, 2]: 'x'}"], 0,
        "Can a dict key be something that might change later?",
        "Lists are mutable and therefore unhashable: TypeError: unhashable type: 'list'. Use a tuple, d[(1, 2)] = 'x', which is how you key a cache by a pair of values.",
        topic="identity", level=3),
    out('t = (1, 2)\nu = t\nt += (3,)\nprint(t, u)',
        ["(1, 2, 3) (1, 2)", "(1, 2, 3) (1, 2, 3)", "TypeError", "(1, 2) (1, 2)"], 0,
        "A tuple can't be changed, so what must += do?",
        "For an immutable tuple, t += (3,) builds a new tuple and rebinds t. u still points at the original. For a list, += would mutate in place and both names would see the change.",
        topic="identity", level=3),
    tf("True, False and None are singletons (only one object of each exists), so `flag is True` works, but `if flag:` is still the idiomatic test.", True,
       "How many True objects can there be?",
       "bool() always returns one of the two cached objects, and None is unique. `if flag:` is preferred because it also handles truthy values like 1; use `is None` for None checks.",
       topic="identity", level=3),
    mcq("Why does CPython pre-create and share the integers from -5 to 256?",
        ["They're used constantly, so sharing them saves allocations",
         "They're the only integers that fit in a single byte",
         "They have to be safe to compare with `is` in user code",
         "They can't be created once a program has started running"], 0,
        "Which integers do loops, lengths and indexes use most?",
        "It's a speed and memory optimisation for very common values, safe because ints are immutable. It's not a promise of the language, so code must still use == for numbers.",
        analogy="Like a flyweight or a connection pool: hand out shared instances instead of creating new ones.",
        topic="caching", level=3),
    out('import math\ntotal = 0.0\nfor v in [0.1] * 10:\n    total += v\nprint(total == 1.0, math.fsum([0.1] * 10) == 1.0)',
        ["False True", "True True", "False False", "True False"], 0,
        "Each += rounds; math.fsum tracks the lost bits.",
        "Adding 0.1 ten times in a loop gives 0.9999999999999999. math.fsum keeps the rounding error as it goes and returns the correctly rounded 1.0.",
        topic="floats", level=3),
    fill("The math function that adds a list of floats without accumulating rounding error is math.____.", "fsum",
         "Its name is one letter longer than the built-in that adds up a list.",
         "math.fsum tracks partial sums exactly and rounds once at the end. Useful when summing many small values like per-sample losses.",
         topic="floats", level=3),
    mcq('This prints nan nan True. Why does one overflowing value often turn a whole training loss into nan?',
        ["inf - inf and inf * 0 give nan, which then spreads",
         "Any float above 1e308 is converted straight to nan",
         "Dividing an ordinary number by inf gives nan",
         "inf compares equal to nan, so the two get mixed up"], 0,
        "What should infinity minus infinity be, and what does nan plus 1 give?",
        "inf - inf and inf * 0 have no defined value, so they give nan, and any arithmetic with nan gives nan again. inf is bigger than any finite number, and 1 / inf is simply 0.0. So one overflowing value turns into inf, then nan, and then the whole loss is nan.",
        code='inf = float("inf")\nprint(inf - inf, inf * 0, inf > 10 ** 308)',
        topic='floats', level=3),
    out('print(f"{0.1:.20f}")',
        ["0.10000000000000000555", "0.10000000000000000000", "0.1", "0.09999999999999999999"], 0,
        "Asking for 20 decimals shows what's really stored.",
        "The float closest to 0.1 is slightly above it. Printing with many decimals reveals the binary rounding that print() normally hides by showing the shortest form that round-trips.",
        topic="floats", level=3),
    out('first, *mid, last = range(5)\na, *b = (1,)\nprint(mid, b)',
        ["[1, 2, 3] []", "(1, 2, 3) ()", "[1, 2, 3] None", "ValueError"], 0,
        "The starred name can sit anywhere and can end up empty.",
        "*mid takes everything between the first and the last item, always as a list. With only one item, a gets it and *b collects nothing: an empty list, not an error.",
        topic="unpacking", level=3),
    out('a, b = {"x": 1, "y": 2}\nprint(a, b)',
        ["x y", "1 2", "('x', 1) ('y', 2)", "ValueError"], 0,
        "What do you get when you iterate over a dict?",
        "Iterating a dict gives its keys, so unpacking takes the keys in insertion order. Use a, b = d.values() or d.items() for the other parts.",
        topic="unpacking", level=3),
    out('a, b = 1',
        ["TypeError", "ValueError", "SyntaxError", "Nothing: a = 1 and b = None"], 0,
        "Is there anything to unpack in an int?",
        "TypeError: cannot unpack non-iterable int object. Compare ValueError, which you get when the thing IS iterable but has the wrong number of items. A function that returns one value instead of a pair shows up like this.",
        topic="unpacking", level=3),
    mcq("Which of these lines is a SyntaxError?",
        ["*a, *b = [1, 2, 3]",
         "a, *b = [1]",
         "*a, b = [1, 2]",
         "[a, *b] = 1, 2, 3"], 0,
        "In which line could the values be split between the names in more than one way?",
        "Only one starred target is allowed per unpacking, since two would be ambiguous. The others are valid: a, *b = [1] gives b = [], *a, b = [1, 2] gives a = [1], and [a, *b] = 1, 2, 3 gives b = [2, 3].",
        topic="unpacking", level=3),
    tf("Annotating `MAX_LEN: Final = 512` (from typing) makes a later `MAX_LEN = 1024` raise an error at runtime.", False,
       "Are type hints enforced when the program runs?",
       "Final, like every hint, is for type checkers. mypy reports the reassignment; Python runs it happily. Constants in Python are a convention plus tooling, not a runtime rule.",
       topic="naming", level=3),
    mcq("Why is this code valid even though match and case begin Python's pattern-matching statement?",
        ["They're soft keywords, special only in a match statement",
         "They stopped being keywords when Python 3.13 came out",
         "They're lowercase, and lowercase keywords can be names",
         "They're keywords only in a file that imports `match`"], 0,
        "Older code already had variables called match. Did the new statement break it?",
        "match, case and type only act as keywords in the specific statements that use them, so they're still allowed as ordinary names. Hard keywords like for or class can never be names.",
        code='match = 5\ntype_ = "x"\ncase = [match, type_]\nprint(case)',
        analogy="Like JavaScript's contextual keywords such as `of` and `async`, which still work as variable names.",
        topic='naming', level=3),
    out('sum = 10          # shadows the built-in\ndel sum\nprint(sum([1, 2]))',
        ['3', 'TypeError', 'NameError', '10'], 0,
        'Deleting the global name uncovers what was underneath.',
        'Once the global sum is deleted, lookup falls through to the built-ins (LEGB) and finds the real sum. This is how you fix a notebook where someone wrote `sum = 0` without restarting the kernel.',
        analogy='Like removing a local override so the default setting shows through again.',
        topic='naming', level=3),
    tf('`global created` lets setup() create a brand-new module-level variable, so this snippet prints yes.', True,
       "Does the name have to exist before `global` mentions it?",
       'The global statement makes the assignment create the module-level variable. Handy, but functions that create globals make code hard to follow; return values instead.',
       code='def setup():\n    global created\n    created = "yes"\n\nsetup()\nprint(created)',
       topic='scope', level=3),
    out('items = []\n\ndef add(x):\n    items.append(x)\n\nadd(1)\nadd(2)\nprint(items)',
        ["[1, 2]", "[]", "UnboundLocalError", "NameError"], 0,
        "Is items being assigned inside add, or only used?",
        "Calling a method on a global is a read, not an assignment, so no `global` is needed and the shared list is mutated. Only `items = ...` or `items += ...` inside the function would make it local.",
        topic="scope", level=3),
    mcq("How does CPython mainly decide when to free an object?",
        ["When its reference count drops to 0",
         "When a timed scan of all memory finds it",
         "When the function that created it returns",
         "When the program calls free() on it"], 0,
        "After `b = a`, does `del a` free the object? Why not?",
        "Each object counts the names and containers pointing at it. Most objects are freed the moment the last reference goes away, which makes Python's memory use predictable. The gc module adds a separate collector for reference cycles that counting alone can't free.",
        topic="lifetime", level=3),
    out('import sys\nx = []\nbefore = sys.getrefcount(x)\ny = x\nprint(sys.getrefcount(x) - before)',
        ['1', '0', '2', 'TypeError'], 0,
        'y = x adds one more name pointing at the same list.',
        'Binding y to the same list adds one reference. (getrefcount itself always reports one extra for its own argument, which is why we compare differences.)',
        diagram="""
x --+
    +--> [ ]    y = x adds one reference
y --+
""",
        topic='lifetime', level=3),
    out('class Model:\n    def __del__(self):\n        print("freed")\n\nm = Model()\nn = m\ndel m\nprint("after del m")\ndel n\nprint("end")',
        ["after del m\nfreed\nend", "freed\nafter del m\nend", "after del m\nend\nfreed", "freed\nfreed\nend"], 0,
        "The object is freed only when its LAST reference goes.",
        "del m removes one of two names, so the object stays alive. del n drops the count to 0 and CPython frees it right away, running __del__.",
        diagram="""
m = Model(); n = m    refcount 2
del m                 refcount 1   (still alive)
del n                 refcount 0   -> freed, __del__ runs
""",
        topic="lifetime", level=3),
    fill("The standard-library module whose collect() function runs the cycle garbage collector is called ____.", "gc",
         "The module is named after its job, cut down to two letters.",
         "gc.collect() finds groups of objects that only reference each other and frees them. Reference counting handles everything else.",
         topic="lifetime", level=3),
    out('import numpy as np\nx = np.float16(65504)\nprint(x * np.float16(2))',
        ["inf", "131008.0", "65504.0", "OverflowError"], 0,
        "65504 is the largest number float16 can hold.",
        "float16 has only 5 exponent bits, so anything past 65504 overflows to inf (NumPy just warns). That's why fp16 training needs loss scaling and why bfloat16 became popular.",
        topic="ml-precision", level=3),
    mcq('A float32 step counter stops increasing after about 16.7 million steps. What does this snippet (which prints True) show?',
        ["At 2**24, adding 1 in float32 rounds back to it",
         "At 2**24, float32 overflows and becomes inf",
         "NumPy clips float32 values to at most 2**24",
         "NumPy compares float32 values to 7 digits only"], 0,
        "How many bits of precision does a float32 have, and what does that mean for big whole numbers?",
        "From 2**24 (16,777,216) up, float32 can't represent every integer: the next value it can hold is 2**24 + 2, so 2**24 + 1 rounds back to 2**24. A float32 counter that adds 1 per training step or token silently sticks there.",
        code='import numpy as np\nbig = np.float32(2 ** 24)\nprint(big + np.float32(1) == big)',
        diagram="""
float32 near 2**24 (16,777,216):
  ... 16777215   16777216   16777218 ...   gap is now 2
16777216 + 1 = 16777217 -> not representable -> 16777216
""",
        topic='ml-precision', level=3),
    mcq("Why do deep-learning frameworks default to float32 instead of the float64 that Python and NumPy use?",
        ["It takes half the memory, runs faster and is precise enough",
         "It can store negative numbers, which float64 can't do",
         "It is more precise than float64 for very small gradients",
         "It is the only float type that a GPU is able to store"], 0,
        "What does each extra byte per weight cost, and what does it buy?",
        "Each float32 weight is 4 bytes instead of 8, and GPUs run float32 (and float16/bfloat16) far faster. Its roughly 7 significant digits are enough for weights and gradients: training noise is much bigger than float32 rounding, so the extra precision buys nothing.",
        topic="ml-precision", level=3),
    out('import numpy as np\nw = np.zeros(1_000_000, dtype=np.float32)\nprint(w.nbytes, w.astype(np.float16).nbytes)',
        ["4000000 2000000", "8000000 4000000", "1000000 1000000", "4000000 4000000"], 0,
        "float32 is 4 bytes per number, float16 is 2.",
        "One million float32 values take 4 MB; casting to float16 halves it. The same maths sizes an LLM: 7 billion parameters is about 28 GB in fp32 but 14 GB in fp16.",
        diagram="""
dtype     bytes   1M params   7B params
float64     8       8 MB       56 GB
float32     4       4 MB       28 GB
float16     2       2 MB       14 GB
""",
        topic="ml-precision", level=3),
    mcq("`json.dumps({\"acc\": acc})` fails with 'Object of type float32 is not JSON serializable', where acc came from a NumPy array. What's the fix?",
        ["Convert it with acc.item() or float(acc)",
         "Round it first with round(acc, 2)",
         "Wrap it first with np.array(acc)",
         "Pass ensure_ascii=False to json.dumps"], 0,
        "NumPy scalars look like numbers but aren't Python's own types.",
        "json only knows Python's built-in int, float, str, bool, None, list and dict. .item() or float()/int() turns a NumPy scalar into one. This bites when logging metrics or returning them from an API.",
        topic="ml-precision", level=3),

    # ------------------------------------------------------------------ L4 (extra)
    out('print(hash(-1) == hash(-2), hash(-1))',
        ["True -2", "False -1", "True -1", "False -2"], 0,
        "In CPython's C code, -1 is reserved as an error signal for hash functions.",
        "hash(-1) can't be -1, because -1 means 'an error happened' inside CPython, so it's quietly changed to -2. The dict still works: equal hashes only mean a collision, and == settles it.",
        topic="core-types", level=4),
    out('print(int("１２") + 1)',
        ["13", "ValueError", "１３", "121"], 0,
        "These are full-width digits, common in Japanese and Chinese text.",
        "int() accepts any Unicode decimal digit, so full-width '１２' becomes 12. Text scraped for NLP can contain such digits; normalise with unicodedata.normalize('NFKC', s) if you need plain ASCII.",
        topic="conversion", level=4),
    out('print(int("0b101", 0), int("0o17", 0), int("0x1f", 0))',
        ["5 15 31", "ValueError", "101 17 1f", "5 17 31"], 0,
        "Base 0 means 'work out the base from the prefix'.",
        "With base 0, int reads the 0b / 0o / 0x prefix just like Python literals: binary 101 = 5, octal 17 = 15, hex 1f = 31. Without base 0, int('0x1f') is a ValueError.",
        topic="conversion", level=4),
    out('t = (1, [2])\ntry:\n    t[1] += [3]\nexcept TypeError:\n    print("TypeError")\nprint(t)',
        ["TypeError\n(1, [2, 3])", "(1, [2, 3])", "TypeError\n(1, [2])", "(1, [2])"], 0,
        "t[1] += [3] is two steps: extend the list in place, then store it back into the tuple.",
        "list.__iadd__ extends the list in place (that succeeds), then Python tries t[1] = result, which fails because tuples don't support item assignment. You get the error AND the change.",
        diagram="""
t[1] += [3]
 1) tmp = t[1].__iadd__([3])   list becomes [2, 3]  OK
 2) t[1] = tmp                 tuple assignment     TypeError
""",
        topic="identity", level=4),
    tf("For any object, `a is b` being True guarantees `a == b` is True.", False,
       "Think of the one float value that isn't equal to itself.",
       "x = float('nan') gives x is x True but x == x False. Any class can also define __eq__ to return something odd. Identity and equality are separate questions.",
       topic="identity", level=4),
    out('import math\nprint(math.isclose(1e-10, 0.0), math.isclose(1e-10, 0.0, abs_tol=1e-9))',
        ['False True', 'True True', 'False False', 'True False'], 0,
        'The default tolerance is RELATIVE to the size of the numbers.',
        "rel_tol=1e-9 scales with the values, and 'relative to zero' is zero, so nothing is close to 0.0 by default. When comparing against 0 (e.g. a loss or gradient), pass abs_tol. np.isclose has a default atol instead.",
        diagram="""
close if |a - b| <= max(rel_tol * max(|a|, |b|), abs_tol)
vs 0.0:  rel_tol * 1e-10 = 1e-19  -> 1e-10 is NOT close
abs_tol=1e-9                      -> 1e-10 is close
""",
        topic='floats', level=4),
    tf('In this snippet -0.0 == 0.0 is True, yet the two zeros can still be told apart with math.copysign or str().', True,
       'IEEE floats have a sign bit, even for zero.',
       "-0.0 and 0.0 compare equal but keep different sign bits, which copysign and str reveal. It shows up as '-0.0' in printed results, e.g. after rounding a tiny negative number.",
       code='import math\nprint(-0.0 == 0.0, math.copysign(1, -0.0), str(-0.0))',
       topic='floats', level=4),
    mcq('This prints True False. What is sys.float_info.epsilon?',
        ["The gap between 1.0 and the next larger float",
         "The smallest positive float Python can store",
         "The rounding error of every float operation",
         "The default tolerance used by math.isclose"], 0,
        "Which of the two additions managed to change 1.0?",
        "sys.float_info.epsilon (about 2.2e-16) is the smallest step from 1.0. Half of it rounds away, so 1.0 + eps/2 is still 1.0. That's why tiny updates to large weights can vanish.",
        code='import sys\neps = sys.float_info.epsilon\nprint(1.0 + eps / 2 == 1.0, 1.0 + eps == 1.0)',
        diagram="""
1.0                     1.0 + eps    (no float in between)
 |-----------+-----------|
        1.0 + eps/2  -> rounds back to 1.0
""",
        topic='floats', level=4),
    out('total = 0.0\nfor v in [0.1] * 10:\n    total += v\nprint(total == 1.0, sum([0.1] * 10) == 1.0)',
        ["False True", "False False", "True True", "True False"], 0,
        "Since Python 3.12, sum() of floats is smarter than a plain loop.",
        "The loop gives 0.9999999999999999, but sum() now uses compensated (Neumaier) summation for floats and returns 1.0. Code that compares results across Python versions can change because of this.",
        topic="floats", level=4),
    out('x = [0, 0]\ni = 0\ni = x[i] = 1\nprint(x)',
        ["[0, 1]", "[1, 0]", "[1, 1]", "SyntaxError"], 0,
        "In a chained assignment the targets are assigned left to right, after the value is computed.",
        "The value 1 is computed once, then i = 1, then x[i] = 1 using the NEW i, so x[1] changes. In JavaScript the same line changes x[0], because x[i] is worked out before i gets its new value.",
        diagram="""
i = x[i] = 1
  value: 1
  step 1: i = 1
  step 2: x[i] = 1   -> x[1] = 1
""",
        topic="unpacking", level=4),
    mcq('What does this snippet (which prints False 1234) show about `__pin`?',
        ["It's renamed to _Account__pin, not made private",
         "It's private and can't be read outside the class",
         "It's deleted as soon as the class is created",
         "It's turned into a constant that can't change"], 0,
        "hasattr says False, yet 1234 was still printed. How?",
        "This is name mangling: inside a class, Python renames __pin to _Account__pin so subclasses don't clash with it by accident. It isn't real privacy: the mangled name is still reachable.",
        code='class Account:\n    __pin = 1234\n\nprint(hasattr(Account, "__pin"), Account._Account__pin)',
        analogy="Not Java's private: more like a namespaced key that avoids collisions.",
        topic='naming', level=4),
    out('ﬁle = 1          # the first two letters are the single "fi" ligature character\nprint(file)',
        ["1", "NameError", "SyntaxError", "<class 'file'>"], 0,
        "Python normalises identifiers with Unicode NFKC when it reads them.",
        "The ligature ﬁ is NFKC-normalised to the two letters 'fi', so ﬁle and file are the same name. Identifiers that look different can collide, and text copied from PDFs often contains ligatures.",
        topic="naming", level=4),
    out('try:\n    1 / 0\nexcept ZeroDivisionError as e:\n    pass\nprint(e)',
        ["NameError", "division by zero", "ZeroDivisionError", "None"], 0,
        "The except ... as name is cleaned up at the end of the block.",
        "Python deletes e when the except block ends, to break a reference cycle between the exception, its traceback and the frame. Save it to another name (err = e) if you need it later.",
        topic="scope", level=4),
    out('class Config:\n    size = 3\n    try:\n        doubled = [size * 2 for _ in range(2)]\n    except NameError:\n        print("NameError")',
        ["NameError", "Nothing is printed", "[6, 6]", "SyntaxError"], 0,
        "A class body is a scope, but is it an ENCLOSING scope for code inside it?",
        "Class bodies don't act as enclosing scopes for nested functions or comprehensions, so the comprehension can't see size. Refer to it as Config.size after the class, or compute it outside the comprehension.",
        topic="scope", level=4),
    mcq("In a notebook you run `del model` but GPU memory used by PyTorch doesn't go down. Which is the most complete explanation?",
        ["Other references may remain, and PyTorch caches freed memory",
         "del frees nothing in Python until the kernel is restarted",
         "GPU memory is only given back when the machine is rebooted",
         "del skips objects above 1 GB and leaves them to the driver"], 0,
        "What does del actually remove, and who decides when GPU memory goes back to the driver?",
        "The object is freed only when its last reference goes, and notebooks keep hidden ones: the optimizer, the Out[n] / _ output history, a stored exception traceback. Even after freeing, PyTorch's caching allocator keeps the memory reserved for reuse; nvidia-smi still shows it until torch.cuda.empty_cache() or a kernel restart.",
        topic="lifetime", level=4),
    mcq("Why can't reference counting alone free these two Node objects after `del a, b`?",
        ["Each node still refers to the other, so no count reaches 0",
         "del only marks an object; gc.collect() is what frees it",
         "Class instances stay alive until the interpreter exits",
         "They were freed at del; gc.collect() only reports them"], 0,
        "Which references are left once the names a and b are gone?",
        'The two nodes point at each other, so their counts never reach 0. The cycle collector finds such unreachable groups and frees them; gc.collect() returns how many unreachable objects it found.',
        code='import gc\n\nclass Node:\n    pass\n\na, b = Node(), Node()\na.other, b.other = b, a\ndel a, b\nprint(gc.collect() > 0)',
        diagram="""
a --> Node1 --other--> Node2
         ^               |
         +-----other-----+
del a, b: no names left, but each count is still 1
""",
        topic='lifetime', level=4),
    out('import weakref\n\nclass Cache:\n    pass\n\nobj = Cache()\nr = weakref.ref(obj)\nprint(r() is obj)\ndel obj\nprint(r())',
        ['True\nNone', 'True\n<__main__.Cache object>', 'False\nNone', 'TypeError'], 0,
        "A weak reference doesn't count towards keeping the object alive.",
        "r() returns the object while something else keeps it alive. Once the only strong reference is deleted, the object is freed and r() returns None. Caches use weak references so they don't leak memory.",
        diagram="""
obj ==strong==> [Cache]
r   --weak----> [Cache]    (doesn't count)
del obj: count 0 -> freed, r() returns None
""",
        analogy='Like a bookmark to a page that may be deleted: you check if it still exists before using it.',
        topic='lifetime', level=4),
    tf("Since Python 3.12, objects such as None, True and small ints are 'immortal' in CPython: their reference count is fixed and they are never freed.", True,
       "Try sys.getrefcount(None) in 3.13.",
       "PEP 683 made core singletons immortal: getrefcount(None) shows a huge number that never changes. It avoids refcount updates on very hot objects and helps the free-threaded build.",
       topic="lifetime", level=4),
    out('import numpy as np\nprint(np.float32(0.1) == 0.1, np.float32(0.1) == np.float64(0.1))',
        ["True False", "False False", "True True", "False True"], 0,
        "NumPy 2 treats a plain Python float as 'weak' and converts it to the other operand's dtype.",
        "Under NumPy 2's promotion rules (NEP 50), np.float32(0.1) == 0.1 compares in float32, so both sides round the same way: True. Against a real float64 the values differ: float32's 0.1 is 0.10000000149.",
        topic="ml-precision", level=4),
    out('import numpy as np\nprint(isinstance(np.float64(1.5), float), isinstance(np.float32(1.5), float), isinstance(np.int64(1), int))',
        ["True False False", "True True True", "False False False", "True False True"], 0,
        "Only one NumPy scalar type inherits from a Python built-in here.",
        "np.float64 subclasses Python float, but np.float32 and np.int64 don't. Code that checks isinstance(x, int) or serialises to JSON breaks on NumPy ints; convert with .item() or int().",
        topic="ml-precision", level=4),
    fill("The NumPy scalar method that returns the matching plain Python number (np.int64 -> int) is .____().", "item",
         "Same name as the PyTorch method for one-element tensors.",
         "x.item() turns a NumPy scalar or a 1-element PyTorch tensor into a Python int/float. Use it when logging loss.item() so you don't hold on to the computation graph.",
         topic="ml-precision", level=4),
    mcq("Why is bfloat16 often preferred over float16 for training large models?",
        ["It has float32's range, so values rarely overflow",
         "It has more digits of precision than float16",
         "It needs half the memory that float16 needs",
         "It runs on GPUs, while float16 needs a CPU"], 0,
        "Both are 16 bits. Compare how many bits go to the exponent.",
        "Range comes from exponent bits, precision from mantissa bits. bfloat16 keeps float32's 8 exponent bits (up to about 3.4e38) and gives up mantissa bits, which suits gradients that span many orders of magnitude. float16 is more precise but tops out at 65504, so it often needs loss scaling.",
        diagram="""
         sign exponent mantissa   max
float32    1     8       23       3.4e38
bfloat16   1     8        7       3.4e38
float16    1     5       10       65504
""",
        topic="ml-precision", level=4),
    out('import numpy as np\nprint(np.float16(2049), np.float32(2049))',
        ["2048.0 2049.0", "2049.0 2049.0", "2050.0 2049.0", "inf 2049.0"], 0,
        "float16 has 11 bits of precision. Up to which integer is every whole number exact?",
        "float16 represents every integer exactly only up to 2048; above that it moves in steps of 2, and 2049 rounds to 2048. Don't store token ids, counts or indexes in fp16.",
        topic="ml-precision", level=4),
    mcq('What does this snippet (it prints [-2147483648] 2147483648) show?',
        ["NumPy's int32 wraps around silently; Python's int grows",
         "NumPy's int32 raised an OverflowError that print hid",
         "NumPy's int32 became a float; Python's int stayed an int",
         "Both ints overflow at 2**31, but only NumPy's shows it"], 0,
        "Which of the two has a fixed number of bits?",
        "NumPy int32 arrays wrap around silently on overflow (two's complement), while Python ints never overflow. Summing large counts or pixel values in a small int dtype gives silently wrong answers.",
        code='import numpy as np\nx = np.array([2 ** 31 - 1], dtype=np.int32)\nprint((x + 1).tolist(), 2 ** 31 - 1 + 1)',
        diagram="""
int32 range:  -2147483648 ............ 2147483647
2147483647 + 1   --wraps around-->   -2147483648
""",
        analogy="Like Java's int, which silently wraps from Integer.MAX_VALUE to Integer.MIN_VALUE.",
        topic='ml-precision', level=4),

    # ---- round 3: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("What does the line `score = 90` do?",
        ["Makes the name score refer to the value 90",
         "Checks whether score is equal to 90",
         "Creates a constant that can never be changed",
         "Prints 90 on the screen"], 0,
        "One equals sign, not two.",
        "A single = is assignment: Python creates the value 90 and attaches the name score to it. Asking 'is it equal?' needs ==. "
        "Nothing is printed and nothing is locked: you can write score = 95 on the next line. Python has no `const` keyword like JavaScript.",
        topic="binding", level=1,
        analogy="Like sticking a name label on a box: the label points at the box, and you can peel it off and stick it on another one."),
    fill("In `epochs = 10`, the single `=` sign is called the ____ operator.", "assignment",
         "It is not called 'equals': that is the job of ==.",
         "= is the assignment operator: it binds the name on the left to the value on the right. It's different from ==, the equality comparison. "
         "Python reads it right to left: work out the value first, then attach the name.",
         topic="binding", level=1),
    tf("`None` is Python's way of saying 'no value here', much like `null` in JavaScript or Java.", True,
       "What does a function without a return statement give back?",
       "None is a real value of type NoneType. Functions that don't return anything give back None, and it's the usual default for 'not set yet', "
       "e.g. `best_model = None` before training starts. Note the capital N: `none` or `null` would be a NameError.",
       topic="core-types", level=1),
    mcq("Which of these values is a float (a number with a decimal point)?",
        ["3.0", "3", "'3.0'", "True"], 0,
        "Look for the decimal point, and watch out for quotes.",
        "3.0 is a float even though its fractional part is zero. 3 is an int, '3.0' is a string (the quotes make it text) and True is a bool. "
        "type(3.0) shows <class 'float'>. A config value like lr = 0.001 is a float for the same reason.",
        topic="core-types", level=1),
    mcq("A form gives you the text `'2.5'`. Which call turns it into a number you can do maths with?",
        ["float('2.5')", "int('2.5')", "str('2.5')", "num('2.5')"], 0,
        "The number has a decimal part.",
        "float('2.5') gives the number 2.5. int('2.5') raises ValueError because int() only accepts whole-number text, str() leaves it as text, "
        "and Python has no num() function. In JavaScript you'd write parseFloat('2.5').",
        topic="conversion", level=1),
    fill("To turn the number 7 into the text '7' you write ____(7).", "str",
         "The converter has the same name as the type. What does type('7') show?",
         "str(7) gives '7'. You need it when gluing a number into text with +, because 'epoch ' + 7 raises TypeError while 'epoch ' + str(7) works. "
         "f-strings (f'epoch {7}') do the conversion for you.",
         topic="conversion", level=1),
    mcq("In Python, where does the type of a value live?",
        ["On the value itself, not on the name",
         "On the name, fixed at first assignment",
         "In a declaration written before use",
         "Nowhere: Python values have no types"], 0,
        "Try `x = 5` and then `x = 'five'`. Does Python complain?",
        "Every object knows its type (type(x) asks the object). Names are just labels, so x can point at an int now and a str later. "
        "That's what 'dynamically typed' means. Java and TypeScript attach the type to the variable instead.",
        topic="dynamic-typing", level=1,
        diagram="""
 name        object
 x  ------>  5        (type: int)
 x = "five"
 x  ------>  "five"   (type: str)
"""),
    tf("`5 == 5.0` is False in Python, because one side is an int and the other is a float.", False,
       "Does == ask about the value or about the type?",
       "An int and a float with the same numeric value compare equal, even though type(5) is int and type(5.0) is float. "
       "So `if epochs == 10:` works whether epochs came in as 10 or 10.0. Unlike JS, there is no separate === operator.",
       topic="identity", level=1),
    mcq("Which single line swaps the values of `a` and `b`?",
        ["a, b = b, a", "a = b; b = a", "a = b = a", "swap(a, b)"], 0,
        "The whole right side is worked out before any name changes.",
        "The right side b, a is built first, then unpacked into a and b, so no temporary variable is needed. "
        "`a = b; b = a` makes both equal to the old b, `a = b = a` changes nothing, and Python has no built-in swap().",
        topic="unpacking", level=1),
    tf("A variable name can start with an underscore, as in `_total = 0`.", True,
       "Names can start with a letter or one other character.",
       "Names may start with a letter or _ and then contain letters, digits and _. A leading underscore is a hint that the name is 'internal'. "
       "What a name can't do is start with a digit (2nd_place) or contain a dash or space.",
       topic="naming", level=1),
    mcq("Why shouldn't you use `==` to check whether a computed float such as `0.1 + 0.2` equals 0.3?",
        ["Their binary versions carry tiny rounding errors",
         "The == operator raises an error on float values",
         "Python rounds each float to 2 decimal places",
         "Python stores floats as text, not as numbers"], 0,
        "Try writing one third as a decimal. Does it ever end?",
        "Just as 1/3 never ends in decimal, 0.1 never ends in binary, so the computer stores the nearest value it can. 0.1 + 0.2 comes out as 0.30000000000000004. "
        "== works, it's just too strict: compare with a small tolerance, e.g. math.isclose. The same is true in JavaScript and Java, which use the same float format.",
        topic="floats", level=1),
    mcq("A variable `total` is created at the top of a script, outside any function. What kind of variable is it?",
        ["A global variable", "A local variable", "A constant", "A parameter"], 0,
        "It lives at the outermost level of the file.",
        "Names created at the top level of a script (or a notebook cell) are globals: any function in that file can read them. "
        "Names created inside a function are locals and vanish when it returns. A parameter is a name in a function's brackets, and Python has no enforced constants.",
        topic="scope", level=1,
        analogy="Like a variable declared at the top of a JS module: every function in that file can read it."),

    # ---------------------------------------------------------------- level 2
    mcq("Training keeps appending to the list `losses`. You want a snapshot at epoch 5 that won't change later. Which line?",
        ["snapshot = list(losses)", "snapshot = losses", "snapshot == losses", "snapshot = losses or []"], 0,
        "Do you want a second name, or a second list?",
        "list(losses) (or losses.copy(), or losses[:]) builds a new list with the same items. snapshot = losses only adds a second name for the SAME list, "
        "so later appends show up in the 'snapshot' too. `losses or []` returns losses itself when it's non-empty.",
        topic="binding", level=2,
        diagram="""
 snapshot = losses        snapshot = list(losses)
 losses   --+              losses   --> [0.9, 0.7]
            +--> [0.9, 0.7]
 snapshot --+              snapshot --> [0.9, 0.7]  (new)
"""),
    mcq("A CSV column `is_test` holds the strings 'True' and 'False'. Why is `bool(value)` the wrong way to read it?",
        ["Any non-empty string is truthy, even 'False'",
         "bool() raises a ValueError on text like 'True'",
         "bool('False') gives None instead of False",
         "bool() accepts only the numbers 0 and 1"], 0,
        "What does bool() check about a string?",
        "bool() on a string only asks 'is it empty?'. 'False' has five characters, so it's True, and every row would be marked as test data. "
        "Compare the text (value.strip().lower() == 'true'), or let pandas parse the column. JavaScript's Boolean('false') has the same trap.",
        topic="conversion", level=2),
    mcq("What is 'duck typing'?",
        ["Code uses any object that has the methods it needs",
         "Python guesses a variable's type from its name",
         "Every type is checked before the program starts",
         "Objects work together only if they share a base class"], 0,
        "'If it walks like a duck and quacks like a duck...'",
        "A function that calls obj.read() works on a file, an io.StringIO or a network stream: Python only checks that read exists when the call happens. "
        "That's why many libraries accept 'any file-like object' or 'any iterable'. The cost: a missing method fails at runtime, not earlier.",
        topic="dynamic-typing", level=2,
        analogy="Close to TypeScript's structural typing (any object with the right shape fits an interface), except Python checks the shape at runtime."),
    fill("The built-in that checks whether a value belongs to a class (or any subclass of it) is ____(value, cls).", "isinstance",
         "Its name reads like a yes/no question about the value.",
         "isinstance(x, int) is True for ints and for subclasses such as bool. type(x) == int is stricter and ignores subclasses, which is usually not what you want. "
         "It also accepts a tuple: isinstance(x, (int, float)).",
         topic="dynamic-typing", level=2),
    tf("Calling `name.upper()` on a string `name` changes `name` in place.", False,
       "Can a string be changed after it's created?",
       "Strings are immutable, so upper() returns a NEW string and name is unchanged. Write name = name.upper() to keep the result. "
       "Lists are the opposite: lst.sort() changes the list and returns None, a classic mix-up when switching between the two.",
       topic="identity", level=2),
    fill("`name, _ = row` fails because row has 5 items. To keep the first item and ignore all the rest, write `name, ____ = row`.", "*_",
         "A star collects 'everything else'.",
         "name, *_ = row puts row[0] in name and the remaining items in a list called _, which by convention means 'ignored'. "
         "The same works in the middle (first, *_, last = row). Plain _ only absorbs exactly one value.",
         topic="unpacking", level=2),
    tf("In a notebook, after `input = 5`, calling `input('Name: ')` in a later cell fails until you `del input` or restart the kernel.", True,
       "Your name now hides the built-in one.",
       "Python finds your global input (the int 5) before the built-in function, so the call raises TypeError: 'int' object is not callable. "
       "The kernel remembers the name even after you edit the cell. Avoid list, str, input, sum, id and type as variable names.",
       topic="naming", level=2),
    mcq("A dashboard shows a metric as 0.30000000000000004. What's the right fix for how it is displayed?",
        ["Format it for display, e.g. f'{acc:.2f}'",
         "Round after every step with round(x, 2)",
         "Switch all of the calculations to Decimal",
         "Convert it with int() just before printing"], 0,
        "How far is the stored value from 0.3?",
        "The value is as accurate as a float can be; only the text is ugly. Formatting (f'{acc:.2f}' gives '0.30') fixes the display without changing the data. "
        "Rounding at every step can add error, Decimal is for exact money maths, and int() throws the value away.",
        topic="floats", level=2),
    mcq("A helper function reads `threshold` without defining it or taking it as a parameter. In a notebook, what's the risk?",
        ["It uses whatever value the global has at call time",
         "It raises a SyntaxError when its cell is run",
         "It keeps the value that threshold had at def time",
         "It fails, because functions can't read globals"], 0,
        "When does Python look the name up: at def time or at call time?",
        "Global names are looked up each time the function runs. Rerun a cell that sets threshold = 0.9 and every later call uses 0.9, with no warning. "
        "Pass it in as a parameter (def predict(x, threshold=0.5)) so each call states what it depends on.",
        topic="scope", level=2,
        analogy="Like a Node handler that reads a shared mutable config object: change the config elsewhere and the handler behaves differently."),
    mcq("Why do Python programmers write names like `class_` or `lambda_`?",
        ["To avoid a clash with a Python keyword",
         "To make the variable private to a module",
         "To mark the variable as a constant",
         "To allow the name inside a class body"], 0,
        "Try `class = 'cat'`.",
        "class and lambda are keywords, so they can't be names. PEP 8 suggests adding one trailing underscore: class_ = 'cat'. "
        "A LEADING underscore means 'internal' instead. You'll see this in ML code too, e.g. `lambda_` for a regularisation strength.",
        topic="naming", level=2),
    tf("Converting a model's weights from float32 to float16 halves the memory they need.", True,
       "Count the bits: 32 vs 16.",
       "float32 takes 4 bytes per number and float16 takes 2, so the same weights need half the memory. "
       "That's why inference often runs in half precision. The cost is precision and range: float16 can't go above 65504.",
       topic="ml-precision", level=2),
    fill("`torch.tensor(0.5)` is created with the default dtype torch.____.", "float32",
         "PyTorch picks a smaller dtype than Python's own float.",
         "PyTorch's default float dtype is float32 (4 bytes), while a Python float and NumPy's default are float64 (8 bytes). "
         "torch.from_numpy(np.array([0.5])) keeps float64, so mixing the two can raise a dtype mismatch in matmul or a loss function.",
         topic="ml-precision", level=2),

    # ---------------------------------------------------------------- level 3
    mcq("A test says `assert response.status is 200` and passes on your machine. Why is it still a bug?",
        ["`is` tests identity, and only the int cache makes it pass",
         "`is` compares types, so any other int would pass as well",
         "`is` converts both sides to text, so '200' would pass too",
         "`is` turns assert into a no-op, so nothing gets checked"], 0,
        "Would it still pass if both numbers were 1000?",
        "CPython pre-creates the ints -5..256, so two 200s happen to be the same object. Use a code like 1000, or a value computed from a parsed string, and `is` may be False. "
        "Since 3.8 the compiler emits SyntaxWarning: \"is\" with 'int' literal. Use == for values; keep `is` for None, True, False and sentinels.",
        topic="caching", level=3,
        analogy="Like comparing Java Integer objects with ==: it works for -128..127 thanks to the Integer cache, then fails for bigger values."),
    tf("This prints 1, because only the name x points at the list.", False,
       "How does getrefcount itself get hold of the object?",
       "It prints 2. While getrefcount runs, its own parameter refers to the object too, so the count is one higher than you might expect. The docs mention this. Use the number to compare before and after, not as an absolute count.",
       topic="lifetime", level=3,
       code="import sys\nx = []\nprint(sys.getrefcount(x))"),
    mcq("You build a 3x3 grid with `grid = [[0] * 3] * 3`, then set `grid[0][0] = 1`. Why does every row change?",
        ["The outer * 3 repeats a reference to one inner list",
         "The assignment is broadcast to each row, as in NumPy",
         "The inner * 3 links the three zeros to each other",
         "The write to row 0 is copied down to the later rows"], 0,
        "How many inner lists does this code actually create?",
        "[0] * 3 is fine because ints are immutable. But [row] * 3 puts the same row object in three slots. "
        "Build independent rows with [[0] * 3 for _ in range(3)], or use np.zeros((3, 3)) for numeric data.",
        topic="binding", level=3,
        code="grid = [[0] * 3] * 3\ngrid[0][0] = 1\nprint(grid)",
        diagram="""
 grid[0] --+
 grid[1] --+--> [0, 0, 0]   one list, three references
 grid[2] --+
"""),
    tf("`float('inf') - float('inf')` gives 0.0, like any other number minus itself.", False,
       "Two infinities of unknown size: what's their difference?",
       "inf - inf, inf * 0 and inf / inf have no sensible value, so IEEE 754 defines them as nan. Python follows the standard and doesn't raise. "
       "In training, one overflow to inf followed by a subtraction or multiply-by-zero is a common route to a nan loss.",
       topic="floats", level=3),
    fill("Python doesn't enforce `def f(x: int) -> int`, but it stores the hints in a dict on the function called f.____.", "__annotations__",
         "It's a dunder attribute. What is the formal word for a type hint?",
         "f.__annotations__ is {'x': int, 'return': int}. Python itself never checks it; tools such as mypy, pydantic and FastAPI read it to validate or generate code. "
         "That's how FastAPI turns `def read(item_id: int)` into automatic request validation.",
         topic="dynamic-typing", level=3,
         code="def f(x: int) -> int:\n    return x\n\nprint(f('hi'))   # prints hi: the hints aren't checked",
         diagram="""
>>> f.__annotations__
{'x': <class 'int'>, 'return': <class 'int'>}
"""),
    mcq("Why can `(lr, batch_size)` be a dict key but `[lr, batch_size]` can't?",
        ["A list can change, so it has no fixed hash",
         "A list can mix types, so it can't be compared",
         "A list is ordered, and dict keys must not be",
         "A list is too slow to compare with other keys"], 0,
        "How does a dict find a key again later?",
        "A dict files each key under its hash. If you could append to a list key after storing it, its hash would change and the entry could never be found again. "
        "So list has no __hash__ and d[[1, 2]] raises TypeError. Tuples of immutable items are hashable, which makes them handy keys for a hyperparameter-search results cache.",
        topic="identity", level=3,
        analogy="Like using a mutable object as a key in a Java HashMap: if its hashCode changes after insertion, the entry is lost. Python simply forbids it for lists."),
    mcq("A function reads a module-level counter and then does `calls += 1`, raising UnboundLocalError. Which fix do most reviewers prefer?",
        ["Pass the value in and return the new value",
         "Declare `global calls` inside the function",
         "Catch UnboundLocalError and start from zero",
         "Rename the counter inside the function"], 0,
        "Two fixes work. Which one keeps the function easy to test?",
        "The += makes calls local for the whole function, so reading it first fails. `global calls` fixes the error, but now the function depends on hidden module state, "
        "which is awkward to test and unsafe across threads. Returning the new value, or a small class / a dict passed in, keeps the data flow visible. Renaming would just count from a different, undefined local.",
        topic="scope", level=3),
    tf("`for i, (x, y) in enumerate(pairs):` is valid: unpacking targets can be nested to match the shape of each item.", True,
       "enumerate gives (index, item), and each item here is a pair.",
       "Each step yields (i, (x, y)), and the brackets on the left mirror that shape. Nested unpacking is common when looping over (input, label) batches: "
       "`for step, (xb, yb) in enumerate(loader):`. If an item has the wrong length you get the usual ValueError.",
       topic="unpacking", level=3,
       code='pairs = [(1, 2), (3, 4)]\nfor i, (x, y) in enumerate(pairs):\n    print(i, x + y)'),
    mcq("Roughly how much memory do the weights of a 7-billion-parameter model need in float16?",
        ["About 14 GB", "About 7 GB", "About 28 GB", "About 3.5 GB"], 0,
        "float16 takes 2 bytes per number.",
        "7e9 parameters x 2 bytes = 14e9 bytes, about 14 GB (13 GiB). float32 would be 28 GB, 8-bit about 7 GB and 4-bit about 3.5 GB. "
        "This is only the weights: training also needs gradients and optimizer state, often 3-4x more.",
        topic="ml-precision", level=3,
        diagram="""
 dtype     bytes   7B params
 float32   4       28 GB
 float16   2       14 GB
 int8      1        7 GB
 int4      0.5      3.5 GB
"""),

    # ---------------------------------------------------------------- level 4
    tf("Since Python 3.4, the cycle collector can free objects in a reference cycle even if they define `__del__`.", True,
       "Look up PEP 442, 'safe object finalization'.",
       "Before 3.4, cycles containing __del__ were put in gc.garbage and leaked, because Python couldn't decide which finalizer to run first. "
       "PEP 442 made it safe to call them in an unspecified order and then free the cycle. Finalizer order is still not guaranteed, so don't rely on __del__ for cleanup; use with blocks.",
       topic="lifetime", level=4),
    fill("Two equal strings built at runtime are usually different objects. You can force them to share one object by passing each through sys.____().", "intern",
         "The same word is used for strings Python shares automatically.",
         "sys.intern(s) returns a single canonical copy of each distinct string, so `is` then works and dict lookups save memory. CPython already interns identifier-like literals, "
         "which is why 'abc' is 'abc' often looks True. It's an optimisation detail, like the small-int cache: compare strings with ==.",
         topic="caching", level=4,
         code='a = "".join(["lay", "er_1"])\nb = "".join(["lay", "er_1"])\nprint(a == b, a is b)   # True False',
         diagram="""
>>> sys.intern(a) is sys.intern(b)
True
"""),
    tf("On a tuple, `a += b` changes the tuple in place, just as it does on a list.", False,
       "What does Python do when a type has no __iadd__ method?",
       "+= first tries __iadd__ (in-place add). Lists have it, so every name pointing at the list sees the change. Tuples don't, so Python computes a + b and rebinds the name, "
       "leaving other names on the old tuple. That difference is behind both the 'aliased list changed' bug and the t[1] += [3] puzzle.",
       topic="identity", level=4,
       code="print(hasattr(list, '__iadd__'), hasattr(tuple, '__iadd__'))"),
    mcq("Why does every function here return 2 instead of 0, 1 and 2?",
        ["Each lambda looks up i when called, after the loop ended",
         "Each lambda copies i, but the list keeps the last copy",
         "range(3) is lazy, so it only produces its final value",
         "The comprehension makes one function and stores it thrice"], 0,
        "Does the lambda store i's value, or the name i?",
        "Closures capture variables, not values (late binding). All three lambdas share the comprehension's single i, which ends at 2. "
        "A default argument is evaluated at definition time, so `lambda i=i: i` freezes the current value; functools.partial also works. "
        "Same trap as `var` in a JavaScript for loop with setTimeout, which `let` fixed.",
        topic="scope", level=4,
        code="fns = [lambda: i for i in range(3)]\nprint([f() for f in fns])"),
    mcq("Two runs of the same training job on a GPU, with the same seed, show losses that differ in the 7th decimal place. What is the usual root cause?",
        ["Float sums depend on order, and the order varies",
         "Each GPU thread is given its own random seed",
         "Floats lose digits when they move to the GPU",
         "The losses are saved as text between epochs"], 0,
        "Does the line of code print True or False?",
        "It prints False: float addition isn't associative, because every addition rounds. GPU kernels split sums across thousands of threads that finish in varying order, giving tiny run-to-run differences that can grow over many steps. PyTorch's torch.use_deterministic_algorithms(True) trades speed for a fixed order.",
        topic="floats", level=4,
        code="print((0.1 + 0.2) + 0.3 == 0.1 + (0.2 + 0.3))",
        diagram="""
 run 1: ((a + b) + c) + d   -> 0.30000001
 run 2: (a + (c + d)) + b   -> 0.29999998
 (illustrative) same numbers, other order, other rounding
"""),
    mcq("With NumPy 2 (NEP 50), what dtype does `np.float32(3) + 3.0` have?",
        ["float32, as a Python float adopts the NumPy type",
         "float64, as Python floats are stored in 64 bits",
         "float16, as the value 3.0 fits in half precision",
         "object, as the two numbers have different types"], 0,
        "Which operand carries a NumPy dtype, and which is a plain Python number?",
        "NEP 50 treats Python int/float/complex as 'weak': they take on the dtype of the NumPy value they meet, so float32 stays float32. "
        "NumPy 1.x sometimes inspected the value and could upcast. The upside is fewer surprise float64 copies of float32 data; the catch is that np.uint8(250) + 10 now overflows instead of upcasting.",
        topic="ml-precision", level=4,
        code="import numpy as np\nprint((np.float32(3) + 3.0).dtype)"),
    mcq("Why must two objects that compare equal (`a == b`) also have equal hashes?",
        ["Dicts and sets find a key by hash before they use ==",
         "Python refuses to create a class where they differ",
         "The == operator works by comparing the two hashes",
         "Dicts and sets keep keys in the order of their hashes"], 0,
        "What are the steps of a dict lookup?",
        "A lookup hashes the key to pick a slot, then compares candidates with ==. Equal keys with different hashes would land in different slots and be stored twice. That's why 1, 1.0 and True share a hash and collapse into ONE dict key. If you override __eq__ in a class, Python sets __hash__ to None unless you define it too, so instances become unhashable instead of silently broken.",
        topic="core-types", level=4,
        diagram="""
 d[key]
   hash(key) -> slot
   slot holds k with hash(k) == hash(key)?
     and k == key?  -> found
 equal but different hash -> wrong slot -> 'missing'
"""),

    # ---- round 3 pass 5: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("A reviewer asks you to explain the `is` operator in `if a is b:`. What is it actually testing?",
        ["Whether a and b are the same object",
         "Whether a and b have equal values",
         "Whether a and b have the same type",
         "Whether a is an instance of class b"], 0,
        "Think of two separate lists that both hold [1, 2].",
        "`is` compares identity: are both names attached to ONE object? == compares values, so two separate lists [1, 2] are == but not `is`. "
        "Use `is` for None (x is None) and == for everything else. Mixing them up is one of the most common Python review comments.",
        topic="identity", level=1,
        analogy="== asks 'do these two files have the same contents?'; `is` asks 'are these two paths the same file?'."),
    mcq("After `x = 5`, `y = x`, `x += 1`, y is still 5. Why?",
        ["x += 1 made a new int and moved only the name x",
         "y = x had already copied the 5 into a new object",
         "x += 1 works in place on lists, and skips ints",
         "y was assigned after x, so Python kept it fixed"], 0,
        "Can the number 5 itself turn into 6?",
        "Numbers are immutable. x += 1 computes a new object (6) and rebinds x to it; y is still attached to the original 5. "
        "Nothing was copied at y = x: for a short time both names pointed at the same 5. With a list, += changes the shared object and both names see it.",
        topic="binding", level=1,
        diagram="""
 y = x      x --> 5 <-- y
 x += 1     x --> 6
                  5 <-- y""",),
    mcq("What does the `: float` part of `lr: float = 0.01` do when the program runs?",
        ["It's a note for readers and tools, and isn't checked",
         "It converts 0.01 to a float before storing it in lr",
         "It stops lr from later holding anything but a float",
         "It reserves 8 bytes of memory for lr in advance"], 0,
        "What happens if the next line is lr = 'fast'?",
        "Type hints are notes. Python records them but never checks them, so lr = 'fast' on the next line runs fine. "
        "Editors use them for autocompletion and mypy/Pyright report mismatches before you run the code, much like the TypeScript compiler. Libraries such as Pydantic read them on purpose to validate data.",
        topic="dynamic-typing", level=1),
    tf("Two different names can refer to the same object at the same time.", True,
        "Does `b = a` create anything new?",
        "After b = a, both names point at one object, and id(a) == id(b). That's harmless for numbers and strings, which can't change. "
        "For lists and dicts it means a change made through one name is visible through the other. This is aliasing, and it's behind many 'why did my list change?' bugs.",
        topic="binding", level=1),
    tf("`x = x + 1` changes the number object that x was pointing to.", False,
        "Read the right side first: what does x + 1 produce?",
        "x + 1 builds a brand-new int, and then = attaches x to it. The old number isn't modified, because ints are immutable. "
        "Assignment never changes an object; it only moves a name. Only operations such as list.append or d[key] = v change an object in place.",
        topic="binding", level=1),
    fill("Inside a function, the statement `____ total` makes `total = 0` update the module-level total instead of creating a local one.",
        "global",
        "Without it, the function would create a name of its own.",
        "Without it, any assignment inside a function creates a local name. `global total` says 'this name means the module's total'. "
        "Use it sparingly: functions that change globals are hard to test. Returning the new value is usually cleaner.",
        topic="scope", level=1),
    # ---------------------------------------------------------------- level 2
    mcq("This prints [1, 2] for the second call, not [2]. Why?",
        ["The default list is made once and shared by the calls",
         "The first return value is cached and used again",
         "The append in the second call adds both of the items",
         "The name bucket becomes a global after the first call"], 0,
        "When is `[]` in the def line evaluated: at each call, or once?",
        "Default values are evaluated once, when the def statement runs, and stored on the function. A mutable default is therefore shared by every call that relies on it, "
        "so it fills up across calls. This is the classic 'mutable default argument' bug: think of a request handler whose `errors=[]` keeps growing between requests.",
        code="def add(item, bucket=[]):\n    bucket.append(item)\n    return bucket\n\nadd(1)\nprint(add(2))",
        topic="binding", level=2,
        diagram="""
 def add(item, bucket=[])      one list, made at def time
                    |
 add(1) -> bucket --+--> [1, 2]
 add(2) -> bucket --+""",),
    mcq("What's the idiomatic fix for `def add(item, bucket=[])`?",
        ["`bucket=None`, then `if bucket is None: bucket = []`",
         "`bucket=list`, then `bucket.append(item)` as before",
         "`bucket=[].copy()`, then `bucket.append(item)` as before",
         "`bucket=[]`, then `global bucket` as the first line"], 0,
        "Where must the new list be built so that it's fresh on every call?",
        "None is immutable, so sharing it is harmless, and a fresh list is made on every call that needs one. `[].copy()` in the def line still runs only once, so it's the same bug. `bucket=list` gives the class itself, not a list. Linters flag mutable defaults (e.g. ruff B006) for exactly this reason. And declaring a parameter `global` is a SyntaxError.",
        topic="binding", level=2),
    tf("Default argument values are evaluated again every time the function is called.", False,
        "Defaults are computed when Python runs the def statement.",
        "They are evaluated once, when the function is defined, and kept in f.__defaults__. That's why a mutable default is shared across calls, "
        "and why `def log(ts=time.time())` stamps every call with the same time. JavaScript does the opposite: its default parameters are evaluated on each call.",
        topic="binding", level=2),
    mcq("What does this print, and why?",
        ["outer: a comprehension has its own scope for x",
         "2: a comprehension leaks x, as a for loop does",
         "NameError: a comprehension deletes x at the end",
         "[0, 1, 2]: x keeps every value the loop gave it"], 0,
        "A plain for loop leaks its variable. Does a comprehension?",
        "Comprehensions run in their own scope (in 3.12+ they're inlined but keep that isolation), so their loop variable never touches the surrounding x. "
        "A normal `for x in range(3):` would leave x = 2 behind. Python 2 leaked comprehension variables, so old tutorials may say otherwise.",
        code="x = 'outer'\nsquares = [x * x for x in range(3)]\nprint(x)",
        topic="scope", level=2),
    mcq("A login check reads `if role is 'admin':`. Why is that a bug even if it works in a quick test?",
        ["`is` tests identity, and equal text may be another object",
         "`is` ignores letter case, so 'ADMIN' would pass as well",
         "`is` works on numbers only and raises TypeError on text",
         "`is` compares hashes, so a different word could pass too"], 0,
        "Two equal strings: same object or not?",
        "String literals in the same file are often shared (interned), so a quick test with a literal can pass. A string built at runtime, e.g. parsed from JSON, is a new object, and `is` returns False. "
        "Python warns (SyntaxWarning: \"is\" with 'str' literal). Use == for strings and other values.",
        topic="caching", level=2),
    fill("After `a = [1]`, `b = a` and `c = list(a)`, the number of separate list objects is ____ (a whole number).",
        "2",
        "Which of these lines builds a list, and which only adds a name?",
        "`[1]` builds one list and list(a) builds a second one with the same items. `b = a` builds nothing: it only gives the first list another name. So a.append(5) shows up through b, but not through c.",
        topic="binding", level=2),
    # ---------------------------------------------------------------- level 3
    mcq("A logging helper is written as `def log(msg, ts=time.time()):`. What goes wrong?",
        ["Every call without ts logs the time def was run",
         "Every call without ts runs time.time() twice",
         "The def line raises TypeError, as it calls a function",
         "The ts value is None, as defaults aren't evaluated"], 0,
        "Same rule as the mutable-default bug, but with an immutable value.",
        "A default can be any expression, but it's evaluated only at definition time. So hours later every log line still carries the import-time timestamp. "
        "Use `ts=None` and `if ts is None: ts = time.time()`. The same goes for datetime.now(), uuid4() or random seeds placed in a def line.",
        topic="binding", level=3),
    mcq("`class Model: layers = []` and each instance does `self.layers.append(...)`. Why do all models end up with every layer?",
        ["layers is one class-level list that all instances share",
         "append writes to the class even if self has its own list",
         "Each instance copies layers, but append skips the copy",
         "Lists with the same name are merged when a model is built"], 0,
        "How many lists exist after you create three models?",
        "Attribute lookup checks the instance first and then the class. With no self.layers set, every instance finds the ONE class-level list and appends to it. The fix is to create it per instance in __init__: self.layers = []. It's the mutable-default bug at class level. For dataclasses, the fix is field(default_factory=list).",
        topic="binding", level=3,
        diagram="""
 Model.layers --> [conv, conv, fc, fc]   shared
     ^      ^
   m1      m2     (no own 'layers', both find the class one)""",),
    mcq("Which line, inside a function with no `global` statement, raises UnboundLocalError when `items` is a module-level list?",
        ["items += [1]", "items.append(1)", "items[0] = 1", "print(len(items))"], 0,
        "Which of these is an assignment to the NAME items?",
        "items += [1] is an augmented ASSIGNMENT, so the compiler treats items as local for the whole function, and reading it first fails. "
        "items.append(1) and items[0] = 1 only change the object the global name points to, and print just reads it, so those three work. "
        "This catches people because += and append do the same thing to a list outside a function.",
        topic="scope", level=3),
    mcq("A function body is `print(x)` followed by `global x`. What happens?",
        ["SyntaxError when the function is compiled",
         "UnboundLocalError when the function is called",
         "It prints the value of the global x",
         "It prints x, and the global line is ignored"], 0,
        "When does Python decide whether x is local or global?",
        "Python decides each name's scope when it compiles the function, so a global statement must come before any use of that name. "
        "Here the error 'name 'x' is used prior to global declaration' appears before anything runs, even if the function is never called. Put global and nonlocal lines at the top of the function.",
        topic="scope", level=3),
    tf("Inside a function, `x = 2` then `del x` then `print(x)` raises UnboundLocalError even when a global x exists.", True,
        "Does del change which scope the name belongs to?",
        "Assigning (and del-ing) x makes it local for the whole function. After del, the local slot is empty, and Python does NOT fall back to the global, "
        "so reading it raises UnboundLocalError. At module level, del of a shadowing global DOES uncover the built-in, because those are separate dicts searched in turn.",
        code="x = 1\n\ndef f():\n    x = 2\n    del x\n    try:\n        print(x)\n    except UnboundLocalError as e:\n        print(type(e).__name__)\n\nf()",
        topic="scope", level=3),
    tf("Each function defined with `def` inside a `for i in range(3)` loop remembers the value i had on that iteration.", False,
        "Does a function store the value of a free variable, or the variable itself?",
        "Closures capture variables, not values, with def as with lambda. All three functions look up the same i when called, after the loop ended at 2, so they all return 2. "
        "Bind the value explicitly: def g(i=i): return i, or functools.partial. In JavaScript, `let` in a for loop makes a fresh binding each iteration; Python has nothing like that.",
        code="fs = []\nfor i in range(3):\n    def g():\n        return i\n    fs.append(g)\nprint([f() for f in fs])",
        topic="scope", level=3),
    fill("A closure keeps its captured outer variables in cell objects, found in the tuple f.____.",
        "__closure__",
        "It's a dunder attribute, and it is None on a function that captures nothing.",
        "f.__closure__ holds one cell per free variable (names listed in f.__code__.co_freevars), and cell.cell_contents is the current value. "
        "Cells are shared with the outer function, which is why late binding happens and why nonlocal writes are seen by every closure over that variable.",
        code="def make():\n    n = 0\n    def inc():\n        nonlocal n\n        n += 1\n        return n\n    return inc\n\nf = make()\nprint(f(), f())   # 1 2: n is kept between calls",
        diagram="""
>>> f.__closure__[0].cell_contents
2
""",
        topic="scope", level=3),
    # ---------------------------------------------------------------- level 4
    mcq("`M.count` is a class-level int and `M.items` a class-level list. After `a.bump()` the snippet prints `0 1 0 [1] [1] True`. What explains it?",
        ["Both += lines set attributes on a, but the list also changes in place",
         "Both += lines write to the class, so a and b see the same new values",
         "Both += lines make copies for a, so b keeps its old count and items",
         "The int line is ignored, as numbers on an instance are read-only"], 0,
        "self.x += v reads self.x, computes, and then assigns self.x.",
        "For the int, __iadd__ doesn't exist, so the result is a new int stored as a.count, which shadows the class's 0. For the list, __iadd__ extends the class's list in place, "
        "and the assignment then stores that same list as a.items, so b sees [1] too. Same statement, opposite effect, depending only on mutability. Initialise per-instance state in __init__.",
        code="class M:\n    count = 0\n    items = []\n    def bump(self):\n        self.count += 1\n        self.items += [1]\n\na, b = M(), M()\na.bump()\nprint(M.count, a.count, b.count, M.items, b.items, 'items' in vars(a))",
        topic="identity", level=4),
    mcq("A dataclass declares `tags: list = []`. What happens?",
        ["ValueError when the class is created",
         "TypeError on the first append to tags",
         "One list is shared by all instances",
         "Each instance gets its own empty list"], 0,
        "dataclasses know about the mutable-default trap.",
        "The decorator turns field defaults into __init__ defaults, which would be shared across instances. So it raises 'mutable default <class 'list'> for field tags is not allowed: use default_factory'. The check looks for unhashable defaults, so a custom mutable class can still slip through. Pydantic models copy defaults per instance instead. So write tags: list = field(default_factory=list).",
        topic="binding", level=4),
    mcq("Which `is` result is guaranteed by the Python language itself, rather than being a CPython optimisation?",
        ["`y is x` after `y = x`",
         "`int('7') is 7`",
         "`'ab' + 'c' is 'abc'`",
         "`() is ()`"], 0,
        "Which one follows from what assignment does, not from caching?",
        "Assignment binds a name to an existing object and never copies, so y is x holds for every object and every implementation. "
        "The others rely on CPython details: the small-int cache, constant folding plus string interning, and a shared empty tuple. Some of them also trigger a SyntaxWarning for `is` with a literal. "
        "PyPy or a future CPython may give different answers, so never let program logic depend on them.",
        topic="caching", level=4),
    mcq("A nested function contains `nonlocal q` and `q = 1`, but no enclosing function ever assigns q (only a global q exists). What happens?",
        ["SyntaxError when the code is compiled",
         "UnboundLocalError when it is called",
         "q is created in the enclosing function",
         "It falls back to the module-level q"], 0,
        "Where may nonlocal look for a name, and can it create one?",
        "nonlocal must refer to a name that some enclosing function already binds. The compiler looks for it, finds nothing and rejects the code before anything runs: no binding for nonlocal 'q' found. Unlike global, which can create a new module-level name, nonlocal never creates a variable and never reaches module level. Use global, or define q in the outer function first.",
        topic="scope", level=4),
    tf("In Python 3.13, writing `locals()['a'] = 99` inside a function does not change the local variable a.", True,
        "PEP 667 defined what locals() returns inside a function.",
        "In an optimised (function) scope, locals() returns an independent snapshot dict, and in 3.13 each call makes a fresh one, so writes to it are discarded. "
        "Here a stays 1, and even locals()['a'] shows 1 again. Code that 'sets variables dynamically' this way never worked reliably. Use a dict of your own, or setattr on an object.",
        code="def f():\n    a = 1\n    locals()['a'] = 99\n    print(a, locals()['a'])\n\nf()",
        topic="scope", level=4),
    fill("A function's default values are stored on the function object in the tuple f.____, which is where a mutable default lives between calls.",
        "__defaults__",
        "It's a plural dunder attribute; keyword-only parameters keep theirs in a separate one.",
        "After def add(item, bucket=[]), add.__defaults__ is ([],), and after a few calls it's ([1, 2],). Keyword-only defaults live in f.__kwdefaults__. "
        "Looking at __defaults__ is a quick way to prove the shared-default bug in a code review, and some people use a mutable default as a deliberate memo cache. That works, but a dict or functools.lru_cache states the intent clearly.",
        code="def add(item, bucket=[]):\n    bucket.append(item)\n    return bucket\n\nadd(1)\nprint(add(2))   # [1, 2]: the list is kept between calls",
        diagram="""
>>> add.__defaults__
([1, 2],)
""",
        topic="binding", level=4),
]
