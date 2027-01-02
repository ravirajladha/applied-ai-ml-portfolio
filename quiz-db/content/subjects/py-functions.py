from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-functions"

TOPICS = [
    ("def-return", "def and return"),
    ("arguments", "Positional, keyword and default arguments"),
    ("args-kwargs", "*args and **kwargs"),
    ("param-kinds", "Keyword-only and positional-only parameters"),
    ("mutable-default", "The mutable default argument trap"),
    ("scope", "Scope: LEGB, global, nonlocal"),
    ("closures", "Closures and late binding"),
    ("first-class", "First-class functions, lambda, higher-order"),
    ("decorators", "Decorators"),
    ("functools", "functools: partial, lru_cache, wraps, reduce"),
    ("hints-docs", "Type hints and docstrings"),
    ("recursion", "Recursion"),
    ("passing", "Argument passing: object references"),
    ("callbacks", "Callbacks and callable objects in ML code"),
]

LESSONS = {
    "def-return": lesson(
        "A function is a named block of code you can run again and again. `return` is how it hands "
        "a result back to the code that called it.",
        ["`def name(params):` creates the function. The indented body runs only when you call it with brackets, "
         "as in `name(3)`.",
         "`return value` ends the function at once and the call becomes that value, so `total = add(2, 3)` stores it.",
         "A function with no `return`, or a bare `return`, gives back `None`. Printing a value shows it on screen "
         "but does not return it.",
         "`return a, b` returns one tuple, which the caller can unpack as `lo, hi = stats(nums)`.",
         "A function can have several `return` lines. Only the first one reached runs, which is handy for dealing "
         "with a bad input early."],
        example="""
def bill(amount, gst=18):
    if amount <= 0:
        return None            # early return
    tax = amount * gst / 100
    return amount + tax, tax   # one tuple

total, tax = bill(500)
print(total, tax)              # 590.0 90.0
print(bill(0))                 # None
print(type(bill).__name__)     # function
""",
        trap="A function that only prints cannot be used as a value: `x = show(5)` stores `None`, and "
             "`show(5) + 1` raises `TypeError`. Use `return` when the caller needs the result."),
    "arguments": lesson(
        "Arguments are how you give a function its inputs. You can pass them by position or by name, "
        "and a function can supply defaults for the ones you leave out.",
        ["A parameter is a name in the `def` line. An argument is the value you pass in a call.",
         "Positional arguments are matched left to right. Keyword arguments, written `name=value`, are matched by "
         "name, so their order does not matter.",
         "A default such as `epochs=10` makes that argument optional. Leaving out a parameter that has no default "
         "raises `TypeError`.",
         "In a call, positional arguments come before keyword ones: `f(a=1, 2)` is a `SyntaxError`. In a `def`, "
         "parameters with defaults come after those without.",
         "A default value is worked out once, when the `def` line runs, not on every call."],
        example="""
def fare(km, rate=12, tip=0):
    return km * rate + tip
print(fare(10))               # 120
print(fare(10, 15))           # 150
print(fare(10, tip=20))       # 140
print(fare(tip=5, km=2))      # 29
base = 100
def price(p=base):            # default fixed now: 100
    return p
base = 999
print(price())                # 100
""",
        trap="`f(1, a=2)` does not override `a` when `a` is the first parameter. The `1` already filled `a` by "
             "position, so Python raises `TypeError: got multiple values for argument 'a'`."),
    "args-kwargs": lesson(
        "Some functions must accept any number of inputs, as `print` does. `*args` and `**kwargs` collect "
        "the extras, and the same stars spread a list or dict out when you make a call.",
        ["In a `def`, `*args` packs the extra positional arguments into a tuple. With no extras it is an empty "
         "tuple `()`, never `None`.",
         "`**kwargs` packs the extra keyword arguments into a normal dict, so `kwargs.get(\"lr\", 0.01)` and "
         "`kwargs.items()` work.",
         "Only the stars matter. `args` and `kwargs` are a convention, and `def concat(*parts, **options)` is "
         "just as valid.",
         "In a call the stars do the opposite: `f(*seq)` spreads a sequence into separate positional arguments "
         "and `f(**cfg)` spreads a dict into keyword arguments.",
         "A wrapper written as `def wrapper(*args, **kwargs): return func(*args, **kwargs)` passes any arguments "
         "through unchanged."],
        example="""
def order(item, *extras, **opts):
    return item, extras, opts

print(order("dosa"))
# ('dosa', (), {})
print(order("dosa", "chutney", "sambar", spicy=True))
# ('dosa', ('chutney', 'sambar'), {'spicy': True})
def train(lr, epochs):
    return f"{epochs} epochs at {lr}"

cfg = {"lr": 0.1, "epochs": 3}
print(train(**cfg))            # 3 epochs at 0.1
""",
        trap="`args` is a tuple, so `args.append(x)` raises `AttributeError`. Convert it with `list(args)` first. "
             "Also, giving the same keyword twice, as in `f(**{\"a\": 1}, a=2)`, raises `TypeError`."),
    "param-kinds": lesson(
        "Two markers in a parameter list control how callers may pass arguments: `*` forces names and `/` "
        "forbids them. Libraries use them to keep calls readable.",
        ["Parameters after a bare `*` are keyword-only: they must be passed by name, as in `fit(X, epochs=5)`.",
         "A bare `*` collects nothing, so an extra positional argument raises `TypeError`. That stops calls like "
         "`fit(X, y, 5, 0.1)`, where nobody can tell which number is which.",
         "Keyword-only parameters may mix defaults in any order: `def f(*, a=1, b):` is valid, and `b` is simply "
         "required by name.",
         "Parameters before `/` are positional-only and cannot be passed by name. Built-ins such as `len(obj, /)` "
         "work this way.",
         "The full order is `def f(pos_only, /, normal, *, kw_only, **kwargs)`: `/` comes before `*`, and "
         "`**kwargs` is last."],
        example="""
def fit(X, /, y, *, epochs=1, lr=0.1):
    return X, y, epochs, lr

print(fit("X", "y", lr=0.5))      # ('X', 'y', 1, 0.5)
print(fit("X", y="y", epochs=3))  # ('X', 'y', 3, 0.1)
try:
    fit("X", "y", 3)              # 3 has no slot
except TypeError as e:
    print(e)
# fit() takes 2 positional arguments but 3 were given
""",
        trap="For `def load(path, *, shuffle=False)`, the call `load(\"a.csv\", True)` does not set `shuffle`. "
             "It raises `TypeError`, because `shuffle` sits after `*` and must be written `shuffle=True`."),
    "mutable-default": lesson(
        "A list or dict used as a default value is shared by every call. This is one of the most common "
        "Python bugs and a favourite interview question, and the fix is one line.",
        ["A default value is created once, when the `def` line runs, and stored on the function. It is not "
         "rebuilt on each call.",
         "If that default is mutable (it can be changed in place, like a list, dict or set), anything one call "
         "adds is still there in the next call.",
         "The fix is the `None` sentinel: write `def f(items=None):`, then `if items is None: items = []` in the "
         "body, which builds a fresh list on each call that needs one.",
         "Immutable defaults such as `None`, numbers, strings and tuples are safe to share, because nothing can "
         "change them.",
         "The shared object is visible in `f.__defaults__`. It is used only when the caller leaves that argument "
         "out."],
        example="""
def bad(item, cart=[]):
    cart.append(item)
    return cart
def good(item, cart=None):
    if cart is None:
        cart = []              # new list on each call
    cart.append(item)
    return cart
bad("tea"); good("tea")
print(bad("rusk"))             # ['tea', 'rusk']
print(good("rusk"))            # ['rusk']
print(bad.__defaults__)        # (['tea', 'rusk'],)
""",
        trap="`def f(x, seen=[])` does not give each call a fresh list. One list is shared, so items from earlier "
             "calls leak into later ones. The same is true of `{}` and `set()` defaults."),
    "scope": lesson(
        "Scope decides which variable a name refers to. The rules explain why a function cannot see some "
        "names, and why an assignment inside it does not change the variable outside.",
        ["A name assigned inside a function is local: it exists only during that call, and code outside gets "
         "`NameError` if it uses it.",
         "A function can read a module-level (global) name without any declaration.",
         "Python searches for a name in the order LEGB: Local, Enclosing function, Global, then Built-in. So a "
         "global variable named `list` hides the built-in `list`.",
         "Assigning to a name inside a function makes a new local and leaves the global alone, unless you declare "
         "`global name`, or `nonlocal name` for a variable of the enclosing function.",
         "An assignment anywhere in a function, including `+=`, makes that name local for the whole body, so "
         "reading it before the assignment raises `UnboundLocalError`."],
        example="""
rate = 5
def read():
    return rate * 2        # reads the global
def shadow():
    rate = 99              # new local, global untouched
def change():
    global rate
    rate += 1              # rebinds the global
shadow()
print(read(), rate)        # 10 5
change()
print(read(), rate)        # 12 6
""",
        trap="With `count = 0` at module level, `def bump(): count += 1` does not update it. `+=` assigns, so "
             "`count` is local and unset, and the call raises `UnboundLocalError`. Declare `global count`, or pass "
             "the value in and return the new one."),
    "closures": lesson(
        "A closure is an inner function that remembers variables of the function that created it. It lets "
        "you build small configured functions, such as a scaler with its factor built in.",
        ["When an inner function uses a variable of its enclosing function, Python keeps that variable alive even "
         "after the outer function has returned.",
         "Each call of the outer function creates fresh variables, so two functions made by two calls do not "
         "share state.",
         "The inner function can read a captured variable freely, but to rebind it, as in `n += 1`, it must "
         "declare `nonlocal n`.",
         "A closure captures the variable, not the value it had at that moment. The value is looked up when the "
         "inner function is called.",
         "Because of this late lookup, functions made in a loop all see the loop variable's final value. A "
         "default such as `k=k` freezes the current value instead."],
        example="""
def make_gst(rate):
    def add(price):
        return price + price * rate // 100
    return add

gst5, gst18 = make_gst(5), make_gst(18)
print(gst5(200), gst18(200))       # 210 236

muls = [lambda x: x * k for k in (2, 3)]
print([m(10) for m in muls])       # [30, 30]
muls = [lambda x, k=k: x * k for k in (2, 3)]
print([m(10) for m in muls])       # [20, 30]
""",
        trap="Lambdas created in a loop do not each remember their own loop value. They all read the variable "
             "when called, after the loop has finished, so they all use its last value."),
    "first-class": lesson(
        "In Python a function is a value like any other: you can store it, pass it to another function and "
        "return it. That is how `sorted`, `map` and `filter` let you plug in your own rule.",
        ["A function name without brackets is the function object itself: `yell = shout` gives it a second name, "
         "and functions can sit in lists and dicts.",
         "`lambda x: x * 2` makes a small unnamed function. Its body is a single expression, which it returns "
         "automatically.",
         "A higher-order function takes a function as an argument: `map(f, items)` applies `f` to every item, and "
         "`filter(f, items)` keeps the items where `f(item)` is truthy.",
         "`key=` in `sorted`, `max` and `min` is called on each item to decide what to compare. The result still "
         "holds the original items.",
         "`map` and `filter` return lazy iterators that can be used only once, so wrap them in `list(...)` to see "
         "the results."],
        example="""
names = ["Rohit", "gill", "Kohli", "Pant"]
print(sorted(names))
# ['Kohli', 'Pant', 'Rohit', 'gill']
print(sorted(names, key=str.lower))
# ['gill', 'Kohli', 'Pant', 'Rohit']
print(max(names, key=len))               # Rohit
print(list(map(len, names)))             # [5, 4, 5, 4]
short = filter(lambda n: len(n) < 5, names)
print(list(short))                       # ['gill', 'Pant']
print(list(short))                       # []
""",
        trap="`map()` and `filter()` do not return lists. They return single-use iterators: the first `list(m)` "
             "gives the results and a second `list(m)` gives `[]`."),
    "decorators": lesson(
        "A decorator adds behaviour such as timing, logging or caching to a function without editing its "
        "body. ML code is full of them, for example `@torch.no_grad()`.",
        ["A decorator is a function that takes a function and returns a function, usually a wrapper that does "
         "something extra and then calls the original.",
         "`@log` above `def pay():` means exactly `pay = log(pay)`: the name now refers to whatever the decorator "
         "returned.",
         "A wrapper written as `def wrapper(*args, **kwargs)` that calls `func(*args, **kwargs)` works for any "
         "function, whatever its parameters.",
         "The wrapper must return the original's result and the decorator must return the wrapper. Forget the "
         "first and every call gives `None`; forget the second and the name itself becomes `None`.",
         "The decorator runs once, when the `def` is executed, not on each call. Stacked decorators apply "
         "bottom-up: the one nearest the `def` wraps first."],
        example="""
def shout(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return result.upper() + "!"
    return wrapper

@shout                     # greet = shout(greet)
def greet(name):
    return "namaste " + name

print(greet("Asha"))       # NAMASTE ASHA!
print(greet.__name__)      # wrapper
""",
        trap="A decorated function does not keep its own name and docstring: `greet.__name__` becomes `wrapper`. "
             "Put `@functools.wraps(func)` above the wrapper to keep them."),
    "functools": lesson(
        "`functools` is a standard-library module of helpers that work on functions: fill in arguments "
        "ahead of time, remember results, fold a list into one value, and keep a decorated function's name.",
        ["`partial(func, ...)` returns a new callable with some arguments already filled in: "
         "`partial(round, ndigits=2)(3.14159)` runs `round(3.14159, ndigits=2)`.",
         "Positional arguments given to `partial` fill the leftmost parameters first, so `partial(pow, 2)` fixes "
         "the base, not the exponent.",
         "`reduce(f, items)` folds a sequence into one value by calling `f(result_so_far, next_item)` from left "
         "to right.",
         "`@lru_cache` remembers results by their arguments, so a repeated call returns at once. The arguments "
         "must be hashable, so a list argument raises `TypeError`.",
         "`@wraps(func)` on a decorator's wrapper copies the original's `__name__` and docstring onto it and sets "
         "`__wrapped__` to the original."],
        example="""
from functools import partial, reduce, lru_cache

two_pow = partial(pow, 2)          # base fixed at 2
print(two_pow(10))                 # 1024
print(reduce(lambda a, b: a + b, [5, 10, 20]))  # 35

@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(50))                     # 12586269025
print(fib.cache_info().misses)     # 51
""",
        trap="`@lru_cache` hands back the same object on every hit, not a fresh copy. If a cached function "
             "returns a list and you append to it, every later call gets the changed list."),
    "hints-docs": lesson(
        "Type hints and docstrings tell the reader, the editor and checking tools what a function expects "
        "and gives back. They make code easier to use correctly, but Python does not enforce them.",
        ["A docstring is a string literal written as the first statement of a function body. It is stored as "
         "`func.__doc__` and shown by `help(func)`.",
         "A type hint is written `name: type` for a parameter and `-> type` for the return value, as in "
         "`def area(r: float) -> float:`.",
         "`list[int]` and `dict[str, float]` say what a container holds. `int | None` means the value may be an "
         "`int` or `None`, so the caller should check for `None`.",
         "Python stores hints in `func.__annotations__` but never checks them when the code runs. A wrong type "
         "fails only if the body itself cannot handle it.",
         "Static checkers such as mypy and pyright, and editors, read the hints and flag mistakes before the "
         "code runs."],
        example="""
def find(xs: list[int], t: int) -> int | None:
    \"\"\"Return the index of t in xs, or None.\"\"\"
    return xs.index(t) if t in xs else None

print(find([4, 8], 8))             # 1
print(find([4, 8], 5))             # None
print(find.__doc__)
# Return the index of t in xs, or None.
print(find("abc", "c"))            # 2 (hints not enforced)
print(find.__annotations__["t"])   # <class 'int'>
""",
        trap="A type hint does not raise an error on a wrong type. With `def half(n: int)`, the call "
             "`half(\"10\")` is not stopped. It fails only if the body cannot handle a string. Run a checker such "
             "as mypy to catch it before the code runs."),
    "recursion": lesson(
        "A recursive function solves a problem by calling itself on a smaller piece of it. It is the natural "
        "way to walk nested data such as folders, JSON or trees.",
        ["Every recursive function needs a base case: an input it answers directly, without calling itself.",
         "The recursive case must call the function with a smaller input, so that each call moves towards the "
         "base case.",
         "Each call waits for the smaller call to finish, and results are combined on the way back: `total(3)` is "
         "`3 + total(2)`, which is `3 + 2 + total(1)`, and so on.",
         "With no base case, or one that is never reached, the calls pile up until Python raises "
         "`RecursionError`. The default limit is about 1000 nested calls.",
         "Python does not optimise deep recursion, so use a loop for long flat sequences and keep recursion for "
         "nested structures."],
        example="""
def power(b, n):
    if n == 0:                 # base case
        return 1
    return b * power(b, n - 1)

print(power(2, 5))             # 32
def total(x):                  # x: an int or a nested list
    if isinstance(x, int):     # base case
        return x
    return sum(total(i) for i in x)

print(total([1, [2, 3], [[4]]]))   # 10
""",
        trap="Recursion is not safe at any depth. A correct function that calls itself once per item still "
             "raises `RecursionError` on a list of 5,000 items, because the limit is about 1000 nested calls. Use "
             "a loop there."),
    "passing": lesson(
        "When you pass a list or a dict to a function, the function does not get a copy. Knowing what is "
        "shared explains why data sometimes changes after a function call.",
        ["A function receives the very same object the caller passed, under a new local name. Nothing is copied.",
         "Changing that object in place, as in `items.append(x)`, `items[0] = x` or `items.clear()`, is visible "
         "to the caller.",
         "Rebinding the parameter, as in `items = []` or `n = n + 1`, only points the local name at a different "
         "object. The caller's variable is unchanged.",
         "Immutable objects such as ints, strings and tuples cannot be changed in place, so a function can never "
         "alter the caller's number or string. It must return the new value.",
         "To keep the caller's data safe, work on a copy such as `items = list(items)`, or build and return a "
         "new object."],
        example="""
def mark_paid(bill):
    bill["paid"] = True        # changes the shared dict

def wipe(bill):
    bill = {}                  # rebinds the local name only

def add_fee(amount):
    amount += 50               # new int, local only
    return amount
b, amt = {"paid": False}, 100
mark_paid(b); wipe(b)
print(b, add_fee(amt), amt)    # {'paid': True} 150 100
""",
        trap="`rows = []` inside a function does not empty the caller's list. It only points the local name at a "
             "new list. Use `rows.clear()` to empty the list that was passed in."),
    "callbacks": lesson(
        "A callback is a function you hand to other code so that it can call it at the right moment. "
        "Training loops, data loaders and sort keys all work this way.",
        ["Pass the function object itself, `f`, with no brackets. Writing `f()` calls it at once and passes its "
         "result instead.",
         "The code that receives the callback decides when to call it and with what arguments, for example once "
         "at the end of each epoch.",
         "Because functions are values, a dict such as `{\"relu\": relu, \"tanh\": tanh}` lets a config string "
         "choose which code runs.",
         "Passing behaviour in, such as `loss_fn=mse`, keeps a training function general: it only needs "
         "something it can call.",
         "An optional callback that defaults to `None` must be checked before use, since calling `None` raises "
         "`TypeError`. Any object with a `__call__` method can also serve as a callback."],
        example="""
def train(epochs, on_epoch_end=None):
    for e in range(epochs):
        loss = 1 / (e + 1)
        if on_epoch_end is not None:
            on_epoch_end(e, loss)
def log(e, loss):
    print(f"epoch {e} loss {loss:.2f}")

train(2, on_epoch_end=log)
# epoch 0 loss 1.00
# epoch 1 loss 0.50
train(1)                     # no callback, no output
""",
        trap="`train(3, on_epoch_end=log())` calls `log` straight away, before `train` even starts, and passes "
             "its result. Here that fails with `TypeError`, because `log` needs two arguments. Pass the function "
             "itself: `on_epoch_end=log`."),
}

QUESTIONS = [
    # ---------------- Level 1: amateur ----------------
    fill("The keyword that starts a function definition in Python is ____.",
         "def",
         "It is three letters long and comes just before the function's name.",
         "`def name(params):` defines a function; the indented lines below are its body.",
         analogy="Like `function name(params) { ... }` in JavaScript.", topic="def-return", level=1),
    out('def double(n):\n    return n * 2\n\nresult = double(4) + 1\nprint(result)',
        ["9", "8", "10", "TypeError"], 0,
        "A call is replaced by the value it returns.",
        "double(4) returns 8, so result = 8 + 1 = 9.",
        topic="def-return", level=1),
    out('def check(n):\n    if n > 0:\n        return "positive"\n    return "not positive"\n\nprint(check(5))',
        ["positive", "not positive", "positive\nnot positive", "None"], 0,
        "Is the second `return` ever reached when n is 5?",
        "Once `return \"positive\"` runs, the function stops; the second return never runs.",
        topic="def-return", level=1),
    tf("Defining a function with `def` also runs its body.", False,
       "Is anything printed if you only write the def?",
       "def just creates the function. The body runs only when you call it with parentheses: name().",
       code='def hello():\n    print("hi")',
       topic="def-return", level=1),
    out('def size(width, height):\n    return f"{width}x{height}"\n\nprint(size(height=2, width=5))',
        ["5x2", "2x5", "TypeError", "widthxheight"], 0,
        "Which value lands in `width`: the one written first, or the one named `width`?",
        "width=5 and height=2, because keyword arguments are matched by name and not by the order you write them, so the text is 5x2.",
        topic="arguments", level=1),
    out('def greet(name, greeting="Hello"):\n    return f"{greeting}, {name}"\n\nprint(greet("Ana"))\nprint(greet("Bo", "Hey"))',
        ["Hello, Ana\nHey, Bo", "Hello, Ana\nHello, Bo", "Ana, Hello\nBo, Hey", "TypeError"], 0,
        "Which of the two calls leaves `greeting` out?",
        "The first call uses the default \"Hello\"; the second passes \"Hey\" positionally.",
        topic="arguments", level=1),
    out('def add(a, b):\n    return a + b\n\nprint(add(1))',
        ["TypeError", "1", "None", "NameError"], 0,
        "b has no default value.",
        "Calling with too few arguments raises TypeError: missing 1 required positional argument: 'b'.",
        topic="arguments", level=1),
    out('def total(*nums):\n    return sum(nums)\n\nprint(total(1, 2, 3))',
        ["6", "(1, 2, 3)", "TypeError", "1"], 0,
        "*nums collects all the arguments.",
        "*nums packs every positional argument into a tuple (1, 2, 3); sum adds them.",
        topic="args-kwargs", level=1),
    out('x = 10\n\ndef show():\n    x = 99\n\nshow()\nprint(x)',
        ["10", "99", "None", "UnboundLocalError"], 0,
        "The x inside the function is a new, local name.",
        "Assigning inside a function creates a local variable. The global x is untouched.",
        diagram="""
 global:  x = 10
 show():  x = 99   (local, gone when show returns)
""",
        topic="scope", level=1),
    out('rate = 3\n\ndef cost(n):\n    return n * rate\n\nprint(cost(2))',
        ["6", "NameError", "2", "None"], 0,
        "Can a function read a variable defined outside it?",
        "Reading a global is fine: rate isn't found locally, so Python looks in the module (global) scope.",
        topic="scope", level=1),
    out('def shout(s):\n    return s.upper()\n\nyell = shout\nprint(yell("hi"))',
        ["HI", "hi", "TypeError", "shout"], 0,
        "No parentheses after shout means you're not calling it.",
        "Functions are values. yell = shout makes another name for the same function.",
        analogy="Like `const yell = shout;` in JavaScript.", topic="first-class", level=1),
    out('nums = [3, 1, 2]\nprint(sorted(nums, key=lambda n: -n))',
        ["[3, 2, 1]", "[1, 2, 3]", "[-3, -2, -1]", "[-1, -2, -3]"], 0,
        "key= says what to sort BY; the items themselves are unchanged.",
        "Sorting by -n puts the largest n first. The returned items are the originals, not the keys.",
        topic="first-class", level=1),
    mcq("What is a docstring?",
        ["A string at the top of a function body that describes it",
         "A comment above the def line that describes the function",
         "A string that Python runs as code when it is called",
         "A type declaration for the function's return value"], 0,
        "It's what help(func) shows.",
        "A triple-quoted string right after the def line becomes func.__doc__ and appears in help() and IDE tooltips.",
        analogy="Like a JSDoc / Javadoc comment, but stored on the function.", topic="hints-docs", level=1),
    out('def fact(n):\n    if n == 1:\n        return 1\n    return n * fact(n - 1)\n\nprint(fact(4))',
        ["24", "10", "4", "RecursionError"], 0,
        "fact(4) = 4 * fact(3) = ...",
        "4 * 3 * 2 * 1 = 24. `if n == 1` is the base case that stops the recursion.",
        topic="recursion", level=1),
    mcq("In a recursive function, what is the 'base case'?",
        ["The condition in which it returns without calling itself",
         "The first call, which is made from outside the function",
         "The largest input that the function is able to handle",
         "The line in which the function calls itself again"], 0,
        "Without it, when would the calls stop?",
        "The base case ends the chain of self-calls. Without one you get infinite recursion and a RecursionError.",
        topic="recursion", level=1),
    tf("`print(x)` inside a function and `return x` do the same thing.", False,
       "Can the caller store what was printed?",
       "print shows text on screen and the function still returns None. return hands the value back so the caller can use it.",
       topic="def-return", level=1),

    # ---------------- Level 2: intermediate ----------------
    out('def stats(nums):\n    return min(nums), max(nums)\n\nresult = stats([4, 1, 9])\nprint(result, type(result).__name__)',
        ["(1, 9) tuple", "[1, 9] list", "1 9 tuple", "(1, 9) list"], 0,
        "How many objects does `return a, b` hand back?",
        "`return a, b` returns one tuple. You can unpack it: lo, hi = stats(...).",
        topic="def-return", level=2),
    out('def f():\n    return\n\nprint(f())',
        ["None", "", "0", "SyntaxError"], 0,
        "What does a function hand back when no value is named?",
        "`return` with no value returns None, the same as falling off the end of the function.",
        topic="def-return", level=2),
    out('def f(a, b, c):\n    return a, b, c\n\nprint(f(1, c=3, b=2))',
        ["(1, 2, 3)", "(1, 3, 2)", "TypeError", "(3, 2, 1)"], 0,
        "Positional first, then keywords in any order.",
        "a=1 positionally; b and c are matched by name.",
        topic="arguments", level=2),
    mcq("Which call is a SyntaxError for `def f(a, b): ...`?",
        ["f(a=1, 2)", "f(1, b=2)", "f(b=2, a=1)", "f(1, 2)"], 0,
        "There's an ordering rule between positional and keyword arguments.",
        "A positional argument can't follow a keyword argument: 'positional argument follows keyword argument'.",
        topic="arguments", level=2),
    out('def info(**details):\n    for k, v in details.items():\n        print(k, v)\n\ninfo(name="Ana", age=30)',
        ["name Ana\nage 30", "('name', 'Ana')\n('age', 30)", "TypeError", "Ana\n30"], 0,
        "**details collects keyword arguments.",
        "**details packs keyword arguments into a dict {'name': 'Ana', 'age': 30}.",
        topic="args-kwargs", level=2),
    out('def point(x, y, z):\n    return x + y * 10 + z * 100\n\nargs = [1, 2]\nprint(point(*args, **{"z": 3}))',
        ["321", "123", "TypeError", "6"], 0,
        "At the call site, * spreads a list and ** spreads a dict.",
        "point(*[1, 2], **{'z': 3}) is point(1, 2, z=3) = 1 + 20 + 300 = 321.",
        analogy="Like spread in JS: point(...args).", topic="args-kwargs", level=2),
    out('print(*["a", "b", "c"], sep="-")',
        ["a-b-c", "['a', 'b', 'c']", "abc", "a b c"], 0,
        "How many arguments does `print` receive here?",
        "print receives three separate arguments and joins them with sep.",
        topic="args-kwargs", level=2),
    out('def connect(host, *, port=80):\n    return f"{host}:{port}"\n\nprint(connect("db", 5432))',
        ["TypeError", "db:5432", "db:80", "SyntaxError"], 0,
        "What does a bare * in the parameter list mean?",
        "Everything after * is keyword-only. You must write connect(\"db\", port=5432).",
        topic="param-kinds", level=2),
    out('def add_item(item, basket=[]):\n    basket.append(item)\n    return basket\n\nadd_item("apple")\nprint(add_item("pear"))',
        ["['apple', 'pear']", "['pear']", "['apple']", "TypeError"], 0,
        "When is the default list created?",
        "The [] default is created once, when def runs, and shared by every call. The second call sees the apple from the first.",
        diagram="""
 def time:  basket -> [ ]  (one list object)
 call 1:    [ 'apple' ]
 call 2:    [ 'apple', 'pear' ]  <- same list
""",
        topic="mutable-default", level=2),
    out('count = 0\n\ndef bump():\n    global count\n    count += 1\n\nbump()\nbump()\nprint(count)',
        ["2", "0", "1", "UnboundLocalError"], 0,
        "What does the `global` line change about `count += 1`?",
        "With `global count`, count += 1 changes the module variable. Without it, you'd get UnboundLocalError.",
        topic="scope", level=2),
    out('def make_multiplier(k):\n    def mul(x):\n        return x * k\n    return mul\n\ntriple = make_multiplier(3)\nprint(triple(5))',
        ["15", "8", "TypeError", "NameError"], 0,
        "Is `k` still reachable once `make_multiplier` has returned?",
        "That memory is a closure: the inner function keeps a reference to k = 3.",
        analogy="A factory that bakes a setting into the function it returns, like a configured middleware.",
        topic="closures", level=2),
    out('print(list(filter(lambda w: len(w) > 2, ["ai", "nlp", "ml", "rag"])))',
        ["['nlp', 'rag']", "['ai', 'ml']", "[False, True, False, True]", "[3, 3]"], 0,
        "Does `filter` hand back the items, or the results of the test?",
        "Only words longer than 2 characters survive.",
        topic="first-class", level=2),
    out('words = ["kiwi", "fig", "banana"]\nprint(max(words, key=len))',
        ["banana", "kiwi", "fig", "6"], 0,
        "Two separate things: what is compared, and what is handed back?",
        "max compares lengths (4, 3, 6) and returns the item with the largest: 'banana'.",
        topic="first-class", level=2),
    out('def loud(func):\n    def wrapper():\n        return func().upper() + "!"\n    return wrapper\n\n@loud\ndef hi():\n    return "hi"\n\nprint(hi())',
        ["HI!", "hi", "hi!", "TypeError"], 0,
        "@loud above def hi means hi = loud(hi).",
        "hi is replaced by wrapper, which calls the original and changes its result.",
        analogy="Like Express middleware wrapping a route handler.", topic="decorators", level=2),
    out('from functools import partial\nto_int_base2 = partial(int, base=2)\nprint(to_int_base2("101"))',
        ["5", "101", "TypeError", "2"], 0,
        "partial pre-fills some arguments.",
        "partial(int, base=2) is a new function that calls int(x, base=2). '101' in binary is 5.",
        topic="functools", level=2),
    out('from functools import reduce\nprint(reduce(lambda acc, x: acc * x, [1, 2, 3, 4]))',
        ["24", "10", "[1, 2, 6, 24]", "TypeError"], 0,
        "How does `reduce` carry the result from one step to the next?",
        "((1*2)*3)*4 = 24.",
        analogy="Array.prototype.reduce in JavaScript.", topic="functools", level=2),
    fill("Complete the hint so `n` is documented as an int and the function returns a str: `def label(n: int) ____ str:`",
         "->",
         "It is two characters, between the parameter list and the return type.",
         "`def label(n: int) -> str:` annotates the parameter and the return type.",
         topic="hints-docs", level=2),
    out('def countdown(n):\n    if n == 0:\n        return [0]\n    return [n] + countdown(n - 1)\n\nprint(countdown(3))',
        ["[3, 2, 1, 0]", "[0, 1, 2, 3]", "[3]", "RecursionError"], 0,
        "Build it from the inside out: countdown(0) is [0].",
        "[3] + ([2] + ([1] + [0])) = [3, 2, 1, 0].",
        topic="recursion", level=2),

    # ---------------- Level 3: advanced ----------------
    out('def f():\n    pass\n\nf.calls = 3\nprint(f.calls, f.__name__)',
        ["3 f", "AttributeError", "3 None", "None f"], 0,
        "Can you store an attribute on a function, and does it know its own name?",
        "A function is an ordinary object: you can attach attributes to it, and it knows its own __name__.",
        topic="def-return", level=3),
    out('x = 1\n\ndef f(y=x):\n    return y\n\nx = 2\nprint(f())',
        ["1", "2", "None", "NameError"], 0,
        "When was the default value computed?",
        "Defaults are evaluated once when def runs. At that moment x was 1.",
        topic="arguments", level=3),
    out('def f(a, b):\n    return a + b\n\nprint(f(1, a=2))',
        ["TypeError", "3", "SyntaxError", "2"], 0,
        "Count how many values parameter `a` is being given.",
        "a gets 1 positionally and then a=2 again: TypeError: got multiple values for argument 'a'.",
        topic="arguments", level=3),
    out('def log(*args, **kwargs):\n    return args, kwargs\n\nprint(log(1, 2, sep="-"))',
        ["((1, 2), {'sep': '-'})", "([1, 2], {'sep': '-'})", "((1, 2, '-'), {})", "TypeError"], 0,
        "What type does `*args` build, and what type does `**kwargs` build?",
        "Positional extras go to args (a tuple); keyword extras go to kwargs (a dict).",
        topic="args-kwargs", level=3),
    out('def f(**kw):\n    return kw\n\nprint(f(**{"a": 1}, a=2))',
        ["TypeError", "{'a': 2}", "{'a': 1}", "{'a': [1, 2]}"], 0,
        "After unpacking, which names does this call pass, and how often?",
        "Unpacking {'a': 1} and also passing a=2 gives 'got multiple values for keyword argument a'. Use {**d, 'a': 2} to merge dicts instead.",
        topic="args-kwargs", level=3),
    out('def scale(x, /, factor):\n    return x * factor\n\nprint(scale(x=2, factor=3))',
        ["TypeError", "6", "SyntaxError", "2"], 0,
        "What does the / in the parameter list do?",
        "Parameters before / are positional-only: scale(2, factor=3) works, x=2 doesn't. Many built-ins like len(obj, /) work this way.",
        topic="param-kinds", level=3),
    out('def add_item(item, basket=None):\n    if basket is None:\n        basket = []\n    basket.append(item)\n    return basket\n\nadd_item("apple")\nprint(add_item("pear"))',
        ["['pear']", "['apple', 'pear']", "None", "TypeError"], 0,
        "Compare this with a `[]` default: when is the list made here?",
        "The None sentinel pattern: the default is immutable None, and a new list is created on each call that needs one.",
        topic="mutable-default", level=3),
    out('def f(x, acc=[]):\n    acc.append(x)\n    return len(acc)\n\nf(1)\nf(2)\nprint(f.__defaults__)',
        ["([1, 2],)", "([],)", "(None,)", "[1, 2]"], 0,
        "The default lives on the function object.",
        "Defaults are stored in f.__defaults__, a tuple. The shared list has been mutated by both calls.",
        topic="mutable-default", level=3),
    out('x = 1\n\ndef f():\n    print(x)\n    x = 2\n\nf()',
        ["UnboundLocalError", "1", "2", "1\n2"], 0,
        "Is `x` local or global inside `f`, and when is that decided?",
        "Because x is assigned somewhere in f, x is local for the whole body. Reading it before assignment raises UnboundLocalError.",
        topic="scope", level=3),
    out('items = [1]\n\ndef add():\n    items += [2]\n\nadd()',
        ["UnboundLocalError", "Nothing is printed and items becomes [1, 2]", "TypeError", "NameError"], 0,
        "+= is an assignment.",
        "items += [2] assigns to items, so items is local and unbound. items.append(2) would work since it only reads the name.",
        topic="scope", level=3),
    out('fs = [lambda: i for i in range(3)]\nprint([f() for f in fs])',
        ["[2, 2, 2]", "[0, 1, 2]", "[0, 0, 0]", "NameError"], 0,
        "When does each lambda look up i?",
        "Closures capture the variable, not its value. All three lambdas read i when called, after the loop ended at 2.",
        topic="closures", level=3),
    out('fs = [lambda i=i: i for i in range(3)]\nprint([f() for f in fs])',
        ["[0, 1, 2]", "[2, 2, 2]", "TypeError", "[None, None, None]"], 0,
        "How does `i=i` differ from just using `i` in the body?",
        "i=i freezes the current value into each lambda's default. functools.partial is another fix.",
        topic="closures", level=3),
    out('m = map(str.upper, ["a", "b"])\nprint(list(m), list(m))',
        ["['A', 'B'] []", "['A', 'B'] ['A', 'B']", "['a', 'b'] []", "TypeError"], 0,
        "Can the object that `map` returns be read twice?",
        "The first list() consumes the map object; the second gets nothing.",
        topic="first-class", level=3),
    out('print(list(filter(None, [0, 1, "", "x", None, [], [3]])))',
        ["[1, 'x', [3]]", "[0, '', None, []]", "[]", "TypeError"], 0,
        "With no function given, what could `filter` test each item by?",
        "With None as the function, filter keeps truthy items. 0, '', None and [] are falsy.",
        topic="first-class", level=3),
    out('def repeat(n):\n    def deco(func):\n        def wrapper(*args, **kwargs):\n            return [func(*args, **kwargs) for _ in range(n)]\n        return wrapper\n    return deco\n\n@repeat(2)\ndef hi(name):\n    return "hi " + name\n\nprint(hi("Bo"))',
        ["['hi Bo', 'hi Bo']", "hi Bo", "['hi Bo']", "TypeError"], 0,
        "@repeat(2) first calls repeat(2), which returns the real decorator.",
        "A decorator with arguments is a factory: hi = repeat(2)(hi). *args/**kwargs let the wrapper pass any arguments through.",
        topic="decorators", level=3),
    out('def deco(func):\n    def wrapper(*args):\n        return func(*args)\n    return wrapper\n\n@deco\ndef train():\n    """Train the model."""\n\nprint(train.__name__, train.__doc__)',
        ["wrapper None", "train Train the model.", "train None", "wrapper Train the model."], 0,
        "After decoration, which function object does the name `train` refer to?",
        "Without functools.wraps, the decorated function reports the wrapper's name and docstring. That breaks logging, debugging and docs.",
        topic="functools", level=3),
    out('from functools import lru_cache\n\n@lru_cache(maxsize=None)\ndef fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\n\nprint(fib(30), fib.cache_info().misses)',
        ["832040 31", "832040 1664079", "832040 30", "RecursionError"], 0,
        "With a cache, each n is computed only once.",
        "fib(0)..fib(30) are each a cache miss once: 31 misses. Without the cache, fib(30) makes over a million calls.",
        topic="functools", level=3),
    out('def double(x: int) -> int:\n    return x * 2\n\nprint(double("ab"))',
        ["abab", "TypeError", "0", "ab"], 0,
        "Does Python check type hints when you call the function?",
        "Hints are not enforced at runtime. \"ab\" * 2 is \"abab\". Tools like mypy would flag it before you run.",
        analogy="Like TypeScript types erased at runtime: the JS still runs.", topic="hints-docs", level=3),
    out('def f(a: int, b: str = "x") -> bool:\n    return True\n\nprint(f.__annotations__)',
        ["{'a': <class 'int'>, 'b': <class 'str'>, 'return': <class 'bool'>}", "{'a': 'int', 'b': 'str'}", "{}", "(int, str, bool)"], 0,
        "Annotations are stored on the function object.",
        "__annotations__ maps parameter names (and 'return') to the hint objects. Libraries like FastAPI and pydantic read them.",
        topic="hints-docs", level=3),
    out('def depth(n):\n    return depth(n + 1)\n\ndepth(0)',
        ["RecursionError", "Runs forever", "MemoryError", "StackOverflowError"], 0,
        "CPython guards its call stack.",
        "There's no base case. CPython stops at the recursion limit (default 1000) with RecursionError.",
        topic="recursion", level=3),

    # ---------------- Level 4: expert ----------------
    out('def f(a, /, **kw):\n    return a, kw\n\nprint(f(1, a=2))',
        ["(1, {'a': 2})", "TypeError", "(2, {})", "SyntaxError"], 0,
        "Can the keyword `a=2` reach the parameter `a` here? If not, where can it go?",
        "a can only be filled by position, so a=2 isn't a duplicate; it lands in **kw. This is why dict(self, /, **kwargs)-style APIs use /.",
        topic="param-kinds", level=4),
    mcq("Which signature is valid Python?",
        ["def f(a, /, b, *, c, **kw):",
         "def f(a, *, b, /, c, **kw):",
         "def f(a, /, b, **kw, *c):",
         "def f(a, /, b, *, **kw):"], 0,
        "Which marker comes first, / or *? And what has to follow a bare *?",
        "The order is: positional-only, /, normal, *, keyword-only, **kwargs. / must come before *, **kwargs must be last, and a bare * must be followed by at least one named parameter.",
        diagram="""
 def f(pos_only, /, normal, *, kw_only, **kwargs)
       \\_______/    \\____/     \\_____/   \\______/
       by position  either     by name   extras
""",
        topic="param-kinds", level=4),
    out('def fib(n, memo={}):\n    if n in memo:\n        return memo[n]\n    memo[n] = n if n < 2 else fib(n - 1) + fib(n - 2)\n    return memo[n]\n\nfib(20)\nprint(len(fib.__defaults__[0]))',
        ["21", "1", "0", "20"], 0,
        "Which object does `fib.__defaults__[0]` refer to, and what gets put into it?",
        "The 'trap' is used deliberately as a cache: memo keeps fib(0)..fib(20), 21 entries, across all calls. Clear but surprising; lru_cache is the cleaner tool.",
        topic="mutable-default", level=4),
    out('def outer():\n    n = 0\n    def inc():\n        n += 1\n        return n\n    return inc\n\nprint(outer()())',
        ["UnboundLocalError", "1", "0", "NameError"], 0,
        "Is `n` local to `inc`, or taken from `outer`?",
        "n += 1 makes n local to inc, so it's read before assignment. Add `nonlocal n` to rebind the enclosing variable.",
        topic="scope", level=4),
    out('def outer():\n    data = []\n    def add(x):\n        data.append(x)\n        return len(data)\n    return add\n\nadd = outer()\nadd("a")\nprint(add("b"), add.__closure__[0].cell_contents)',
        ["2 ['a', 'b']", "1 ['b']", "UnboundLocalError", "2 []"], 0,
        "Does `add` assign to `data`, or only use it?",
        "data.append only reads the name, so no nonlocal is needed. The closure keeps data in a cell, visible via __closure__.",
        topic="closures", level=4),
    out('def a(f):\n    def w():\n        return "a(" + f() + ")"\n    return w\n\ndef b(f):\n    def w():\n        return "b(" + f() + ")"\n    return w\n\n@a\n@b\ndef g():\n    return "g"\n\nprint(g())',
        ["a(b(g))", "b(a(g))", "a(g)", "g"], 0,
        "In what order are the two decorators applied to `g`?",
        "Stacking means g = a(b(g)): b wraps g, then a wraps that. a's wrapper runs outermost.",
        topic="decorators", level=4),
    out('def register(func):\n    print("registering", func.__name__)\n    return func\n\n@register\ndef task():\n    print("running")\n\nprint("end")',
        ["registering task\nend", "end", "registering task\nrunning\nend", "running\nend"], 0,
        "When does a decorator body run?",
        "The decorator runs at definition (import) time, not when task is called. That's how Flask's @app.route registers routes.",
        topic="decorators", level=4),
    out('from functools import lru_cache\n\n@lru_cache\ndef total(xs):\n    return sum(xs)\n\nprint(total([1, 2, 3]))',
        ["TypeError", "6", "None", "KeyError"], 0,
        "The cache stores calls in a dict keyed by the arguments.",
        "Lists aren't hashable, so lru_cache can't build the key: TypeError. Pass a tuple instead.",
        topic="functools", level=4),
    mcq("Why is `@lru_cache` on an instance method a known memory-leak risk?",
        ["The cache key holds self, so cached instances stay alive",
         "The cache copies the whole object on each new call",
         "The cache grows with each attribute set on the object",
         "The cache is rebuilt per call, and old ones are kept"], 0,
        "What's in the cache key for obj.method(x)?",
        "The cache lives on the class-level function and its keys include self, a strong reference. So each cached instance can't be garbage-collected until its entries are evicted, and with maxsize=None that never happens. Use functools.cached_property or a per-instance cache.",
        topic="functools", level=4),
    out('from functools import wraps\n\ndef deco(func):\n    @wraps(func)\n    def wrapper(*a, **k):\n        return func(*a, **k) * 2\n    return wrapper\n\n@deco\ndef three():\n    return 3\n\nprint(three(), three.__wrapped__())',
        ["6 3", "6 6", "3 3", "AttributeError"], 0,
        "What would `__wrapped__` have to point at to be useful?",
        "wraps copies the name and docstring and sets __wrapped__ to the undecorated function, which inspect.signature and testing tools use.",
        topic="functools", level=4),
    tf("CPython optimises tail calls, so `def f(n): return f(n - 1) if n else 0` can safely recurse 100,000 times.", False,
       "Does each recursive call reuse the current frame, or add a new one?",
       "CPython has no tail-call optimisation; every call adds a frame and you hit RecursionError. Rewrite as a loop for deep recursion.",
       topic="recursion", level=4),
    mcq("Why can't `lambda x: return x * 2` be written?",
        ["A lambda body must be a single expression, not a statement",
         "A lambda must be assigned to a name before it can return",
         "A lambda must have brackets around the value it returns",
         "A lambda can't do arithmetic on its own arguments"], 0,
        "What does a lambda automatically do with its body?",
        "lambda args: expr returns expr implicitly. Statements (return, =, if-blocks) are a SyntaxError. Use def for anything bigger.",
        topic="first-class", level=4),
    out('people = [("Bo", 30), ("Ana", 25), ("Cy", 30)]\nprint(sorted(people, key=lambda p: p[1], reverse=True))',
        ["[('Bo', 30), ('Cy', 30), ('Ana', 25)]", "[('Cy', 30), ('Bo', 30), ('Ana', 25)]", "[('Ana', 25), ('Bo', 30), ('Cy', 30)]", "[('Ana', 25), ('Cy', 30), ('Bo', 30)]"], 0,
        "What happens to the order of the two people who are both 30?",
        "Equal keys keep their original order: Bo stays before Cy. reverse=True does not flip ties.",
        topic="first-class", level=4),
]


# ---------------- Expansion: more questions per topic ----------------
QUESTIONS += [
    # ---------------- Level 1: amateur ----------------
    mcq("When you call `f(nums)` with a list, what does the function receive?",
        ["The same list object, under a new name",
         "A new list with copies of the elements",
         "The first element of the list, nums[0]",
         "The text 'nums', which it then looks up"], 0,
        "If f appends to its parameter, what does the caller see?",
        "The parameter is a second name for the very same object. If f changes the list (append, sort), the caller sees the change.",
        analogy="Like sharing a link to a Google Doc rather than emailing a copy: edits show up for everyone holding the link.",
        topic="passing", level=1),
    mcq("What is the difference between `button.on_click(save)` and `button.on_click(save())`?",
        ["The first passes the function; the second passes its result",
         "The first passes the result; the second passes the function",
         "The first calls save once; the second calls it on each click",
         "The first is a SyntaxError; the second passes the function"], 0,
        "Parentheses mean 'call it now'.",
        "A callback is the function object, with no (). Writing save() runs it immediately and hands over whatever it returned, often None.",
        analogy="addEventListener('click', save) vs addEventListener('click', save()) in JavaScript: the same bug.",
        topic="callbacks", level=1),
    out('def f():\n    return "hi"\n\nprint(type(f).__name__, type(f()).__name__)',
        ["function str", "str str", "function function", "NoneType str"], 0,
        "One of these two expressions calls the function and one does not.",
        "Without parentheses you have the function object itself. With them you get the result of calling it, here a str.",
        topic="def-return", level=1),
    tf("A function can contain more than one return statement.", True,
       "How many `return` lines can one call actually reach?",
       "A function can have many returns, but only one runs per call: the first one reached ends the function.",
       topic="def-return", level=1),
    fill("What does this print? Type the exact output.",
         '#ai#',
         "Passing sym replaces the default.",
         "sym=\"#\" overrides the default \"*\", so the text is wrapped in #.",
         code='def tag(text, sym="*"):\n    return sym + text + sym\n\nprint(tag("ai", sym="#"))',
        topic="arguments",
        level=1),
    fill("In `def f(*args):`, Python packs the extra positional arguments into a ____.",
         "tuple",
         "Think about what `type(args)` would report.",
         "args is a tuple, so you can loop over it or index it, but not append to it.",
         topic="args-kwargs", level=1),
    out('def f():\n    y = 1\n\nf()\nprint(y)',
        ["NameError", "1", "None", "0"], 0,
        "Where does y live?",
        "y is local to f and disappears when f returns. The code outside has no name y, so it raises NameError. Return the value if the caller needs it.",
        analogy='Like a variable declared inside a JS function: gone once the function returns.',
        topic="scope", level=1),
    out('def total(n):\n    if n == 0:\n        return 0\n    return n + total(n - 1)\n\nprint(total(3))',
        ["6", "3", "0", "RecursionError"], 0,
        "total(3) = 3 + total(2) = ...",
        "3 + 2 + 1 + 0 = 6. Each call waits for the smaller one to finish, and n == 0 stops the chain.",
        diagram="""
 total(3) = 3 + total(2)
               2 + total(1)
                   1 + total(0)
                       0          <- base case
""",
        topic="recursion", level=1),
    out('nums = [1, 2, 3]\nprint(list(map(lambda n: n * 10, nums)))',
        ["[10, 20, 30]", "[1, 2, 3]", "<map object>", "60"], 0,
        "map applies the function to every item.",
        "map calls the lambda on 1, 2 and 3, and list() collects the results. A list comprehension [n * 10 for n in nums] does the same thing.",
        topic="first-class", level=1),
    mcq("What does `def area(r: float) -> float:` tell you?",
        ["r should be a float, and the function returns a float",
         "r is converted to a float before the function runs",
         "r must be a float, or Python raises a TypeError",
         "r is a float by default, so callers may leave it out"], 0,
        "These are called type hints.",
        "Type hints describe the intended types. Editors and checkers like mypy use them, but Python itself doesn't convert or check anything at runtime.",
        analogy="Like TypeScript annotations: helpful to tools, gone at runtime.",
        topic="hints-docs", level=1),

    # ---------------- Level 2: intermediate ----------------
    tf("This code prints `['a', 'new']`.", True,
        "Does `append` build a new list, or change the one it is given?",
        "append mutates the shared list object, so the caller's list changes. Functions that do this should say so in their name or docstring.",
        code='def add_tag(tags):\n    tags.append("new")\n\nmine = ["a"]\nadd_tag(mine)\nprint(mine)',
        diagram="""
 mine --+
        +--> ['a', 'new']   (one list object)
 tags --+
""",
        topic="passing",
        level=2),
    tf('This code prints `[]`.', False,
        "Is this mutating the list, or pointing a name at a new one?",
        "tags = [] only re-points the local name tags at a new empty list. mine still points at the original. To empty the caller's list use tags.clear().",
        code='def reset(tags):\n    tags = []\n\nmine = ["a"]\nreset(mine)\nprint(mine)',
        diagram="""
 before: mine, tags --> ['a']
 after:  mine --> ['a']     tags --> []
""",
        topic="passing",
        level=2),
    out('def train(epochs, on_epoch_end):\n    for e in range(epochs):\n        on_epoch_end(e)\n\ndef log(e):\n    print("epoch", e, "done")\n\ntrain(2, log)',
        ["epoch 0 done\nepoch 1 done", "epoch 1 done\nepoch 2 done", "Nothing is printed", "TypeError"], 0,
        "train calls whatever function you hand it.",
        "log is passed in as a callback, and train decides when to call it. Keras callbacks and PyTorch Lightning hooks work the same way.",
        analogy="Like a webhook: you register a URL, and the service calls it when the event happens.",
        diagram="""
 train(2, log)
   e = 0 -> on_epoch_end(0) -> log(0)
   e = 1 -> on_epoch_end(1) -> log(1)
""",
        topic="callbacks", level=2),
    out('def relu(x):\n    return max(0, x)\n\ndef neg(x):\n    return -x\n\nACTS = {"relu": relu, "neg": neg}\nprint(ACTS["relu"](-3), ACTS["neg"](-3))',
        ["0 3", "-3 3", "0 -3", "KeyError"], 0,
        "Functions can be stored in a dict like any other value.",
        "A dict from names to functions lets a config string like 'relu' pick the code to run. Many ML libraries look up activations and optimizers this way.",
        diagram="""
 config 'relu' --> ACTS['relu'] --> relu --> relu(-3) = 0
""",
        analogy='Like a route table that maps a URL to its handler function.',
        topic="callbacks", level=2),
    out('print(sorted(["aa", "b"], key=len()))',
        ["TypeError", "['b', 'aa']", "['aa', 'b']", "SyntaxError"], 0,
        "key= wants a function. What does len() evaluate to?",
        "len() calls len with no argument and fails at once: TypeError. Pass the function itself: key=len.",
        topic="callbacks", level=2),
    fill("What does this print? Type the exact output.",
         '13',
         "A keyword argument can skip over defaults in the middle.",
         "a = 1, b keeps its default 2, c = 10, so the total is 13. Keywords let you set just the option you care about.",
         code='def f(a, b=2, c=3):\n    return a + b + c\n\nprint(f(1, c=10))',
        topic="arguments",
        level=2,
        diagram="""
 f(1, c=10)
   a <- 1      (position)
   b <- 2      (default kept)
   c <- 10     (by name)
"""),
    mcq("Which function definition is a SyntaxError?",
        ["def f(a=1, b):", "def f(a, b=1):", "def f(a, *args, b=1):", "def f(*, a=1, b):"], 0,
        "Think about how Python would fill b from a positional call.",
        "A parameter without a default can't follow one with a default, unless it's keyword-only (after *). `def f(*, a=1, b):` is fine because a and b are both keyword-only.",
        topic="arguments", level=2),
    out('def f(a, *rest):\n    return a, rest\n\nprint(f(1), f(1, 2, 3))',
        ["(1, ()) (1, (2, 3))", "(1, None) (1, [2, 3])", "TypeError", "(1, []) (1, [2, 3])"], 0,
        "What is `rest` when there is nothing left to collect?",
        "With no extra arguments, rest is an empty tuple, never None. With extras it's (2, 3).",
        topic="args-kwargs", level=2),
    out('config = {"lr": 0.1, "epochs": 3}\n\ndef train(lr, epochs):\n    return f"{epochs} epochs at {lr}"\n\nprint(train(**config))',
        ["3 epochs at 0.1", "0.1 epochs at 3", "TypeError", "{'lr': 0.1, 'epochs': 3} epochs at None"], 0,
        "Do the dict's keys or their order decide which parameter gets what?",
        "train(**config) is train(lr=0.1, epochs=3). It's how hyperparameter dicts loaded from YAML/JSON are passed to model or trainer constructors.",
        topic="args-kwargs", level=2),
    out('def f(*args):\n    args.append(1)\n\nf(1)',
        ["AttributeError", "TypeError", "Nothing is printed", "NameError"], 0,
        "What type is args?",
        "args is a tuple, and tuples have no append: AttributeError. Convert with list(args) if you need to change it.",
        topic="args-kwargs", level=2),
    out('def fit(X, *, epochs=1, lr=0.1):\n    return epochs, lr\n\nprint(fit("data", lr=0.5))',
        ["(1, 0.5)", "(0.5, 0.1)", "TypeError", "('data', 0.5)"], 0,
        "After *, parameters must be named.",
        "Keyword-only options can't be mixed up by position, which is why libraries like scikit-learn make most estimator options keyword-only.",
        analogy='Like a JS options object, fit(X, { epochs, lr }): options are named, never positional.',
        topic="param-kinds", level=2),
    tf("The mutable default trap only affects lists; dict and set defaults are safe.", False,
       "What do lists, dicts and sets have in common?",
       "Any mutable default (list, dict, set, or an object you change) is created once and shared by every call. Use None and build a fresh one inside.",
       topic="mutable-default", level=2),
    out('list = [1, 2]\nprint(list("ab"))',
        ["TypeError", "['a', 'b']", "[1, 2]", "NameError"], 0,
        "LEGB: which 'list' is found first?",
        "The global name list now hides the built-in list type, so calling it raises TypeError: 'list' object is not callable. A common notebook bug; restart the kernel or `del list`.",
        topic="scope", level=2),
    out('x = "global"\n\ndef outer():\n    x = "enclosing"\n    def inner():\n        return x\n    return inner()\n\nprint(outer())',
        ["enclosing", "global", "NameError", "None"], 0,
        "`inner` has no `x` of its own. Where does Python look next?",
        "inner has no local x, so Python checks the enclosing function next and finds 'enclosing' before it ever reaches the global.",
        diagram="""
 B  built-ins   (len, print, list)
 G  module      x = "global"
 E  outer()     x = "enclosing"   <- found here
 L  inner()     (no x)
""",
        topic="scope", level=2),
    out('def setup():\n    global model\n    model = "bert"\n\nsetup()\nprint(model)',
        ["bert", "NameError", "None", "UnboundLocalError"], 0,
        "The module never assigns `model` itself. Can the function still create it?",
        "With `global model`, the assignment creates or rebinds the module variable. It works, but hidden globals make notebooks hard to reason about; return the value instead.",
        topic="scope", level=2),
    fill("What does this print? Type the exact output.",
         '3',
         "Count every call to `c`, including the first two.",
         "Each call bumps the same captured n: 1, 2, 3. The closure keeps private state between calls, like a tiny object with one field.",
         code='def make_counter():\n    n = 0\n    def inc():\n        nonlocal n\n        n += 1\n        return n\n    return inc\n\nc = make_counter()\nc()\nc()\nprint(c())',
        analogy="Like a private field in a class with a single increment method.",
        topic="closures",
        level=2),
    out('words = ["b", "a", "C"]\nprint(sorted(words), sorted(words, key=str.lower))',
        ["['C', 'a', 'b'] ['a', 'b', 'C']", "['a', 'b', 'C'] ['a', 'b', 'C']", "['C', 'a', 'b'] ['C', 'a', 'b']", "TypeError"], 0,
        "How does plain string order compare a capital letter with a small one?",
        "Default string order compares character codes, and 'C' (67) is before 'a' (97). key=str.lower sorts case-insensitively but returns the original strings.",
        topic="first-class", level=2),
    tf('This code prints `[9, 8]`.', False,
        "With two iterables, map passes one item from each.",
        "map(pow, a, b) calls pow(2, 3) and pow(3, 2). Like zip, it stops at the shorter input.",
        code='print(list(map(pow, [2, 3], [3, 2])))',
        topic="first-class",
        level=2),
    fill("`@timer` written above `def train():` is shorthand for `train = ____`.",
         "timer(train)",
         "The decorator receives the function and returns a replacement.",
         "Decorator syntax just calls the decorator with the function and rebinds the name to whatever it returns.",
         topic="decorators", level=2),
    fill("What does this print? Type the exact output.",
         'Return one.',
         "The docstring is stored on the function.",
         "The first string in the body becomes f.__doc__, which help(f) and IDE tooltips show.",
         code='def f():\n    """Return one."""\n    return 1\n\nprint(f.__doc__)',
        topic="hints-docs",
        level=2),
    mcq("What does the hint `def find(xs: list[int], t: int) -> int | None:` say about the return value?",
        ["It is either an int or None",
         "It is an int and None, in a tuple",
         "It is the bitwise OR of an int and None",
         "It is an int; returning None is an error"], 0,
        "What does | mean between two types?",
        "int | None (Python 3.10+) means either type. It's the same as Optional[int] and tells the caller to check for None before using the result.",
        topic="hints-docs", level=2),
    tf('This code prints `None 2.0`.', True,
        "Trace each call: which `return` runs?",
        "An early return handles the bad case first, which keeps the main path un-nested. / always gives a float, so 6 / 3 is 2.0.",
        code='def safe_div(a, b):\n    if b == 0:\n        return None\n    return a / b\n\nprint(safe_div(1, 0), safe_div(6, 3))',
        topic="def-return",
        level=2),

    # ---------------- Level 3: advanced ----------------
    mcq('A tuple is immutable, yet `data` changes here. Why?',
        ["The tuple holds a reference to a list that can still change",
         "The tuple becomes a list when it is passed to a function",
         "The tuple is unlocked while a function is working on it",
         "The tuple is copied for the function, but the list isn't"], 0,
        "After the call, does data still hold the same two objects?",
        "A tuple holds references. The list it points to is still mutable, so the 'immutable' tuple's contents change. Passing a tuple is not a guarantee of safety.",
        code='def f(t):\n    t[1].append(3)\n\ndata = (1, [2])\nf(data)\nprint(data)',
        topic="passing",
        level=3,
        diagram="""
 data = ( 1 , [*] )
              |
              v
             [2, 3]   <- the list itself can change
""",
        analogy="A read-only folder that contains a writable file: you can't swap the file, but you can edit it."),
    mcq("Which describes how Python passes arguments?",
        ["The parameter is a new name for the object the caller passed",
         "The parameter gets its own copy of the object the caller passed",
         "The parameter is the caller's variable, so rebinding changes it",
         "The parameter copies ints and strings but shares lists and dicts"], 0,
        "Mutation is visible to the caller; rebinding isn't. Which model explains both?",
        "Every argument is an object reference passed by assignment (also called 'call by sharing'). Ints only look like 'by value' because they're immutable, so you can't mutate them.",
        topic="passing", level=3),
    mcq('What is the line `xs = xs[:]` for?',
        ["It copies the list, so the caller's list isn't changed",
         "It makes the list a tuple, so its items can't be changed",
         "It sorts the list, so the shares come out in order",
         "It checks that xs is a list, so that sum() can't fail"], 0,
        "What would w look like after the call without that line?",
        "Copying at the top makes the function pure: the caller's list is untouched. Without that line, w would be overwritten too.",
        code='def normalise(xs):\n    xs = xs[:]\n    total = sum(xs)\n    for i in range(len(xs)):\n        xs[i] /= total\n    return xs\n\nw = [1, 3]\nprint(normalise(w), w)',
        topic="passing",
        level=3,
        analogy='A defensive copy, like cloning state in a reducer instead of mutating it.'),
    out('def same(a):\n    return a is data\n\ndata = [1]\nprint(same(data), same(data[:]))',
        ["True False", "True True", "False False", "False True"], 0,
        "`is` compares identity, not contents.",
        "Passing data gives the function the same object, so `is` is True. data[:] is a new list with equal contents, so `is` is False.",
        topic="passing", level=3),
    mcq('What makes `double(21)` work on an object?',
        ["Scale defines __call__, so its instances can be called",
         "Scale defines __init__, so its instances can be called",
         "Scale stores a number, so its instances can be called",
         "Assigning the object to a name turns it into a function"], 0,
        "Which method of Scale does double(21) run?",
        "Any object with __call__ can be passed where a function is expected, and it can carry configuration (here k). PyTorch models and transforms are callable objects like this.",
        code='class Scale:\n    def __init__(self, k):\n        self.k = k\n    def __call__(self, x):\n        return x * self.k\n\ndouble = Scale(2)\nprint(double(21), callable(double), callable(21))',
        topic="callbacks",
        level=3,
        diagram="""
 double(21)
   -> type(double).__call__(double, 21)
   -> 21 * double.k = 42
"""),
    out('def train(steps, callbacks):\n    for s in range(steps):\n        if any(cb(s) for cb in callbacks):\n            return s\n    return steps\n\nstop_at_2 = lambda s: s == 2\nprint(train(5, [lambda s: False, stop_at_2]))',
        ["2", "5", "3", "0"], 0,
        "At which step does one of the callbacks first return True?",
        "Each step asks every callback whether to stop. At s = 2, stop_at_2 returns True, so train returns 2. This is the shape of an early-stopping callback.",
        topic="callbacks", level=3),
    mcq('Why does calling `cb` update `lg.lines`?',
        ["cb is a bound method, so it keeps lg as its self",
         "cb is a second name for the lg object itself",
         "cb is a plain function that finds lg as a global",
         "cb is a new Logger that shares its lines with lg"], 0,
        "log needs self as well as msg. Where does cb get it?",
        "A bound method remembers its object (cb.__self__), so cb('a') is lg.log('a'), and passing lg.log as a callback still updates lg. It also keeps lg alive as long as the callback is stored.",
        code="class Logger:\n    def __init__(self):\n        self.lines = []\n    def log(self, msg):\n        self.lines.append(msg)\n\nlg = Logger()\ncb = lg.log\ncb(\"a\")\ncb(\"b\")\nprint(lg.lines)",
        topic="callbacks",
        level=3),
    out('print(callable(int), callable(int("3")), callable(print))',
        ["True False True", "False False True", "True True True", "True False False"], 0,
        "Ask of each argument: could you put `()` after it?",
        "int is a class, and calling it builds an int. The int 3 itself isn't callable. callable() checks whether x(...) would be allowed.",
        topic="callbacks", level=3),
    mcq('Why does this print `1 1 1`?',
        ["stamp() ran once, when def was executed",
         "stamp() ran on each call but returned 1 each time",
         "f() stored the result of its own first call",
         "print() called f() once and reused the result"], 0,
        "How many times does the default expression run?",
        "stamp() runs once, when def executes. That's why `def log(t=datetime.now())` stamps every call with the import time. Use t=None and compute inside.",
        code='calls = []\n\ndef stamp():\n    calls.append(1)\n    return len(calls)\n\ndef f(x=stamp()):\n    return x\n\nprint(f(), f(), len(calls))',
        topic="arguments",
        level=3,
        analogy='Like a static initializer that runs once when the class loads, not on each call.'),
    mcq("What does `kwargs.setdefault('c', 100)` do in this wrapper?",
        ["It adds c=100 only if the caller didn't pass c",
         "It replaces c with 100, whatever the caller passed",
         "It raises a TypeError if the caller passed c",
         "It changes base's own default for c to 100"], 0,
        "Compare the two results: what was c in each call?",
        "setdefault writes c=100 only if c isn't in kwargs already, so the caller's c=5 wins. The wrapper forwards everything else. That's how wrappers add default options without knowing the full signature.",
        code='def base(a, b=0, c=0):\n    return a + b + c\n\ndef wrapper(*args, **kwargs):\n    kwargs.setdefault("c", 100)\n    return base(*args, **kwargs)\n\nprint(wrapper(1, 2), wrapper(1, c=5))',
        topic="args-kwargs",
        level=3,
        diagram="""
 wrapper(1, 2):   kwargs {} -> {'c': 100}
                  -> base(1, 2, c=100) = 103
 wrapper(1, c=5): kwargs {'c': 5} unchanged
                  -> base(1, c=5) = 6
""",
        analogy="Like a proxy that adds a default header only if the client didn't send one."),
    tf("This code prints `{'x': 99}`.", False,
        "Do `kw` and `opts` name the same dict?",
        "**kw in the function builds a brand-new dict, so changing it doesn't touch opts. Passing the dict itself (f(opts)) would share it.",
        code='def f(**kw):\n    kw["x"] = 99\n\nopts = {"x": 1}\nf(**opts)\nprint(opts)',
        topic="args-kwargs",
        level=3,
        diagram="""
 opts = {'x': 1}
 f(**opts)  -> unpack -> x=1 -> new dict kw = {'x': 1}
 kw['x'] = 99 changes kw only; opts untouched
"""),
    out('def f(a, *args, b):\n    return a, args, b\n\nprint(f(1, 2, 3, b=4))',
        ["(1, (2, 3), 4)", "(1, (2, 3, 4), None)", "TypeError", "(1, 2, (3, 4))"], 0,
        "Which parameter takes the 2 and the 3?",
        "*args swallows all remaining positional arguments, so b must be given as b=4. f(1, 2, 3) would raise TypeError: missing keyword-only argument 'b'.",
        diagram="""
 f(1, 2, 3, b=4)
   a     <- 1
   *args <- (2, 3)   swallows the rest
   b     <- 4        name only
""",
        topic="param-kinds", level=3),
    out('print(len(obj=[1, 2]))',
        ["TypeError", "2", "SyntaxError", "NameError"], 0,
        "Many built-ins have positional-only parameters.",
        "len's signature is len(obj, /), so its argument can't be passed by keyword. help(len) shows the slash.",
        topic="param-kinds", level=3),
    mcq('Why is `a is b` True?',
        ["Both calls used the one list made when def ran",
         "Both lists hold 2 and 3, and is compares contents",
         "Both are equal copies, which Python merges into one",
         "Both are small lists, which Python keeps in a cache"], 0,
        "Which of the three calls brought a list of its own?",
        "Passing your own list bypasses the default. Both default calls return the same shared object, so a and b are one list holding 2 and 3.",
        code='def add(x, acc=[]):\n    acc.append(x)\n    return acc\n\nmine = add(1, [])\na = add(2)\nb = add(3)\nprint(mine, a is b, a)',
        topic="mutable-default",
        level=3),
    tf("`def f(x=())` (a tuple default) has the same shared-state bug as `def f(x=[])`.", False,
       "Can the default object be changed?",
       "The default is still created once, but a tuple can't be mutated, so no call can leave changes behind for the next. The bug needs a mutable default.",
       topic="mutable-default", level=3),
    mcq('Why does the second call return `[2, 1, 1]`?',
        ["It starts with the list that the first call filled",
         "It copies the list at each level of the recursion",
         "It runs collect(1) twice, so 1 is appended twice",
         "It counts down from 2, whatever n is passed to it"], 0,
        "Recursive helpers often use an accumulator. Where does this one come from?",
        "The first call fills the shared default with 2, 1. The second call starts with that same list and adds 1. Recursive accumulators are a common place for this bug.",
        code='def collect(n, out=[]):\n    if n == 0:\n        return out\n    out.append(n)\n    return collect(n - 1, out)\n\ncollect(2)\nprint(collect(1))',
        topic="mutable-default",
        level=3,
        diagram="""
 collect(2): out=[] -> [2] -> [2, 1]   (the default itself)
 collect(1): out is that same list -> [2, 1, 1]
"""),
    out('x = 1\n\ndef f(flag):\n    if flag:\n        x = 2\n    return x\n\nprint(f(True))\nprint(f(False))',
        ["2\nUnboundLocalError", "2\n1", "2\n2", "UnboundLocalError"], 0,
        "Is `x` local in `f` only when the `if` runs, or throughout?",
        "Because x is assigned somewhere in f, it's local everywhere in f. When flag is False the local was never set, so reading it raises UnboundLocalError instead of falling back to the global.",
        diagram="""
 compile f: sees 'x = 2' -> x is LOCAL in all of f
 f(True):  x = 2, return 2
 f(False): return x -> local x never set -> error
""",
        topic="scope", level=3),
    mcq('Why does the partial version avoid the late-binding bug?',
        ["partial stores the value of i when it is created",
         "partial runs the lambda at once and stores the result",
         "partial looks up i again each time it is called",
         "partial makes i a global that the lambda can read"], 0,
        "When is i read: as partial(...) runs, or as f() runs?",
        "partial(fn, i) saves the current i inside the partial object, so there's no late binding. It's often clearer than the lambda i=i trick.",
        code='from functools import partial\nfs = [partial(lambda i: i * 10, i) for i in range(3)]\nprint([f() for f in fs])',
        topic="closures",
        level=3),
    fill("What does this print? Type the exact output.",
         '5',
         "Does get save k's value at def time, or the variable?",
         "A closure holds the variable (a cell), not a snapshot. k was 5 by the time make returned, so get sees 5.",
         code='def make():\n    k = 1\n    def get():\n        return k\n    k = 5\n    return get\n\nprint(make()())',
        topic="closures",
        level=3,
        diagram="""
 make():  k = 1 -> get defined -> k = 5 -> return get
 get():   reads the cell k at CALL time -> 5
"""),
    tf('This code prints `0 7`.', False,
        "max has two useful keyword options.",
        "default= avoids ValueError on an empty input. key=lambda x: -x makes max pick the item with the largest -x, which is the smallest x.",
        code='print(max([], default=0), max([3, 7], key=lambda x: -x))',
        topic="first-class",
        level=3),
    mcq('What does the key `(-r[1], r[0])` do?',
        ["Sorts by score, highest first, then by name from a to z",
         "Sorts by score, lowest first, then by name from z to a",
         "Sorts by name from z to a, then by score, lowest first",
         "Sorts by name from a to z, then by score, highest first"], 0,
        "Tuples compare item by item.",
        "The key sorts by score descending (-r[1]), then by name ascending to break ties. Returning a tuple from key= is the standard multi-column sort.",
        code='rows = [("b", 2), ("a", 2), ("c", 1)]\nprint(sorted(rows, key=lambda r: (-r[1], r[0])))',
        topic="first-class",
        level=3,
        diagram="""
 row       key
 (b, 2) -> (-2, 'b')
 (a, 2) -> (-2, 'a')   <- smallest key first
 (c, 1) -> (-1, 'c')
"""),
    mcq('Why does PEP 8 advise against `f = lambda x: x`?',
        ["The function is then named '<lambda>', not f",
         "The function then runs more slowly than a def",
         "The function then can't be passed to sorted()",
         "The function then can't have default arguments"], 0,
        "How would this function be listed in a traceback?",
        "Every lambda is named '<lambda>', so tracebacks and profilers can't tell them apart. PEP 8 says: if you assign it to a name, use def.",
        diagram="f = lambda x: x\n\ndef g(x):\n    return x\n\nf.__name__   # '<lambda>'\ng.__name__   # 'g'",
        topic="first-class",
        level=3),
    mcq('Why is `hi` None after decoration?',
        ["deco never returns wrapper",
         "wrapper never calls f",
         "wrapper never returns hi()",
         "hi was never called"], 0,
        "The @ line means hi = deco(hi). Where could a None come from?",
        "deco forgot `return wrapper`, so it returns None and hi = deco(hi) makes hi None. Calling hi() would then raise TypeError: 'NoneType' object is not callable.",
        code='def deco(f):\n    def wrapper():\n        return f()\n\n@deco\ndef hi():\n    return "hi"\n\nprint(hi)',
        topic="decorators",
        level=3),
    mcq('Why does `add(2, 3)` give None?',
        ["wrapper calls f but never returns its result",
         "wrapper returns the None that print gives back",
         "wrapper loses the two arguments that add needs",
         "wrapper can't see f once log has returned"], 0,
        "Follow the 5 from add. Where does it stop?",
        "wrapper calls f but throws away its result, so every decorated call returns None. Always write `return f(*a, **k)` in a wrapper.",
        code='def log(f):\n    def wrapper(*a, **k):\n        print("calling", f.__name__)\n        f(*a, **k)\n    return wrapper\n\n@log\ndef add(a, b):\n    return a + b\n\nprint(add(2, 3))',
        topic="decorators",
        level=3,
        analogy='Like middleware that calls next() but forgets to pass the response back.'),
    fill("What does this print? Type the exact output.",
         '2',
         "The counter is stored as an attribute on the wrapper function.",
         "Each call goes through wrapper, which increments its own attribute. Function attributes are a lightweight way for a decorator to keep stats.",
         code='def count_calls(f):\n    def wrapper(*a):\n        wrapper.calls += 1\n        return f(*a)\n    wrapper.calls = 0\n    return wrapper\n\n@count_calls\ndef sq(x):\n    return x * x\n\nsq(2)\nsq(3)\nprint(sq.calls)',
        topic="decorators",
        level=3),
    fill("What does this print? Type the exact output.",
         '9',
         "Which parameter does the 3 fill: `base` or `exp`?",
         "partial(power, 3) fixes base = 3, not exp, so cube(2) is 3 ** 2 = 9. Use partial(power, exp=3) to fix the exponent.",
         code='from functools import partial\n\ndef power(base, exp):\n    return base ** exp\n\ncube = partial(power, 3)\nprint(cube(2))',
        topic="functools",
        level=3,
        diagram="""
 power(base, exp)
 partial(power, 3) -> base = 3 fixed
 cube(2)           -> exp = 2  => 3 ** 2 = 9
"""),
    out('from functools import reduce\nprint(reduce(lambda a, b: a + b, [], 0), reduce(max, [3, 9, 2]))',
        ["0 9", "TypeError", "None 9", "0 3"], 0,
        "The third argument is the starting value.",
        "With an initial value, reduce on an empty list returns it. Without one, reduce([]) raises TypeError. reduce(max, xs) is just max(xs) the long way.",
        topic="functools", level=3),
    mcq('What shape does reduce build here?',
        ["((ab)c): it folds from the left",
         "(a(bc)): it folds from the right",
         "(abc): it joins all the items at once",
         "(ab)(c): it works in separate pairs"], 0,
        "Which two items does the lambda get first?",
        "reduce folds from the left, combining the running result with each next item: first (ab), then that with c, giving ((ab)c). The order matters for operations that aren't associative, such as subtraction or string building.",
        code='from functools import reduce\nprint(reduce(lambda a, b: f"({a}{b})", "abc"))',
        diagram="""
  a   b   c
   \\ /    |
  (ab)    |
     \\   /
    ((ab)c)
""",
        topic="functools",
        level=3),
    tf('This code prints `a`.', True,
        "Does Python compare the default with the hint?",
        "Hints aren't checked, even against the function's own default. Only an external checker (mypy, pyright) would complain.",
        code='def f(x: int = "a"):\n    return x\n\nprint(f())',
        topic="hints-docs",
        level=3),
    fill("What does this print? Type the exact output.",
         '177',
         "Every call (except base cases) makes two more calls.",
         "Naive fib recomputes the same values again and again, so the number of calls grows exponentially (about 1.6^n). Memoising with lru_cache brings it down to 11.",
         code='calls = 0\n\ndef fib(n):\n    global calls\n    calls += 1\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\n\nfib(10)\nprint(calls)',
        topic="recursion",
        level=3,
        diagram="""
            fib(4)
          /        \\
      fib(3)      fib(2)
      /    \\      /    \\
  fib(2) fib(1) fib(1) fib(0)
  (fib(2) is computed twice already)
"""),
    out('def flatten(x):\n    if not isinstance(x, list):\n        return [x]\n    out = []\n    for item in x:\n        out += flatten(item)\n    return out\n\nprint(flatten([1, [2, [3, 4]], 5]))',
        ["[1, 2, 3, 4, 5]", "[1, [2, [3, 4]], 5]", "[1, 2, [3, 4], 5]", "RecursionError"], 0,
        "Nested lists of unknown depth are a natural fit for recursion.",
        "The base case is 'not a list'. Each nested list is flattened by the same function, however deep it goes.",
        diagram="""
 flatten([1, [2, [3, 4]], 5])
   1        -> [1]
   [2, [3, 4]] -> [2] + flatten([3, 4]) -> [2, 3, 4]
   5        -> [5]
""",
        topic="recursion", level=3),

    # ---------------- Level 4: expert ----------------
    mcq("Why does `a` change but `b` doesn't?",
        ["+= changes a list in place but builds a new tuple",
         "+= builds a new list but changes a tuple in place",
         "+= is skipped for a tuple, because it is immutable",
         "+= gets a copy of a tuple but the original of a list"], 0,
        "Which of the two types can grow without a new object being made?",
        "For a list, += calls __iadd__, which extends the same object in place, so the caller sees it. A tuple has no __iadd__, so += builds a new tuple and only rebinds the local x.",
        code='def grow(x):\n    x += [9] if isinstance(x, list) else (9,)\n\na, b = [1], (1,)\ngrow(a)\ngrow(b)\nprint(a, b)',
        topic="passing",
        level=4,
        diagram="""
 list:  x --> [1] --(+= in place)--> [1, 9]   a sees it
 tuple: x --> (1,)   x = (1,) + (9,) --> new (1, 9)
        b --> (1,)   still the old tuple
"""),
    mcq('Why does only `scale_b` change `a`?',
        ["x *= 2 writes into the array; x * 2 makes a new one",
         "x * 2 writes into the array; x *= 2 makes a new one",
         "scale_a gets a copy of the array; scale_b gets the original",
         "scale_a returns nothing; scale_b returns x automatically"], 0,
        "After x = x * 2, does x still refer to the caller's array?",
        "x = x * 2 builds a new array and only rebinds the local name; x *= 2 changes the caller's data. In-place operators on arrays and tensors are a real source of bugs in preprocessing functions, and in PyTorch they can break autograd.",
        code='import numpy as np\n\ndef scale_a(x):\n    x = x * 2\n\ndef scale_b(x):\n    x *= 2\n\na = np.array([1, 2])\nscale_a(a)\nprint(a.tolist())\nscale_b(a)\nprint(a.tolist())',
        topic="passing",
        level=4,
        diagram="""
 scale_a: x = x * 2 -> x --> NEW array [2, 4]
                       a still [1, 2]
 scale_b: x *= 2    -> writes into a's buffer
                       a is now [2, 4]
"""),
    mcq("A DataLoader with `num_workers=4` crashes on Windows with \"Can't pickle <lambda>\" when you pass `transform=lambda x: x / 255`. What's the best fix?",
        ["Define the transform with def at the top level of a module",
         "Define the lambda on its own line and pass its name instead",
         "Define the lambda inside the __init__ method of the Dataset",
         "Raise num_workers, so that each worker gets its own lambda"], 0,
        "How does a new process get a copy of your function?",
        "On Windows (and macOS) workers are spawned and everything they need is pickled. Pickle saves a function as 'module.name', which a lambda or nested function doesn't have. A functools.partial of a module-level function works too.",
        diagram="""
 main process --pickle(transform)--> worker 1..4
 pickle stores a function as "module.name"
 <lambda> has no importable name -> PicklingError
""",
        topic="callbacks", level=4),
    mcq("Both hooks below are registered, then the model is called through `forward` directly. Which hooks run?",
    ["Only the hook on model.layer",
     "Only the hook on the model",
     "Both hooks, the layer's first",
     "Neither of the two hooks"], 0,
    "For each module, ask how it was called: with round brackets, or through .forward?",
    "Hooks are run by __call__, which wraps forward. model.forward(x) skips the model's own __call__, so its hook stays silent. Inside forward, self.layer(x) is a normal call, so the layer's hook does run. That is what makes this bug confusing: some of your callbacks work and others don't. Write model(x) and both run.",
    code="""import torch
import torch.nn as nn
class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.layer = nn.Linear(2, 2)
    def forward(self, x):
        return self.layer(x)
model = Net()
model.register_forward_hook(lambda *a: print("model"))
model.layer.register_forward_hook(lambda *a: print("layer"))
y = model.forward(torch.ones(1, 2))""",
    analogy="Calling an Express handler directly skips the app's middleware, but any service it calls still runs its own.",
    topic="callbacks", level=4),
    out('class Model:\n    size = 3\n    def get(self):\n        return size\n\nprint(Model().get())',
        ["NameError", "3", "AttributeError", "None"], 0,
        "Is a class body an 'enclosing' scope for its methods?",
        "Class-level names are not part of LEGB for methods. Inside get you must write self.size or Model.size.",
        diagram="""
 B  built-ins
 G  module
 E  enclosing FUNCTIONS only
 L  get()          (class body is skipped)
 class Model: size = 3  -> reach it via self.size
""",
        topic="scope", level=4),
    out('def f():\n    nonlocal x\n    x = 1',
        ["SyntaxError", "NameError", "Nothing is printed", "UnboundLocalError"], 0,
        "Which kind of scope would `nonlocal x` have to find `x` in?",
        "f is at module level, so there's no enclosing function scope. Python rejects this at compile time: no binding for nonlocal 'x' found. Use global for module names.",
        topic="scope", level=4),
    mcq("Why does `outer()` still return 'e'?",
        ["inner changes the module's x, not outer's",
         "inner changes a new local x of its own",
         "inner changes outer's x, but after the return",
         "inner is defined, but it is never called"], 0,
        "How many different variables called x are there?",
        "inner's global x rebinds the module x. outer's local x is a different variable and stays 'e'. To change outer's x you need nonlocal.",
        code='x = "g"\n\ndef outer():\n    x = "e"\n    def inner():\n        global x\n        x = "changed"\n    inner()\n    return x\n\nprint(outer(), x)',
        topic="scope",
        level=4,
        diagram="""
 module x: 'g' -> 'changed'   <- inner's global x
 outer  x: 'e'                <- untouched
"""),
    mcq('Why does `get()` see 2?',
        ["inc and get share one variable n",
         "inc and get each have a copy of n",
         "inc returns n, and get receives it",
         "inc makes n global by using nonlocal"], 0,
        "How many variables called n does one call of make create?",
        "inc and get share one cell for n, so get sees inc's updates. Closures from the same call share state; closures from different calls of make don't.",
        code='def make():\n    n = 0\n    def inc():\n        nonlocal n\n        n += 1\n    def get():\n        return n\n    return inc, get\n\ninc, get = make()\ninc()\ninc()\nprint(get())',
        diagram="""
 make() call
   cell n  (one shared box)
   inc --> uses cell n
   get --> uses cell n   (same cell)
""",
        topic="closures",
        level=4),
    out('def outer():\n    a = 1\n    b = 2\n    def inner():\n        return a\n    return inner\n\nprint(outer().__code__.co_freevars)',
        ["('a',)", "('a', 'b')", "()", "('inner',)"], 0,
        "Which outer names does `inner` actually refer to?",
        "inner refers to a, so only a becomes a free variable with a cell. b is never kept alive. That's useful to know when a closure might hold a large tensor.",
        analogy="Like a bundler's tree-shaking: only the names the inner function actually uses are kept.",
        topic="closures", level=4),
    mcq('Why do the factories run a then b, but the decorators apply b then a?',
        ["Decorator lines are evaluated downwards, then applied upwards",
         "Decorator lines are evaluated upwards, then applied downwards",
         "Factories run when g is defined, decorators when g is called",
         "Factories run in alphabetical order, decorators in reverse"], 0,
        "Which decorator is closest to the function itself?",
        "Python first evaluates deco('a') and then deco('b'), top to bottom. Then it applies the results to g starting from the one nearest the def: b, then a.",
        code='def deco(tag):\n    print("factory", tag)\n    def apply(f):\n        print("apply", tag)\n        return f\n    return apply\n\n@deco("a")\n@deco("b")\ndef g():\n    pass',
        topic="decorators",
        level=4,
        diagram="""
 evaluate:  deco('a') -> A,  deco('b') -> B   (top-down)
 apply:     g = A(B(g))                       (bottom-up)
"""),
    mcq('What does `@Count` turn `hi` into?',
        ["An instance of Count that calls the original function",
         "A function named Count that wraps the original one",
         "A subclass of Count that inherits from the original",
         "The original function with an extra attribute n"], 0,
        "A decorator can be any callable, including a class.",
        "@Count makes hi = Count(hi), an instance whose __call__ wraps the function. Class-based decorators keep state cleanly, but they don't work as methods unless they also implement __get__.",
        code='class Count:\n    def __init__(self, f):\n        self.f = f\n        self.n = 0\n    def __call__(self, *a):\n        self.n += 1\n        return self.f(*a)\n\n@Count\ndef hi():\n    return "hi"\n\nhi()\nhi()\nprint(hi.n, type(hi).__name__)',
        topic="decorators",
        level=4),
    mcq('Which call evicts 2 from this cache?',
        ["The only call sq(3)",
         "The second call sq(1)",
         "The last call sq(1)",
         "The last call sq(2)"], 0,
        "A full LRU cache evicts the least recently USED entry.",
        "1 miss, 2 miss, 1 hit, 3 miss (evicts 2, the least recently used), 1 hit, 2 miss (evicts 3). maxsize trades memory for hit rate, and cache_info() is how you tune it.",
        code='from functools import lru_cache\n\n@lru_cache(maxsize=2)\ndef sq(x):\n    return x * x\n\nfor x in [1, 2, 1, 3, 1, 2]:\n    sq(x)\ninfo = sq.cache_info()\nprint(info.hits, info.misses)',
        diagram="""
 call: 1    2      1      3      1      2
 hit?  miss miss   HIT    miss   HIT    miss
 cache [1]  [1,2]  [2,1]  [1,3]  [3,1]  [1,2]
""",
        topic="functools",
        level=4,
        analogy='Same eviction rule as an LRU cache in Redis or a browser: the entry untouched longest goes first.'),
    tf('This code prints `0.1`.', False,
        "Is `cfg` a copy of what the cache holds?",
        "Every later call gets the same dict, so mutating one result corrupts the cache for everyone. Return immutable values (tuples, frozen dataclasses) from cached functions, or copy them.",
        code='from functools import cache\n\n@cache\ndef defaults():\n    return {"lr": 0.1}\n\ncfg = defaults()\ncfg["lr"] = 99\nprint(defaults()["lr"])',
        topic="functools",
        level=4,
        analogy="Like a cache that hands every caller the same mutable singleton: one caller's edit corrupts it for all."),
    out('from functools import lru_cache\n\n@lru_cache\ndef f(x):\n    return x\n\nf(1)\nf(x=1)\nprint(f(1.0), f.cache_info().misses)',
        ["1.0 3", "1 2", "1 1", "1.0 2"], 0,
        "What goes into the cache key: only the values, or also how they were passed?",
        "f(x=1) builds a different key from f(1), so it is a second miss. Even f(1.0) misses: the docs warn that int and str arguments may be cached separately even with typed=False, so you get three entries for one logical input. Normalise arguments before calling a cached function.",
        diagram="""
 call      cache key        result
 f(1)      1                miss
 f(x=1)    (kwd mark, x, 1)  miss
 f(1.0)    (1.0,)           miss
""",
        topic="functools", level=4),
    out('from __future__ import annotations\n\ndef f(x: int) -> str:\n    return str(x)\n\nprint(f.__annotations__)',
        ["{'x': 'int', 'return': 'str'}", "{'x': <class 'int'>, 'return': <class 'str'>}", "{}", "SyntaxError"], 0,
        "This future import changes when annotations are evaluated.",
        "With postponed evaluation the hints are stored as strings. Tools like pydantic and FastAPI call typing.get_type_hints() to turn them back into real types.",
        topic="hints-docs", level=4),
    mcq("`@lru_cache` on a recursive `fib`, then a first call of `fib(5000)`. What happens?",
        ["RecursionError: the first call still needs 5000 nested calls",
         "MemoryError: the cache has to hold 5000 large results",
         "It returns at once: all the results are already cached",
         "It works: lru_cache turns the recursion into a loop"], 0,
        "What is in the cache when fib(5000) starts?",
        "Memoisation removes repeated work, not depth: it makes fib linear in time, but the first call still has to nest down to fib(1), far past the default limit of 1000. Warm the cache bottom-up (fib(500), fib(1000), ...) or write an iterative version.",
        topic="recursion", level=4),
    tf("Raising `sys.setrecursionlimit(10**6)` makes very deep recursion safe.", False,
       "What does the limit protect, and does raising it add any of that?",
       "The limit is a guard, not extra memory. Once it is raised, plain Python recursion can go deep, but every frame still costs memory, and recursion that passes through C code (a function that recurses inside a `sorted` key) uses the fixed-size native stack: the interpreter can then crash outright instead of raising RecursionError. Convert deep recursion to a loop with an explicit stack.",
       topic="recursion", level=4),
    out('rows = [("bo", 30), ("al", 25), ("cy", 30), ("al", 30)]\nrows.sort(key=lambda r: r[0])\nrows.sort(key=lambda r: r[1], reverse=True)\nprint(rows)',
        ["[('al', 30), ('bo', 30), ('cy', 30), ('al', 25)]", "[('bo', 30), ('cy', 30), ('al', 30), ('al', 25)]", "[('cy', 30), ('bo', 30), ('al', 30), ('al', 25)]", "[('al', 25), ('al', 30), ('bo', 30), ('cy', 30)]"], 0,
        "A stable sort keeps the previous order among equal keys.",
        "Sort by the secondary key first, then by the primary key. Stability keeps names in order within each age, so you get age descending, name ascending.",
        diagram="""
 pass 1 (name):     al25 al30 bo30 cy30
 pass 2 (age desc): al30 bo30 cy30 | al25
                    ties keep pass-1 order
""",
        topic="first-class", level=4),
    out('import inspect\n\ndef f(a, /, b, *args, c, **kw):\n    pass\n\nprint([p.kind.name for p in inspect.signature(f).parameters.values()])',
        ["['POSITIONAL_ONLY', 'POSITIONAL_OR_KEYWORD', 'VAR_POSITIONAL', 'KEYWORD_ONLY', 'VAR_KEYWORD']",
         "['POSITIONAL', 'POSITIONAL', 'VAR', 'KEYWORD', 'VAR']",
         "['POSITIONAL_OR_KEYWORD', 'POSITIONAL_OR_KEYWORD', 'VAR_POSITIONAL', 'KEYWORD_ONLY', 'VAR_KEYWORD']",
         "TypeError"], 0,
        "There are exactly five kinds of parameter.",
        "inspect.signature exposes the kinds that frameworks (FastAPI, pytest fixtures, click) read to decide how to fill each parameter.",
        diagram="""
 def f(a, /, b, *args, c, **kw)
       |     |   |      |   |
       |     |   |      |   VAR_KEYWORD
       |     |   |      KEYWORD_ONLY
       |     |   VAR_POSITIONAL
       |     POSITIONAL_OR_KEYWORD
       POSITIONAL_ONLY
""",
        topic="param-kinds", level=4),
    out('def f(a, b=2, *, c=3):\n    pass\n\nprint(f.__defaults__, f.__kwdefaults__)',
        ["(2,) {'c': 3}", "(2, 3) None", "{'b': 2, 'c': 3} None", "(2,) None"], 0,
        "Which parameters come before the bare `*`, and which after it?",
        "__defaults__ is a tuple for the last positional parameters; __kwdefaults__ is a dict for keyword-only ones. Both are created once at def time, so the mutable-default trap applies to both.",
        diagram="""
 def f(a, b=2, *, c=3)
          \\_/      \\_/
   __defaults__   __kwdefaults__
      (2,)          {'c': 3}
""",
        topic="param-kinds", level=4),

    # ---- round 3: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("You defined `def train():`. Which line actually runs it?",
        ["train()", "train", "call train", "def train()"], 0,
        "Running a function needs something after its name.",
        "The brackets are what call a function. A bare `train` just refers to the function object (useful when you hand it to other code), "
        "`call train` isn't Python, and `def train()` starts a new definition. Same as JavaScript: `train` vs `train()`.",
        topic="def-return", level=1),
    mcq("What does a `return` statement do?",
        ["Ends the function and gives the caller a value",
         "Ends the function and prints a value on the screen",
         "Ends the function and saves a value in a global variable",
         "Pauses the function until the caller asks for more"], 0,
        "Think about `result = f(3)`: where does the value come from?",
        "return stops the function right there and the call expression becomes that value, so `result = f(3)` stores it. Printing only shows text to a human; "
        "the caller gets nothing it can compute with. Lines after a return that has run are never reached.",
        topic="def-return", level=1,
        diagram="""
 caller:  result = f(3)
                    |  goes in
 f(x):    ...  return x * 2
                    |  comes back
 caller:  result = 6
"""),
    tf("You must run a function's `def` before you call it; calling it on a line above its def raises NameError.", True,
       "Python runs a file from top to bottom.",
       "def is a statement that creates the function when it runs. Until then the name doesn't exist, so an earlier call raises NameError. "
       "Calls inside other functions are fine as long as the def has run by the time they're called, which is why helper functions can live further down a module.",
       topic="def-return", level=1,
       code='try:\n    train()\nexcept NameError as e:\n    print("NameError:", e)\n\ndef train():\n    return "done"\n\nprint(train())'),
    tf("In `def greet(name):` the word `name` is a parameter; in `greet(\"Ana\")` the value \"Ana\" is an argument.", True,
       "One is the placeholder, the other is what fills it.",
       "Parameters are the names in the def line; arguments are the actual values passed in a call. Error messages use both words "
       "(\"missing 1 required positional argument\"), so knowing which is which makes them easier to read.",
       topic="arguments", level=1),
    fill("`area(width=5, height=2)` passes ____ arguments: they are matched by name, so their order doesn't matter.", "keyword",
         "Look at the `name=value` form of each one.",
         "name=value arguments are keyword arguments. Python matches them to parameters by name, so area(height=2, width=5) gives the same result. "
         "They make calls with many options readable, e.g. fit(X, y, epochs=10, lr=0.01).",
         topic="arguments", level=1),
    mcq("Why would you write `def log(*messages):` instead of `def log(message):`?",
        ["So callers can pass any number of positional values",
         "So callers have to pass at least two positional values",
         "So callers can pass the message only by keyword",
         "So callers can pass a message of any data type"], 0,
        "What does the star collect?",
        "*messages gathers however many positional arguments arrive into one tuple, including zero, so log('a') and log('a', 'b', 'c') both work. That is also why print('a', 'b', 3) is allowed. In JavaScript the same idea is a rest parameter: function log(...messages).",
        topic="args-kwargs", level=1,
        analogy="Like a bag at a checkout: one item or ten, they all go into the same bag."),
    mcq("A variable is created inside a function (a 'local' variable). Where can you use it?",
        ["Only inside that function, while it is running",
         "Anywhere in the file, once the function has been defined",
         "Anywhere in the file, once the function has been called",
         "In every function defined below it"], 0,
        "Each call gets its own private workspace.",
        "Local variables live in the call's own scope and disappear when the function returns. Code outside gets a NameError. "
        "To get a value out, return it. That's the same as a variable declared with let inside a JavaScript function.",
        topic="scope", level=1),
    tf("`lambda x: x * 2` creates a small function with no name that returns `x * 2`.", True,
       "Look at what sits on each side of the colon.",
       "A lambda takes parameters before the colon and has a single expression after it, which it returns automatically. "
       "It's mostly used inline, e.g. sorted(runs, key=lambda r: r['loss']). It's Python's version of a JS arrow function `x => x * 2`.",
       topic="first-class", level=1),
    mcq("Which `def` does the same thing as `square = lambda n: n * n`?",
        ["def square(n): return n * n",
         "def square(n): print(n * n)",
         "def square(): return n * n",
         "square = n * n"], 0,
        "A lambda returns its expression; it doesn't print it.",
        "The lambda takes one parameter n and returns n * n. The print version returns None, the no-parameter version would look for a global n, "
        "and `square = n * n` just computes a number once (or fails if n isn't defined).",
        topic="first-class", level=1),
    fill("To hint that the parameter `name` should be text, write `def greet(name: ____):`", "str",
         "Use the name of Python's built-in type for text.",
         "`name: str` is a type hint (also called an annotation). Editors and checkers use it for autocomplete and warnings; Python itself doesn't check it when the code runs.",
         topic="hints-docs", level=1),
    tf("A recursive function with no base case keeps calling itself until Python stops it with an error.", True,
       "What tells a recursive function to stop?",
       "The base case is the input the function answers directly, without calling itself. Without one, every call makes another call, the call stack fills up, "
       "and Python raises RecursionError (after about 1000 nested calls by default). It's the recursion version of an infinite loop.",
       topic="recursion", level=1),
    mcq("In ML libraries you often hand a function to a trainer, e.g. `trainer.add_callback(save_checkpoint)`. What is a callback?",
        ["A function you hand to other code, which calls it later",
         "A function that calls itself until it reaches the end",
         "A function that undoes the work of the previous call",
         "A function that runs again when the first call fails"], 0,
        "Who calls it, and when?",
        "You pass the function object, and the trainer calls it at the moment it chooses (end of an epoch, after each batch). "
        "It's the same idea as button.addEventListener('click', handler) in JavaScript: you supply the code, the framework decides when it runs.",
        topic="callbacks", level=1,
        analogy="Leaving your phone number with a shop: they call you back when the order arrives, you don't keep asking."),

    # ---------------------------------------------------------------- level 2
    mcq("Why doesn't `bump(n)` change `n`?",
        ["x = x + 1 gives the name x a new int; n still refers to 5",
         "x = x + 1 changes a copy of n that was made for the call",
         "x = x + 1 changes n, but return x then sets it back to 5",
         "x = x + 1 changes n only if x is declared global first"], 0,
        "Can you change the number 5 itself?",
        "x and n start as two names for the same int object. Ints can't be changed in place, so x + 1 makes a new int and only the local x moves to it. "
        "The 'by value vs by reference' story is a guess: Python always passes object references, and the difference is whether you mutate or rebind. To update n, return the new value: n = bump(n).",
        topic="passing", level=2,
        code='def bump(x):\n    x = x + 1\n    return x\n\nn = 5\nprint(bump(n), n)',
        diagram="""
 n ---> 5 <--- x        (on entry: same object)
 x = x + 1
 n ---> 5      x ---> 6 (x rebound, n untouched)
"""),
    mcq("Given `def fit(X, y, epochs=10, lr=0.01):`, which call is valid?",
        ["fit(X, y, lr=0.1)",
         "fit(X, lr=0.1, y)",
         "fit(epochs=5, X, y)",
         "fit(X, y, 5, epochs=20)"], 0,
        "Positional first, keywords after, and each parameter gets one value.",
        "Skipping epochs and naming lr is fine: epochs keeps its default. A positional argument after a keyword one, as in fit(X, lr=0.1, y), is a SyntaxError. fit(X, y, 5, epochs=20) gives epochs two values (5 by position and 20 by name), a TypeError.",
        topic="arguments", level=2,
        diagram="""
 def fit(X,  y,  epochs=10,  lr=0.01)
 fit(    X,  y,              lr=0.1 )   epochs -> 10
 fit(    X,  y,  5,   epochs=20     )   epochs twice -> TypeError
"""),
    tf("Inside `def f(**kwargs):`, `kwargs` is a normal dict, so `kwargs.get(\"lr\", 0.01)` works.", True,
       "What type does ** pack keyword arguments into?",
       "**kwargs collects the extra keyword arguments into a fresh dict, so every dict method works: get with a default, items(), pop. "
       "That's how many config-driven functions read optional settings without listing every one in the signature.",
       topic="args-kwargs", level=2),
    fill("What does this print? Type the exact output.", "3 1",
         "Count the arguments each of the two calls really passes.",
         "`count(*rows)` unpacks the list into three separate arguments, while `count(rows)` passes one argument that happens to be a list. "
         "In a def, *args packs arguments into a tuple; in a call, * does the reverse, like JavaScript's spread: f(...rows).",
         code='def count(*args):\n    return len(args)\n\nrows = ["a", "b", "c"]\nprint(count(*rows), count(rows))',
         topic="args-kwargs", level=2,
         diagram="""
 count(*rows) == count('a', 'b', 'c') -> args = ('a', 'b', 'c')
 count(rows)  == count(['a','b','c']) -> args = (['a','b','c'],)
"""),
    mcq("What happens when `return` runs inside a `for` loop in a function?",
        ["The function ends at once, and the loop doesn't finish",
         "The loop goes on to its next item, as with continue",
         "The loop ends, and the code after it still runs",
         "The loop finishes, and then the value is returned"], 0,
        "What would break do differently here?",
        "return exits the function at once, which is how 'find the first match' helpers stop early. break would only leave the loop. "
        "A common bug is an early `return` indented inside the loop when it was meant to come after it, so the function only ever looks at the first item.",
        topic="def-return", level=2,
        code='def first_bad(losses):\n    for i, x in enumerate(losses):\n        if x > 10:\n            return i\n    return None\n\nprint(first_bad([0.5, 42.0, 99.0]), first_bad([0.1]))'),
    mcq("Which default value avoids the shared-state bug?",
        ["def add(item, items=None)",
         "def add(item, items=[])",
         "def add(item, items={})",
         "def add(item, items=set())"], 0,
        "Which of these defaults can't be changed in place?",
        "A default is built once, when def runs, and reused by every call. A list, dict or set default is mutable, so items added in one call show up in the next. "
        "None can't be mutated: write `if items is None: items = []` inside the body to get a fresh list each call.",
        topic="mutable-default", level=2,
        analogy="A mutable default is like a static field in Java: one object shared by every call."),
    mcq("What is a closure?",
        ["An inner function that remembers its outer function's variables",
         "An inner function that closes its open files when it returns",
         "A function that can't be called again after it has returned",
         "A function that has no name, such as one made with lambda"], 0,
        "What does make_multiplier(3) hand back, and what will that need later?",
        "When an inner function uses a variable of its enclosing function, Python keeps that variable alive with the inner function, even after the enclosing function has returned. That lets a factory like make_scaler(k) return small configured functions. JavaScript closures work the same way. A lambda can be a closure, but the terms aren't the same thing.",
        topic="closures", level=2,
        diagram="""
 make_multiplier(3)
   k = 3  ----------------+
   def mul(x): x * k      |  mul keeps a link to k
   return mul             |
 triple = mul  -----------+   (k lives on)
"""),
    mcq("In `sorted(runs, key=lambda r: r[\"loss\"])`, what does the key function receive?",
        ["One element, and it returns the value to sort by",
         "Two elements, and it returns the smaller of them",
         "The index of an element, and it returns a new index",
         "The whole list, and it returns the list in order"], 0,
        "Python's key is not a JavaScript-style comparator.",
        "key maps each element to a sort value (here its loss), and sorted compares those values. JS's arr.sort((a, b) => a - b) takes two items; Python dropped that cmp style in Python 3 "
        "(functools.cmp_to_key converts one if you have it). key is also computed once per element, which is faster.",
        topic="first-class", level=2),
    mcq("In one sentence, what is a decorator such as `@timed` above a training function?",
        ["A function that takes a function and returns a replacement",
         "A comment that tools read and that Python itself ignores",
         "A base class that the decorated function inherits from",
         "A setting that makes the function run in the background"], 0,
        "What does `@timed` turn `def train` into?",
        "`@timed` above `def train` means train = timed(train): the name now points at whatever timed returned, typically a wrapper that starts a timer, calls the original and logs the time. "
        "It's how logging, timing, caching (@lru_cache) and no-grad (@torch.no_grad()) get bolted onto functions without editing them.",
        topic="decorators", level=2,
        analogy="Like Express middleware or a Spring AOP aspect: extra behaviour wrapped around a handler without touching its code."),
    fill("`square = functools.____(pow, exp=2)` makes a new function where `square(5)` gives 25.", "partial",
         "It pre-fills some arguments of an existing function.",
         "partial(func, *args, **kwargs) returns a callable with those arguments fixed, so square(5) runs pow(5, exp=2). "
         "It's a tidy way to configure a function before passing it as a callback, and unlike a lambda, a partial of a module-level function can be pickled.",
         topic="functools", level=2),
    tf("Since Python 3.9 you can write hints like `list[int]` and `dict[str, float]` without importing anything from `typing`.", True,
       "How does newer code write the hint for a list of integers?",
       "From 3.9 the built-in list, dict, tuple and set accept [] in hints, so typing.List and typing.Dict are only needed for older Pythons. "
       "From 3.10, `int | None` replaces Optional[int]. You'll still see the old spellings in a lot of ML code written for 3.8.",
       topic="hints-docs", level=2),
    mcq("A training loop takes an optional `on_epoch_end=None` callback. Which line calls it safely?",
        ["if on_epoch_end is not None: on_epoch_end(epoch, logs)",
         "on_epoch_end(epoch, logs)",
         "if on_epoch_end(): on_epoch_end(epoch, logs)",
         "on_epoch_end = on_epoch_end(epoch, logs) or None"], 0,
        "What happens if you call None?",
        "Calling None raises TypeError: 'NoneType' object is not callable, so check first. `if on_epoch_end():` already calls the callback (with the wrong arguments) just to test it. Many frameworks avoid the check by defaulting to a list of callbacks and looping over it: `for cb in callbacks: cb(epoch, logs)` works even when the list is empty.",
        topic="callbacks", level=2),

    # ---------------------------------------------------------------- level 3
    mcq("`def get(d, key, default=None)` must tell 'caller passed None on purpose' apart from 'caller passed nothing'. What's the standard fix?",
        ["Use a private object() as the default and test it with `is`",
         "Use None as the default and test it with `is None`",
         "Use False as the default and test it with `if not default`",
         "Use an empty list as the default and test it with len()"], 0,
        "Which of these values could a caller also pass as real data?",
        "None is the usual sentinel, but when None is a valid value you need another one. A fresh object() is unique and only compared with `is`, so nobody can collide with it. "
        "dict.pop and getattr-style APIs work this way. `not default` also treats 0 and '' as missing; [] reintroduces the mutable default trap.",
        topic="mutable-default", level=3,
        diagram="_MISSING = object()\n\ndef get(d, key, default=_MISSING):\n    if key in d:\n        return d[key]\n    if default is _MISSING:\n        raise KeyError(key)\n    return default\n\nget({}, \"lr\", None)   # None, no KeyError"),
    fill("Inside a nested counter function, `count += 1` raises UnboundLocalError until you declare `____ count`, so it rebinds the outer function's variable.", "nonlocal",
         "global would point at the module, not the enclosing function.",
         "Assigning makes a name local to the inner function. nonlocal tells Python the name belongs to the nearest enclosing function, so += updates the variable the closure shares. "
         "Mutating instead of rebinding (count[0] += 1, or an attribute on an object) also works without it, which is why older code is full of one-element lists.",
         topic="closures", level=3),
    mcq("What happens when `train(\"bert\", epochs=3)` runs?",
        ["TypeError, because wrapper() accepts no arguments",
         "TypeError, because train() receives model twice",
         "It returns 'bert x3', because wrapper passes them on",
         "It returns 'bert x1', because wrapper drops epochs"], 0,
        "After decoration, which function does `train` actually name?",
        "train now refers to wrapper, so the call's arguments go to wrapper, which takes none. The decorator only 'worked' while it was used on zero-argument functions. "
        "A general-purpose wrapper should be `def wrapper(*args, **kwargs): return func(*args, **kwargs)` (plus @functools.wraps).",
        topic="decorators", level=3,
        code="def log_calls(func):\n    def wrapper():\n        print(\"calling\", func.__name__)\n        return func()\n    return wrapper\n\n@log_calls\ndef train(model, epochs=1):\n    return f\"{model} x{epochs}\""),
    tf("`@functools.cache` (Python 3.9+) behaves like `@functools.lru_cache(maxsize=None)`: an unbounded cache that never evicts.", True,
       "What does maxsize=None turn off?",
       "cache is the simple unbounded form. It's ideal for pure functions over a small set of inputs (memoised recursion, loading a tokenizer by name), "
       "but on a function called with ever-new arguments it grows without limit. Then use lru_cache(maxsize=N) so old entries are dropped.",
       topic="functools", level=3),
    tf("`any(map(is_corrupt, files))` stops calling `is_corrupt` at the first True, because `map` produces values lazily.", True,
       "In Python 3, does map compute everything up front?",
       "map returns an iterator, so any() pulls one result at a time and stops when it finds a True; the remaining files are never checked. "
       "`any([is_corrupt(f) for f in files])` would check every file first. Laziness matters when each call is expensive (a disk read, a model call).",
       topic="first-class", level=3),
    tf("`cfg = copy.copy(cfg)` at the top of a function means `cfg[\"layers\"].append(64)` can't affect the caller's config.", False,
       "How many levels deep does `copy.copy` go?",
       "A shallow copy makes a new dict whose values are the same objects, so the 'layers' list is still shared and the append shows up in the caller's config. "
       "Replacing a key (cfg['lr'] = 0.1) would be safe; changing a nested value isn't. Use copy.deepcopy for nested configs, or build new values instead of mutating.",
       topic="passing", level=3,
       diagram="""
 caller cfg  --> {'lr':..., 'layers': --+
 copy.copy   --> {'lr':..., 'layers': --+--> [32, 64]
                 two dicts, ONE shared list
"""),
    mcq("Why do frameworks usually write early stopping as a class with `__call__` (as here) rather than a plain function?",
        ["It keeps named state between calls and is still callable",
         "It runs faster than a function that does the same checks",
         "It can be passed to a training loop, unlike a function",
         "It runs in its own thread, so the loop doesn't wait"], 0,
        "Between calls, where does 'best so far' live?",
        "A callback that remembers things needs somewhere to keep them. A closure can do it, but a class names the state (stopper.best, stopper.wait), lets you add reset() or a state_dict for checkpointing, "
        "and reads clearly in a stack trace. Because it defines __call__, the loop simply calls stopper(loss) like any function.",
        topic="callbacks", level=3,
        code='class EarlyStopping:\n    def __init__(self, patience=2):\n        self.patience, self.best, self.wait = patience, float("inf"), 0\n    def __call__(self, val_loss):\n        if val_loss < self.best:\n            self.best, self.wait = val_loss, 0\n        else:\n            self.wait += 1\n        return self.wait >= self.patience\n\nstopper = EarlyStopping()\nprint([stopper(l) for l in [0.9, 0.7, 0.8, 0.75]], stopper.best)'),
    mcq("Why does the naive `fib(n) = fib(n - 1) + fib(n - 2)` become unusably slow around n = 35?",
        ["It computes the same smaller values again and again",
         "It adds very large integers, which takes most of the time",
         "It gets close to the recursion limit, which slows each call",
         "It copies the whole call stack each time it calls itself"], 0,
        "How many times is fib(2) computed inside fib(6)?",
        "fib(n) calls fib(n-1) and fib(n-2), and each of those repeats the same work, so the number of calls grows exponentially: about 1.6 times more for each step of n, or roughly 30 million calls for fib(35). The depth is only n, so it's not a recursion-limit problem. Caching results (@lru_cache) or a simple loop makes it linear. This is the textbook route into dynamic programming.",
        topic="recursion", level=3,
        diagram="""
              fib(5)
          /           \\
      fib(4)         fib(3)
      /    \\         /    \\
  fib(3)  fib(2)  fib(2)  fib(1)
  /    \\
 fib(2) fib(1)    fib(3), fib(2) repeated
"""),
    mcq("Why does the second call raise TypeError?",
        ["fit gets verbose twice: from wrapper and from kwargs",
         "fit loses its verbose parameter when it is decorated",
         "kwargs can hold strings and numbers but no booleans",
         "wrapper can forward *args but not **kwargs as well"], 0,
        "Write out the full call that wrapper makes to fit.",
        "func(*args, verbose=False, **kwargs) is fine until the caller also passes verbose; then the same keyword appears twice and Python refuses: 'got multiple values for keyword argument'. "
        "Decide the precedence explicitly: setdefault lets the caller win, kwargs['verbose'] = False forces the wrapper's value.",
        topic="args-kwargs", level=3,
        analogy="Like a proxy that always adds a header the client may also have sent: the server rejects the duplicate instead of guessing which one wins.",
        code='def quiet(func):\n    def wrapper(*args, **kwargs):\n        return func(*args, verbose=False, **kwargs)\n    return wrapper\n\n@quiet\ndef fit(X, verbose=True):\n    return verbose\n\nprint(fit("X"))\ntry:\n    fit("X", verbose=True)\nexcept TypeError as e:\n    print("TypeError:", e)'),

    # ---------------------------------------------------------------- level 4
    mcq("A library maintainer marks a parameter positional-only: `def tokenize(text, /, *, lower=True)`. What does the `/` buy them?",
        ["They can rename text later without breaking any caller",
         "They can make text required, which it isn't without the /",
         "They can stop callers from passing a variable as text",
         "They can make each call measurably faster to parse"], 0,
        "Which way of calling tokenize does the / forbid?",
        "A parameter that can be passed by keyword makes its name part of the public API; renaming it breaks every text=... call. Positional-only parameters keep the name private, "
        "which is why many built-ins (len(obj, /), dict.get) use it. It also avoids clashes in functions that accept **kwargs, where a user key could otherwise collide with the parameter name.",
        topic="param-kinds", level=4,
        analogy="Like a private field versus a public JSON field in a REST API: you can rename the private one freely, the public one is a contract."),
    mcq("You want the timing log to record only real computations (cache misses), not cache hits. Which stacking does that?",
        ["@lru_cache on top, with @timer under it",
         "@timer on top, with @lru_cache under it",
         "Either order, since both see every call",
         "Neither, since @lru_cache must stand alone"], 0,
        "Stacked decorators are applied bottom-up, so the top one is the outermost layer.",
        "With @lru_cache on top, embed = lru_cache(timer(embed)): a hit returns from the cache layer and never calls the timer wrapper, so embedding 'gpu', 'gpu', 'tpu' logs 2 entries, not 3. With @timer on top, every call (hits too) passes through the timer first, which makes cached calls look suspiciously fast in your metrics. Layer order is behaviour, the same as middleware order in a web server.",
        topic="decorators", level=4,
        code="from functools import lru_cache\nlog = []\n\ndef timer(func):\n    def wrapper(*args):\n        log.append(args)\n        return func(*args)\n    return wrapper\n\ndef embed(word):   # add @lru_cache and @timer here\n    return len(word)",
        diagram="""
 call --> [ lru_cache ] --hit--> return cached
               | miss
               v
          [  timer   ] --> log, then
               v
          [ embed()  ]
"""),
    fill("With `@functools.wraps(func)` on a wrapper, the original undecorated function stays reachable as `wrapper.____`.", "__wrapped__",
         "A dunder attribute that wraps sets for you.",
         "wraps copies __name__, __doc__ and friends and sets __wrapped__ to the inner function. inspect.signature follows it to show the real parameters, "
         "and tests can call train.__wrapped__(...) to bypass a cache or retry decorator. Without wraps, tools only ever see `wrapper(*args, **kwargs)`.",
         topic="functools", level=4),
    fill("`sys.____()` returns the current maximum recursion depth (1000 by default in CPython).", "getrecursionlimit",
         "One long lowercase word: a verb, then what it reads.",
         "The limit catches runaway recursion as a RecursionError. Raising it with setrecursionlimit does not make the native stack any bigger, so recursion that passes through C code can then crash the interpreter. Deep tree or graph walks are usually rewritten with an explicit stack instead.",
         topic="recursion", level=4),
    tf("Two inner functions created by the same call of an outer function share one cell for a variable they both use, so a `nonlocal` update in one is seen by the other.", True,
       "What does each inner function hold on to: a value, or the variable?",
       "Both functions hold a reference to the same cell object (the snippet checks with `is`), so inc's += is visible through get. Each NEW call of make() creates fresh cells, "
       "which is why two counters from two calls don't interfere. This is also why closures can replace a small class: shared private state with a couple of methods.",
       topic="closures", level=4,
       code='def make():\n    n = 0\n    def inc():\n        nonlocal n\n        n += 1\n    def get():\n        return n\n    return inc, get\n\ninc, get = make()\ninc()\ninc()\nprint(get(), inc.__closure__[0] is get.__closure__[0])'),
    mcq("A notebook calls `layer.register_forward_hook(save_activation)` at the start of every epoch. By epoch 10 each forward pass is slower and logs 10 copies of every activation. Why?",
        ["Each call adds one more hook; remove it through its handle",
         "Each epoch re-runs the older hooks; clear them with eval()",
         "Each hook calls itself again; give save_activation a base case",
         "Each hook stays until the model is moved; call model.cpu()"], 0,
        "What does the tenth registration do to the first nine?",
        "A hook registry is a collection of callbacks, so every registration adds one more. Register once before the loop, or keep the RemovableHandle that the call returns and use handle.remove(). The same bug shows up with event listeners in the browser (addEventListener in a re-render) and with logging handlers added on every import: always pair register with remove.",
        topic="callbacks", level=4,
        analogy="Like calling addEventListener in a React effect with no cleanup: every re-render stacks another listener."),
    tf("`def fib(n, _memo={}):` is a known (if debated) idiom: because the default dict is created once and reused, it works as a cache that persists across calls.", True,
       "The default dict is made once. What happens to anything stored in it?",
       "The once-only evaluation that causes the mutable default trap is exactly what a memo needs. The leading underscore signals 'don't pass this'. "
       "Its downsides: the cache never shrinks, it's shared by every caller and thread, and a caller can pass their own dict by accident. functools.cache gives the same effect with clearer intent and cache_clear().",
       topic="mutable-default", level=4),

    # ---------------- Round 3 type mix (conceptual mcq / tf / fill) ----------------
    fill("A function's docstring is stored on the function object as `func.____`, which is what `help(func)` reads.",
         "__doc__",
         "Double underscores on both sides, like __name__.",
         "The first string literal in the body becomes `func.__doc__`. help(), IDE tooltips and documentation generators all read this attribute, "
         "which is why a docstring is more useful than a # comment: a comment is thrown away when the code is compiled.",
         topic="hints-docs", level=1),
    tf("You can put functions in a list and loop over it, calling each one, e.g. `for step in [clean, tokenize, pad]: data = step(data)`.", True,
       "What kinds of things can a list hold?",
       "A function is an ordinary object, so it can sit in a list, a dict or a variable. Looping over a list of steps is how simple data pipelines "
       "(and sklearn's Pipeline idea) are built: change the list, change the pipeline, without touching the loop.",
       analogy="Like an array of middleware functions in Express that a request passes through one by one.",
       topic="first-class", level=1),
    mcq("Why would you give a parameter a default value, as in `def train(data, epochs=10):`?",
        ["So callers can leave it out and get a sensible value",
         "So callers can't pass a different value for epochs",
         "So Python checks that epochs is always an int",
         "So the function runs faster when epochs is passed"], 0,
        "What happens when you call train(data) with only one argument?",
        "A default makes an argument optional: train(data) uses 10, train(data, epochs=50) overrides it. "
        "It does not lock the value or check its type. Good defaults keep the common call short while leaving every knob available.",
        topic="arguments", level=1),
    tf("Inside `def shout(s):`, the line `s = s.upper()` also changes the string the caller passed in.", False,
       "Can a string ever be changed in place?",
       "Strings are immutable, so s.upper() builds a NEW string, and `s = ...` only points the local name s at it. The caller's variable "
       "still refers to the original. To get the new value out, the function must `return s` and the caller must use it.",
       diagram="""
 caller: word --> "hi"
 shout:  s ------^        (s starts on the same object)
 after s = s.upper():
 caller: word --> "hi"
 shout:  s -----> "HI"    (only the local name moved)
""",
       topic="passing", level=1),
    mcq("What is the main reason to move a block of code into its own function?",
        ["To give it a name and reuse it instead of copying lines",
         "To make it run in parallel with the rest of the code",
         "To let it use variables, which only functions can have",
         "To stop Python from reading it when the file is loaded"], 0,
        "Think about what happens when you find a bug in copied code.",
        "A function names a job (`clean_text`) and lets you reuse it. Fix a bug once and every caller gets the fix; copy-pasted blocks drift apart. "
        "Small named functions are also easy to test on their own, the same reason you split a large controller into services.",
        topic="def-return", level=1),
    tf("The names `args` and `kwargs` are required: `def f(*items, **options):` would be a SyntaxError.", False,
       "Which part is the real syntax: the stars or the words?",
       "Only the `*` and `**` matter. args and kwargs are just a convention every Python developer recognises, so stick to them unless a "
       "clearer name helps, e.g. `def concat(*tensors)` or `def build(**layer_options)`.",
       topic="args-kwargs", level=1),
    mcq("In `def fit(X, y, *, epochs=10, lr=0.01):`, what does the bare `*` do?",
        ["Makes epochs and lr keyword-only",
         "Makes epochs and lr positional-only",
         "Makes X and y keyword-only",
         "Collects extra positional values"], 0,
        "A bare star is like *args with no name to collect into.",
        "Everything after a bare `*` must be passed by name. There is no tuple to catch extra positionals, so `fit(X, y, 5)` raises TypeError. "
        "It forces readable calls: `fit(X, y, 5, 0.1)` hides which number is which; `fit(X, y, epochs=5, lr=0.1)` doesn't.",
        diagram="""
 def fit(X, y, *, epochs=10, lr=0.01)
         \\___/    \\______________/
       positional   keyword-only
       or keyword   (name required)
""",
        topic="param-kinds", level=2),
    tf("`def f(*, a=1, b):` is a SyntaxError, just like `def f(a=1, b):`, because a parameter without a default follows one with a default.", False,
       "Why does the order rule exist for positional parameters at all?",
       "For positional parameters the rule prevents ambiguity: in f(5), which slot gets 5? Keyword-only parameters are always matched by name, "
       "so there's no ambiguity and any mix of defaults is allowed. `f(b=2)` returns a=1, b=2. Libraries use this to keep related options together.",
       topic="param-kinds", level=2),
    tf("With `def add_tag(tag, tags=None):` followed by `if tags is None: tags = []`, each call that omits `tags` gets a brand-new list.", True,
       "When does the line `tags = []` run: at def time or at call time?",
       "The default None is evaluated once, but None is immutable so sharing it is harmless. The `tags = []` line is in the body, so it runs on every call "
       "that needs it and builds a fresh list. That is the standard fix for the mutable default trap.",
       topic="mutable-default", level=2),
    mcq("`def area(r: float) -> float:` has type hints. Which tool actually checks that callers pass floats?",
        ["A static checker such as mypy, before a run",
         "The Python interpreter, each time area is called",
         "The Python interpreter, when the file is imported",
         "The Python compiler, when it creates the bytecode"], 0,
        "Does Python itself stop `area(\"5\")` from running?",
        "CPython stores hints but never enforces them. Static checkers read them and flag `area(\"5\")` in the editor or in CI. "
        "That's the TypeScript model: types are checked by a tool before running, then thrown away at runtime.",
        analogy="Like TypeScript: tsc checks the types, but the emitted JavaScript runs without them.",
        topic="hints-docs", level=2),
    mcq("`double = make_multiplier(2)` and `triple = make_multiplier(3)` both return the same inner function `def mul(x): return x * k`. Why does `double(5)` still give 10 after triple is made?",
        ["Each call of make_multiplier creates its own k",
         "Each call of make_multiplier rewrites the code of mul",
         "Each call of double sets k back to 2 before it runs",
         "Each call of mul reads k from the global scope"], 0,
        "How many times did the body of make_multiplier run?",
        "Every call runs the outer body again and creates a fresh k, and the inner function returned from that call keeps a link to that k. "
        "Two calls, two separate k's. That's why closure factories are a cheap way to make configured functions.",
        diagram="""
 make_multiplier(2) -> scope A: k=2 <-- double
 make_multiplier(3) -> scope B: k=3 <-- triple
""",
        topic="closures", level=2),
    mcq("Why does a general-purpose decorator's wrapper usually take `(*args, **kwargs)` and call `func(*args, **kwargs)`?",
        ["So it works on functions with any parameters",
         "So the function's arguments all become optional",
         "So Python accepts it: the two names are required",
         "So it can call the function more than once"], 0,
        "Think of decorating both `train(model)` and `evaluate(model, data, k=5)`.",
        "The wrapper doesn't know what the wrapped function needs, so it accepts anything and forwards it. A wrapper written as `def wrapper(x):` "
        "would break as soon as you decorate a function with two parameters or keyword arguments.",
        analogy="Like a reverse proxy that forwards whatever request it gets to the real server without parsing the body.",
        topic="decorators", level=2),
    mcq("Which problem is recursion the most natural fit for?",
        ["Walking nested data, such as a tree of folders",
         "Adding up a flat list of a million numbers",
         "Reading a long text file one line at a time",
         "Repeating the same step exactly ten times"], 0,
        "Look for data that contains smaller copies of itself.",
        "A folder contains folders; a JSON object contains objects. The function for the whole is the same as the function for each part, so a "
        "recursive call per child is short and clear. For flat sequences a loop is simpler and avoids the recursion depth limit.",
        diagram="""
 walk(root)
  |-- walk(a)
  |     |-- walk(a1)   <- leaf: base case
  |-- walk(b)          <- leaf: base case
""",
        topic="recursion", level=2),
    mcq("A function body contains `yield` instead of `return`. What does calling it, e.g. `g = read_batches(path)`, give you?",
        ["A generator object; none of the body has run yet",
         "A generator object; the body has run to the first yield",
         "A list of all the values that the body yields",
         "The first value that the body yields, on its own"], 0,
        "When is the file opened: at this line, or at the first next(g)?",
        "Any `yield` turns the function into a generator function. Calling it only creates a paused generator; each next() (or loop step) runs the body "
        "up to the next yield. That's why generators can stream batches from a dataset far larger than memory, while `return list(...)` must build everything first.",
        topic="def-return", level=2),
    fill("`list(____(lambda x: x > 0, losses))` keeps only the positive values from `losses`.",
         "filter",
         "A built-in that keeps the items where the function returns True.",
         "filter(func, items) yields each item for which func(item) is truthy. Like map, it's lazy, hence the list(...). "
         "Most Python code writes the same thing as `[x for x in losses if x > 0]`, which many find easier to read.",
         topic="first-class", level=2),
    mcq("`make_opt = functools.partial(torch.optim.SGD, lr=0.01, momentum=0.9)`. What is `make_opt`?",
        ["A callable that builds an SGD optimizer later",
         "An SGD optimizer that has already been created",
         "A subclass of SGD with different default values",
         "A dictionary that holds the settings for SGD"], 0,
        "Has SGD been called by the time this line finishes?",
        "partial freezes some arguments and returns a new callable that waits for the rest: make_opt(model.parameters()) then builds the optimizer with those settings. It's handy for configs: the hyperparameters are fixed in one place and the trainer calls make_opt(params) without knowing them.",
        topic="functools", level=2),
    mcq("A `train(model, data, loss_fn)` function receives the loss as an argument (e.g. `loss_fn=mse` or `loss_fn=cross_entropy`). What's the main benefit?",
        ["You can switch the loss without editing train",
         "You can compute the loss faster than inside train",
         "You can compute the loss just once per training run",
         "You can train the model without computing gradients"], 0,
        "Which file do you edit to try a new loss?",
        "train depends only on 'something I can call with (pred, target)', not on a specific loss. That's dependency injection: the caller chooses the behaviour. "
        "The tempting idea that it's faster is wrong; it's about flexibility and testing (pass a fake loss in a unit test).",
        analogy="Like injecting a payment gateway into a checkout service instead of hard-coding Stripe inside it.",
        topic="callbacks", level=2),
    mcq("Which version of `normalize` is a pure function?",
        ["`def normalize(xs): return [x / sum(xs) for x in xs]`",
         "`def normalize(xs): total = sum(xs); xs[:] = [x / total for x in xs]`",
         "`def normalize(xs): global last; last = xs; return [x / sum(xs) for x in xs]`",
         "`def normalize(xs): print(xs); xs.sort(); return xs`"], 0,
        "A pure function's only effect is its return value.",
        "A pure function gives the same output for the same input and changes nothing outside itself. The others mutate the caller's list, write a global, "
        "or sort the input in place. Pure functions are easy to test, cache and run in parallel because nothing hidden changes.",
        topic="passing", level=2),
    mcq("Many library APIs put options after a bare `*`, e.g. `def split(*arrays, test_size=None, shuffle=True, seed=None)`. Why do maintainers like keyword-only options?",
        ["They can add or reorder options without breaking calls",
         "They can make keyword calls faster than positional ones",
         "They can have Python check the option types at runtime",
         "They can keep the options hidden from normal callers"], 0,
        "What does a positional call depend on that a keyword call doesn't?",
        "If callers could write split(X, y, 0.2, False), inserting a parameter would silently shift every value into the wrong slot. With keyword-only options "
        "the call `split(X, y, test_size=0.2, shuffle=False)` keeps meaning the same thing. It's the same reason REST APIs take JSON objects, not positional arrays.",
        analogy="Like a JSON request body with named fields instead of a CSV row where meaning depends on column order.",
        topic="param-kinds", level=3),
    fill("In `def clip(x, lo, hi, /, *, inplace=False):`, the symbol that makes x, lo and hi positional-only is ____.",
         "/",
         "It's the other half of the pair with `*`.",
         "Parameters before `/` can only be passed by position, so `clip(x=1, ...)` is a TypeError. Many built-ins work this way (`len(obj=...)` fails). "
         "It frees the library to rename those parameters later, because no caller can depend on their names.",
         topic="param-kinds", level=3),
    mcq("Why does `@dataclass class Config: layers: list = []` raise ValueError, and what's the fix?",
        ["All instances would share the list; use field(default_factory=list)",
         "Fields can't have default values; set layers in __post_init__",
         "The type hint is incomplete; write layers: list[str] = [] instead",
         "The [] literal is not allowed; write layers: list = list() instead"], 0,
        "Think of `def __init__(self, layers=[])`, which the dataclass would generate.",
        "A dataclass writes __init__ for you with your defaults, so a [] default would be shared by every Config. Python raises "
        "'mutable default <class 'list'> for field layers is not allowed: use default_factory'. default_factory=list is called per instance, so each gets a fresh list. "
        "`list()` as the default would still be evaluated once and is equally wrong.",
        topic="mutable-default", level=3),
    mcq("`clean = preprocess(raw)`, where preprocess calls `df.dropna(inplace=True)` and sets `df[\"age\"] = ...` on its parameter. Afterwards `raw` has changed too. Why, and what's the usual fix?",
        ["df is the same object as raw; start with df = df.copy()",
         "df is a copy that is written back to raw; return None instead",
         "inplace=True acts on every DataFrame; avoid that argument",
         "clean overwrites raw on return; use another name for clean"], 0,
        "What does the parameter df point to when the call starts?",
        "Arguments are passed by object reference, so every in-place change on df is a change to raw. That surprises callers and breaks notebooks "
        "that re-run a cell. One `df = df.copy()` at the top makes the function safe; it costs memory, which is the usual trade-off.",
        diagram="""
 raw ---\\
         >--> [ one DataFrame ]  <- dropna(inplace) hits it
 df  ---/
""",
        topic="passing", level=3),
    mcq("What does the hint `loss_fn: Callable[[Tensor, Tensor], Tensor]` say about the loss_fn parameter?",
        ["It should be a function: two tensors in, one tensor out",
         "It should be a tensor that holds three other tensors",
         "It should be a function: a list of two tensors in, one out",
         "It is checked by Python at the call: it must take two tensors"], 0,
        "What do the inner brackets list, and what comes after them?",
        "`Callable[[A, B], R]` describes a function shape: the inner brackets list the argument types A and B, one per argument, and R is the result. It lets mypy flag passing a function with the wrong arity or a plain number. Like every hint, it is not checked at runtime.",
        topic="hints-docs", level=3),
    mcq("Each of these is meant to make the lambdas in `fns = [lambda: i for i in range(3)]` return 0, 1, 2. Which one does NOT fix the late-binding bug?",
        ["`[lambda: int(i) for i in range(3)]`",
         "`[lambda i=i: i for i in range(3)]`",
         "`[functools.partial(lambda n: n, i) for i in range(3)]`",
         "`[make(i) for i in range(3)]` where `def make(n): return lambda: n`"], 0,
        "When is i looked up in each version: when the lambda is made, or when it's called?",
        "int(i) runs only when the lambda is called, by which time i is 2, so all three still return 2. The other three capture the current value at creation: "
        "a default argument is evaluated when the lambda is defined, partial stores the argument, and make(i) gives each lambda its own n.",
        topic="closures", level=3),
    tf("`@retry(times=3)` above `def fetch():` first calls `retry(times=3)`, and whatever that returns is then applied to `fetch`.", True,
       "Work out what Python has to evaluate on the `@` line first.",
       "It's `fetch = retry(times=3)(fetch)`. So retry is a decorator factory: it returns the real decorator, which returns the wrapper. "
       "That's why decorators with arguments have three nested functions: factory(times) -> decorator(func) -> wrapper(*args, **kwargs).",
       diagram="""
 retry(times=3)        -> decorator
 decorator(fetch)      -> wrapper
 fetch = wrapper       (calls fetch up to 3 times)
""",
       topic="decorators", level=3),
    tf("Any recursive function can be rewritten as a loop that keeps its own explicit stack (a list) of pending work.", True,
       "What is the call stack, really?",
       "Recursion uses the interpreter's call stack to remember what's left to do. A list used as a stack can hold the same information, with no depth limit "
       "except memory. That's the standard fix when deep data (a 10,000-level tree) hits RecursionError.",
       topic="recursion", level=3),
    mcq("Which of these can go inside a lambda body?",
        ["A conditional expression: `lambda x: x if x > 0 else 0`",
         "A try/except: `lambda x: try: int(x) except: 0`",
         "An assignment statement: `lambda x: y = x * 2`",
         "A for loop statement: `lambda xs: for x in xs: print(x)`"], 0,
        "Which of these produces a value on its own?",
        "A lambda body must be a single expression, something that produces a value. Expressions (calls, arithmetic, `a if c else b`, comprehensions) are allowed; statements (try, for, plain assignment, return) are not. Once you need a statement, write a def: it also gets a real name in tracebacks.",
        topic="first-class", level=3),
    fill("Inside a decorator, writing `@functools.____(func)` above `def wrapper` copies `__name__` and `__doc__` from func onto the wrapper.",
         "wraps",
         "It lives in `functools` and is used on the inner function.",
         "Without it every decorated function is called 'wrapper' in logs, tracebacks and help(). wraps also sets `wrapper.__wrapped__`, "
         "which tools like inspect.signature follow to show the real parameters.",
         topic="functools", level=3),
    tf("With `lr_fn = functools.partial(step, lr=0.1)`, the call `lr_fn(x, lr=0.5)` still uses lr=0.1, because partial locks its keyword arguments.", False,
       "Are the stored keywords fixed, or can a later call replace them?",
       "Keywords given at call time override the ones stored in the partial, so step runs with lr=0.5. (`lr_fn.keywords` still shows {'lr': 0.1}.) "
       "Positional arguments are different: they're prepended, so you can't override them by position.",
       topic="functools", level=3),
    mcq("`def log(msg, when=datetime.now()):` is used all day in a server. Every log line shows the same timestamp. Why?",
        ["The default ran once, when the def line was executed",
         "The default runs on each call, but Python caches the time",
         "The default runs again only when msg has a new value",
         "The default runs once per minute, to save time"], 0,
        "When exactly does the expression after `=` in a def line run?",
        "Default expressions run once, at definition time, exactly like the mutable default trap but with a value that should have been fresh. "
        "Fix: `when=None` and `when = when or datetime.now()` (or `if when is None`). The same bug hits `run_id=uuid4()` and `seed=random.random()` defaults.",
        topic="arguments", level=3),
    mcq("You give a PyTorch DataLoader (batch_size=32) a custom `collate_fn`. What does the DataLoader pass to it?",
        ["A list of 32 samples, to be combined into one batch",
         "One sample at a time, to be changed and then returned",
         "A stacked tensor of 32 samples, to be changed",
         "The whole dataset, to choose the next 32 samples from"], 0,
        "What would the default collate need to do with variable-length sentences?",
        "collate_fn is a callback with one job: a list of samples in (each exactly as __getitem__ returned it), one batch out. The common reason to write one is padding variable-length token sequences, which the default (torch.stack under the hood) can't do. It must be a top-level function (or a partial of one) if num_workers > 0, since workers may need to pickle it.",
        diagram="""
 dataset[i] x32 -> [s0, s1, ..., s31]
                         |
                    collate_fn(list)
                         v
                  padded batch tensors
""",
        topic="callbacks", level=3),
    fill("For `def fit(X, *, lr=0.1):`, `inspect.signature(fit).parameters[\"lr\"].kind.name` is the string ____.",
         "KEYWORD_ONLY",
         "The five kind names are written in capitals with underscores.",
         "inspect exposes the five parameter kinds, and frameworks use them: FastAPI, Typer and pytest read signatures to decide how to fill each parameter. "
         "lr sits after the bare `*`, so it's KEYWORD_ONLY; X is POSITIONAL_OR_KEYWORD.",
         topic="param-kinds", level=4),
    tf("If you pass a list to a function running in a `multiprocessing.Process` and the worker appends to it, the parent process sees the new item.", False,
       "Do two processes share the same memory?",
       "Each process has its own memory. The argument is pickled and rebuilt in the child (or copied at fork), so the worker mutates its own copy. "
       "'Mutation is visible to the caller' is only true inside one process. Results must come back through a Queue, a Pipe, a Manager or the return value of Pool.map.",
       diagram="""
 parent: data=[1,2] --pickle--> child: data=[1,2]
                                child: data.append(3)
 parent: data=[1,2]   (unchanged; separate memory)
""",
       topic="passing", level=4),
    mcq("Python never enforces type hints, yet FastAPI returns a 422 error when a request sends `\"abc\"` for a parameter annotated `limit: int`. How?",
        ["FastAPI reads the annotations and validates the input itself",
         "FastAPI turns on a mode in which Python enforces the hints",
         "Python tries to convert 'abc' to an int, and that fails",
         "The server runs mypy on each request before the function"], 0,
        "Where are annotations kept after the def runs?",
        "Annotations are just data on the function (`__annotations__`, read via typing.get_type_hints). Libraries are free to act on that data: FastAPI and Pydantic "
        "build validators from it. The interpreter still ignores them, so calling the same function directly with 'abc' won't fail on its own.",
        analogy="Like a DTO with validation decorators in NestJS: the framework, not the language, rejects the bad request.",
        topic="hints-docs", level=4),
    mcq("Inside `def setup():` you create `model` and return `on_step = lambda: log(model.training)`, which goes into a long-lived callbacks list. Later you drop every other reference to the model, but its GPU memory is never freed. Why?",
        ["The lambda's closure still holds a reference to model",
         "The lambda made its own copy of model when it was created",
         "The lambda turned model into a global variable",
         "The lambda runs on the GPU, so its memory stays in use"], 0,
        "What will the lambda need each time it is called later?",
        "A closure keeps the variables it uses alive, and that keeps the objects they point at alive. Capturing a model, a big dataset or a tensor in a callback "
        "is a classic memory leak in notebooks and long training jobs. Capture only what you need (e.g. a name or a weakref), or remove the callback when done.",
        topic="closures", level=4),
    mcq("A `@timed` decorator measures `time.perf_counter()` before and after a GPU training step and reports 0.3 ms, although the step clearly takes about 50 ms. Why?",
        ["The call returns before the GPU finishes; synchronize first",
         "The timer ran at definition time; move it into the wrapper",
         "The clock is too coarse for 50 ms; use time.time() instead",
         "The wrapper timed itself; add functools.wraps(func) to it"], 0,
        "Why would adding print(loss.item()) inside the step change the reported time?",
        "PyTorch queues GPU kernels and returns at once; Python only waits when something needs the result (like loss.item()). A wrapper that times the call measures the launch, not the work. Call torch.cuda.synchronize() before reading each time (or use torch.cuda.Event timers). The decorator itself was fine.",
        diagram="""
 CPU: |launch|-> returns (0.3 ms)
 GPU:    |=========== kernels ===========| (50 ms)
          ^ synchronize() waits for this end
""",
        topic="decorators", level=4),
    tf("`**kwargs` keeps the order in which the caller wrote the keyword arguments, so `f(z=1, a=2)` gives `['z', 'a']` from `list(kwargs)`.", True,
       "What type is `kwargs`, and what does that type promise about order?",
       "PEP 468 (Python 3.6) guarantees kwargs preserves the call order. Code that builds an ordered structure from keywords, such as "
       "`nn.Sequential(OrderedDict(...))`-style helpers or a CLI that prints options in the order given, can rely on it.",
       topic="args-kwargs", level=4),
    mcq("On Python 3.13 this prints `NameError: name 'k' is not defined`. Why does defining the class fail?",
        ["The comprehension has its own scope, which can't see k",
         "The comprehension can use only its own loop variable",
         "The class body has to finish before k can be read",
         "The name k needs self in front of it in a class body"], 0,
        "`vals = [y for y in range(k)]` in the same class works. What's different about where k is used?",
        "A comprehension behaves like a small nested function. Only its first iterable is evaluated in the class body; everything else is looked up through LEGB, "
        "which skips class scopes (the same reason methods need self.k). Fixes: compute it in a method or classmethod, or move the constant to module level.",
        code="try:\n    class C:\n        k = 10\n        vals = [y * k for y in range(3)]\nexcept NameError as e:\n    print(\"NameError:\", e)",
        diagram="""
 class C:   k = 10        <- class scope (skipped by LEGB)
   [ y * k  for y in range(3) ]
     ^ inner scope       ^ evaluated in class scope
   lookup: local -> (no enclosing fn) -> global -> builtin
""",
        topic="scope", level=4),
    mcq("In a training framework, why does an early-stopping callback usually set `trainer.should_stop = True` instead of raising an exception to end the loop?",
        ["So the other callbacks still run before the loop stops",
         "So the loop stops sooner than it would on an exception",
         "So Python doesn't reject an exception from a callback",
         "So training doesn't start again from the first epoch"], 0,
        "Where does control go straight after a raise?",
        "A raised exception unwinds out of the loop at once, skipping every callback after the current one, so the best checkpoint or final metrics may never be saved. "
        "A flag is a message to the loop owner, who stops at a safe point. Same idea as a graceful shutdown signal versus killing a process.",
        analogy="Like a server finishing in-flight requests after SIGTERM instead of being hit with kill -9.",
        topic="callbacks", level=4),
    mcq("A subclass writes `def __init__(self, *args, **kwargs): super().__init__(*args, **kwargs)` to pass everything to its parent. What is the main cost of this style?",
        ["The real parameters are hidden from editors and help()",
         "The arguments are all copied, so more memory is used",
         "The parent's __init__ is skipped if there are no arguments",
         "The parent is not allowed to have keyword-only parameters"], 0,
        "How would a new user find out what to pass?",
        "Forwarding keeps the subclass in sync with the parent when the parent gains parameters, which is why it's common in framework code. The price is discoverability: help() shows (*args, **kwargs), there is no autocomplete or type checking, and a typo like `lerning_rate=` is only caught when the parent rejects it. Listing the important parameters explicitly and forwarding only the rest is a common middle ground.",
        topic="args-kwargs", level=4),
    mcq("A recursive `walk(node)` hits RecursionError at a depth of about 1000. After you add a logging decorator (a wrapper using functools.wraps) to walk, it fails at about 500. Why?",
        ["Each level now uses two frames: the wrapper and walk",
         "Each level now runs walk twice, once for the log",
         "functools.wraps lowers the recursion limit to 500",
         "The log messages fill half of the call stack"], 0,
        "The name walk inside the body now refers to what?",
        "After decoration, the global name walk is the wrapper, so the recursive call goes wrapper -> walk -> wrapper -> walk... The recursion limit counts frames, "
        "not logical levels, so the usable depth halves (measured: 998 vs 498 on Python 3.13). Stacking more decorators shrinks it further.",
        diagram="""
 without: walk -> walk -> walk ...        1 frame/level
 with:    wrapper -> walk -> wrapper ...  2 frames/level
""",
        topic="recursion", level=4),
]
