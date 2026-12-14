from helpers import mcq, tf, out, fill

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

QUESTIONS = [
    # ---------------- Level 1: amateur ----------------
    fill("The keyword that starts a function definition in Python is ____.",
         "def",
         "Short for 'define'.",
         "`def name(params):` defines a function; the indented lines below are its body.",
         analogy="Like `function name(params) { ... }` in JavaScript.", topic="def-return", level=1),
    out('def double(n):\n    return n * 2\n\nresult = double(4) + 1\nprint(result)',
        ["9", "8", "10", "Error"], 0,
        "A call is replaced by the value it returns.",
        "double(4) returns 8, so result = 8 + 1 = 9.",
        topic="def-return", level=1),
    out('def check(n):\n    if n > 0:\n        return "positive"\n    return "not positive"\n\nprint(check(5))',
        ["positive", "not positive", "positive\nnot positive", "None"], 0,
        "return ends the function straight away.",
        "Once `return \"positive\"` runs, the function stops; the second return never runs.",
        topic="def-return", level=1),
    tf("Defining a function with `def` also runs its body.", False,
       "Is anything printed if you only write the def?",
       "def just creates the function. The body runs only when you call it with parentheses: name().",
       code='def hello():\n    print("hi")',
       topic="def-return", level=1),
    out('def area(width, height):\n    return width * height\n\nprint(area(height=2, width=5))',
        ["10", "Error", "7", "25"], 0,
        "Keyword arguments are matched by name, not position.",
        "width=5 and height=2 regardless of order, so 5 * 2 = 10.",
        topic="arguments", level=1),
    out('def greet(name, greeting="Hello"):\n    return f"{greeting}, {name}"\n\nprint(greet("Ana"))\nprint(greet("Bo", "Hey"))',
        ["Hello, Ana\nHey, Bo", "Hello, Ana\nHello, Bo", "Ana, Hello\nBo, Hey", "Error"], 0,
        "A default is used only when you leave that argument out.",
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
        ["A string literal on the first line of a function body that describes what it does",
         "A comment that starts with #",
         "A string that Python runs as code",
         "A required type declaration"], 0,
        "It's what help(func) shows.",
        "A triple-quoted string right after the def line becomes func.__doc__ and appears in help() and IDE tooltips.",
        analogy="Like a JSDoc / Javadoc comment, but stored on the function.", topic="hints-docs", level=1),
    out('def fact(n):\n    if n == 1:\n        return 1\n    return n * fact(n - 1)\n\nprint(fact(4))',
        ["24", "10", "4", "RecursionError"], 0,
        "fact(4) = 4 * fact(3) = ...",
        "4 * 3 * 2 * 1 = 24. `if n == 1` is the base case that stops the recursion.",
        topic="recursion", level=1),
    mcq("In a recursive function, what is the 'base case'?",
        ["The condition where the function returns without calling itself again",
         "The first line of the function",
         "The largest input it can handle",
         "The default argument"], 0,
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
        "The comma makes the return value a single object.",
        "`return a, b` returns one tuple. You can unpack it: lo, hi = stats(...).",
        topic="def-return", level=2),
    out('def f():\n    return\n\nprint(f())',
        ["None", "", "0", "SyntaxError"], 0,
        "A bare return still returns something.",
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
        "*list passes each item as its own argument.",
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
        "global lets the function rebind the module-level name.",
        "With `global count`, count += 1 changes the module variable. Without it, you'd get UnboundLocalError.",
        topic="scope", level=2),
    out('def make_multiplier(k):\n    def mul(x):\n        return x * k\n    return mul\n\ntriple = make_multiplier(3)\nprint(triple(5))',
        ["15", "8", "TypeError", "NameError"], 0,
        "mul remembers k even after make_multiplier has returned.",
        "That memory is a closure: the inner function keeps a reference to k = 3.",
        analogy="A factory that bakes a setting into the function it returns, like a configured middleware.",
        topic="closures", level=2),
    out('print(list(filter(lambda w: len(w) > 2, ["ai", "nlp", "ml", "rag"])))',
        ["['nlp', 'rag']", "['ai', 'ml']", "[False, True, False, True]", "[3, 3]"], 0,
        "filter keeps items where the function returns True.",
        "Only words longer than 2 characters survive.",
        topic="first-class", level=2),
    out('words = ["kiwi", "fig", "banana"]\nprint(max(words, key=len))',
        ["banana", "kiwi", "fig", "6"], 0,
        "key= changes what max compares, not what it returns.",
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
        "reduce folds the list into one value, two at a time.",
        "((1*2)*3)*4 = 24.",
        analogy="Array.prototype.reduce in JavaScript.", topic="functools", level=2),
    fill("Complete the hint so `n` is documented as an int and the function returns a str: `def label(n: int) ____ str:`",
         "->",
         "Return-type hints use an arrow.",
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
        "Functions are objects.",
        "A function is an ordinary object: you can attach attributes to it, and it knows its own __name__.",
        topic="def-return", level=3),
    out('x = 1\n\ndef f(y=x):\n    return y\n\nx = 2\nprint(f())',
        ["1", "2", "None", "NameError"], 0,
        "When was the default value computed?",
        "Defaults are evaluated once when def runs. At that moment x was 1.",
        topic="arguments", level=3),
    out('def f(a, b):\n    return a + b\n\nprint(f(1, a=2))',
        ["TypeError", "3", "SyntaxError", "2"], 0,
        "1 already filled a by position.",
        "a gets 1 positionally and then a=2 again: TypeError: got multiple values for argument 'a'.",
        topic="arguments", level=3),
    out('def log(*args, **kwargs):\n    return args, kwargs\n\nprint(log(1, 2, sep="-"))',
        ["((1, 2), {'sep': '-'})", "([1, 2], {'sep': '-'})", "((1, 2, '-'), {})", "TypeError"], 0,
        "One collects into a tuple, the other into a dict.",
        "Positional extras go to args (a tuple); keyword extras go to kwargs (a dict).",
        topic="args-kwargs", level=3),
    out('def f(**kw):\n    return kw\n\nprint(f(**{"a": 1}, a=2))',
        ["TypeError", "{'a': 2}", "{'a': 1}", "{'a': [1, 2]}"], 0,
        "Two keyword arguments with the same name in one call.",
        "Unpacking {'a': 1} and also passing a=2 gives 'got multiple values for keyword argument a'. Use {**d, 'a': 2} to merge dicts instead.",
        topic="args-kwargs", level=3),
    out('def scale(x, /, factor):\n    return x * factor\n\nprint(scale(x=2, factor=3))',
        ["TypeError", "6", "SyntaxError", "2"], 0,
        "What does the / in the parameter list do?",
        "Parameters before / are positional-only: scale(2, factor=3) works, x=2 doesn't. Many built-ins like len(obj, /) work this way.",
        topic="param-kinds", level=3),
    out('def add_item(item, basket=None):\n    if basket is None:\n        basket = []\n    basket.append(item)\n    return basket\n\nadd_item("apple")\nprint(add_item("pear"))',
        ["['pear']", "['apple', 'pear']", "None", "TypeError"], 0,
        "A fresh list is made inside the function now.",
        "The None sentinel pattern: the default is immutable None, and a new list is created on each call that needs one.",
        topic="mutable-default", level=3),
    out('def f(x, acc=[]):\n    acc.append(x)\n    return len(acc)\n\nf(1)\nf(2)\nprint(f.__defaults__)',
        ["([1, 2],)", "([],)", "(None,)", "[1, 2]"], 0,
        "The default lives on the function object.",
        "Defaults are stored in f.__defaults__, a tuple. The shared list has been mutated by both calls.",
        topic="mutable-default", level=3),
    out('x = 1\n\ndef f():\n    print(x)\n    x = 2\n\nf()',
        ["UnboundLocalError", "1", "2", "1\n2"], 0,
        "Python decides which names are local before the function runs.",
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
        "A default is evaluated when the lambda is created.",
        "i=i freezes the current value into each lambda's default. functools.partial is another fix.",
        topic="closures", level=3),
    out('m = map(str.upper, ["a", "b"])\nprint(list(m), list(m))',
        ["['A', 'B'] []", "['A', 'B'] ['A', 'B']", "['a', 'b'] []", "TypeError"], 0,
        "map returns an iterator in Python 3.",
        "The first list() consumes the map object; the second gets nothing.",
        topic="first-class", level=3),
    out('print(list(filter(None, [0, 1, "", "x", None, [], [3]])))',
        ["[1, 'x', [3]]", "[0, '', None, []]", "[]", "TypeError"], 0,
        "filter(None, ...) uses each item's own truthiness.",
        "With None as the function, filter keeps truthy items. 0, '', None and [] are falsy.",
        topic="first-class", level=3),
    out('def repeat(n):\n    def deco(func):\n        def wrapper(*args, **kwargs):\n            return [func(*args, **kwargs) for _ in range(n)]\n        return wrapper\n    return deco\n\n@repeat(2)\ndef hi(name):\n    return "hi " + name\n\nprint(hi("Bo"))',
        ["['hi Bo', 'hi Bo']", "hi Bo", "['hi Bo']", "TypeError"], 0,
        "@repeat(2) first calls repeat(2), which returns the real decorator.",
        "A decorator with arguments is a factory: hi = repeat(2)(hi). *args/**kwargs let the wrapper pass any arguments through.",
        topic="decorators", level=3),
    out('def deco(func):\n    def wrapper(*args):\n        return func(*args)\n    return wrapper\n\n@deco\ndef train():\n    """Train the model."""\n\nprint(train.__name__, train.__doc__)',
        ["wrapper None", "train Train the model.", "train None", "wrapper Train the model."], 0,
        "train now IS the wrapper.",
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
        "Because a is positional-only, the keyword name 'a' is free.",
        "a can only be filled by position, so a=2 isn't a duplicate; it lands in **kw. This is why dict(self, /, **kwargs)-style APIs use /.",
        topic="param-kinds", level=4),
    mcq("Which signature is valid Python?",
        ["def f(a, /, b, *, c, **kw):", "def f(a, *, b, /, c):", "def f(**kw, *args):", "def f(*, **kw):"], 0,
        "The order is: positional-only, /, normal, *, keyword-only, **kwargs.",
        "/ must come before *, **kwargs must be last, and a bare * must be followed by at least one named parameter.",
        diagram="""
 def f(pos_only, /, normal, *, kw_only, **kwargs)
       \\_______/    \\____/     \\_____/   \\______/
       by position  either     by name   extras
""",
        topic="param-kinds", level=4),
    out('def fib(n, memo={}):\n    if n in memo:\n        return memo[n]\n    memo[n] = n if n < 2 else fib(n - 1) + fib(n - 2)\n    return memo[n]\n\nfib(20)\nprint(len(fib.__defaults__[0]))',
        ["21", "1", "0", "20"], 0,
        "The shared default persists between calls on purpose here.",
        "The 'trap' is used deliberately as a cache: memo keeps fib(0)..fib(20), 21 entries, across all calls. Clear but surprising; lru_cache is the cleaner tool.",
        topic="mutable-default", level=4),
    out('def outer():\n    n = 0\n    def inc():\n        n += 1\n        return n\n    return inc\n\nprint(outer()())',
        ["UnboundLocalError", "1", "0", "NameError"], 0,
        "Rebinding a closed-over int needs a declaration.",
        "n += 1 makes n local to inc, so it's read before assignment. Add `nonlocal n` to rebind the enclosing variable.",
        topic="scope", level=4),
    out('def outer():\n    data = []\n    def add(x):\n        data.append(x)\n        return len(data)\n    return add\n\nadd = outer()\nadd("a")\nprint(add("b"), add.__closure__[0].cell_contents)',
        ["2 ['a', 'b']", "1 ['b']", "UnboundLocalError", "2 []"], 0,
        "Mutating a captured object is not rebinding its name.",
        "data.append only reads the name, so no nonlocal is needed. The closure keeps data in a cell, visible via __closure__.",
        topic="closures", level=4),
    out('def a(f):\n    def w():\n        return "a(" + f() + ")"\n    return w\n\ndef b(f):\n    def w():\n        return "b(" + f() + ")"\n    return w\n\n@a\n@b\ndef g():\n    return "g"\n\nprint(g())',
        ["a(b(g))", "b(a(g))", "a(g)", "g"], 0,
        "The decorator nearest the def is applied first.",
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
        ["The cache key includes self, so the cache holds a strong reference to every instance it has seen and they are never garbage-collected",
         "lru_cache copies the whole object on every call",
         "Methods can't be cached at all and raise TypeError",
         "The cache is per-instance and grows with each new attribute"], 0,
        "What's in the cache key for obj.method(x)?",
        "The cache lives on the class-level function and keys include self, keeping objects alive. Use functools.cached_property or a per-instance cache.",
        topic="functools", level=4),
    out('from functools import wraps\n\ndef deco(func):\n    @wraps(func)\n    def wrapper(*a, **k):\n        return func(*a, **k) * 2\n    return wrapper\n\n@deco\ndef three():\n    return 3\n\nprint(three(), three.__wrapped__())',
        ["6 3", "6 6", "3 3", "AttributeError"], 0,
        "wraps adds a link back to the original.",
        "wraps copies the name and docstring and sets __wrapped__ to the undecorated function, which inspect.signature and testing tools use.",
        topic="functools", level=4),
    tf("CPython optimises tail calls, so `def f(n): return f(n - 1) if n else 0` can safely recurse 100,000 times.", False,
       "Check what f(100000) raises.",
       "CPython has no tail-call optimisation; every call adds a frame and you hit RecursionError. Rewrite as a loop for deep recursion.",
       topic="recursion", level=4),
    mcq("Why can't `lambda x: return x * 2` be written?",
        ["A lambda body must be a single expression; return, assignments and other statements are not allowed",
         "Lambdas can't take arguments",
         "Lambdas must be assigned to a name first",
         "x * 2 is not allowed in a lambda"], 0,
        "What does a lambda automatically do with its body?",
        "lambda args: expr returns expr implicitly. Statements (return, =, if-blocks) are a SyntaxError. Use def for anything bigger.",
        topic="first-class", level=4),
    out('people = [("Bo", 30), ("Ana", 25), ("Cy", 30)]\nprint(sorted(people, key=lambda p: p[1], reverse=True))',
        ["[('Bo', 30), ('Cy', 30), ('Ana', 25)]", "[('Cy', 30), ('Bo', 30), ('Ana', 25)]", "[('Ana', 25), ('Bo', 30), ('Cy', 30)]", "[('Ana', 25), ('Cy', 30), ('Bo', 30)]"], 0,
        "Python's sort is stable, even with reverse=True.",
        "Equal keys keep their original order: Bo stays before Cy. reverse=True does not flip ties.",
        topic="first-class", level=4),
]


# ---------------- Expansion: more questions per topic ----------------
QUESTIONS += [
    # ---------------- Level 1: amateur ----------------
    mcq("When you call `f(nums)` with a list, what does the function receive?",
        ["The same list object, under a new parameter name (no copy is made)",
         "A fresh copy of the list",
         "Only the first element",
         "The variable name 'nums' as text"], 0,
        "Python never copies arguments for you.",
        "The parameter is a second name for the very same object. If f changes the list (append, sort), the caller sees the change.",
        analogy="Like sharing a link to a Google Doc rather than emailing a copy: edits show up for everyone holding the link.",
        topic="passing", level=1),
    mcq("What is the difference between `button.on_click(save)` and `button.on_click(save())`?",
        ["The first passes the function itself to be called later; the second calls save right now and passes its return value",
         "There is no difference",
         "The first is a SyntaxError",
         "The second passes the function, the first passes nothing"], 0,
        "Parentheses mean 'call it now'.",
        "A callback is the function object, with no (). Writing save() runs it immediately and hands over whatever it returned, often None.",
        analogy="addEventListener('click', save) vs addEventListener('click', save()) in JavaScript: the same bug.",
        topic="callbacks", level=1),
    out('def f():\n    return "hi"\n\nprint(type(f).__name__, type(f()).__name__)',
        ["function str", "str str", "function function", "NoneType str"], 0,
        "f is the function; f() is what it returns.",
        "Without parentheses you have the function object itself. With them you get the result of calling it, here a str.",
        topic="def-return", level=1),
    tf("A function can contain more than one return statement.", True,
       "Think of an if/else where each branch returns.",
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
         "It's an immutable sequence type.",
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
        ["r is expected to be a float and the function returns a float; it's documentation for readers and tools",
         "Python will convert r to a float automatically",
         "Python raises an error if r is not a float",
         "The function can only be called once"], 0,
        "These are called type hints.",
        "Type hints describe the intended types. Editors and checkers like mypy use them, but Python itself doesn't convert or check anything at runtime.",
        analogy="Like TypeScript annotations: helpful to tools, gone at runtime.",
        topic="hints-docs", level=1),

    # ---------------- Level 2: intermediate ----------------
    tf("This code prints `['a', 'new']`.", True,
        "tags and mine point to the same list.",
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
        "A parameter without a default can't follow one with a default (unless it's keyword-only, after *). The last option is fine because a and b are both keyword-only.",
        topic="arguments", level=2),
    out('def f(a, *rest):\n    return a, rest\n\nprint(f(1), f(1, 2, 3))',
        ["(1, ()) (1, (2, 3))", "(1, None) (1, [2, 3])", "TypeError", "(1, []) (1, [2, 3])"], 0,
        "*rest is always a tuple, even when there are no extras.",
        "With no extra arguments, rest is an empty tuple, never None. With extras it's (2, 3).",
        topic="args-kwargs", level=2),
    out('config = {"lr": 0.1, "epochs": 3}\n\ndef train(lr, epochs):\n    return f"{epochs} epochs at {lr}"\n\nprint(train(**config))',
        ["3 epochs at 0.1", "0.1 epochs at 3", "TypeError", "{'lr': 0.1, 'epochs': 3} epochs at None"], 0,
        "** spreads a dict into keyword arguments.",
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
        "Search order: Local, Enclosing, Global, Built-in.",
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
        "global can also create a module-level name.",
        "With `global model`, the assignment creates or rebinds the module variable. It works, but hidden globals make notebooks hard to reason about; return the value instead.",
        topic="scope", level=2),
    fill("What does this print? Type the exact output.",
         '3',
         "nonlocal lets inc update n in the enclosing function.",
         "Each call bumps the same captured n: 1, 2, 3. The closure keeps private state between calls, like a tiny object with one field.",
         code='def make_counter():\n    n = 0\n    def inc():\n        nonlocal n\n        n += 1\n        return n\n    return inc\n\nc = make_counter()\nc()\nc()\nprint(c())',
        analogy="Like a private field in a class with a single increment method.",
        topic="closures",
        level=2),
    out('words = ["b", "a", "C"]\nprint(sorted(words), sorted(words, key=str.lower))',
        ["['C', 'a', 'b'] ['a', 'b', 'C']", "['a', 'b', 'C'] ['a', 'b', 'C']", "['C', 'a', 'b'] ['C', 'a', 'b']", "TypeError"], 0,
        "Upper-case letters come before lower-case ones in plain string order.",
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
        ["It returns an int, or None (for example when t isn't found)",
         "It returns an int and None together as a tuple",
         "It returns a bitwise OR of an int and None",
         "It must return an int; None is an error"], 0,
        "| between types means 'either'.",
        "int | None (Python 3.10+) means either type. It's the same as Optional[int] and tells the caller to check for None before using the result.",
        topic="hints-docs", level=2),
    tf('This code prints `None 2.0`.', True,
        "The guard clause returns before the division runs.",
        "An early return handles the bad case first, which keeps the main path un-nested. / always gives a float, so 6 / 3 is 2.0.",
        code='def safe_div(a, b):\n    if b == 0:\n        return None\n    return a / b\n\nprint(safe_div(1, 0), safe_div(6, 3))',
        topic="def-return",
        level=2),

    # ---------------- Level 3: advanced ----------------
    mcq('A tuple is immutable, yet `data` changes here. Why?',
        ['The tuple only holds references; the list it points to is still mutable', 'Passing a tuple to a function turns it into a list', "append works on tuples when it's called inside a function", 'The function receives a copy of the tuple but not of the list'], 0,
        "The tuple can't change, but what about the list inside it?",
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
        ["Call by object reference: the parameter is a new name bound to the same object the caller passed",
         "Call by value: every argument is copied",
         "Call by reference, like C++ `&`: rebinding the parameter rebinds the caller's variable",
         "It depends on the type: ints by value, lists by reference"], 0,
        "Mutation is visible to the caller; rebinding isn't. Which model explains both?",
        "Every argument is an object reference passed by assignment (also called 'call by sharing'). Ints only look like 'by value' because they're immutable, so you can't mutate them.",
        topic="passing", level=3),
    mcq('What is the line `xs = xs[:]` for?',
        ["It makes a copy, so the function doesn't overwrite the caller's list", 'It converts xs to a tuple', 'It sorts xs before normalising', 'Python needs it before you can divide list items'], 0,
        "xs[:] makes a shallow copy first.",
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
        ['Scale defines __call__, so its instances can be called like functions', 'Every object in Python can be called', 'The assignment double = Scale(2) turns the object into a function', '__init__ runs again on each call'], 0,
        "__call__ makes an object usable like a function.",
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
        "Any callback returning True stops training.",
        "Each step asks every callback whether to stop. At s = 2, stop_at_2 returns True, so train returns 2. This is the shape of an early-stopping callback.",
        topic="callbacks", level=3),
    mcq('Why does calling `cb` update `lg.lines`?',
        ["lg.log is a bound method that carries lg as self, so cb('a') is lg.log('a')", 'cb is a copy of the Logger class', 'Methods are stored as global functions', 'The callback writes to a global list'], 0,
        "lg.log without () is a bound method.",
        "A bound method remembers its object (cb.__self__), so passing lg.log as a callback still updates lg. It also keeps lg alive as long as the callback is stored.",
        code='class Logger:\n    def __init__(self):\n        self.lines = []\n    def log(self, msg):\n        self.lines.append(msg)\n\nlg = Logger()\ncb = lg.log\ncb("a")\ncb("b")\nprint(lg.lines, cb.__self__ is lg)',
        topic="callbacks",
        level=3),
    out('print(callable(int), callable(int("3")), callable(print))',
        ["True False True", "False False True", "True True True", "True False False"], 0,
        "Classes can be called to make objects.",
        "int is a class, and calling it builds an int. The int 3 itself isn't callable. callable() checks whether x(...) would be allowed.",
        topic="callbacks", level=3),
    mcq('Why does this print `1 1 1`?',
        ['The default expression stamp() ran once, when def executed, and both calls reuse that value', 'f caches its own results', 'stamp() runs on every call but always returns 1', 'Default values are only recomputed when they change'], 0,
        "How many times does the default expression run?",
        "stamp() runs once, when def executes. That's why `def log(t=datetime.now())` stamps every call with the import time. Use t=None and compute inside.",
        code='calls = []\n\ndef stamp():\n    calls.append(1)\n    return len(calls)\n\ndef f(x=stamp()):\n    return x\n\nprint(f(), f(), len(calls))',
        topic="arguments",
        level=3,
        analogy='Like a static initializer that runs once when the class loads, not on each call.'),
    mcq("What does `kwargs.setdefault('c', 100)` do in this wrapper?",
        ["It adds c=100 only when the caller didn't pass c", 'It always replaces c with 100', 'It raises an error if the caller passed c', "It permanently changes base's default for c"], 0,
        "setdefault only fills c if the caller didn't pass it.",
        "The wrapper forwards everything and injects a default for c. That's how wrappers add or override options without knowing the full signature.",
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
        "** at the call site unpacks into new keyword arguments.",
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
        "Anything after *args can only be passed by name.",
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
        ['Both calls used the default, which is one list object created at def time', 'is compares list contents, and both hold 2 and 3', 'add returns a copy, and Python merges equal copies', 'Python caches small lists'], 0,
        "Only calls that USE the default share it.",
        "Passing your own list bypasses the default. Both default calls return the same shared object, so a and b are one list holding 2 and 3.",
        code='def add(x, acc=[]):\n    acc.append(x)\n    return acc\n\nmine = add(1, [])\na = add(2)\nb = add(3)\nprint(mine, a is b, a)',
        topic="mutable-default",
        level=3),
    tf("`def f(x=())` (a tuple default) has the same shared-state bug as `def f(x=[])`.", False,
       "Can the default object be changed?",
       "The default is still created once, but a tuple can't be mutated, so no call can leave changes behind for the next. The bug needs a mutable default.",
       topic="mutable-default", level=3),
    mcq('Why does the second call return `[2, 1, 1]`?',
        ['It starts from the same default list that the first call already filled with 2 and 1', 'Recursion copies the list at each level', 'collect(1) calls itself twice', 'out is only reset on the first call'], 0,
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
        "Python decides 'local or not' when it compiles the function, not per call.",
        "Because x is assigned somewhere in f, it's local everywhere in f. When flag is False the local was never set, so reading it raises UnboundLocalError instead of falling back to the global.",
        diagram="""
 compile f: sees 'x = 2' -> x is LOCAL in all of f
 f(True):  x = 2, return 2
 f(False): return x -> local x never set -> error
""",
        topic="scope", level=3),
    mcq('Why does the partial version avoid the late-binding bug?',
        ["partial stores the current value of i when it's created, instead of looking i up later", 'partial makes the lambda run immediately', 'partial copies the whole loop', "Comprehension variables can't be captured at all"], 0,
        "partial stores the argument's value when it's created.",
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
        ['Sorts by score descending, then by name ascending to break ties', 'Sorts by name descending, then by score', 'Sorts by score ascending only', 'Reverses each tuple before sorting'], 0,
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
        ["The function's __name__ is '<lambda>', which makes tracebacks and profiles harder to read; def gives it a real name", 'Lambdas are slower than defs', "Lambdas can't be assigned to variables", 'Lambdas are deprecated in Python 3.13'], 0,
        "Does assigning a lambda to a name give it that name?",
        "Every lambda is named '<lambda>', so tracebacks and profilers can't tell them apart. PEP 8 says: if you assign it to a name, use def.",
        code='f = lambda x: x\n\ndef g():\n    pass\n\nprint(f.__name__, g.__name__)',
        topic="first-class",
        level=3),
    mcq('Why is `hi` None after decoration?',
        ["deco doesn't return wrapper, so it returns None and hi = deco(hi) is None", 'wrapper is never defined', "Decorators always replace the function with None until it's called", "hi() wasn't called before printing"], 0,
        "What does deco return?",
        "deco forgot `return wrapper`, so it returns None and hi = deco(hi) makes hi None. Calling hi() would then raise TypeError: 'NoneType' object is not callable.",
        code='def deco(f):\n    def wrapper():\n        return f()\n\n@deco\ndef hi():\n    return "hi"\n\nprint(hi)',
        topic="decorators",
        level=3),
    mcq('Why does `add(2, 3)` give None?',
        ['wrapper calls f but never returns its result', 'print inside wrapper returns None', 'f.__name__ breaks the call', '*a, **k loses the arguments'], 0,
        "Look at what wrapper returns.",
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
         "Positional arguments to partial fill parameters from the left.",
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
        ['((ab)c): it folds from the left, combining the running result with each next item', '(a(bc)): it folds from the right', '(abc): it combines all items at once', 'abc: it ignores the lambda for strings'], 0,
        "reduce folds from the left.",
        "First (ab), then that combined with c: ((ab)c). The order matters for operations that aren't associative, such as subtraction or string building.",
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
        ['list += extends the same object in place; tuple += builds a new tuple and only rebinds the local name', "Tuples can't be passed to functions", 'isinstance fails for tuples, so nothing is added', '+= is not allowed on tuples and is skipped'], 0,
        "+= behaves differently for mutable and immutable types.",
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
        ['x *= 2 writes into the existing array; x = x * 2 builds a new array and rebinds the local name', 'NumPy copies arrays passed to scale_a but not to scale_b', 'scale_a has a syntax problem and does nothing', '*= is slower, so its result appears later'], 0,
        "x * 2 makes a new array; x *= 2 writes into the existing one.",
        "In-place operators on arrays and tensors mutate the caller's data. That's a real source of bugs in preprocessing functions, and in PyTorch it can break autograd.",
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
        ["Define the transform as a module-level def (or a functools.partial of one); worker processes receive it by pickle, which stores functions by their importable name",
         "Set num_workers=8",
         "Wrap the lambda in another lambda",
         "Add @staticmethod to the lambda"], 0,
        "How does a new process get a copy of your function?",
        "On Windows (and macOS) workers are spawned and everything they need is pickled. Pickle saves a function as 'module.name', which a lambda or nested function doesn't have.",
        diagram="""
 main process --pickle(transform)--> worker 1..4
 pickle stores a function as "module.name"
 <lambda> has no importable name -> PicklingError
""",
        topic="callbacks", level=4),
    mcq("Why do you call `model(x)` instead of `model.forward(x)` on a PyTorch nn.Module?",
        ["Module.__call__ runs registered hooks and other bookkeeping around forward; calling forward directly skips them",
         "forward is a private method and raises an error",
         "model(x) runs on the GPU and forward(x) on the CPU",
         "They are identical; it's only a style choice"], 0,
        "What can __call__ do before and after forward?",
        "__call__ is a wrapper, like a decorator: it fires forward pre-hooks and hooks (used by profilers, feature extractors and some pruning tools), then calls forward.",
        analogy="Like calling an Express route through the app (middleware runs) vs calling the handler function directly (middleware skipped).",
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
        "nonlocal needs an enclosing FUNCTION that has the name.",
        "f is at module level, so there's no enclosing function scope. Python rejects this at compile time: no binding for nonlocal 'x' found. Use global for module names.",
        topic="scope", level=4),
    mcq("Why does `outer()` still return 'e'?",
        ["inner's global x skips the enclosing function and rebinds the module x; outer's local x is a separate variable", "global makes inner's x local", 'outer caches the value of x before calling inner', 'inner never actually runs'], 0,
        "global jumps straight to the module scope and skips the enclosing function.",
        "inner's global x rebinds the module x. outer's local x is a different variable and stays 'e'. To change outer's x you need nonlocal.",
        code='x = "g"\n\ndef outer():\n    x = "e"\n    def inner():\n        global x\n        x = "changed"\n    inner()\n    return x\n\nprint(outer(), x)',
        topic="scope",
        level=4,
        diagram="""
 module x: 'g' -> 'changed'   <- inner's global x
 outer  x: 'e'                <- untouched
"""),
    mcq('Why does `get()` see 2?',
        ["inc and get close over the same cell for n, so get reads inc's updates", 'get re-runs make() to recompute n', 'nonlocal turns n into a global', 'inc returns n, and get receives it'], 0,
        "Both inner functions close over the same variable.",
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
        "The compiler only captures names the inner function actually uses.",
        "inner refers to a, so only a becomes a free variable with a cell. b is never kept alive. That's useful to know when a closure might hold a large tensor.",
        analogy="Like a bundler's tree-shaking: only the names the inner function actually uses are kept.",
        topic="closures", level=4),
    mcq('Why do the factories run a then b, but the decorators apply b then a?',
        ['Decorator expressions are evaluated top to bottom; the resulting decorators are then applied bottom-up, nearest the def first', 'Python applies decorators in alphabetical order', 'The factories run when g is first called', 'Stacked decorators run in parallel, so the order is random'], 0,
        "The decorator expressions are evaluated top-down; applying them is bottom-up.",
        "Python first evaluates deco('a') and then deco('b'), top to bottom. Then it applies the results to g starting from the one nearest the def: b, then a.",
        code='def deco(tag):\n    print("factory", tag)\n    def apply(f):\n        print("apply", tag)\n        return f\n    return apply\n\n@deco("a")\n@deco("b")\ndef g():\n    pass',
        topic="decorators",
        level=4,
        diagram="""
 evaluate:  deco('a') -> A,  deco('b') -> B   (top-down)
 apply:     g = A(B(g))                       (bottom-up)
"""),
    mcq('What does `@Count` turn `hi` into?',
        ['An instance of Count whose __call__ wraps the original function', 'A function named Count', 'A subclass of the function type', 'The original function with an n attribute added'], 0,
        "A decorator can be any callable, including a class.",
        "@Count makes hi = Count(hi), an instance whose __call__ wraps the function. Class-based decorators keep state cleanly, but they don't work as methods unless they also implement __get__.",
        code='class Count:\n    def __init__(self, f):\n        self.f = f\n        self.n = 0\n    def __call__(self, *a):\n        self.n += 1\n        return self.f(*a)\n\n@Count\ndef hi():\n    return "hi"\n\nhi()\nhi()\nprint(hi.n, type(hi).__name__)',
        topic="decorators",
        level=4),
    mcq('Which call evicts 2 from this cache?',
        ['sq(3), because at that point 2 is the least recently used entry', 'The second sq(1)', 'The final sq(2)', 'None: a maxsize of 2 never evicts anything'], 0,
        "A full LRU cache evicts the least recently USED entry.",
        "1 miss, 2 miss, 1 hit, 3 miss (evicts 2), 1 hit, 2 miss (evicts 3). maxsize trades memory for hit rate, and cache_info() is how you tune it.",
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
        "The cache stores the returned object, not a copy.",
        "Every later call gets the same dict, so mutating one result corrupts the cache for everyone. Return immutable values (tuples, frozen dataclasses) from cached functions, or copy them.",
        code='from functools import cache\n\n@cache\ndef defaults():\n    return {"lr": 0.1}\n\ncfg = defaults()\ncfg["lr"] = 99\nprint(defaults()["lr"])',
        topic="functools",
        level=4,
        analogy="Like a cache that hands every caller the same mutable singleton: one caller's edit corrupts it for all."),
    out('from functools import lru_cache\n\n@lru_cache\ndef f(x):\n    return x\n\nf(1)\nf(x=1)\nprint(f(1.0), f.cache_info().misses)',
        ["1.0 3", "1 2", "1 1", "1.0 2"], 0,
        "The cache key is built from HOW the arguments were passed, not just their values.",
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
        ["RecursionError: the cache doesn't help on the first call, because fib(5000) still has to recurse about 5000 frames deep to fill it",
         "It returns instantly because results are cached",
         "MemoryError, because the cache is too big",
         "It works, because lru_cache turns the recursion into a loop"], 0,
        "Caching removes repeated work, not depth.",
        "Memoisation makes fib linear in time, but the first call still nests down to fib(1). Warm the cache bottom-up (fib(500), fib(1000), ...) or write an iterative version.",
        topic="recursion", level=4),
    tf("Raising `sys.setrecursionlimit(10**6)` makes very deep recursion safe.", False,
       "The limit is a guard, not extra memory.",
       "The limit protects the real C stack. Set it too high and deep recursion can crash the whole interpreter with a segmentation fault instead of raising a catchable RecursionError. Convert deep recursion to a loop with an explicit stack.",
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
        "Positional defaults and keyword-only defaults are stored separately.",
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
        ["Ends the function and hands a value back to whoever called it",
         "Prints the value on the screen",
         "Starts the function again from the top",
         "Saves the value in a global variable for later"], 0,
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
         "The opposite of positional.",
         "name=value arguments are keyword arguments. Python matches them to parameters by name, so area(height=2, width=5) gives the same result. "
         "They make calls with many options readable, e.g. fit(X, y, epochs=10, lr=0.01).",
         topic="arguments", level=1),
    mcq("Why would you write `def log(*messages):` instead of `def log(message):`?",
        ["So callers can pass any number of positional values: log('a'), log('a', 'b', 'c')",
         "To make messages a required argument",
         "To make the function run faster",
         "So messages can only be passed by keyword"], 0,
        "What does the star collect?",
        "*messages gathers however many positional arguments arrive into one tuple, including zero. print() works the same way, which is why print('a', 'b', 3) is allowed. "
        "In JavaScript the same idea is a rest parameter: function log(...messages).",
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
       "lambda is a short way to write a one-line function.",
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
    fill("In `def area(r: float) -> float:`, the `: float` part is called a type ____.", "hint",
         "It hints at the type; it doesn't force it.",
         "Type hints (also called annotations) document what a function expects and returns. Editors and checkers use them for autocomplete and warnings; "
         "Python itself doesn't check them when the code runs. It looks like TypeScript, but there's no compile step that enforces it.",
         topic="hints-docs", level=1),
    tf("A recursive function with no base case keeps calling itself until Python stops it with an error.", True,
       "What tells a recursive function to stop?",
       "The base case is the input the function answers directly, without calling itself. Without one, every call makes another call, the call stack fills up, "
       "and Python raises RecursionError (after about 1000 nested calls by default). It's the recursion version of an infinite loop.",
       topic="recursion", level=1),
    mcq("In ML libraries you often hand a function to a trainer, e.g. `trainer.add_callback(save_checkpoint)`. What is a callback?",
        ["A function you give to other code so that code can call it later, at the right moment",
         "A function that calls itself",
         "A function that undoes the previous call",
         "A function that can only be called once"], 0,
        "Who calls it, and when?",
        "You pass the function object, and the trainer calls it at the moment it chooses (end of an epoch, after each batch). "
        "It's the same idea as button.addEventListener('click', handler) in JavaScript: you supply the code, the framework decides when it runs.",
        topic="callbacks", level=1,
        analogy="Leaving your phone number with a shop: they call you back when the order arrives, you don't keep asking."),

    # ---------------------------------------------------------------- level 2
    mcq("Why doesn't `bump(n)` change `n`?",
        ["`x = x + 1` points the local name x at a new int; the caller's n still refers to 5",
         "Python copies every argument before the call",
         "Integers are passed by value and lists by reference",
         "bump needs `return` before it can change n"], 0,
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
        "Skipping epochs and naming lr is fine: epochs keeps its default. A positional argument after a keyword one is a SyntaxError (options 2 and 3). "
        "fit(X, y, 5, epochs=20) gives epochs two values (5 by position and 20 by name), a TypeError.",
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
    fill("At a call site, the `*` in `print(*rows)` ____ the list into separate arguments.", "unpacks",
         "It does the opposite of what *args does in a def.",
         "In a def, *args packs extra arguments into a tuple. In a call, *rows unpacks a sequence into separate positional arguments (and **cfg unpacks a dict into keyword arguments). "
         "It's JavaScript's spread operator: console.log(...rows).",
         topic="args-kwargs", level=2,
         diagram="""
 rows = ['a', 'b', 'c']
 print(*rows)  ==  print('a', 'b', 'c')
 def f(*args)  :  f('a', 'b', 'c') -> args = ('a', 'b', 'c')
"""),
    mcq("What happens when `return` runs inside a `for` loop in a function?",
        ["The whole function ends immediately with that value; the rest of the loop never runs",
         "It skips to the next loop iteration, like continue",
         "It stores the value and returns it when the loop finishes",
         "It leaves the loop and carries on with the code after it"], 0,
        "return leaves the function, not just the loop.",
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
        ["An inner function that remembers variables from the function that created it, even after that function has returned",
         "A function that closes files automatically",
         "A function that can't be called again after it returns",
         "Another name for a lambda"], 0,
        "make_multiplier(3) has returned, yet the 3 is still known.",
        "When an inner function uses a variable of its enclosing function, Python keeps that variable alive with the inner function. "
        "That lets a factory like make_scaler(k) return small configured functions. JavaScript closures work the same way. A lambda can be a closure, but the terms aren't the same thing.",
        topic="closures", level=2,
        diagram="""
 make_multiplier(3)
   k = 3  ----------------+
   def mul(x): x * k      |  mul keeps a link to k
   return mul             |
 triple = mul  -----------+   (k lives on)
"""),
    mcq("In `sorted(runs, key=lambda r: r[\"loss\"])`, what does the key function receive?",
        ["One element at a time; sorted then orders the elements by the values key returns",
         "Two elements, and it must return which one is smaller",
         "The index of each element",
         "The whole list, once"], 0,
        "Python's key is not a JavaScript-style comparator.",
        "key maps each element to a sort value (here its loss), and sorted compares those values. JS's arr.sort((a, b) => a - b) takes two items; Python dropped that cmp style in Python 3 "
        "(functools.cmp_to_key converts one if you have it). key is also computed once per element, which is faster.",
        topic="first-class", level=2),
    mcq("In one sentence, what is a decorator such as `@timed` above a training function?",
        ["A function that takes a function and returns a new one (usually a wrapper that adds behaviour before and after the call)",
         "A comment that tools read but Python ignores",
         "A special class that every function must inherit from",
         "A way to run the function in the background"], 0,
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
       "PEP 585 made the built-in types usable as generics.",
       "From 3.9 the built-in list, dict, tuple and set accept [] in hints, so typing.List and typing.Dict are only needed for older Pythons. "
       "From 3.10, `int | None` replaces Optional[int]. You'll still see the old spellings in a lot of ML code written for 3.8.",
       topic="hints-docs", level=2),
    mcq("A training loop takes an optional `on_epoch_end=None` callback. Which line calls it safely?",
        ["if on_epoch_end is not None: on_epoch_end(epoch, logs)",
         "on_epoch_end(epoch, logs)",
         "if on_epoch_end(): on_epoch_end(epoch, logs)",
         "on_epoch_end = on_epoch_end(epoch, logs) or None"], 0,
        "What happens if you call None?",
        "Calling None raises TypeError: 'NoneType' object is not callable, so check first. Option 3 calls the callback (with the wrong arguments) just to test it. "
        "Many frameworks avoid the check by defaulting to a list of callbacks and looping over it: `for cb in callbacks: cb(epoch, logs)` works even when the list is empty.",
        topic="callbacks", level=2),

    # ---------------------------------------------------------------- level 3
    mcq("`def get(key, default=None)` must tell 'caller passed None on purpose' apart from 'caller passed nothing'. What's the standard fix?",
        ["Use a private sentinel: `_MISSING = object()` as the default, then check `if default is _MISSING:`",
         "Use `default=False` instead",
         "Check `if not default:`",
         "Use `default=[]` and check if it's empty"], 0,
        "You need a default value that no caller could ever pass by accident.",
        "None is the usual sentinel, but when None is a valid value you need another one. A fresh object() is unique and only compared with `is`, so nobody can collide with it. "
        "dict.pop and getattr-style APIs work this way. `not default` also treats 0 and '' as missing; [] reintroduces the mutable default trap.",
        topic="mutable-default", level=3,
        code='_MISSING = object()\n\ndef get(d, key, default=_MISSING):\n    if key in d:\n        return d[key]\n    if default is _MISSING:\n        raise KeyError(key)\n    return default\n\nprint(get({}, "lr", None))'),
    fill("Inside a nested counter function, `count += 1` raises UnboundLocalError until you declare `____ count`, so it rebinds the outer function's variable.", "nonlocal",
         "global would point at the module, not the enclosing function.",
         "Assigning makes a name local to the inner function. nonlocal tells Python the name belongs to the nearest enclosing function, so += updates the variable the closure shares. "
         "Mutating instead of rebinding (count[0] += 1, or an attribute on an object) also works without it, which is why older code is full of one-element lists.",
         topic="closures", level=3),
    mcq("What happens when `train(\"bert\", epochs=3)` runs?",
        ["TypeError, because wrapper() accepts no arguments; define it as wrapper(*args, **kwargs) and forward them",
         "It works: the arguments go straight to the original train",
         "The arguments are silently dropped and train uses its defaults",
         "SyntaxError when the decorator is applied"], 0,
        "After decoration, which function does `train` actually name?",
        "train now refers to wrapper, so the call's arguments go to wrapper, which takes none. The decorator only 'worked' while it was used on zero-argument functions. "
        "A general-purpose wrapper should be `def wrapper(*args, **kwargs): return func(*args, **kwargs)` (plus @functools.wraps).",
        topic="decorators", level=3,
        code='def log_calls(func):\n    def wrapper():\n        print("calling", func.__name__)\n        return func()\n    return wrapper\n\n@log_calls\ndef train(model, epochs=1):\n    return f"{model} x{epochs}"\n\ntry:\n    train("bert", epochs=3)\nexcept TypeError as e:\n    print("TypeError:", e)'),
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
       "copy.copy copies the outer dict only.",
       "A shallow copy makes a new dict whose values are the same objects, so the 'layers' list is still shared and the append shows up in the caller's config. "
       "Replacing a key (cfg['lr'] = 0.1) would be safe; changing a nested value isn't. Use copy.deepcopy for nested configs, or build new values instead of mutating.",
       topic="passing", level=3,
       diagram="""
 caller cfg  --> {'lr':..., 'layers': --+
 copy.copy   --> {'lr':..., 'layers': --+--> [32, 64]
                 two dicts, ONE shared list
"""),
    mcq("Why do frameworks usually write early stopping as a class with `__call__` (as here) rather than a plain function?",
        ["It keeps state (best score, epochs waited) in named attributes you can inspect, reset or save, and the object still works anywhere a function is expected",
         "Plain functions can't be passed to a training loop",
         "Classes run faster than functions",
         "__call__ makes the callback run in a background thread"], 0,
        "Between calls, where does 'best so far' live?",
        "A callback that remembers things needs somewhere to keep them. A closure can do it, but a class names the state (stopper.best, stopper.wait), lets you add reset() or a state_dict for checkpointing, "
        "and reads clearly in a stack trace. Because it defines __call__, the loop simply calls stopper(loss) like any function.",
        topic="callbacks", level=3,
        code='class EarlyStopping:\n    def __init__(self, patience=2):\n        self.patience, self.best, self.wait = patience, float("inf"), 0\n    def __call__(self, val_loss):\n        if val_loss < self.best:\n            self.best, self.wait = val_loss, 0\n        else:\n            self.wait += 1\n        return self.wait >= self.patience\n\nstopper = EarlyStopping()\nprint([stopper(l) for l in [0.9, 0.7, 0.8, 0.75]], stopper.best)'),
    mcq("Why does the naive `fib(n) = fib(n - 1) + fib(n - 2)` become unusably slow around n = 35?",
        ["It recomputes the same subproblems over and over, so the number of calls grows exponentially with n",
         "Python's recursion limit slows every call down",
         "Adding big integers is what takes the time",
         "Each call copies the whole call stack"], 0,
        "How many times is fib(2) computed inside fib(6)?",
        "fib(n) calls fib(n-1) and fib(n-2), and each of those repeats the same work, so the call tree roughly doubles at every level (about 30 million calls for fib(35)). "
        "The depth is only n, so it's not a recursion-limit problem. Caching results (@lru_cache) or a simple loop makes it linear. This is the textbook route into dynamic programming.",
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
        ["The wrapper passes verbose=False and **kwargs also contains verbose, so fit gets two values for it; use kwargs.setdefault('verbose', False) instead",
         "fit doesn't accept a verbose parameter",
         "**kwargs can't contain booleans",
         "A wrapper may only forward *args, not **kwargs"], 0,
        "Count how many times the keyword verbose reaches fit.",
        "func(*args, verbose=False, **kwargs) is fine until the caller also passes verbose; then the same keyword appears twice and Python refuses: 'got multiple values for keyword argument'. "
        "Decide the precedence explicitly: setdefault lets the caller win, kwargs['verbose'] = False forces the wrapper's value.",
        topic="args-kwargs", level=3,
        analogy="Like a proxy that always adds a header the client may also have sent: the server rejects the duplicate instead of guessing which one wins.",
        code='def quiet(func):\n    def wrapper(*args, **kwargs):\n        return func(*args, verbose=False, **kwargs)\n    return wrapper\n\n@quiet\ndef fit(X, verbose=True):\n    return verbose\n\nprint(fit("X"))\ntry:\n    fit("X", verbose=True)\nexcept TypeError as e:\n    print("TypeError:", e)'),

    # ---------------------------------------------------------------- level 4
    mcq("A library maintainer marks a parameter positional-only: `def tokenize(text, /, *, lower=True)`. What does the `/` buy them?",
        ["Callers can't depend on the name `text`, so it can be renamed later without breaking anyone, and **kwargs-style options can use that name freely",
         "Faster argument parsing that callers can measure",
         "text becomes required; without / it would be optional",
         "It stops callers from passing text as a variable"], 0,
        "If nobody can write tokenize(text=...), who cares what the parameter is called?",
        "A parameter that can be passed by keyword makes its name part of the public API; renaming it breaks every text=... call. Positional-only parameters keep the name private, "
        "which is why many built-ins (len(obj, /), dict.get) use it. It also avoids clashes in functions that accept **kwargs, where a user key could otherwise collide with the parameter name.",
        topic="param-kinds", level=4,
        analogy="Like a private field versus a public JSON field in a REST API: you can rename the private one freely, the public one is a contract."),
    mcq("You want the timing log to record only real computations (cache misses), not cache hits. Which stacking does that?",
        ["@lru_cache on top and @timer underneath it, as in the snippet: hits are answered by the cache before the timer is reached",
         "@timer on top and @lru_cache underneath it",
         "Either order: decorators don't interact",
         "Neither: lru_cache can't be stacked with other decorators"], 0,
        "Stacked decorators are applied bottom-up, so the top one is the outermost layer.",
        "This is embed = lru_cache(timer(embed)): a hit returns from the cache layer and never calls the timer wrapper, so log has 2 entries for 3 calls. "
        "With @timer on top, every call (hits too) passes through the timer first, which makes cached calls look suspiciously fast in your metrics. Layer order is behaviour, the same as middleware order in a web server.",
        topic="decorators", level=4,
        code='from functools import lru_cache\nlog = []\n\ndef timer(func):\n    def wrapper(*args):\n        log.append(args)\n        return func(*args)\n    return wrapper\n\n@lru_cache\n@timer\ndef embed(word):\n    return len(word)\n\nfor w in ["gpu", "gpu", "tpu"]:\n    embed(w)\nprint(len(log))',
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
         "Its partner is sys.setrecursionlimit.",
         "The limit guards the C stack: each Python call also uses native stack space. Raising it with setrecursionlimit can turn a clean RecursionError into a hard interpreter crash, "
         "so deep tree or graph walks are usually rewritten with an explicit stack instead.",
         topic="recursion", level=4),
    tf("Two inner functions created by the same call of an outer function share one cell for a variable they both use, so a `nonlocal` update in one is seen by the other.", True,
       "A closure captures the variable, not a snapshot of its value.",
       "Both functions hold a reference to the same cell object (the snippet checks with `is`), so inc's += is visible through get. Each NEW call of make() creates fresh cells, "
       "which is why two counters from two calls don't interfere. This is also why closures can replace a small class: shared private state with a couple of methods.",
       topic="closures", level=4,
       code='def make():\n    n = 0\n    def inc():\n        nonlocal n\n        n += 1\n    def get():\n        return n\n    return inc, get\n\ninc, get = make()\ninc()\ninc()\nprint(get(), inc.__closure__[0] is get.__closure__[0])'),
    mcq("A notebook calls `layer.register_forward_hook(save_activation)` at the start of every epoch. By epoch 10 each forward pass is slower and logs 10 copies of every activation. Why?",
        ["Each call adds another hook, and all of them stay registered; keep the handle it returns and call handle.remove() (or register once)",
         "PyTorch hooks re-run once for every epoch that has passed",
         "save_activation is being called recursively",
         "Forward hooks are only cleared when the model is moved to the GPU"], 0,
        "Registering a callback is not the same as replacing one.",
        "A hook registry is a list of callbacks, so every registration appends one more. The returned RemovableHandle is the only clean way to take one off. "
        "The same bug shows up with event listeners in the browser (addEventListener in a re-render) and with logging handlers added on every import: always pair register with remove.",
        topic="callbacks", level=4,
        analogy="Like calling addEventListener in a React effect with no cleanup: every re-render stacks another listener."),
    tf("`def fib(n, _memo={}):` is a known (if debated) idiom: because the default dict is created once and reused, it works as a cache that persists across calls.", True,
       "The 'bug' is sometimes the feature.",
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
       "Functions are values, just like numbers and strings.",
       "A function is an ordinary object, so it can sit in a list, a dict or a variable. Looping over a list of steps is how simple data pipelines "
       "(and sklearn's Pipeline idea) are built: change the list, change the pipeline, without touching the loop.",
       analogy="Like an array of middleware functions in Express that a request passes through one by one.",
       topic="first-class", level=1),
    mcq("Why would you give a parameter a default value, as in `def train(data, epochs=10):`?",
        ["So callers can leave that argument out and get a sensible value",
         "So the parameter can never be changed by the caller",
         "So Python checks that epochs is always an int",
         "So the function runs faster"], 0,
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
        ["To give it a name and reuse it in many places instead of copying the lines",
         "Because Python runs code faster inside functions, so every line should be in one",
         "Because variables outside functions are not allowed",
         "To make the code run in parallel"], 0,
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
        ["Makes epochs and lr keyword-only: `fit(X, y, 5)` is a TypeError, `fit(X, y, epochs=5)` works",
         "Collects extra positional arguments into a tuple called *",
         "Makes X and y optional",
         "Marks epochs and lr as private parameters"], 0,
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
        ["A separate static checker such as mypy or pyright (or your IDE), before the code runs",
         "The Python interpreter, every time area is called",
         "The interpreter, but only when the file is imported",
         "Nothing can check them; hints are only comments"], 0,
        "Does Python itself stop `area(\"5\")` from running?",
        "CPython stores hints but never enforces them. Static checkers read them and flag `area(\"5\")` in the editor or in CI. "
        "That's the TypeScript model: types are checked by a tool before running, then thrown away at runtime.",
        analogy="Like TypeScript: tsc checks the types, but the emitted JavaScript runs without them.",
        topic="hints-docs", level=2),
    mcq("`double = make_multiplier(2)` and `triple = make_multiplier(3)` both return the same inner function `def mul(x): return x * k`. Why does `double(5)` still give 10 after triple is made?",
        ["Each call of make_multiplier creates a new scope, so each inner function closes over its own k",
         "Python copies the value of k into the inner function's code when it is compiled",
         "triple overwrote k, so double(5) actually gives 15",
         "Inner functions can't see outer variables; k is read from the global scope"], 0,
        "How many times did the body of make_multiplier run?",
        "Every call runs the outer body again and creates a fresh k, and the inner function returned from that call keeps a link to that k. "
        "Two calls, two separate k's. That's why closure factories are a cheap way to make configured functions.",
        diagram="""
 make_multiplier(2) -> scope A: k=2 <-- double
 make_multiplier(3) -> scope B: k=3 <-- triple
""",
        topic="closures", level=2),
    mcq("Why does a general-purpose decorator's wrapper usually take `(*args, **kwargs)` and call `func(*args, **kwargs)`?",
        ["So the same decorator works on functions with any signature, passing every argument through unchanged",
         "Because Python requires every wrapper to use exactly those names",
         "To make all of the decorated function's arguments optional",
         "So the decorator can run the function twice"], 0,
        "Think of decorating both `train(model)` and `evaluate(model, data, k=5)`.",
        "The wrapper doesn't know what the wrapped function needs, so it accepts anything and forwards it. A wrapper written as `def wrapper(x):` "
        "would break as soon as you decorate a function with two parameters or keyword arguments.",
        analogy="Like a reverse proxy that forwards whatever request it gets to the real server without parsing the body.",
        topic="decorators", level=2),
    mcq("Which problem is recursion the most natural fit for?",
        ["Walking tree-shaped data such as nested JSON, a folder tree or a parse tree",
         "Adding up a flat list of a million numbers",
         "Reading a file line by line",
         "Looping exactly ten times"], 0,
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
        ["A generator object; none of the body has run yet, it runs a step at a time as you iterate",
         "The first yielded value",
         "A list of all the yielded values",
         "None, because there is no return statement"], 0,
        "Nothing is read from the file until you loop over g.",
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
        ["A callable that builds an SGD optimizer with those settings when you call `make_opt(model.parameters())`",
         "An SGD optimizer that's already been created",
         "A copy of the SGD class with its source code changed",
         "The result of calling SGD with no parameters, so it raises TypeError"], 0,
        "partial doesn't call anything yet.",
        "partial freezes some arguments and returns a new callable that waits for the rest. It's handy for configs: the hyperparameters are fixed in one place "
        "and the trainer later calls make_opt(params) without knowing them.",
        topic="functools", level=2),
    mcq("A `train(model, data, loss_fn)` function receives the loss as an argument (e.g. `loss_fn=mse` or `loss_fn=cross_entropy`). What's the main benefit?",
        ["You can switch the loss without editing train: the loop just calls loss_fn(pred, target)",
         "Passing a function makes the loss compute faster",
         "It means the loss is computed only once per training run",
         "It lets train change which model it was given"], 0,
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
        ["They can add, remove or reorder options later without breaking anyone's calls, and every call site names what it sets",
         "Keyword arguments are processed faster than positional ones",
         "It stops callers from passing the options at all",
         "It makes the options' types checked at runtime"], 0,
        "Imagine a new option is inserted between test_size and shuffle in the next release.",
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
        ["A list default would be one object shared by every instance (the mutable default trap), so dataclasses refuse it; use `field(default_factory=list)`",
         "Dataclass fields can't have default values at all",
         "list is not a valid type hint for a dataclass field",
         "The default must be written as `list()` instead of `[]`"], 0,
        "Think of `def __init__(self, layers=[])`, which the dataclass would generate.",
        "A dataclass writes __init__ for you with your defaults, so a [] default would be shared by every Config. Python raises "
        "'mutable default <class 'list'> for field layers is not allowed: use default_factory'. default_factory=list is called per instance, so each gets a fresh list. "
        "`list()` as the default would still be evaluated once and is equally wrong.",
        topic="mutable-default", level=3),
    mcq("`clean = preprocess(raw)`, where preprocess calls `df.dropna(inplace=True)` and sets `df[\"age\"] = ...` on its parameter. Afterwards `raw` has changed too. Why, and what's the usual fix?",
        ["df and raw are the same DataFrame object; start with `df = df.copy()` (or avoid in-place steps) and return the new frame",
         "Pandas always writes changes back to the variable it was loaded into",
         "inplace=True makes the change global to every DataFrame in the program",
         "Functions receive a copy, but returning it overwrites the original"], 0,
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
        ["It should be a function that takes two tensors and returns a tensor",
         "It is a tensor holding three values",
         "loss_fn will be called with a list of two tensors",
         "Python will check that loss_fn has exactly two parameters when it's passed"], 0,
        "Read it as Callable[[argument types], return type].",
        "`Callable[[A, B], R]` describes a function shape: arguments A and B, result R. It lets mypy flag passing a function with the wrong arity or a plain number. "
        "Like every hint, it is not checked at runtime.",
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
       "Parentheses after the decorator name mean a call happens first.",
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
        "A lambda body must be a single expression, something that produces a value.",
        "Expressions (calls, arithmetic, `a if c else b`, comprehensions) are allowed; statements (try, for, plain assignment, return) are not. "
        "Once you need a statement, write a def: it also gets a real name in tracebacks.",
        topic="first-class", level=3),
    fill("Inside a decorator, writing `@functools.____(func)` above `def wrapper` copies `__name__` and `__doc__` from func onto the wrapper.",
         "wraps",
         "The decorator that 'wraps' the wrapper with the original's metadata.",
         "Without it every decorated function is called 'wrapper' in logs, tracebacks and help(). wraps also sets `wrapper.__wrapped__`, "
         "which tools like inspect.signature follow to show the real parameters.",
         topic="functools", level=3),
    tf("With `lr_fn = functools.partial(step, lr=0.1)`, the call `lr_fn(x, lr=0.5)` still uses lr=0.1, because partial locks its keyword arguments.", False,
       "partial's stored keywords act like new defaults.",
       "Keywords given at call time override the ones stored in the partial, so step runs with lr=0.5. (`lr_fn.keywords` still shows {'lr': 0.1}.) "
       "Positional arguments are different: they're prepended, so you can't override them by position.",
       topic="functools", level=3),
    mcq("`def log(msg, when=datetime.now()):` is used all day in a server. Every log line shows the same timestamp. Why?",
        ["The default is evaluated once, when the def runs at import time, and that one datetime is reused",
         "datetime.now() is cached by Python for performance",
         "The server's clock stopped when the module was imported",
         "Default arguments are re-evaluated, but only once per minute"], 0,
        "When exactly does the expression after `=` in a def line run?",
        "Default expressions run once, at definition time, exactly like the mutable default trap but with a value that should have been fresh. "
        "Fix: `when=None` and `when = when or datetime.now()` (or `if when is None`). The same bug hits `run_id=uuid4()` and `seed=random.random()` defaults.",
        topic="arguments", level=3),
    mcq("You give a PyTorch DataLoader (batch_size=32) a custom `collate_fn`. What does the DataLoader pass to it?",
        ["A list of 32 samples, each exactly as your dataset's __getitem__ returned it; collate_fn must combine them into one batch",
         "One sample at a time, 32 times",
         "An already-stacked tensor of shape (32, ...)",
         "The whole dataset, so it can choose the batch"], 0,
        "What would the default collate need to do with variable-length sentences?",
        "collate_fn is a callback with one job: list of samples in, batch out. The common reason to write one is padding variable-length token sequences, "
        "which the default (torch.stack under the hood) can't do. It must be a top-level function (or a partial of one) if num_workers > 0, since workers may need to pickle it.",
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
         "One of POSITIONAL_ONLY, POSITIONAL_OR_KEYWORD, VAR_POSITIONAL, KEYWORD_ONLY, VAR_KEYWORD.",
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
        ["FastAPI reads the annotations at runtime (they're stored on the function) and validates the input itself, using Pydantic",
         "FastAPI switches on a hidden interpreter mode that enforces hints",
         "The hint makes Python convert 'abc' to an int and that fails",
         "uvicorn compiles the app with mypy before starting"], 0,
        "Where are annotations kept after the def runs?",
        "Annotations are just data on the function (`__annotations__`, read via typing.get_type_hints). Libraries are free to act on that data: FastAPI and Pydantic "
        "build validators from it. The interpreter still ignores them, so calling the same function directly with 'abc' won't fail on its own.",
        analogy="Like a DTO with validation decorators in NestJS: the framework, not the language, rejects the bad request.",
        topic="hints-docs", level=4),
    mcq("Inside `def setup():` you create `model` and return `on_step = lambda: log(model.training)`, which goes into a long-lived callbacks list. Later you drop every other reference to the model, but its GPU memory is never freed. Why?",
        ["The lambda's closure cell still references model, so the object stays alive as long as on_step does",
         "Lambdas copy the entire model into themselves when they're created",
         "GPU memory can never be freed in Python",
         "The model is stored in a global variable by the lambda"], 0,
        "What does `on_step.__closure__` hold?",
        "A closure keeps the variables it uses alive, and that keeps the objects they point at alive. Capturing a model, a big dataset or a tensor in a callback "
        "is a classic memory leak in notebooks and long training jobs. Capture only what you need (e.g. a name or a weakref), or remove the callback when done.",
        topic="closures", level=4),
    mcq("A `@timed` decorator measures `time.perf_counter()` before and after a GPU training step and reports 0.3 ms, although the step clearly takes about 50 ms. Why?",
        ["CUDA work is queued asynchronously, so the call returns before the GPU finishes; call torch.cuda.synchronize() before reading the end time",
         "perf_counter can't measure anything shorter than one second",
         "The decorator runs at definition time, so it timed the def, not the call",
         "functools.wraps was missing, so the wrong function was timed"], 0,
        "Did the Python call wait for the GPU kernels to finish?",
        "PyTorch launches GPU kernels and returns at once; Python only waits when something needs the result (like loss.item()). A wrapper that times "
        "the call measures the launch, not the work. Synchronise first (or use torch.cuda.Event timers). The decorator itself was fine.",
        diagram="""
 CPU: |launch|-> returns (0.3 ms)
 GPU:    |=========== kernels ===========| (50 ms)
          ^ synchronize() waits for this end
""",
        topic="decorators", level=4),
    tf("`**kwargs` keeps the order in which the caller wrote the keyword arguments, so `f(z=1, a=2)` gives `['z', 'a']` from `list(kwargs)`.", True,
       "Dicts have kept insertion order since Python 3.7.",
       "PEP 468 (Python 3.6) guarantees kwargs preserves the call order. Code that builds an ordered structure from keywords, such as "
       "`nn.Sequential(OrderedDict(...))`-style helpers or a CLI that prints options in the order given, can rely on it.",
       topic="args-kwargs", level=4),
    mcq("On Python 3.13 this prints `NameError: name 'k' is not defined`. Why does defining the class fail?",
        ["The comprehension body runs in its own scope, and a class body is not an enclosing scope for it, so k can't be found",
         "Class variables can only be read after the class is fully defined, so `range(3)` fails too",
         "Comprehensions can't use variables at all; only the loop variable",
         "k must be written as `self.k` inside a class body"], 0,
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
        ["So the loop can finish the epoch cleanly and the other callbacks (checkpointing, logging, LR scheduler) still run before stopping",
         "Because callbacks are not allowed to raise exceptions in Python",
         "Setting an attribute is much faster than raising",
         "Because an exception inside a callback would restart training from epoch 0"], 0,
        "Think about the checkpoint callback that runs after early stopping in the same epoch.",
        "A raised exception unwinds out of the loop at once, skipping every callback after the current one, so the best checkpoint or final metrics may never be saved. "
        "A flag is a message to the loop owner, who stops at a safe point. Same idea as a graceful shutdown signal versus killing a process.",
        analogy="Like a server finishing in-flight requests after SIGTERM instead of being hit with kill -9.",
        topic="callbacks", level=4),
    mcq("A subclass writes `def __init__(self, *args, **kwargs): super().__init__(*args, **kwargs)` to pass everything to its parent. What is the main cost of this style?",
        ["The subclass's real signature is hidden: IDEs and help() show (*args, **kwargs), and a typo like `lerning_rate=` is only caught when the parent rejects it",
         "It copies every argument, doubling memory use",
         "It stops the parent's __init__ from running",
         "It is a SyntaxError when the parent has keyword-only parameters"], 0,
        "What does autocomplete show for the subclass now?",
        "Forwarding keeps the subclass in sync with the parent when the parent gains parameters, which is why it's common in framework code. The price is "
        "discoverability: no autocomplete, no type checking on those arguments, and errors point at the parent. Listing the important parameters explicitly "
        "and forwarding only the rest is a common middle ground.",
        topic="args-kwargs", level=4),
    mcq("A recursive `walk(node)` hits RecursionError at a depth of about 1000. After you add a logging decorator (a wrapper using functools.wraps) to walk, it fails at about 500. Why?",
        ["Each recursive call now goes through the wrapper too, so every level uses two Python frames against the same limit",
         "functools.wraps lowers sys.getrecursionlimit() to 500",
         "Logging writes to the stack and fills it twice as fast",
         "The decorator makes walk call itself twice per level"], 0,
        "The name walk inside the body now refers to what?",
        "After decoration, the global name walk is the wrapper, so the recursive call goes wrapper -> walk -> wrapper -> walk... The recursion limit counts frames, "
        "not logical levels, so the usable depth halves (measured: 998 vs 498 on Python 3.13). Stacking more decorators shrinks it further.",
        diagram="""
 without: walk -> walk -> walk ...        1 frame/level
 with:    wrapper -> walk -> wrapper ...  2 frames/level
""",
        topic="recursion", level=4),
]
