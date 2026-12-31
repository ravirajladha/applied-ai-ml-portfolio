from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-basics"

TOPICS = [
    ("running", "Running Python: script, REPL, notebook"),
    ("print", "print(): sep, end, file, flush"),
    ("comments", "Comments and docstrings"),
    ("indentation", "Indentation and blocks"),
    ("arithmetic", "Arithmetic operators"),
    ("precedence", "Operator precedence"),
    ("input", "Reading input with input()"),
    ("introspection", "help(), dir(), type()"),
    ("execution", "How Python executes code"),
    ("line-structure", "Lines and statements: continuation, semicolons, pass"),
    ("cli-args", "Command-line arguments: sys.argv, argparse, exit codes"),
]

LESSONS = {
    "running": lesson(
        "There are three everyday ways to run Python: a script, the interactive prompt and a notebook. "
        "Knowing how each behaves saves a lot of confusion about what ran and what is still in memory.",
        ["A script is a text file ending in `.py`; the terminal command `python hello.py` runs it from the top line to the bottom.",
         "The REPL (the `>>>` prompt you get by typing `python`) reads one statement, runs it, shows the result and waits for the next.",
         "A Jupyter notebook is an `.ipynb` file made of cells; its kernel is one Python process that runs the cells and remembers their variables.",
         "The REPL and a notebook display the value of the last expression by themselves; a script shows nothing unless you call `print`.",
         "Python sets `__name__` to `\"__main__\"` in the file you run directly and to the module's name when the file is imported, "
         "so code under `if __name__ == \"__main__\":` is skipped on import."],
        example="""
# tools.py
def double(x):
    return x * 2

if __name__ == "__main__":
    print(double(21))

# python tools.py       -> prints 42
# import tools          -> prints nothing,
#                          tools.double is ready to use
""",
        lang="text",
        trap="Deleting a notebook cell does not delete its variables: the kernel still holds them, so later cells "
             "keep working until a restart. Use Restart and Run All to check the notebook really works from top to bottom."),

    "print": lesson(
        "`print` is how a program shows you what it is doing, from a first hello to the loss of every training step. "
        "Four small options control exactly what appears.",
        ["`print` turns each value into text and writes them on one line; you can pass several values of any type, separated by commas.",
         "`sep` is the text placed between the values and defaults to one space; `sep=\"\"` joins them with nothing in between.",
         "`end` is the text written after the last value and defaults to a newline, so a bare `print()` gives one empty line.",
         "A star unpacks a list into separate values: `print(*items)` prints the items without brackets or commas.",
         "`print` only shows text and returns `None`; `file=` picks where the text goes and `flush=True` pushes it out at once."],
        example="""
print("score", 91, True)        # score 91 True
print(4, 5, 6, sep="-")         # 4-5-6
print("Namaste", end=" ")
print("India")                  # Namaste India
runs = [4, 6, 1]
print(*runs, sep=", ")          # 4, 6, 1
r = print("ok")                 # ok
print(r)                        # None
""",
        trap="`x = print(\"hi\")` does not store the text: `print` returns `None`, so `x` is `None`. "
             "To keep text in a variable, build the string itself, for example with an f-string."),

    "comments": lesson(
        "Comments and docstrings are notes for people. Python skips comments completely, but it keeps docstrings, "
        "and tools such as `help` read them.",
        ["A comment starts with `#` and runs to the end of that line; Python ignores it when the code runs.",
         "A `#` inside quotes is ordinary text, not a comment, so `\"#1\"` is a normal string.",
         "Python has no block comment like `/* ... */`; to comment out several lines, put `#` at the start of each one.",
         "A docstring is a string written as the first statement of a function, class or module; Python stores it in the object's `__doc__`.",
         "A useful comment explains why the code does something; repeating what the line already says adds nothing."],
        example="""
def area(w, h):
    \"\"\"Return the area of a rectangle.\"\"\"
    return w * h      # Python ignores this note

print(area(3, 4))     # 12
print(area.__doc__)   # Return the area of a rectangle.
print("#tag")         # #tag
""",
        trap="A triple-quoted string in the middle of code is not a comment. Python still builds the string and throws "
             "it away, and it must be indented correctly like any other statement."),

    "indentation": lesson(
        "Python uses indentation, the spaces at the start of a line, to decide which lines belong together. "
        "Other languages use braces; here the spacing itself is the structure.",
        ["A line ending in a colon, such as `if x > 0:`, opens a block, and the block needs at least one line indented further.",
         "All lines of one block must be indented by the same amount; the style guide PEP 8 recommends 4 spaces per level.",
         "The block ends at the first line that goes back to the earlier indentation; that line runs whether or not the `if` was true.",
         "An `else:` lines up with the `if` it belongs to, and its own block is indented under it.",
         "Indentation that fits no block raises `IndentationError`, and mixing tabs with spaces in a block can raise `TabError`; "
         "both are found before any line runs."],
        example="""
marks = 35
if marks >= 40:
    print("pass")       # in the if block: skipped
    print("well done")  # in the if block: skipped
else:
    print("fail")       # fail
print("checked")        # checked (always runs)
""",
        trap="One wrong indent changes the meaning without any error. A line you meant to keep inside the `if` but "
             "wrote at the outer level runs every time, even when the condition is false."),

    "arithmetic": lesson(
        "Python works as a calculator, but its three division operators and the power operator have rules that "
        "surprise people coming from school maths or from other languages.",
        ["`/` is true division and always gives a float, even when the answer is whole: `9 / 3` is `3.0`.",
         "`//` is floor division, which rounds down to the whole number below; `%` gives the remainder, so `17 // 5` is `3` and `17 % 5` is `2`.",
         "`**` is power: `2 ** 3` is `8`, a negative power gives a fraction and a power of `0.5` gives a square root.",
         "With a negative number `//` still rounds down, toward minus infinity, and `%` takes the sign of the number on its right.",
         "`%` wraps a count around like a clock, and `(n + size - 1) // size` counts batches including a smaller last one."],
        example="""
print(9 / 3)              # 3.0
print(23 // 5, 23 % 5)    # 4 3
print(-9 // 2, -9 % 4)    # -5 3
print(int(-9 / 2))        # -4 (int() cuts toward zero)
print(3 ** 2, 9 ** 0.5)   # 9 3.0
print(5 ^ 1)              # 4 (XOR, not power)
print((23 + 5 - 1) // 5)  # 5 batches of up to 5
""",
        trap="`^` is not power. It is bitwise XOR, which compares the bits of two integers, so `5 ^ 1` is `4`. "
             "Always write a power with `**`."),

    "precedence": lesson(
        "When one line has several operators, Python follows fixed rules about which goes first. "
        "Knowing them lets you read an expression correctly and see where brackets are needed.",
        ["Brackets go first, then `**`, then `*`, `/`, `//` and `%`, then `+` and `-`; so `1 + 2 * 5` is `11`.",
         "`*`, `/`, `//` and `%` share one level, as do `+` and `-`; operators on the same level run left to right.",
         "`**` is the exception: it runs right to left, so `3 ** 2 ** 2` means `3 ** (2 ** 2)`.",
         "`**` binds tighter than a minus sign on its left, so `-3 ** 2` means `-(3 ** 2)`.",
         "Comparisons such as `==` come after all arithmetic, and `not` comes after comparisons: `not a == b` means `not (a == b)`."],
        example="""
print(1 + 2 * 5)        # 11
print((1 + 2) * 5)      # 15
print(20 - 8 - 2)       # 10 (left to right)
print(8 % 3 * 2)        # 4  (same level: left to right)
print(3 ** 2 ** 2)      # 81 (right to left)
print(-3 ** 2)          # -9
print((-3) ** 2)        # 9
print(not 2 == 3)       # True
""",
        trap="`a + b / 2` divides only `b`, so it is not the average of `a` and `b`. Division goes before addition; "
             "write `(a + b) / 2`. When in doubt, add brackets."),

    "input": lesson(
        "`input` lets a program ask the person at the keyboard a question. What it hands back is always text, "
        "which is the one fact to remember.",
        ["`input(\"Name: \")` shows the prompt, pauses the program until the user presses Enter, then returns what was typed.",
         "The result is always a `str`, even when the user types digits, and it does not include the newline from the Enter key.",
         "Convert the text before doing maths: `int(text)` for whole numbers, `float(text)` for decimals.",
         "`int` raises `ValueError` when the text is not a whole number, for example `int(\"ten\")`.",
         "For several values on one line, `text.split()` cuts the line at spaces into a list of strings; convert each piece separately."],
        example="""
import io, sys
sys.stdin = io.StringIO("25\\n")   # as if the user typed 25
age = input()
sys.stdin = sys.__stdin__
print(type(age).__name__)   # str
print(age * 2)              # 2525 (text repeated)
print(int(age) * 2)         # 50
print("7 8".split())        # ['7', '8']
""",
        trap="Using the result as a number without converting it. Adding an `int` to the text raises `TypeError`, and "
             "`*` silently repeats the text instead of multiplying."),

    "introspection": lesson(
        "Python can describe itself. Three built-in functions tell you what an object is, what it can do and how "
        "to use it, without leaving your prompt or notebook.",
        ["`type(x)` tells you the class of an object, for example `<class 'float'>` for `3.5`.",
         "`dir(x)` returns a list of the names of the attributes and methods available on `x`.",
         "`help(x)` shows the documentation of `x`: what it does and how to call it. In Jupyter, `x?` shows the same kind of help.",
         "Names in `dir` with double underscores, such as `__len__`, are special methods that Python calls for you: `len(s)` calls `s.__len__()`.",
         "Functions are objects too, so `type` works on them: a built-in such as `len` reports `builtin_function_or_method`."],
        example="""
print(type(3.5))                 # <class 'float'>
names = dir("abc")
print("upper" in names)          # True
print("__len__" in names)        # True
print("abc".__len__())           # 3
public = [n for n in names if not n.startswith("_")]
print(public[:2])        # ['capitalize', 'casefold']
print(callable(len), callable(3))  # True False
""",
        trap="`dir(x)` gives only names, as strings. It does not say what each one does. Pick a name from the list "
             "and pass the real attribute to `help`, as in `help(str.upper)`."),

    "execution": lesson(
        "Python runs your source file directly, but it still checks the whole file before the first line runs. "
        "That explains which errors appear at once and which appear only later.",
        ["You run a `.py` file with the `python` program; there is no separate build step that you run yourself.",
         "Python first compiles the whole file to bytecode, a simpler internal form, and then runs that from top to bottom, one statement at a time.",
         "A `def` is a statement that runs like any other: it creates the function and binds its name at that moment, so a call must come after it.",
         "A second `def` with the same name replaces the first, because the name can point to only one function.",
         "A runtime error such as `NameError` or `ZeroDivisionError` stops the program at that line; the output of earlier lines has already appeared."],
        example="""
print("start")              # start
try:
    print(area(2))          # area does not exist yet
except NameError:
    print("NameError")      # NameError
def area(side):
    return side * side
print(area(2))              # 4
""",
        trap="A `SyntaxError` anywhere in the file means nothing runs, not even the lines above it. A wrong name is "
             "different: it raises `NameError` only when that line is reached, so a typo inside a function hides until the call."),

    "line-structure": lesson(
        "Python normally reads one statement per line. A few simple rules cover long lines, two statements on one "
        "line and blocks that are still empty.",
        ["Each statement normally sits on its own line, and the end of the line ends the statement; no semicolon is needed.",
         "While a bracket `(`, `[` or `{` is open, Python keeps reading the same statement on the next lines, so long expressions go inside brackets.",
         "A semicolon may separate two statements on one line, as in `a = 1; b = 2`; one at the end of a line is allowed but does nothing.",
         "`pass` is a statement that does nothing; use it where Python needs a statement, such as the body of a function you will write later.",
         "A backslash at the end of a line also continues it, but brackets are safer because a space after the backslash breaks it."],
        example="""
prices = [
    120,
    80,
]
a = 1; b = 2
def todo():
    pass                    # empty body for now
lr = 0.01,                  # note the trailing comma
print(sum(prices), a + b)   # 200 3
print(type(lr).__name__)    # tuple
""",
        trap="A comma left at the end of an assignment, as in `lr = 0.01,`, makes a one-item tuple `(0.01,)` instead "
             "of a number. Nothing fails on that line; the error comes later, when `lr` is used in maths."),

    "cli-args": lesson(
        "Command-line arguments let you rerun the same script with different settings, such as a file name or the "
        "number of epochs, without editing the code.",
        ["The words typed after the script name, as in `python train.py --epochs 5`, are handed to the script as command-line arguments.",
         "`sys.argv` is a list holding those words: `sys.argv[0]` is the script name and the arguments start at `sys.argv[1]`.",
         "Every item in `sys.argv` is a `str`, even when it looks like a number, so convert it with `int` or `float` before doing maths.",
         "The standard-library module `argparse` handles named options such as `--lr 0.01`: it converts values with `type=`, "
         "fills in `default=` and builds a `--help` message.",
         "A script ends with an exit code: `0` means success and any other number means failure; `sys.exit(1)` ends it with code 1."],
        example="""
import sys
# what `python train.py --epochs 5` gives
sys.argv = ["train.py", "--epochs", "5"]
print(sys.argv[0])            # train.py
print(sys.argv[1:])           # ['--epochs', '5']
print(sys.argv[2] * 2)        # 55 (text repeated)
print(int(sys.argv[2]) * 2)   # 10
""",
        trap="Forgetting that arguments arrive as text. `sys.argv[2] * 2` gives `'55'`, not `10`, and an `argparse` "
             "option without `type=` is also a `str`. Convert first, or pass `type=int`."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ L1
    mcq("What is the Python REPL?",
        ["A prompt that runs each line as you type it",
         "A tool that turns .py files into .exe files",
         "A text editor that is installed with Python",
         "A command that installs Python packages"], 0,
        "REPL is short for four steps: Read, Eval, Print, Loop.",
        "You get the REPL by typing `python` with no file. It's a live playground: type an expression, see the answer immediately.",
        analogy="Like the browser DevTools console for JavaScript.",
        topic="running", level=1),
    mcq("You saved your code in a file called hello.py. Which terminal command runs it?",
        ["python hello.py", "run hello.py", "python -run hello", "exec hello.py"], 0,
        "Name the program first, then the file you want it to run.",
        "`python hello.py` starts the Python interpreter and runs the file from top to bottom.",
        analogy="Same shape as `node app.js`.",
        topic="running", level=1),
    tf("In a Jupyter notebook, a cell whose last line is just the expression `2 + 3` shows nothing unless you call print().", False,
       "Does a notebook treat the last line of a cell like a line in a script?",
       "Notebooks (and the REPL) display the value of the last expression in a cell, so 5 appears without print(). A script shows nothing unless you call print().",
       topic="running", level=1),
    out('print("a", "b", "c")',
        ["a b c", "abc", "a,b,c", "('a', 'b', 'c')"], 0,
        "What does print put between values by default?",
        "print separates its arguments with a single space by default (sep=' ').",
        topic="print", level=1),
    out('print("Hi", end="!")\nprint("There")',
        ["Hi!There", "Hi!\nThere", "Hi There!", "Hi\n!There"], 0,
        "end replaces what print normally adds at the very end.",
        "Normally print ends with a newline. end='!' puts '!' there instead, so the next print continues on the same line.",
        topic="print", level=1),
    out('print("A")\nprint()\nprint("B")',
        ["A\n\nB", "A\nB", "A B", "A\nNone\nB"], 0,
        "print() with nothing inside still prints its ending.",
        "An empty print() outputs just the newline, giving a blank line between A and B.",
        topic="print", level=1),
    tf("print('Hello') and print(\"Hello\") produce exactly the same output.", True,
       "What are the quotes for: part of the text, or marks around it?",
       "Single and double quotes both make a str. Pick one style; switch when the text itself contains a quote.",
       topic="print", level=1),
    mcq("What happens when Python runs this line?",
        ["It sets x to 5 and ignores the rest",
         "It sets x to 5 and prints the rest",
         "It sets x to '5  # set x to five'",
         "It raises a SyntaxError at the #"], 0,
        "Who is the text after a # written for?",
        "Everything from # to the end of the line is a comment. Python only runs `x = 5`.",
        code='x = 5  # set x to five',
        topic="comments", level=1),
    tf("Python has a block-comment syntax like /* ... */ from Java and JavaScript.", False,
       "Think about which single symbol Python uses for comments.",
       "Python only has # line comments. For several lines, put # on each line (editors do this with Ctrl+/).",
       topic="comments", level=1),
    mcq("How much indentation does the official Python style guide (PEP 8) recommend per level?",
        ["4 spaces", "2 spaces", "1 tab", "8 spaces"], 0,
        "PEP 8 is Python's shared style guide, like a team's lint config.",
        "PEP 8 recommends 4 spaces per indentation level. Editors usually insert 4 spaces when you press Tab in a .py file.",
        topic="indentation", level=1),
    out('if True:\n    print("yes")\nprint("done")',
        ["yes\ndone", "yes", "done", "IndentationError"], 0,
        "Which lines belong to the if, and which line is back at the left edge?",
        "print('yes') is inside the if (indented) and runs because the condition is True; print('done') is outside and always runs.",
        diagram="""
if True:            <- block starts after the colon
    print("yes")    <- indented: inside the if
print("done")       <- back at column 0: outside
""",
        topic="indentation", level=1),
    out('print(10 / 5)',
        ["2.0", "2", "2.5", "0.5"], 0,
        "What type does the / operator always give back?",
        "The / operator always returns a float in Python 3, even when the division comes out even.",
        topic="arithmetic", level=1),
    out('print(10 % 3)',
        ["1", "3", "3.33", "0"], 0,
        "% gives what's left over.",
        "10 divided by 3 is 3 with remainder 1. % returns the remainder.",
        analogy="Like sharing 10 sweets among 3 kids: each gets 3, 1 is left over.",
        topic="arithmetic", level=1),
    out('print(2 + 3 * 4)',
        ["14", "20", "24", "9"], 0,
        "Same order of operations as school maths.",
        "Multiplication happens before addition: 3 * 4 = 12, then 2 + 12 = 14.",
        topic="precedence", level=1),
    out('print((2 + 3) * 4)',
        ["20", "14", "24", "9"], 0,
        "Parentheses go first.",
        "The brackets force 2 + 3 = 5 first, then 5 * 4 = 20.",
        topic="precedence", level=1),
    mcq("A user types 42 when your program calls input(). What type of value does input() give back?",
        ["A str, e.g. '42'",
         "An int, e.g. 42",
         "A float, e.g. 42.0",
         "Whichever type fits"], 0,
        "input() can't know whether you wanted text or a number.",
        "input() always returns a string, here '42'. Convert it yourself with int() or float() if you need a number.",
        topic="input", level=1),
    fill("The built-in function that shows the documentation for any object is ____.", "help",
         "Its name is what you'd ask for when stuck.",
         "help(print) shows print's signature and description. In a notebook you can also type print? and run the cell.",
         topic="introspection", level=1),
    mcq("Which statement best describes how you run Python code?",
        ["You run the source file with python",
         "You compile it to an .exe first, as in C",
         "You compile it with javac first, as in Java",
         "You open the source file in a web browser"], 0,
        "Think of `node app.js` compared with `javac` + `java`.",
        "Python is used like an interpreted language: `python file.py` runs the source, with no separate build step for you to run. (Under the hood Python compiles it to bytecode automatically.)",
        topic="execution", level=1),

    # ------------------------------------------------------------------ L2
    out('print(1, 2, 3, sep="")',
        ["123", "1 2 3", "1,2,3", "(1, 2, 3)"], 0,
        "sep is the glue between the values.",
        "sep='' means nothing goes between the values, so they are printed back to back.",
        topic="print", level=2),
    out('print("a", "b", sep=", ", end=".\\n")\nprint("c")',
        ["a, b.\nc", "a, b\n.c", "a b.\nc", "a, b, .\nc"], 0,
        "sep goes between values, end goes after the last one.",
        "sep=', ' joins a and b, then end='.\\n' adds a full stop and a newline, so c starts on the next line.",
        topic="print", level=2),
    out('nums = [1, 2, 3]\nprint(*nums, sep="|")',
        ["1|2|3", "[1, 2, 3]", "[1|2|3]", "|1|2|3|"], 0,
        "The * spreads the list out into separate arguments.",
        "print(*nums) is the same as print(1, 2, 3). With sep='|' you get 1|2|3.",
        analogy="Like the JavaScript spread operator: console.log(...nums).",
        topic="print", level=2),
    out('x = print("hi")\nprint(x)',
        ["hi\nNone", "hi\nhi", "None", "hi"], 0,
        "print shows something on the screen, but what does it give back?",
        "print returns None. The first line shows 'hi' and stores None in x; the second line prints None.",
        topic="print", level=2),
    out('print(-7 // 2)',
        ["-4", "-3", "-3.5", "-3.0"], 0,
        "// rounds down, and 'down' means toward minus infinity.",
        "-7 / 2 is -3.5; floor division rounds it down to -4. Java and C would truncate to -3.",
        diagram="""
   -4      -3.5     -3
  --|-------*-------|--->
  floor     |     truncate
  (Python)  |     (Java/C)
""",
        topic="arithmetic", level=2),
    out('print(-7 % 3)',
        ["2", "-1", "1", "-2"], 0,
        "In Python the remainder has the same sign as the number you divide BY.",
        "-7 // 3 is -3 (floor), and -3 * 3 + 2 == -7, so -7 % 3 is 2. JavaScript's -7 % 3 gives -1.",
        topic="arithmetic", level=2),
    out('print(type(10 // 2), type(10 / 2))',
        ["<class 'int'> <class 'float'>", "<class 'int'> <class 'int'>",
         "<class 'float'> <class 'float'>", "<class 'float'> <class 'int'>"], 0,
        "Only one of these operators always returns a float.",
        "10 // 2 on two ints stays an int (5); 10 / 2 is always a float (5.0).",
        topic="arithmetic", level=2),
    out('print(2 ** -1, 4 ** 0.5)',
        ["0.5 2.0", "-2 2.0", "0.5 2", "ValueError"], 0,
        "A negative power means 'one over'; a power of 0.5 is a square root.",
        "2 ** -1 = 1/2 = 0.5, and 4 ** 0.5 = sqrt(4) = 2.0 (a float, because the exponent is a float).",
        topic="arithmetic", level=2),
    out('print(2 ** 3 ** 2)',
        ["512", "64", "18", "36"], 0,
        "With ** Python works from the right.",
        "** is right-associative: 2 ** (3 ** 2) = 2 ** 9 = 512, not (2 ** 3) ** 2 = 64.",
        topic="precedence", level=2),
    out('print(-2 ** 2)',
        ["-4", "4", "-2", "SyntaxError"], 0,
        "Which binds tighter: the minus sign or the power?",
        "** binds before the unary minus, so this is -(2 ** 2) = -4. Write (-2) ** 2 to get 4.",
        topic="precedence", level=2),
    out('print(not 1 == 2)',
        ["True", "False", "TypeError", "-1"], 0,
        "Does `not` apply to 1, or to the whole comparison?",
        "`not` has lower precedence than ==, so this is not (1 == 2) = not False = True.",
        topic="precedence", level=2),
    out('print(7 // 2 * 2 + 7 % 2)',
        ["7", "8", "6", "7.0"], 0,
        "//, * and % have the same precedence and go left to right; + comes last.",
        "(7 // 2) * 2 = 6 and 7 % 2 = 1, so 6 + 1 = 7. This is the identity a == (a // b) * b + a % b.",
        topic="precedence", level=2),
    out('age = "30"      # this is what input() gives you\nprint(age + 1)',
        ["TypeError", "31", "301", "ValueError"], 0,
        "What is the type of age?",
        "input() returns text, and Python won't add a str and an int. Convert first: int(age) + 1.",
        topic="input", level=2),
    mcq("You want the user's age as a number you can do maths with. Which line is correct?",
        ['age = int(input("Age: "))', 'age = input(int("Age: "))',
         'age = input("Age: ", type=int)', 'age = int.input("Age: ")'], 0,
        "Get the text first, then convert it.",
        "input() returns a str; wrapping it in int() converts it. int('Age: ') would try to convert the prompt itself and fail.",
        topic="input", level=2),
    out('x = 5\nif x > 10:\n    print("big")\n    print("really")\nprint("end")',
        ["end", "really\nend", "big\nreally\nend", "IndentationError"], 0,
        "Both indented lines belong to the same block.",
        "x > 10 is False, so the whole indented block (both prints) is skipped. Only the unindented print runs.",
        topic="indentation", level=2),
    out('if True:\n    x = 1\n  y = 2\nprint(x)',
        ["IndentationError", "1", "SyntaxError", "NameError"], 0,
        "Python compares each line's indentation with the blocks it has already opened.",
        "Line 3 is indented 2 spaces, which matches no open block (0 or 4), so the file fails with IndentationError before anything runs.",
        topic="indentation", level=2),
    tf("In Python 3, indenting some lines with tabs and others with spaces in the same block can raise TabError.", True,
       "Python refuses to guess how wide a tab is.",
       "Python 3 raises TabError when tabs and spaces are mixed inconsistently. Configure your editor to insert spaces.",
       topic="indentation", level=2),
    mcq("What is a docstring?",
        ["A string at the start of a function, class or module",
         "A comment that starts with two # signs in a row",
         "A string that takes up more than one line of code",
         "A text file that describes how to use a package"], 0,
        "It's what help() shows you.",
        "A string literal as the first statement becomes the object's __doc__, which help() displays. Usually written with triple quotes.",
        analogy="Like a JSDoc / Javadoc comment, except Python keeps it at runtime.",
        topic="comments", level=2),
    out('def add(a, b):\n    """Add two numbers."""\n    return a + b\n\nprint(add.__doc__)',
        ["Add two numbers.", "None", '"""Add two numbers."""', "add(a, b)"], 0,
        "The docstring is stored on the function.",
        "The first string in the function body is saved as add.__doc__, without the quotes.",
        topic="comments", level=2),
    mcq("What does dir(x) give you?",
        ["The names of x's attributes and methods",
         "The path of the folder that x was saved in",
         "The documentation text written for x",
         "The class of x and all of its parents"], 0,
        "How would the results of dir('') and dir([]) differ?",
        "dir(x) returns a sorted list of names, e.g. dir('') includes 'upper' and 'split'. help() explains them; type() gives the class.",
        topic="introspection", level=2),
    out('print(type(print))',
        ["<class 'builtin_function_or_method'>", "<class 'function'>", "<class 'NoneType'>", "<class 'print'>"], 0,
        "print is written in C, not in Python.",
        "Functions built into CPython (written in C) have type builtin_function_or_method; functions you write with def have type function.",
        topic="introspection", level=2),
    mcq("What is `__name__` set to inside a file you run directly with `python app.py`?",
        ['"__main__"', '"app"', '"app.py"', "None"], 0,
        "This is what `if __name__ == ...` checks.",
        "The file you run gets __name__ == '__main__'. When the same file is imported, __name__ is the module name ('app'), so the guarded block doesn't run.",
        analogy="Like Java's public static void main: the entry point only when launched directly.",
        topic="running", level=2),

    # ------------------------------------------------------------------ L3
    out('print(round(2.5), round(3.5), round(-0.5))',
        ["2 4 0", "3 4 -1", "3 4 0", "2 3 -1"], 0,
        "Python rounds exact halves to the nearest EVEN number.",
        "round() uses banker's rounding: 2.5 -> 2, 3.5 -> 4, -0.5 -> 0. This avoids a bias upward when rounding many values.",
        topic="arithmetic", level=3),
    out('print(divmod(-7, 2))',
        ["(-4, 1)", "(-3, -1)", "(-4, -1)", "(-3, 1)"], 0,
        "divmod(a, b) returns (a // b, a % b).",
        "-7 // 2 is -4 (floor) and -7 % 2 is 1; check: -4 * 2 + 1 == -7.",
        topic="arithmetic", level=3),
    out('print(7.0 // 2, 7 % 2.5)',
        ["3.0 2.0", "3 2", "3.5 2.0", "3.0 2"], 0,
        "If either side is a float, the result is a float.",
        "Floor division with a float gives a float (3.0), and 7 % 2.5 is 2.0 because 2 * 2.5 = 5 and 7 - 5 = 2.",
        topic="arithmetic", level=3),
    out('print(2 ** 100)',
        ["1267650600228229401496703205376", "1.2676506002282294e+30", "OverflowError", "0"], 0,
        "Python ints don't have a fixed size.",
        "Python ints grow as needed (arbitrary precision), so the exact value prints. Java's long would overflow; a float would lose digits.",
        topic="arithmetic", level=3),
    out('print(0 ** 0, 0.0 ** 0)',
        ["1 1.0", "0 0.0", "ZeroDivisionError", "1 0.0"], 0,
        "Anything to the power 0 is...",
        "Python follows the usual convention 0 ** 0 == 1 (and 1.0 for floats). Only negative powers of 0 raise ZeroDivisionError.",
        topic="arithmetic", level=3),
    out('print(1 < 3 > 2, (5 > 4) > 3)',
        ["True False", "False False", "True True", "False True"], 0,
        "Python chains comparisons without brackets, but brackets change the meaning.",
        "1 < 3 > 2 means (1 < 3) and (3 > 2) = True. (5 > 4) > 3 is True > 3, i.e. 1 > 3 = False.",
        topic="precedence", level=3),
    out('print(True + True * 2)',
        ["3", "True", "2", "TypeError"], 0,
        "bool is a kind of int in Python.",
        "True behaves like 1, so this is 1 + 1 * 2 = 3.",
        topic="precedence", level=3),
    out('x = 1 if False else 2 + 10\nprint(x)',
        ["12", "2", "1", "11"], 0,
        "The conditional expression `a if cond else b` has very low precedence.",
        "It parses as 1 if False else (2 + 10), and the condition is False, so x = 12.",
        topic="precedence", level=3),
    out('import sys\nprint("loading...", file=sys.stderr)\nprint("result")',
        ["result", "loading...\nresult", "loading...", "result\nloading..."], 0,
        "There are two output streams: standard output and standard error.",
        "file=sys.stderr sends the first line to the error stream. Only stdout is captured here, so just 'result' appears. Notebooks show stderr with a red background.",
        diagram="""
print(...)                 -> stdout  (normal output)
print(..., file=sys.stderr) -> stderr  (warnings, progress)
python train.py > out.txt  -> only stdout goes to the file
""",
        topic="print", level=3),
    mcq("You run `nohup python train.py > log.txt &` and the per-epoch print() lines don't appear in log.txt for minutes. Most likely reason?",
        ["Output to a file is buffered; use print(..., flush=True)",
         "print() can't be redirected; use the logging module",
         "A background job logs only when it ends; drop the &",
         "nohup holds all output back; run the script without it"], 0,
        "Does print() write at once when stdout isn't a terminal?",
        "When stdout isn't a terminal it's block-buffered, so lines wait until the buffer (several KB) fills up or the script ends. flush=True, python -u, or PYTHONUNBUFFERED=1 write them immediately. nohup and & don't delay anything themselves.",
        analogy="Like a database driver batching writes until the batch is full.",
        topic="print", level=3),
    out('print("data" "set", "ok")',
        ["dataset ok", "data set ok", "datasetok", "SyntaxError"], 0,
        "Two string literals written side by side with no comma...",
        "Adjacent string literals are joined at compile time, so 'data' 'set' is 'dataset'. A forgotten comma in a list of strings silently merges two items this way.",
        topic="print", level=3),
    mcq("A script calls input() but is run with its stdin connected to an empty file (`python app.py < empty.txt`). What happens?",
        ["input() raises EOFError", "input() returns None", "input() waits forever", "input() returns '\\n'"], 0,
        "There is no line to read at all.",
        "When the input stream ends with nothing to read, input() raises EOFError. An empty line typed by a user returns '' instead.",
        topic="input", level=3),
    tf("In a notebook, deleting a cell that defined `df` also removes `df` from memory.", False,
       "The notebook kernel is a long-running process.",
       "The kernel keeps every variable until you restart it or `del` the name. This 'hidden state' is why a notebook can work for you but fail top-to-bottom after Restart & Run All.",
       topic="running", level=3),
    tf("If two modules both run `import config`, the top-level code in config.py runs twice in that process, once for each import.", False,
       "Python keeps a registry of modules it has already loaded.",
       "The first import executes the module and stores it in sys.modules; later imports reuse that object. That's why editing a module needs a kernel restart or importlib.reload.",
       topic="running", level=3),
    tf("In the interactive REPL, the variable `_` holds the result of the last expression you evaluated.", True,
       "Try typing 2 + 3 and then _ * 10 in the REPL.",
       "The REPL stores the last displayed result in `_`. In a script `_` is just an ordinary name, often used for values you ignore.",
       topic="running", level=3),
    mcq("What does the first line of this file do?",
        ["It names the interpreter for running ./script.py",
         "It imports the python3 module from /usr/bin",
         "It makes Python start up faster on Linux",
         "It sets the lowest Python version allowed"], 0,
        "It starts with #, so what does Python think of it?",
        "The #! 'shebang' line is read by the operating system (Linux, macOS) when the file is executed directly, as ./script.py. To Python it's just a comment, and on Windows it's mostly ignored.",
        code='#!/usr/bin/env python3\nprint("hello")',
        topic="comments", level=3),
    out('print([name for name in dir("") if name.startswith("up")])',
        ["['upper']", "['update', 'upper']", "[]", "upper"], 0,
        "dir('') lists the attributes of a string.",
        "Among str's attributes only 'upper' starts with 'up'. Filtering dir() like this is a quick way to discover methods.",
        topic="introspection", level=3),
    out('print(callable(print), callable("hi"))',
        ["True False", "True True", "False False", "False True"], 0,
        "Can you put () after it?",
        "callable(x) is True when x can be called like a function. print can be called; a string can't.",
        topic="introspection", level=3),
    out('print("start")\nx = (1 +\nprint("end")',
        ["SyntaxError", "start\nSyntaxError", "start\nend", "start"], 0,
        "When does Python check the grammar of the file?",
        "Python compiles the whole file to bytecode before running any of it. The unclosed bracket is a SyntaxError, so not even 'start' is printed.",
        topic="execution", level=3),
    out('def report():\n    return undefined_name\n\nprint("defined")',
        ["defined", "NameError", "defined\nNameError", "SyntaxError"], 0,
        "Is the function body executed here?",
        "A misspelt name is a runtime error, not a syntax error. It only fails when report() is called, which never happens here.",
        topic="execution", level=3),
    fill("The standard-library module that shows the bytecode instructions of a function is called ____.", "dis",
         "Think of taking a machine apart to see its pieces.",
         "import dis; dis.dis(f) prints the bytecode CPython runs for f. Handy for seeing what a line really does.",
         topic="execution", level=3),

    # ------------------------------------------------------------------ L4
    mcq("Why is `-7 // 2 == -4` in Python while Java's `-7 / 2 == -3`?",
        ["// rounds down, so that % takes the divisor's sign",
         "// rounds to the nearest int, after a float division",
         "// rounds away from zero, for either sign of result",
         "// keeps an old bug, for backwards compatibility"], 0,
        "Think about which identity Python wants // and % to satisfy together.",
        "Python's // floors toward minus infinity: -10 // 3 is -4 (not the nearest, -3) and 7 // 2 is 3 (not away from zero). Together with a == (a // b) * b + a % b, that gives a % b the sign of b, which is useful for things like clock arithmetic. Java truncates toward zero, so its % takes the sign of a.",
        topic="arithmetic", level=4),
    out('print(7 % -3, -7 % -3)',
        ["-2 -1", "1 -1", "1 2", "-2 2"], 0,
        "The remainder takes the sign of the divisor, which is negative in both.",
        "7 // -3 is -3, and 7 - (-3 * -3) = -2. -7 // -3 is 2, and -7 - (2 * -3) = -1.",
        topic="arithmetic", level=4),
    out('print(10 ** 400 // 10 ** 399, 10 ** 400 / 10 ** 399)\nprint(float(10 ** 400))',
        ["10 10.0\nOverflowError", "10 10.0\ninf", "OverflowError", "10 inf\nOverflowError"], 0,
        "Int true division is done carefully; converting a huge int to float is not.",
        "int / int is computed with a correctly rounded algorithm, so the 10.0 result is fine even though both operands are too big for a float. float(10**400) exceeds the double range and raises OverflowError.",
        topic="arithmetic", level=4),
    out('print(2 ** -1 ** 2)',
        ["0.5", "0.25", "4", "-4"], 0,
        "The right operand of ** may itself start with a minus, and ** is right-associative.",
        "The grammar parses this as 2 ** (-(1 ** 2)): the minus applies to 1 ** 2 = 1, and -1 becomes the exponent of 2. So the answer is 2 ** -1 = 0.5.",
        topic="precedence", level=4),
    out('print("a", "b", sep=None, end=None)\nprint("c")',
        ["a b\nc", "abc", "ab\nc", "TypeError"], 0,
        "What does None usually mean for an optional parameter?",
        "print treats sep=None and end=None as 'use the default' (a space and a newline). Useful when forwarding optional arguments.",
        topic="print", level=4),
    tf("Python's tokenizer turns changes in indentation into INDENT and DEDENT tokens, which is why dedenting to a column that no open block started at raises an IndentationError.", True,
       "Indentation plays the role of { and }, so something must produce those 'braces'.",
       "The tokenizer keeps a stack of indentation levels. A dedent must return to a level on the stack; otherwise it reports 'unindent does not match any outer indentation level'.",
       diagram="""
col 0  if a:          stack [0]
col 4      if b:      INDENT -> [0, 4]
col 8          x()    INDENT -> [0, 4, 8]
col 2    y()          DEDENT to 2? not in stack -> error
""",
       topic="indentation", level=4),
    mcq("What is stored in the .pyc files inside a __pycache__ folder?",
        ["Bytecode compiled from an imported module",
         "Machine code that runs faster than bytecode",
         "A backup copy of the module's source code",
         "Results cached from earlier function calls"], 0,
        "It saves a step at import time, not at run time.",
        "CPython caches the bytecode of imported modules (checked against the source's timestamp or hash). It speeds up startup only: the same bytecode is still interpreted. The script you run directly is not cached.",
        topic="execution", level=4),
    tf("In CPython 3.13, running a script normally compiles it to bytecode and then interprets that bytecode in a virtual machine loop; the experimental JIT is off unless CPython was built with it and you enable it.", True,
       "CPython is the standard interpreter from python.org and Anaconda.",
       "Source -> AST -> bytecode -> evaluation loop. 3.13 ships an experimental JIT as a build-time option, disabled by default; PyPy is the implementation with a mature JIT.",
       topic="execution", level=4),
    out('def area():\n    return 60 * 60 * 24\n\nprint(area.__code__.co_consts[-1])',
        ["86400", "24", "60", "None"], 0,
        "The compiler can do simple maths on constants before the program even runs.",
        "CPython's optimizer folds 60 * 60 * 24 into the single constant 86400 at compile time, so no multiplication happens when area() runs.",
        topic="execution", level=4),
    mcq("What does running a script with `python -O` change?",
        ["It removes the assert statements",
         "It compiles code to machine code",
         "It enforces all of the type hints",
         "It deletes the unused imports"], 0,
        "The flag is about debug-only code.",
        "-O strips assert statements (and `if __debug__:` blocks, as __debug__ becomes False). That's why you should never use assert for input validation in production code.",
        topic="execution", level=4),
    mcq("What happens, in order, the FIRST time a process runs `import mymod`?",
        ["Find it, load or compile it, register it, run its code",
         "Find it, run its code, register it, write the bytecode",
         "Find it, paste its source into the current file, run both",
         "Find it, run it in a new process, copy the names back"], 0,
        "What must already exist if two modules import each other?",
        "Import finds the module, gets its bytecode (from __pycache__ or a fresh compile), creates a module object and puts it in sys.modules, and only then runs its top-level code. Later imports just return the module cached in sys.modules.",
        diagram="""
import mymod
  -> find   mymod.py on sys.path
  -> load   __pycache__/mymod.*.pyc or compile
  -> cache  sys.modules['mymod'] = module
  -> exec   top-level code of mymod
""",
        topic="execution", level=4),
    fill("A function's compiled bytecode and constants live on its code object, reached as f.____.", "__code__",
         "A 'dunder' (double-underscore) attribute.",
         "f.__code__ is the code object: co_code (bytecode), co_consts, co_varnames and more. dis.dis(f) reads it for you.",
         topic="introspection", level=4),

    # ------------------------------------------------------------------ L1 (extra)
    mcq("What does the `pass` statement do?",
        ["It does nothing, and only fills an empty block",
         "It skips the rest of the loop, like continue",
         "It ends the program without showing an error",
         "It passes a value to the caller, like return"], 0,
        "What would you write as the body of a function you haven't finished?",
        "A block can't be empty, so `pass` fills it: `def train(): pass` lets you sketch a function and write the body later.",
        topic="line-structure", level=1),
    out('print("2 + 3", 2 + 3)',
        ["2 + 3 5", "5 5", "2 + 3 2 + 3", "SyntaxError"], 0,
        "One of these is text in quotes, the other is maths.",
        "Anything in quotes is printed exactly as written; the unquoted 2 + 3 is calculated first. print puts a space between them.",
        topic="print", level=1),
    tf("When you run `python train.py --epochs 5`, the words after the file name are handed to the script as command-line arguments.", True,
       "That's how one script can be run with different settings.",
       "Everything after the script name is passed in as text. The script reads it from sys.argv (or with argparse), which is how training jobs get settings like epochs or learning rate.",
       topic="cli-args", level=1),
    mcq("You have 17 images and put 5 in each batch. Which expression gives the number of FULL batches?",
        ["17 // 5", "17 / 5", "17 % 5", "17 ** 5"], 0,
        "You want a whole number, with the leftover ignored.",
        "17 // 5 is 3 full batches; 17 % 5 is the 2 images left over; 17 / 5 is 3.4, which isn't a count of batches.",
        analogy="Packing 17 eggs into boxes of 5: 3 full boxes, 2 eggs left over.",
        topic="arithmetic", level=1),
    tf("A line ending in a colon, such as `if x > 0:`, can be left with no indented line under it when there is nothing to do yet.", False,
       "What does the colon promise the reader, and Python?",
       "The colon opens a block, and a block needs at least one indented line. Leaving it empty raises IndentationError: expected an indented block. Write `pass` as a placeholder when there is nothing to do yet.",
       topic="indentation", level=1),
    out('print(10 - 4 - 3)',
        ["3", "9", "1", "-3"], 0,
        "Operators with the same precedence work left to right.",
        "Subtraction goes left to right: (10 - 4) - 3 = 3. Right to left would be 10 - (4 - 3) = 9.",
        topic="precedence", level=1),
    mcq("Which file is a Jupyter notebook?",
        ["analysis.ipynb", "analysis.py", "analysis.pyc", "analysis.txt"], 0,
        "Jupyter grew out of a project called IPython.",
        ".ipynb files hold cells, outputs and plots. .py files are plain scripts; .pyc files are compiled bytecode that Python makes for itself.",
        topic="running", level=1),

    # ------------------------------------------------------------------ L2 (extra)
    tf('This snippet is valid and prints 6: Python keeps reading one statement across lines while a bracket is open.', True,
       'What does Python do while a bracket is still open?',
       'Inside (), [] or {} a statement can carry on over several lines. This is the clean way to split a long formula or a long list of arguments.',
       code='total = (1 +\n         2 +\n         3)\nprint(total)',
       topic='line-structure', level=2),
    tf("`x = 1; y = 2` is valid Python: a semicolon can separate two statements on one line.", True,
       "What tells Python that one statement has ended?",
       "Semicolons work, but PEP 8 discourages them; Python code puts one statement per line. Unlike JavaScript, you never need a semicolon at the end of a line.",
       topic="line-structure", level=2),
    out('import sys\nsys.argv = ["train.py", "--lr", "0.1"]   # what `python train.py --lr 0.1` gives\nprint(sys.argv[1:], type(sys.argv[2]).__name__)',
        ["['--lr', '0.1'] str", "['--lr', 0.1] float", "['train.py', '--lr'] str", "['--lr', '0.1'] float"], 0,
        "The terminal only ever passes text.",
        "sys.argv is a list of strings: the script name first, then every argument. '0.1' is a str until you convert it with float().",
        topic="cli-args", level=2),
    mcq("You run `python train.py data.csv`. Inside train.py, what is `sys.argv[0]`?",
        ["'train.py'", "'data.csv'", "'python'", "The first line of data.csv"], 0,
        "Position 0 is taken before your own arguments start.",
        "sys.argv[0] is the script's name; your arguments start at sys.argv[1]. The word 'python' is the program, not part of argv.",
        topic="cli-args", level=2),
    fill("The list that holds a script's command-line arguments is sys.____.", "argv",
         "A name inherited from the main function of C programs.",
         "sys.argv[0] is the script name and sys.argv[1:] are the arguments, all as strings.",
         topic="cli-args", level=2),
    out('print(2 ^ 3)',
        ["1", "8", "9", "6"], 0,
        "In Python, ^ is not the power operator.",
        "^ is bitwise XOR: 10 XOR 11 = 01, which is 1. The power operator is **, so 2 ** 3 is 8. A classic bug when porting maths from a spreadsheet.",
        diagram="""
  2 = 1 0
  3 = 1 1
XOR = 0 1   -> 1   (1 where the bits differ)
""",
        topic="arithmetic", level=2),
    out('print("epoch", 3, "loss", 0.25, True, None)',
        ["epoch 3 loss 0.25 True None", "TypeError", "epoch3loss0.25TrueNone", "epoch 3 loss 0.25"], 0,
        "print turns each argument into text for you.",
        "print calls str() on every argument, so ints, floats, bools and None can be mixed freely. Only + between a str and a number raises TypeError.",
        topic="print", level=2),
    out('print((0 - 1) % 5, (4 + 1) % 5)',
        ["4 0", "-1 0", "-1 5", "4 5"], 0,
        "% with a positive divisor always lands in 0..divisor-1.",
        "Python's % wraps around: one step back from 0 is 4, one step forward from 4 is 0. That makes % perfect for circular buffers and round-robin GPU assignment.",
        diagram="""
   0 -> 1 -> 2 -> 3 -> 4
   ^                   |
   +-------------------+   (i + 1) % 5 / (i - 1) % 5
""",
        analogy="Like a clock: one hour before 0 is 11, not -1.",
        topic="arithmetic", level=2),
    out('print(2 * 3 % 4, 2 * (3 % 4))',
        ["2 6", "6 6", "2 2", "6 2"], 0,
        "* and % have the same precedence.",
        "Same precedence means left to right: (2 * 3) % 4 = 6 % 4 = 2. The brackets force 3 % 4 = 3 first, giving 6.",
        topic="precedence", level=2),
    out('print("a" + "b" * 3)',
        ["abbb", "ababab", "abab", "TypeError"], 0,
        "String * and + follow the same precedence as with numbers.",
        "* happens before +, so 'b' * 3 = 'bbb' first, then 'a' + 'bbb'. Write ('a' + 'b') * 3 for 'ababab'.",
        topic="precedence", level=2),
    out('import io, sys\nsys.stdin = io.StringIO("3 4\\n")   # pretend the user typed 3 4\na, b = map(int, input().split())\nsys.stdin = sys.__stdin__\nprint(a * b)',
        ["12", "34", "TypeError", "'3''4'"], 0,
        "split() cuts the line into pieces and map(int, ...) converts each one.",
        "input() gives '3 4'; split() gives ['3', '4']; map(int, ...) converts both. This one-liner is the standard way to read two numbers on coding-interview platforms.",
        topic="input", level=2),
    tf("input('Name: ') shows the prompt 'Name: ', waits for Enter, and returns what was typed WITHOUT the trailing newline.", True,
       "Do you need to strip the Enter key yourself?",
       "input() removes the newline for you. sys.stdin.readline(), the faster alternative, keeps it ('Ravi\\n').",
       topic="input", level=2),
    out('print(greet())\n\ndef greet():\n    return "hi"',
        ["NameError", "hi", "None", "SyntaxError"], 0,
        "Python runs the file from top to bottom. Has greet been created yet on line 1?",
        "def is a statement that runs when Python reaches it. On line 1 the name greet doesn't exist yet, so NameError. Python has no hoisting.",
        analogy="Unlike JavaScript, where function declarations are hoisted to the top of the file.",
        topic="execution", level=2),
    mcq('What does this snippet show about defining two functions with the same name?',
        ["The second def rebinds f, so the first is replaced",
         "The name f keeps both, and Python picks by arguments",
         "The second def raises an error, as f already exists",
         "The first def wins, as it was created before the other"], 0,
        "What does a def statement do with the name that follows it?",
        'Each def binds the name f to a new function object; the second one replaces the first. Python has no overloading by signature, so two helpers with the same name in one notebook silently shadow each other.',
        code='def f():\n    return "first"\n\ndef f():\n    return "second"\n\nprint(f())',
        analogy='Not like Java method overloading: more like assigning a variable twice.',
        topic='execution', level=2),
    out('print("A")\n1 / 0\nprint("B")',
        ["A\nZeroDivisionError", "ZeroDivisionError", "A\nB", "A\ninf\nB"], 0,
        "This is a runtime error, not a syntax error.",
        "The file compiles fine, so line 1 runs and prints A. The division fails when it is reached and stops the program before B. Compare a SyntaxError, which stops everything before line 1.",
        topic="execution", level=2),
    fill("In Jupyter, writing a name followed by ____ (e.g. `len`) and running the cell shows its documentation.", "?",
         "One punctuation character; two of them show the source code.",
         "`len?` shows the docstring and signature; `func??` also shows the source when it's written in Python. Shift+Tab inside the brackets does the same in JupyterLab.",
         topic="introspection", level=2),
    mcq("Before sending a notebook to a teammate, why should you click 'Restart Kernel and Run All'?",
        ["It shows that the cells work in order from a fresh start",
         "It makes the notebook file smaller and quicker to send",
         "It has to be done before Jupyter will save the file",
         "It removes the outputs, so that nobody can read them"], 0,
        "What does your kernel remember that your teammate's won't?",
        "Your kernel may hold variables from cells you deleted or ran out of order. A fresh run catches those hidden dependencies before someone else hits a NameError.",
        analogy="Like a clean CI build instead of 'works on my machine'.",
        topic="running", level=2),

    # ------------------------------------------------------------------ L3 (extra)
    mcq('A config cell contains `lr = 0.01,` (note the trailing comma). What is lr?',
        ['A one-item tuple, (0.01,)', 'The float 0.01: the comma is ignored', 'A SyntaxError', 'A one-item list, [0.01]'], 0,
        "What type is 1, 2 when you write it without brackets?",
        "A trailing comma turns the value into a one-item tuple. Then lr * 2 gives (0.01, 0.01) instead of 0.02: a real config bug that's hard to spot.",
        code='lr = 0.01,\nprint(lr, type(lr).__name__)',
        topic='line-structure', level=3),
    out('def train():\n    ...\n\nprint(train())',
        ["None", "...", "Ellipsis", "SyntaxError"], 0,
        "The three dots are a real value, and the function has no return.",
        "`...` is the Ellipsis object, used like pass as a placeholder body. The function has no return statement, so calling it gives None.",
        topic="line-structure", level=3),
    fill("The built-in constant written as three dots `...` is called ____.", "Ellipsis",
         "Same word as the punctuation mark.",
         "`...` is Ellipsis. It's a placeholder in stubs and type hints, and NumPy uses it in indexing: a[..., 0] means 'all leading axes'.",
         topic="line-structure", level=3),
    mcq("Why does PEP 8 prefer brackets over a backslash `\\` at the end of a line to continue a statement?",
        ["An unseen space after a backslash breaks the code",
         "A backslash is no longer valid syntax in Python 3",
         "A backslash makes the code run a little slower",
         "A pair of brackets makes a tuple, which is faster"], 0,
        "What is allowed to come after the backslash?",
        "`\\` must be the very last character on the line; a trailing space makes it a SyntaxError you can't see. Inside (), [] or {} Python keeps reading until the bracket closes.",
        topic="line-structure", level=3),
    out('import argparse\np = argparse.ArgumentParser()\np.add_argument("--lr", type=float, default=0.01)\np.add_argument("--epochs", type=int, default=3)\nargs = p.parse_args(["--lr", "0.1"])\nprint(args.lr * 2, args.epochs)',
        ["0.2 3", "0.10.1 3", "0.02 3", "0.2 None"], 0,
        "type= converts the text; default= is used when the option is missing.",
        "argparse converts '0.1' with float, so args.lr is 0.1 and doubles to 0.2. --epochs wasn't given, so its default 3 is used. parse_args(list) is handy for testing; with no list it reads sys.argv.",
        analogy="Like commander or yargs in Node: declare the options once, get a parsed object back.",
        topic="cli-args", level=3),
    mcq('This snippet prints 55 instead of 10. Why?',
        ["The value is the string '5', so * 2 repeats it",
         "The value is the list ['5', '5'], printed as one",
         "The default 3 is joined to the 5 as extra text",
         "The parser multiplies the value by 11 on reading"], 0,
        'No type= was given. What type does the terminal hand over?',
        "Without type=int the value stays the string '5', and '5' * 2 is '55'. Worse, the default 3 IS an int, so the bug only appears when someone passes the flag.",
        code='import argparse\np = argparse.ArgumentParser()\np.add_argument("--epochs", default=3)\nargs = p.parse_args(["--epochs", "5"])\nprint(args.epochs * 2)',
        diagram="""
python train.py --epochs 5
          argv: ['--epochs', '5']      <- text
no type=   ->  args.epochs = '5'   ('5' * 2 = '55')
type=int   ->  args.epochs = 5     (5 * 2 = 10)
""",
        topic='cli-args', level=3),
    mcq('This prints 32. Why is the attribute called args.batch_size when the option is --batch-size?',
        ["Dashes become underscores, to make a valid name",
         "Dashes are dropped with all other punctuation",
         "The attribute's name has to be set with dest=",
         "The name batch_size is reserved by argparse"], 0,
        "args.batch-size would read as 'args.batch minus size'.",
        'argparse turns dashes in option names into underscores for the attribute: --batch-size becomes args.batch_size. No arguments were passed, so the default 32 is used.',
        code='import argparse\np = argparse.ArgumentParser()\np.add_argument("--batch-size", type=int, default=32)\nargs = p.parse_args([])\nprint(args.batch_size)',
        topic='cli-args', level=3),
    out('import argparse\np = argparse.ArgumentParser()\np.add_argument("--fp16", action="store_true")\nprint(p.parse_args([]).fp16, p.parse_args(["--fp16"]).fp16)',
        ["False True", "None True", "False False", "TypeError"], 0,
        "store_true makes an on/off switch that takes no value.",
        "A store_true flag is False when absent and True when present. That's the right way to make boolean options like --fp16 or --debug.",
        analogy="Like `npm install --save-dev`: the flag being present is the value.",
        topic="cli-args", level=3),
    mcq('A training script hits a bad config and calls `sys.exit(1)`. What does the 1 tell the outside world?',
        ["The process failed: any non-zero code is an error",
         "The process succeeded: a code of 1 stands for True",
         "The process found one error: the code is the count",
         "The process should be restarted: 1 means once more"], 0,
        "What does the shell check before it runs the command after &&?",
        "The exit code is the program's final status. 0 means success; non-zero stops `python prep.py && python train.py` chains and marks CI jobs as failed. An uncaught exception exits with 1 too.",
        diagram="""
python prep.py && python train.py && python eval.py
exit 0  -> the next command runs
exit 1  -> the chain stops, CI job turns red
""",
        analogy='Like an HTTP status code: 200 for OK, anything else signals trouble.',
        topic='cli-args', level=3),
    out('import sys\ntry:\n    sys.exit("bad config")\nexcept SystemExit as e:\n    print(type(e).__name__, e.code)',
        ["SystemExit bad config", "bad config", "SystemExit 1", "Nothing is printed"], 0,
        "sys.exit doesn't kill the process directly. How does it stop the program?",
        "sys.exit raises the SystemExit exception, and its argument becomes e.code. Because it's an exception, a bare `except:` can swallow it and keep running a script that should have stopped.",
        topic="cli-args", level=3),
    out('print(-(7 // 2), -7 // 2)',
        ["-3 -4", "-3 -3", "-4 -4", "-4 -3"], 0,
        "Does the minus sign apply before or after the //?",
        "Unary minus binds tighter than //, so -7 // 2 is (-7) // 2 = -4. Negating 7 // 2 = 3 gives -3. Two expressions that look alike give different answers.",
        diagram="""
-7 // 2      ->  (-7) // 2  ->  floor(-3.5) = -4
-(7 // 2)    ->  -(3)                       = -3
""",
        topic="precedence", level=3),
    tf("In a chained comparison like `a < f() < c`, the function f is called twice, once for each `<`.", False,
       "Is the chain the same as writing a < f() and f() < c by hand?",
       "Python evaluates the shared middle operand once and reuses it. It also short-circuits: if a < f() is False, c is never evaluated.",
       topic="precedence", level=3),
    out('print(round(1234.5678, -2), round(25, -1))',
        ["1200.0 20", "1200 30", "1234.57 20", "1200.0 30"], 0,
        "A negative ndigits rounds to tens, hundreds... and halves still go to even.",
        "round(x, -2) rounds to the nearest hundred and keeps the float type. 25 is exactly halfway between 20 and 30, so banker's rounding picks the even ten: 20.",
        topic="arithmetic", level=3),
    mcq('This prints 1024 24. What does pow(a, b, m) compute, and why is it preferred for huge exponents?',
        ["(a ** b) % m, without ever building a ** b",
         "a ** (b % m), which keeps the exponent small",
         "(a % m) ** b, which keeps the base small",
         "a ** b, showing only the last m digits"], 0,
        "How can 24 come from 1024 and 1000?",
        "pow(a, b, m) computes (a ** b) % m efficiently without building the huge power first. It's used in hashing and cryptography, and in DSA problems that ask for answers 'mod 10**9 + 7'.",
        code='print(pow(2, 10), pow(2, 10, 1000))',
        topic='arithmetic', level=3),
    out('print(1.0 / 0)',
        ["ZeroDivisionError", "inf", "nan", "0.0"], 0,
        "Plain Python floats don't follow NumPy's rules here.",
        "Python raises ZeroDivisionError for floats too. NumPy instead returns inf with a RuntimeWarning, which is how inf losses sneak into training runs.",
        topic="arithmetic", level=3),
    out('print(type((-1) ** 0.5).__name__, -1 ** 0.5)',
        ["complex -1.0", "float -1.0", "ValueError", "complex 1.0"], 0,
        "One of these is the square root of minus one; the other is parsed differently.",
        "(-1) ** 0.5 has no real answer, so Python returns a complex number (about 1j). Without brackets, -1 ** 0.5 is -(1 ** 0.5) = -1.0. math.sqrt(-1) raises ValueError instead.",
        topic="arithmetic", level=3),
    tf("`3.7 // 1` returns an int, so you can use the result directly as a list index.", False,
       "What type does // return when one side is a float?",
       "Floor division keeps the float type when either side is a float, so this is 3.0, and using it as an index raises TypeError. Use int(x) or math.floor(x) when you need an int.",
       topic="arithmetic", level=3),
    out('print(repr("hi"), str("hi"))',
        ["'hi' hi", "hi hi", "'hi' 'hi'", "\"hi\" hi"], 0,
        "One function is for developers, the other for end users.",
        "repr() gives an unambiguous, code-like form (with quotes); str() gives the plain text. Debug output should use repr so '1' and 1 don't look the same.",
        topic="print", level=3),
    mcq("In a notebook, a cell ending with the line `name` shows 'Ravi' with quotes, but `print(name)` shows Ravi without them. Why?",
        ["The cell display uses repr(), print uses str()",
         "The cell display uses str(), print uses repr()",
         "The string is stored with quotes, print cuts them",
         "The notebook adds quotes to mark a global name"], 0,
        "Two different ways of turning a value into text.",
        "Notebooks and the REPL show repr(value) so you can tell '42' from 42. print shows str(value). It's also why a DataFrame looks different printed than displayed.",
        topic="running", level=3),
    out('import io\nbuf = io.StringIO()\nprint("hello", file=buf)\nprint(repr(buf.getvalue()))',
        ["'hello\\n'", "'hello'", "hello", "''"], 0,
        "file= can be anything with a write() method, and print still adds its end.",
        "print wrote 'hello' plus the default end '\\n' into the in-memory buffer. The same file= trick writes to an open log file: print(msg, file=f).",
        topic="print", level=3),
    out('import sys\nn = sys.stdout.write("hi\\n")\nprint(n)',
        ["hi\n3", "hi\nNone", "3", "hi\n2"], 0,
        "write() is lower-level than print and returns something useful.",
        "sys.stdout.write writes exactly the text you pass (no automatic newline or spaces) and returns the number of characters written, 3 here.",
        topic="print", level=3),
    mcq("Why do progress-bar libraries like tqdm write to stderr by default instead of stdout?",
        ["So that redirected output holds only results",
         "So that a large output takes less time to write",
         "So that the same line can be drawn more than once",
         "So that the progress is saved to a log by default"], 0,
        "What would `python train.py > results.txt` put in the file otherwise?",
        "Redirecting stdout leaves stderr on the screen. Keeping progress and warnings on stderr means piped output stays clean, machine-readable data.",
        analogy="Like logging to the console while the API response body stays clean JSON.",
        topic="print", level=3),
    fill("To run a script with unbuffered output so every print appears in the log immediately, use `python ____ train.py`.", "-u",
         "A one-letter flag for 'unbuffered'.",
         "python -u (or the env var PYTHONUNBUFFERED=1) turns off stdout/stderr buffering. Docker images for training jobs often set it so logs stream live.",
         topic="print", level=3),
    mcq("An online judge gives 200,000 lines of input and your input()-based solution times out. What is the usual fix?",
        ["Read with sys.stdin.readline instead of input()",
         "Convert each line with int() as soon as it's read",
         "Print the answers with print(..., flush=True)",
         "Raise the limit with sys.setrecursionlimit()"], 0,
        "Which part of the program runs 200,000 times?",
        "input() does extra work on every call. That's fine for a few lines, but for huge inputs `input = sys.stdin.readline` or one bulk sys.stdin.read().split() is much faster. Remember readline keeps the '\\n' (int() ignores it, string comparisons don't).",
        diagram="""
input()            per line, strips '\\n'   (slow in a loop)
sys.stdin.readline per line, keeps '\\n'    (fast)
sys.stdin.read()   whole input at once     (fastest)
""",
        topic="input", level=3),
    out('import io, sys\nsys.stdin = io.StringIO("1 2 3\\n")\nnums = input().split()\nsys.stdin = sys.__stdin__\nprint(sum(nums))',
        ["TypeError", "6", "123", "ValueError"], 0,
        "What type are the items in nums?",
        "split() returns strings, ['1', '2', '3'], and sum() starts from 0, so it tries 0 + '1': TypeError. Convert first: sum(map(int, nums)).",
        topic="input", level=3),
    out('print(type(int), type(type))',
        ["<class 'type'> <class 'type'>", "<class 'int'> <class 'type'>",
         "<class 'class'> <class 'type'>", "<class 'type'> <class 'object'>"], 0,
        "int is itself an object. What kind of object is a class?",
        "Every class is an instance of type, including type itself. That's why a class can be called to make objects: type(5)('42') is 42.",
        topic="introspection", level=3),
    mcq("This prints ['bool', 'int', 'object']. What does that explain?",
        ["Why True + True is 2 and True is an int",
         "Why bool values can't be used in arithmetic",
         "Why bool() of an empty list gives False",
         "Why True and 1 are two different dict keys"], 0,
        '__mro__ lists the class and all its parents, nearest first.',
        "bool inherits from int, which inherits from object. That's why True + True works and isinstance(True, int) is True.",
        code='print([c.__name__ for c in bool.__mro__])',
        topic='introspection', level=3),
    tf("Calling dir() with no argument lists the names defined in the current scope, such as the variables you've created in a notebook.", True,
       "Without an object to inspect, what's left to list?",
       "dir() alone lists the current namespace. In a messy notebook it's a quick way to see which variables the kernel is still holding.",
       topic="introspection", level=3),
    mcq("Why is `result = eval(input('Formula: '))` dangerous in a web app or a shared tool?",
        ["eval runs any expression, so users can run their own code",
         "eval handles ints only, so a decimal formula would crash",
         "eval caches results, so users can see each other's answers",
         "eval needs a file, so it fails on the text from input()"], 0,
        "What exactly does eval accept?",
        "eval executes arbitrary code with your program's permissions: a user could type __import__('os').remove(...) and it would run. To parse plain literals safely use ast.literal_eval; for config files use json or yaml.safe_load.",
        analogy="The Python version of SQL injection.",
        topic="execution", level=3),
    tf('In this code, the comment at column 0 ends the if block, so the print runs outside it.', False,
       'Do comment lines take part in the indentation rules?',
       "The tokenizer skips comment-only and blank lines when tracking indentation, so the comment at column 0 doesn't end the block.",
       code='if True:\n# a comment at column 0\n    print("still inside")',
       topic='indentation', level=3),
    out('x = [1,\n  2,\n        3]\nprint(x)',
        ["[1, 2, 3]", "IndentationError", "[1]", "SyntaxError"], 0,
        "Is indentation checked inside an open bracket?",
        "Inside brackets Python ignores indentation completely; it's all one logical line. Line it up however reads best.",
        diagram="""
x = [1,          <- bracket opens: one logical line
  2,             <- indentation ignored
        3]       <- bracket closes: line ends here
""",
        topic="indentation", level=3),
    mcq("In C, `if (a) if (b) x(); else y();` is ambiguous about which if owns the else. Why doesn't Python have this 'dangling else' problem?",
        ["The else goes with the if it lines up with",
         "The else goes with the outer if by default",
         "Python doesn't allow an if inside another if",
         "Python needs elif in the places C has else"], 0,
        "What decides which block a line belongs to in Python?",
        "An else must sit at the same indentation as its if. Indent it under the inner if or the outer one, and the meaning follows what you see.",
        topic="indentation", level=3),
    out('def f():\n    x = 1\n    """not a docstring"""\n    return x\n\nprint(f.__doc__)',
        ["None", "not a docstring", "x = 1", "SyntaxError"], 0,
        "Where must a string be to count as a docstring?",
        "Only a string that is the FIRST statement of the body becomes __doc__. A triple-quoted string elsewhere is just an unused expression, so this function has no docstring.",
        topic="comments", level=3),
    mcq("What does the comment in `import os  # noqa: F401` do?",
        ["It turns off a linter warning for that line",
         "It stops Python from importing the os module",
         "It marks os as an optional dependency",
         "It delays the import until os is first used"], 0,
        "Python ignores every comment. Who else might read this one?",
        "It tells flake8 or ruff to skip rule F401, 'imported but unused', on that line. Comments can carry directives for tools: `# noqa` for linters, `# type: ignore` for type checkers, `# pragma: no cover` for coverage. The interpreter never sees them.",
        topic="comments", level=3),
    out('import sys, math\nprint("math" in sys.modules, type(sys.modules).__name__)',
        ["True dict", "False dict", "True list", "True module"], 0,
        "sys.modules is the cache that import checks first.",
        "sys.modules is a dict from module name to module object. After `import math` it contains 'math', so later imports skip loading.",
        topic="running", level=3),

    # ------------------------------------------------------------------ L4 (extra)
    mcq('With this parser, `python train.py --shuffle False` still gives args.shuffle == True. Why?',
        ["bool('False') is True, as the string isn't empty",
         "'False' isn't a valid bool, so the default is used",
         "argparse ignores any value given to a bool option",
         "default=True wins over the command-line value"], 0,
        "What does type=bool do with the text it receives?",
        "bool('False') is True because any non-empty string is truthy, so the flag can never be turned off. Use action='store_true' or argparse.BooleanOptionalAction (--shuffle / --no-shuffle).",
        code='import argparse\np = argparse.ArgumentParser()\np.add_argument("--shuffle", type=bool, default=True)\nargs = p.parse_args(["--shuffle", "False"])\nprint(args.shuffle)',
        topic='cli-args', level=4),
    out('print(3 > 1 & 2 > 0)',
        ["False", "True", "0", "TypeError"], 0,
        "& binds tighter than comparison operators.",
        "It parses as 3 > (1 & 2) > 0, and 1 & 2 is 0, so this is the chain 3 > 0 > 0, which is False. This is exactly why pandas filters need brackets: (df.a > 1) & (df.b > 0).",
        diagram="""
what you meant:  (3 > 1) & (2 > 0)        -> True
what it means:   3 > (1 & 2) > 0
                 3 >   0     > 0          -> False
""",
        topic="precedence", level=4),
    out('print(False == False in [False])',
        ["True", "False", "TypeError", "[True]"], 0,
        "`in` is a comparison operator, so it can be chained like < and ==.",
        "It's a chained comparison: (False == False) and (False in [False]), so True and True = True. It is NOT (False == False) in [False], which would be False.",
        topic="precedence", level=4),
    out('print(7 // 0.1, 7 % 0.1 > 0.09)',
        ['69.0 True', '70.0 False', '70 False', '69.0 False'], 0,
        'The float 0.1 is stored as slightly MORE than one tenth.',
        'Because 0.1 is really 0.1000000000000000055..., it fits into 7 only 69 whole times, leaving a remainder of almost 0.1. Never use // or % on floats when you need an exact count; scale to ints first.',
        diagram="""
stored 0.1 = 0.1000000000000000055...
70 * stored 0.1 = 7.0000000000000004 > 7   -> doesn't fit
7 // 0.1 = 69.0     7 % 0.1 = 0.0999999999999996
""",
        topic='arithmetic', level=4),
    out('print(int(1e20) == 10 ** 20, int(1e23) == 10 ** 23)',
        ["True False", "True True", "False False", "OverflowError"], 0,
        "A float holds 53 bits of precision. Is every power of ten exactly representable?",
        "10**20 happens to fit a double exactly, but 10**23 doesn't: 1e23 is stored as 99999999999999991611392. Write big exact numbers as ints (10 ** 23), not float literals.",
        topic="arithmetic", level=4),
    out('print(~5, -5 >> 1)',
        ["-6 -3", "-5 -2", "250 -2", "-6 -2"], 0,
        "Python ints behave as if they had infinitely many sign bits (two's complement).",
        "~x is always -x - 1, so ~5 is -6. Right shift is floor division by 2, so -5 >> 1 is floor(-2.5) = -3, matching -5 // 2.",
        topic="arithmetic", level=4),
    out('class M:\n    def __str__(self):\n        return "str-M"\n    def __repr__(self):\n        return "repr-M"\n\nprint(M(), [M()], f"{M()!r}")',
        ['str-M [repr-M] repr-M', 'str-M [str-M] repr-M', 'repr-M [repr-M] repr-M', 'str-M [str-M] str-M'], 0,
        'What does a list use to show its items?',
        "print calls str() on its argument; a list's str shows each ITEM with repr(). !r forces repr in an f-string. Always define __repr__ on your own classes (e.g. a model config) so lists and debuggers show something useful.",
        diagram="""
print(obj)     -> str(obj)    -> __str__ (falls back to __repr__)
print([obj])   -> str(list)   -> repr() of each item
f"{obj!r}"     -> repr(obj)   -> __repr__
""",
        topic='print', level=4),
    mcq("Your repo has `src/train.py` that does `from src.utils import load`. `python src/train.py` fails with ModuleNotFoundError, but `python -m src.train` from the repo root works. Why?",
        ["-m puts the current folder on sys.path, not src/",
         "-m compiles the package first, so src/ is found",
         "-m skips import errors, so the script carries on",
         "-m installs the package first, so src/ is found"], 0,
        "Where does Python look for `src` in each case?",
        "With a file path, sys.path[0] is src/, and there's no `src` package inside it. With -m, sys.path[0] is the current directory (the repo root), so `src.utils` resolves. Run project code with -m.",
        diagram="""
repo/            <- python -m src.train     sys.path[0] = repo/
  src/           <- python src/train.py     sys.path[0] = src/
    train.py
    utils.py
""",
        analogy="Like running `npm run` from the project root instead of `node` inside a subfolder.",
        topic="running", level=4),
    mcq("On Windows, a PyTorch script with `DataLoader(..., num_workers=4)` at the top level crashes or keeps spawning processes. What's the fix?",
        ["Put the training code under `if __name__ == '__main__':`",
         "Set num_workers to a power of two, such as 2 or 8",
         "Move `import torch` inside each of the functions",
         "Run the script with `python -O` from a new terminal"], 0,
        'How does a new process on Windows get your code?',
        "Windows uses the 'spawn' start method: each worker imports your main module from scratch. Unguarded top-level code runs again in every worker, which tries to create more workers. The __main__ guard stops that.",
        diagram="""
python train.py                  (main process)
  DataLoader(num_workers=4)
    worker: imports train.py again
      unguarded top-level code -> runs again (more workers!)
      under if __name__ == "__main__": -> skipped, safe
""",
        topic='running', level=4),
    mcq('What does compile() return in this snippet?',
        ["A code object that exec() then runs",
         "A function object that exec() calls",
         "The string 'x = 5', after the sum",
         "A .pyc file saved in __pycache__"], 0,
        'compile() is the step Python normally does for you before running a file.',
        'compile() turns source text into a code object (bytecode + constants); exec runs it in the namespace you give. Running a .py file goes through this same pipeline.',
        code='code = compile("x = 2 + 3", "<config>", "exec")\nns = {}\nexec(code, ns)\nprint(type(code).__name__, ns["x"])',
        diagram="""
"x = 2 + 3" --compile()--> code object --exec(code, ns)-->
 source text               LOAD_CONST 5        ns['x'] = 5
                           STORE_NAME x
""",
        topic='execution', level=4),
    mcq("This prints 'passed' even though x is -1. Why?",
        ["The brackets make a non-empty tuple, which is truthy",
         "The assert is switched off in scripts by default",
         "The -1 is non-zero, so the condition counts as true",
         "The assert checks only the message, not the condition"], 0,
        "What does Python build from (a, b)?",
        'The brackets make a 2-item tuple, and a non-empty tuple is always truthy, so the assert never fails (Python only emits a SyntaxWarning). Write `assert x > 0, "message"` without brackets.',
        code='x = -1\nassert (x > 0, "x must be positive")\nprint("passed")',
        topic='execution', level=4),
    out('code = "if True:\\n\\tx = 1\\n        y = 2\\n"\ntry:\n    compile(code, "<t>", "exec")\nexcept SyntaxError as e:\n    print(type(e).__name__, isinstance(e, IndentationError))',
        ['TabError True', 'IndentationError True', 'SyntaxError False', 'TabError False'], 0,
        'One line uses a tab, the next uses 8 spaces. And how are these error classes related?',
        'A tab and 8 spaces may look the same but Python refuses to guess, so it raises TabError. TabError is a subclass of IndentationError, which is a subclass of SyntaxError, so `except SyntaxError` catches all three.',
        diagram="""
SyntaxError
 +-- IndentationError
      +-- TabError        (except SyntaxError catches all three)
""",
        topic='indentation', level=4),
    mcq("A CLI tool builds its --help text from function docstrings. It works normally but prints blank help when run with `python -OO`. Why?",
        ["-OO strips docstrings, so every __doc__ is None",
         "-OO strips comments, and docstrings are comments",
         "-OO switches print() off, so no help is shown",
         "-OO skips any function that isn't called by name"], 0,
        "-O removes asserts. What does the second O remove?",
        "-O removes assert statements; -OO also discards docstrings to save memory. Code that reads __doc__ at runtime must handle None.",
        topic="comments", level=4),
    out('import inspect\nprint(inspect.signature(round))',
        ["(number, ndigits=None)", "(x, n=0)", "(*args, **kwargs)", "ValueError"], 0,
        "inspect.signature reads the parameter list, even for many built-ins.",
        "round takes number and an optional ndigits that defaults to None (meaning 'return an int'). inspect.signature is what IDEs and Jupyter's Shift+Tab use to show you parameters.",
        topic="introspection", level=4),
    tf("dir(obj) is guaranteed to list every attribute you can access on obj.", False,
       "What about attributes computed on the fly?",
       "dir() is a convenience for interactive use. Attributes served by __getattr__ (common in proxy, ORM and config objects) and many metaclass attributes don't appear. Read the docs or source when dir() looks incomplete.",
       topic="introspection", level=4),
    fill("Setting the environment variable PYTHON____=1 stops Python from writing .pyc files into __pycache__.", "DONTWRITEBYTECODE",
         "The name reads like an order, in three words run together.",
         "PYTHONDONTWRITEBYTECODE=1 (or python -B) skips the bytecode cache. Docker images often set it to keep containers small and clean.",
         topic="execution", level=4),

    # ---- round 3: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("What is the main job of `print()`?",
        ["To show values as text in the output",
         "To return values as text for later use",
         "To save values as text in a new file",
         "To ask the user to type in some text"], 0,
        "It's the Python version of console.log.",
        "print() writes its arguments as text to standard output, which is your terminal or the area under a notebook cell. It returns None, so it doesn't hand anything back. "
        "Asking the user for text is input()'s job, and writing to a file needs open() or print(..., file=f).",
        topic="print", level=1,
        analogy="Like console.log in JavaScript or System.out.println in Java."),
    tf("In `print('#1 model')`, the `#` starts a comment, so only `print('` runs.", False,
       "Is the # inside or outside the quotes?",
       "A # inside a string is just a character, so this prints #1 model. Only a # outside any string starts a comment that runs to the end of the line. "
       "Editors colour the two differently, which is a quick way to tell.",
       topic="comments", level=1),
    mcq("What tells Python which lines belong inside an `if` block?",
        ["The indentation of the lines",
         "The curly braces around them",
         "The keyword `end` after them",
         "The semicolon after the block"], 0,
        "How would a person see where the block ends, just by looking?",
        "Every line indented under the `if ...:` line belongs to it; the first line back at the outer level ends the block. "
        "In JavaScript or Java braces mark the block and indentation is only for readers. In Python the indentation IS the structure, so it has to be consistent.",
        topic="indentation", level=1,
        diagram="""
 if score > 50:
     print("pass")    <- inside the if
     grade = "B"      <- inside the if
 print("done")        <- outside: always runs
"""),
    mcq("Which operator gives the remainder after division, such as the 1 left over from 7 divided by 3?",
        ["%", "/", "//", "**"], 0,
        "It's called the modulo operator.",
        "7 % 3 is 1. / gives the exact quotient (2.333...), // gives the whole-number quotient (2), and ** is power. "
        "A common use is `if step % 100 == 0:` to log every 100th training step.",
        topic="arithmetic", level=1),
    fill("In Python, '2 to the power 3' (which is 8) is written 2 ____ 3.", "**",
         "It isn't ^, which means something else in Python.",
         "** is the power operator, so 2 ** 3 == 8 and 10 ** -3 == 0.001. The ^ symbol that some calculators use for power means bitwise XOR in Python: 2 ^ 3 is 1.",
         topic="arithmetic", level=1),
    mcq("You want the average of two losses `a` and `b`. Which expression is right?",
        ["(a + b) / 2", "a + b / 2", "a + (b / 2)", "a + b // 2"], 0,
        "Division happens before addition unless you use brackets.",
        "Without brackets Python does b / 2 first and then adds a, as in school maths. Brackets force the sum first. "
        "The // version also floors the result. When in doubt, add brackets: they cost nothing and make your intent clear.",
        topic="precedence", level=1),
    mcq("What does a program do while it's running `input()`?",
        ["It waits until the user presses Enter",
         "It carries on and gets the answer later",
         "It reads the next line of the source file",
         "It stops the program and closes it"], 0,
        "Think of a prompt in a terminal.",
        "input() pauses the program, shows the prompt if you gave one, and waits. When the user presses Enter, it returns what they typed as a string and the program continues. "
        "That waiting is why input() doesn't fit scripts that run without a person, such as scheduled training jobs; they read files or command-line arguments instead.",
        topic="input", level=1),
    tf("You have to compile a .py file into an .exe or another build output before you can run it.", False,
       "What happens when you type `python hello.py`?",
       "There's no separate build step: `python hello.py` runs the file directly. Behind the scenes Python translates it into bytecode in memory, but you never run a compiler yourself. "
       "That quick edit-and-run loop is one reason Python is popular for experiments.",
       topic="execution", level=1),
    mcq("In Jupyter, what is the 'kernel'?",
        ["The process that runs your cells and keeps variables",
         "The file on disk that stores your cells and their outputs",
         "The first cell, which sets up the rest of the notebook",
         "The library that you import before using the notebook"], 0,
        "It's what you restart when things get stuck.",
        "The notebook page is only the interface; the kernel is a live Python process. A variable made in one cell stays in the kernel until you restart it, "
        "which is why cells can share data, and also why running cells out of order can confuse you.",
        topic="running", level=1,
        analogy="Like a browser tab (the notebook) talking to a running backend server (the kernel)."),
    tf("`help(len)` shows a short description of what `len` does and how to call it.", True,
       "What does the name of the function promise?",
       "help(len) prints len's documentation: its signature and a one-line description. It works on functions, modules and your own code (it shows the docstring). "
       "Press q to leave the help pager in a terminal.",
       topic="introspection", level=1),
    tf("In Python, each statement normally goes on its own line, and no semicolon is needed at the end.", True,
       "Compare with Java or C.",
       "The end of the line ends the statement. A semicolon is allowed (to put two statements on one line, or even at the end), but style guides discourage it. "
       "Coming from Java, leaving out the semicolons is one of the first habits to drop.",
       topic="line-structure", level=1),
    mcq("Why pass settings such as `--epochs 5` on the command line instead of editing the number inside the script?",
        ["To rerun the same code with different settings",
         "To make the same code run faster each time",
         "To save the new number inside the script",
         "To stop other users from seeing the settings"], 0,
        "What does editing the file cost you by the tenth run?",
        "Command-line arguments let you launch `python train.py --epochs 5` and `python train.py --epochs 20` from the same untouched file, which also makes runs easy to script and log. "
        "Editing the file each time is slow and easy to forget, so you lose track of which setting produced which result.",
        topic="cli-args", level=1,
        analogy="Like query parameters in a URL: the same page, shown with different settings."),

    # ---------------------------------------------------------------- level 2
    mcq("`e = 3` and `l = 0.25`. Which line prints exactly `epoch=3 loss=0.25`?",
        ['print(f"epoch={e} loss={l}")',
         'print("epoch=" + e + " loss=" + l)',
         'print("epoch=", e, "loss=", l)',
         'print("epoch={e} loss={l}")'], 0,
        "Watch for a TypeError, extra spaces, and a missing letter.",
        "The f-string fills in each {} with the value. Joining with + fails with TypeError because e and l aren't strings. Separate arguments get a space between them, giving 'epoch= 3 loss= 0.25'. "
        "Without the f prefix the braces print literally.",
        topic="print", level=2),
    fill("The keyword argument that replaces the newline print() adds at the end is ____.", "end",
         "Its default value is '\\n'.",
         "print('loading', end='') keeps the cursor on the same line, and end='\\r' returns to the start of the line, which is how simple progress counters overwrite themselves. "
         "sep is the other one: it goes between arguments.",
         topic="print", level=2),
    mcq("Why put the training loop of train.py under `if __name__ == \"__main__\":`?",
        ["So that importing the file won't start training",
         "So that the training loop runs faster on each epoch",
         "So that Python agrees to run the file at all",
         "So that the training loop runs on the GPU"], 0,
        "What is __name__ when the file is imported rather than run?",
        "When you run the file, __name__ is '__main__' and the block runs. When another file does `import train`, __name__ is 'train' and the block is skipped, "
        "so only the functions get defined. Without the guard, a test that imports one helper would kick off a full training run.",
        topic="running", level=2,
        analogy="Like a Node module that only starts the server when `require.main === module`."),
    tf("An `else:` must be indented to the same level as the `if:` it belongs to.", True,
       "Indentation is how Python pairs them.",
       "Python matches else to the if at the same indentation. Indent it differently and you get a SyntaxError or IndentationError, or, with nested ifs, it quietly pairs with a different if. This is also why Python has no 'dangling else' ambiguity.",
       topic="indentation", level=2),
    mcq("Which comment is the most useful?",
        ["# skip line 1: it holds column names",
         "# add 1 to i, then store it in i",
         "# loop over all of the rows here",
         "# this is a variable called rows"], 0,
        "A good comment says something the code can't.",
        "The code already shows WHAT happens (i += 1). Comments are most valuable for WHY: a reason, an assumption or a warning a reader couldn't guess. "
        "Comments that just repeat the code go stale and add noise, and reviewers will ask you to delete them.",
        topic="comments", level=2),
    mcq("A dataset has 100 samples and a batch size of 32. Which expression gives the number of batches, counting the smaller last batch?",
        ["(100 + 32 - 1) // 32",
         "(100 - 32 + 1) // 32",
         "(100 - 1) // 32",
         "round(100 / 32)"], 0,
        "100 // 32 is 3, but 3 * 32 is only 96.",
        "Adding batch_size - 1 before the floor division rounds UP: (100 + 31) // 32 is 4. (100 - 1) // 32 and round(100 / 32) both give 3, which misses the last 4 samples, and swapping the signs gives 69 // 32 = 2. math.ceil(100 / 32) also works; this is what len(DataLoader) gives with drop_last=False.",
        topic="arithmetic", level=2,
        diagram="""
 samples: 100, batch: 32
 [32][32][32][4]   -> 4 batches
 100 // 32         -> 3  (drops the last 4)
 (100 + 31) // 32  -> 4
"""),
    tf("`-7 // 2` and `int(-7 / 2)` give the same result.", False,
       "One floors, the other truncates.",
       "-7 // 2 floors toward minus infinity and gives -4. -7 / 2 is -3.5, and int() truncates toward zero, giving -3. "
       "For positive numbers they agree, which is why the difference shows up only in edge cases, such as negative offsets or time deltas.",
       topic="arithmetic", level=2),
    mcq("In what order does Python evaluate the operators in `a + b * c ** 2`?",
        ["** first, then *, then +",
         "+ first, then *, then **",
         "* first, then **, then +",
         "** first, then +, then *"], 0,
        "Work it out with a = 1, b = 2, c = 3, as in school maths.",
        "The order is ** then * / // % then + -. So with a = 1, b = 2, c = 3 the result is 1 + 2 * 9 = 19. "
        "This is the same order as in maths class; brackets override it.",
        topic="precedence", level=2,
        diagram="""
 a + b * c ** 2
         '----'  1. c ** 2
     '--------'  2. b * (...)
 '------------'  3. a + (...)
"""),
    fill("`age = int(input())` crashes when the user types 'ten'. The exception raised is ____.", "ValueError",
         "The type is fine (a str); the content isn't.",
         "int('ten') raises ValueError: invalid literal for int() with base 10. A TypeError would mean the wrong type was passed (e.g. int(None)). "
         "Wrap the conversion in try/except ValueError and ask again, the same way a form shows 'please enter a number'.",
         topic="input", level=2),
    mcq("Why does `dir('')` list names like `__len__` and `__add__`?",
        ["They're special methods that Python calls for you",
         "They're private methods that raise an error if used",
         "They're old methods, kept for Python 2 programs",
         "They're methods that str no longer supports"], 0,
        "What happens behind the scenes when you write len(s) or s + t?",
        "Double-underscore ('dunder') methods are hooks for built-in syntax: len() calls __len__, + calls __add__, print() calls __str__. "
        "To see only the everyday methods, filter them out: [n for n in dir('') if not n.startswith('_')].",
        topic="introspection", level=2),
    tf("A semicolon at the end of a line, as in `x = 1;`, is a SyntaxError in Python.", False,
       "A semicolon separates statements. Does something have to follow it?",
       "A trailing semicolon is legal (it just ends the statement), so pasted Java/JS habits still run. PEP 8 and linters flag it as unnecessary. "
       "In Jupyter it has one real use: ending a cell's last line with ; hides its displayed value, e.g. plt.plot(x);",
       topic="line-structure", level=2,
       code="x = 1;\nprint(x)"),
    fill("The standard-library module that parses named command-line options such as `--lr 0.01` is ____.", "argparse",
         "Its job is to parse what follows the script name, and its name says so.",
         "argparse turns sys.argv into an object with typed attributes, generates --help automatically, and reports errors for bad values. "
         "Reading sys.argv by hand works for one argument but gets fragile fast. Larger ML projects often add a config tool on top (Hydra, a YAML file).",
         topic="cli-args", level=2),

    # ---------------------------------------------------------------- level 3
    mcq("`print(model)` shows `<__main__.Model object at 0x7f...>`. Why?",
        ["The class has no __str__ or __repr__ of its own",
         "The object was deleted before it was printed",
         "The object is stored in the memory of a GPU",
         "The print function can display only strings"], 0,
        "What does print() call on an object to get its text?",
        "print calls str(obj), which uses __str__, falling back to __repr__, falling back to object's default: the class name and a memory address. Define __repr__ to return something like Model(layers=3). PyTorch modules do this, which is why print(model) lists the layers. Like overriding toString() in Java.",
        topic="print", level=3),
    fill("`m, s = ____(3725, 60)` gives the minutes and the leftover seconds in one call.", "divmod",
         "It does // and % together.",
         "divmod(3725, 60) returns (62, 5): 62 minutes and 5 seconds. Call it again on the minutes for hours. "
         "It's handy for formatting training ETAs, and it's one operation instead of two.",
         topic="arithmetic", level=3),
    tf("`a == (a // b) * b + a % b` holds for every pair of ints with `b != 0`, including negative ones.", True,
       "This identity is what decides how // and % behave together.",
       "Python defines // as floor division and then picks % so this identity always holds; that's why % takes the sign of the divisor. "
       "With a = -7 and b = 2: -4 * 2 + 1 == -7. C and Java truncate instead, and the identity holds with a negative remainder there.",
       topic="arithmetic", level=3,
       code="a, b = -7, 2\nprint(a // b, a % b, (a // b) * b + a % b == a)"),
    mcq("How does Python read `a < b == c`?",
        ["As a < b and b == c",
         "As (a < b) == c",
         "As a < (b == c)",
         "As a SyntaxError"], 0,
        "1 < x < 10 is valid Python. Does == follow the same rule?",
        "Comparisons chain like in maths: a < b == c means a < b and b == c, with b evaluated once. So 1 < 2 == 2 is True. "
        "Reading it as (a < b) == c would compare a bool with c, which is how C and JavaScript treat it. Add brackets if you really mean that.",
        topic="precedence", level=3,
        code="print(1 < 2 == 2, (1 < 2) == 2)"),
    mcq("A typo `loger.error(...)` sits in an except branch that rarely runs, and it shipped to production. Why didn't Python catch it when the file loaded?",
        ["Names are looked up only when the line runs",
         "Except blocks are skipped by the compiler",
         "Misspelled names are replaced with None",
         "Production servers switch error checks off"], 0,
        "Is `loger.error(...)` valid syntax?",
        "The line is syntactically fine, so compiling succeeds; NameError fires only if that branch executes, often at the worst possible moment. "
        "A static checker (pyflakes/ruff, mypy) reports undefined names without running anything, like a TypeScript compiler would. Tests that force the error path also help.",
        topic="execution", level=3,
        analogy="Like plain JavaScript, where a misspelled variable in a rarely-clicked handler only fails when someone clicks it."),
    fill("You edited utils.py, but running `import utils` again in the same notebook kernel still uses the old code. Call importlib.____(utils) to load the changes.", "reload",
         "The old code is cached. What do you want Python to do with the file?",
         "import checks sys.modules first and returns the cached module, so a second import does nothing. importlib.reload(utils) re-runs the file. "
         "Objects created before the reload keep the old code, though, so many people use the %autoreload 2 extension or simply restart the kernel.",
         topic="running", level=3),
    mcq("With `p.add_argument('--layers', type=int, nargs='+')`, what is `args.layers` after `--layers 64 32`?",
        ["[64, 32]", "'64 32'", "64", "['64', '32']"], 0,
        "nargs='+' means 'one or more values'; type= is applied to each.",
        "nargs='+' collects every value after the option into a list, and type=int converts each one. Without nargs you'd get an error for the extra value; without type you'd get strings. "
        "It's a clean way to pass a list of hidden-layer sizes to a training script.",
        topic="cli-args", level=3,
        code="import argparse\np = argparse.ArgumentParser()\np.add_argument('--layers', type=int, nargs='+')\nprint(p.parse_args(['--layers', '64', '32']).layers)"),
    tf("`input().split()` with no argument splits on any run of whitespace, so extra spaces don't create empty strings.", True,
       "Compare split() with split(' ').",
       "split() with no argument treats any run of spaces, tabs or newlines as one separator and drops leading and trailing whitespace. "
       "split(' ') splits on every single space, so 'a  b' gives ['a', '', 'b'] and int('') then fails.",
       topic="input", level=3,
       code="print('a  b '.split(), 'a  b '.split(' '))"),
    mcq("Why does this function return None instead of the sum?",
        ["The bare `return` ends there; the next line never runs",
         "The indented line is joined on, but its value is lost",
         "The return statement takes only names, not expressions",
         "The name total is used twice, so the sum is overwritten"], 0,
        "Is any bracket open at the end of the `return` line?",
        "Python only joins lines inside open brackets (or after a backslash). A bare `return` is a complete statement, and the next line is just an expression that never runs. Open a bracket on the return line, return (a + b), and break the line inside it. JavaScript has the same trap through automatic semicolon insertion.",
        topic="line-structure", level=3,
        code="def total(a, b):\n    return\n    a + b\n\nprint(total(1, 2))"),

    # ---------------------------------------------------------------- level 4
    mcq("How does Python know that a cached .pyc file is out of date after you edit the source?",
        ["It stores the source's modification time and size",
         "It recompiles each of the files on every run",
         "It compares the bytecode with the source, line by line",
         "It doesn't; you have to delete __pycache__ by hand"], 0,
        "How could you spot an edited file without reading all of it?",
        "By default the .pyc header holds a magic number (the Python version), then the source's mtime and size (or, with PEP 552, a hash of the source). On import Python compares them with the source file and rewrites a stale .pyc. Hash-based .pyc files exist for reproducible builds, where timestamps aren't reliable.",
        topic="execution", level=4,
        analogy="Like make or an incremental TypeScript build: rebuild an output only when its source has changed."),
    tf("Python 3 raises TabError for any file that indents one block with tabs and a different block with spaces.", False,
       "When does the width of a tab change what the code means?",
       "TabError is raised only when the meaning would depend on how wide a tab is, such as a tab line and a space line inside the same block. Two separate blocks, one all tabs and one all spaces, each read the same at any tab width, so the file is legal. It is still a bad idea: one edit can mix them. Set your editor to insert 4 spaces.",
       topic="indentation", level=4),
    mcq("In an interview you write a binary search with `mid = (lo + hi) // 2`. Why is this fine in Python but a famous bug in Java?",
        ["Python ints can't overflow, while Java's int can wrap",
         "Python's // raises an error when the sum overflows",
         "Java's / rounds up, so mid can go past the end",
         "Java has no integer division, so mid is a fraction"], 0,
        "What if lo and hi are both above two billion?",
        "In Java (and C) lo + hi can exceed the int range for huge arrays and wrap to a negative index; this bug sat in the JDK's binary search for years. Python ints grow as needed, so the plain form is correct. The overflow trap comes back with NumPy int32 arrays, and the safe form costs nothing, so mentioning it scores points. The safe Java form is lo + (hi - lo) / 2.",
        topic="arithmetic", level=4),
    fill("`inspect.____(fn)` returns the source code of a Python function as a string.", "getsource",
         "Its sibling functions are getdoc and getfile.",
         "inspect.getsource reads the function's file using fn.__code__.co_filename and line numbers, so it fails for built-ins written in C and for code typed straight into the REPL. "
         "Jupyter's fn?? uses it. Other helpers: inspect.signature, inspect.getdoc, inspect.getfile.",
         topic="introspection", level=4),
    tf("`print(a, b)` builds the whole line as one string and writes it to the file in a single call.", False,
       "Give print a file object that counts its write() calls.",
       "CPython's print writes each piece separately: str(a), the separator, str(b), then end, so this snippet counts 4 writes. "
       "That's why prints from several threads can interleave mid-line. Build the line first (an f-string) or use logging, which formats each record before writing it.",
       topic="print", level=4,
       code="class Counter:\n    calls = 0\n    def write(self, s):\n        Counter.calls += 1\n\nprint('a', 'b', file=Counter())\nprint(Counter.calls)"),
    mcq("Why is `ok = flag == not other` a SyntaxError?",
        ["`not` binds looser than `==`, so it needs brackets",
         "`not` can only be used at the start of an if condition",
         "`==` can't be used when one of the sides is a boolean",
         "`not` has to be written as `!` inside an expression"], 0,
        "How does Python read `not a == b`?",
        "In the grammar, comparisons take arithmetic expressions as operands, and `not x` sits one level looser than comparisons. So `not a == b` parses as not (a == b), but `a == not b` has nothing valid after ==. Brackets fix it. Coming from JS, where !b binds tightly, this one surprises people. Here, write flag == (not other).",
        topic="precedence", level=4,
        code='try:\n    compile("ok = flag == not other", "<t>", "exec")\nexcept SyntaxError:\n    print("SyntaxError")'),
    mcq("A script wraps its main code in `try: ... except: print('error')`. Calling `sys.exit(2)` inside it doesn't stop the script. Why?",
        ["sys.exit raises SystemExit, which a bare except catches",
         "sys.exit works only in a function, not at the top level",
         "sys.exit ignores codes above 1, so the script goes on",
         "sys.exit waits for the try block, and print cancels it"], 0,
        "What does sys.exit do under the hood?",
        "sys.exit raises SystemExit, which normally travels up and ends the program. A bare except (or except BaseException) swallows it, so the script keeps going and exits with 0. SystemExit and KeyboardInterrupt inherit from BaseException, not Exception, precisely so that `except Exception:` lets them through. Same for Ctrl+C during training. So catch Exception, not everything.",
        topic="cli-args", level=4,
        code='import sys\ntry:\n    sys.exit(2)\nexcept:\n    print("swallowed")\nprint("still running")',
        diagram="""
 BaseException
  +-- SystemExit         <- sys.exit()
  +-- KeyboardInterrupt  <- Ctrl+C
  +-- Exception          <- ValueError, TypeError, ...
"""),
]
