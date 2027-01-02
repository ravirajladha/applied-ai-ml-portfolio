from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-errors"

TOPICS = [
    ("tracebacks", "Reading tracebacks"),
    ("builtin-errors", "Common built-in exceptions"),
    ("try-except", "try / except / else / finally"),
    ("catching", "Catching well: specific vs bare, hierarchy"),
    ("raising", "raise, re-raise and chaining"),
    ("custom-exceptions", "Custom exception classes"),
    ("context-managers", "with and context managers"),
    ("assert-warnings", "assert and warnings"),
    ("debugging", "Debugging: print, logging, pdb"),
    ("exception-groups", "ExceptionGroup and except*"),
    ("ml-patterns", "Error handling in real ML code"),
]

LESSONS = {
    "tracebacks": lesson(
        "When Python crashes it prints a traceback: the chain of calls that led to the error. "
        "Reading it in the right order tells you what went wrong and where, usually in under a minute.",
        ["The last line is `ErrorType: message`, such as `KeyError: 'label'`. The word before the colon is the kind "
         "of error, and the text after it is the detail.",
         "The lines above it are frames, one per function call, each with a file, a line number and the code on that "
         "line. They are printed oldest first, so the call that raised is at the bottom.",
         "Read from the bottom up: first the error line, then the frame just above it, which is where the error was raised.",
         "When the bottom frames are inside a library such as pandas, walk up to the last frame from your own file. "
         "The bug is usually in what your code passed in.",
         "In Jupyter a frame reads `Cell In[12], line 4`: line 4 of the cell that ran as execution number 12. "
         "In a script, an error that nothing catches ends the run with a non-zero exit code."],
        example="""
Traceback (most recent call last):
  File "shop.py", line 6, in <module>
    total = bill("50rs", 2)
  File "shop.py", line 3, in bill
    return int(price) * qty
           ~~~^^^^^^^
ValueError: invalid literal for int() with base 10: '50rs'

Read it bottom-up:
  what   ValueError, the text '50rs' is not a whole number
  where  shop.py line 3, inside bill()
  who    line 6 called bill() with the bad value
""",
        lang="text",
        trap="The first lines are not the error. They show where the program started. People fix the top frame and "
             "miss the real message, which is always the last line."),
    "builtin-errors": lesson(
        "Python gives each kind of error a name. Once you know the common names, the last line of a traceback "
        "already tells you what sort of bug to look for.",
        ["An exception is an object that describes an error. It stops the normal flow of the program unless some code catches it.",
         "`TypeError` means the wrong kind of object, as in `\"a\" + 1` or `len(5)`. `ValueError` means the right type "
         "but a value that cannot be used, as in `int(\"abc\")`.",
         "A missing dict key is `KeyError`, a list position out of range is `IndexError`, a name that was never "
         "defined is `NameError`, and a method or attribute the object does not have is `AttributeError`.",
         "Dividing by zero raises `ZeroDivisionError` for ints and floats alike, opening a file that is not there "
         "raises `FileNotFoundError`, and `next()` on an iterator with nothing left raises `StopIteration`.",
         "`SyntaxError` is different: Python finds it while reading the code, so no line of that file runs. "
         "The others happen while the code is running."],
        example="""
int("abc")           ValueError   right type, bad value
int(None)            TypeError    wrong type
"Rs " + 500          TypeError    str + int
a, b = [1, 2, 3]     ValueError   3 values, 2 names
{"a": 1}["b"]        KeyError     no such key
{"a": 1}.get("b")    None         get never raises
[1, 2, 3][5]         IndexError   no position 5
[1, 2, 3][5:9]       []           slices never raise
None.shape           AttributeError
{[1, 2]: "x"}        TypeError    a list cannot be a key
""",
        lang="text",
        trap="`int(\"3.5\")` raises `ValueError`. It does not give 3, because `int` on text accepts only a whole number "
             "(spaces around it are fine). Use `float(\"3.5\")` first if the text may have a decimal point."),
    "try-except": lesson(
        "`try` lets a program survive an error it expects, such as bad input, instead of crashing. "
        "The skill is knowing exactly which block runs when.",
        ["Code in `try:` runs normally. If a line raises, the rest of the `try` block is skipped and Python jumps "
         "to the first `except` clause whose error type matches.",
         "When the `except` block finishes, the program carries on below the whole statement. If no clause matches, "
         "the error keeps travelling up to the caller.",
         "`else:` runs only when the `try` block finished with no error. `finally:` runs last in every case, even "
         "after a `return`, so cleanup goes there.",
         "`except (KeyError, IndexError) as e:` catches either type and gives the exception object the name `e`. "
         "Python deletes `e` when that block ends.",
         "Keep the `try` block small: only the lines that can raise the error you handle. A `try` with just "
         "`finally` and no `except` is also valid."],
        example="""
for s in ["8", "eight"]:
    try:
        n = int(s)
    except ValueError:
        print("not a number")
    else:
        print("ok", n)
    finally:
        print("checked", s)
# "8":     ok 8, then checked 8
# "eight": not a number, then checked eight
""",
        trap="`else` does not run after an error was caught. It runs only when `try` finished cleanly. "
             "Also, using `e` after its `except` block raises `NameError`, because Python has deleted the name."),
    "catching": lesson(
        "Catching too much is worse than catching nothing, because it hides real bugs. "
        "Catch only the errors you know how to handle.",
        ["Name the error you expect: `except ValueError:` catches `ValueError` and its subclasses and nothing else. "
         "A `TypeError` passes straight through.",
         "A bare `except:` catches everything, including the `KeyboardInterrupt` from Ctrl+C and the `NameError` "
         "from your own typo. Bugs stay hidden and a loop may refuse to stop.",
         "Exceptions form a family tree. `Exception` is the parent of the ordinary errors. `KeyboardInterrupt` and "
         "`SystemExit` sit beside it under `BaseException`, so `except Exception:` lets Ctrl+C through.",
         "Clauses are tried top to bottom and only the first match runs, so put the subclass first: "
         "`except ValueError:` above `except Exception:`.",
         "Catching a parent catches its children: `except LookupError:` handles both `KeyError` and `IndexError`. "
         "For unrelated types use a tuple, `except (A, B):`."],
        example="""
print(issubclass(KeyError, LookupError))         # True
print(issubclass(ValueError, Exception))         # True
print(issubclass(KeyboardInterrupt, Exception))  # False
try:
    int("x")
except ValueError:         # the specific clause first
    print("bad number")    # bad number
except Exception:
    print("something else")
""",
        trap="With `except Exception:` written above `except ValueError:`, the first clause matches every ordinary "
             "error, so the `ValueError` clause can never run. Python gives no warning about it."),
    "raising": lesson(
        "A function that cannot do its job should say so loudly. `raise` is how you signal an error yourself, "
        "and how you pass on one you caught.",
        ["`raise ValueError(\"age must be >= 0\")` creates an exception and stops the function at once. Raise when the "
         "caller must not carry on as if the call worked. Returning `None` hides the problem.",
         "The exception travels up the call stack until a matching `except` catches it, even several calls up. "
         "If nothing catches it, the program stops with a traceback.",
         "Pick the type by meaning: `TypeError` for the wrong kind of object, `ValueError` for the right type "
         "with a value that is not allowed, such as a negative batch size.",
         "Write the message for the person who will fix it: say what was expected and what arrived. "
         "The message is kept in `e.args[0]` and shown by `str(e)`.",
         "Inside `except`, a bare `raise` re-raises the same exception with its original traceback, so you can "
         "log and still let the caller see it. `raise NewError(...) from e` wraps it and keeps `e` as `__cause__`."],
        example="""
def set_lr(lr):
    if lr <= 0:
        raise ValueError(f"lr must be > 0, got {lr}")
    return lr
try:
    try:
        set_lr(-0.1)
    except ValueError:
        print("log it")    # log it
        raise              # the same error goes on up
except ValueError as e:
    print(e.args[0])       # lr must be > 0, got -0.1
""",
        trap="`raise e` and a bare `raise` both re-raise, but `raise e` adds the line of the `raise e` itself to the "
             "traceback, which is noise. A bare `raise` leaves the traceback as it was. Outside an `except` block a "
             "bare `raise` is a `RuntimeError`."),
    "custom-exceptions": lesson(
        "Your own exception classes give a problem a name that callers can catch on purpose, such as `ConfigError`, "
        "instead of a vague `Exception`.",
        ["A custom exception is a class that inherits from `Exception`: `class ConfigError(Exception): pass` is "
         "complete. By convention the name ends in `Error`.",
         "Raise and catch it like a built-in: `raise ConfigError(\"no lr\")`, then `except ConfigError:`. The caller "
         "handles exactly that problem and does not swallow unrelated bugs by accident.",
         "`except` matches subclasses too. A library defines one base class with specific errors under it, so a "
         "caller can catch one specific error, or everything from that library with a single clause.",
         "Inherit from a built-in when your error is a kind of it: `class BadLabelError(ValueError)` is still caught "
         "by `except ValueError:`.",
         "To carry extra data, write an `__init__` that stores the fields and calls `super().__init__(message)`, "
         "so `str(e)` and `e.args` keep working."],
        example="""
class DataError(Exception):
    pass
class BadLabelError(DataError):
    pass
try:
    raise BadLabelError("row 7 has no label")
except DataError as e:          # the base catches the child
    print(type(e).__name__, "-", e)
# BadLabelError - row 7 has no label
print(issubclass(BadLabelError, Exception))   # True
""",
        trap="Inherit from `Exception`, not `BaseException`. An error that subclasses `BaseException` directly slips "
             "past every `except Exception:` handler, just as Ctrl+C does, and crashes code that thought it was protected."),
    "context-managers": lesson(
        "Files, locks and settings must be released even when the code in between crashes. "
        "`with` does that cleanup for you every time.",
        ["`with open(\"data.csv\") as f:` closes the file when the block ends, whether it ends normally or with an "
         "error. The name `f` still exists afterwards, but the file is closed.",
         "The object after `with` is a context manager: it has an `__enter__` method that runs on the way in and an "
         "`__exit__` method that runs on the way out, even if the body raises.",
         "`as x` binds whatever `__enter__` returns, which is not always the manager itself. If `__enter__` returns "
         "nothing, `x` is `None`.",
         "`with a, b:` enters `a` then `b` and exits in reverse order. `with torch.no_grad():` follows the same "
         "protocol: gradient tracking is off inside the block and restored on exit.",
         "`@contextlib.contextmanager` turns a generator function into a context manager: the code before `yield` "
         "is the enter step and the code after it is the exit step. Wrap the `yield` in `try`/`finally`."],
        example="""
class Session:
    def __enter__(self):
        print("open")                # open
        return "db"
    def __exit__(self, et, e, tb):
        print("close", et.__name__)  # close ValueError
try:
    with Session() as s:
        print("using", s)            # using db
        int("x")
except ValueError:
    print("caught")                  # caught
""",
        trap="If `__exit__` returns a true value, Python treats the exception as handled and it vanishes silently. "
             "Return nothing (`None`) unless you really mean to suppress the error."),
    "assert-warnings": lesson(
        "`assert` is a quick self-check of your own assumptions, and a warning is a message that does not stop "
        "the program. Each has one job, and input checking is neither.",
        ["`assert cond` does nothing when `cond` is true and raises `AssertionError` when it is false. "
         "`assert cond, \"message\"` puts the message into the error.",
         "Use `assert` for things that must be true if your own code is right, such as `assert x.shape[1] == 784` "
         "inside a model. A failing assert means a bug in the program, not bad data from outside.",
         "Asserts can be switched off: running `python -O script.py` removes every `assert`. So never check user "
         "input or files with them. Use `if ...: raise ValueError(...)` for that.",
         "`warnings.warn(\"slow path\")` prints a warning to stderr and the program keeps running. It suits things "
         "the user should know that are not fatal, such as an argument that will be removed later."],
        example="""
import warnings

def mean(xs):
    assert len(xs) > 0, "xs is empty"
    return sum(xs) / len(xs)
print(mean([2, 4]))             # 3.0
try:
    mean([])
except AssertionError as e:
    print("bug:", e)            # bug: xs is empty
warnings.warn("old option")     # a message on stderr
print("still running")          # still running
""",
        trap="`assert (x > 0, \"msg\")` never fails. The brackets make a two-item tuple, and a non-empty tuple is "
             "always true. Write it without brackets: `assert x > 0, \"msg\"`."),
    "debugging": lesson(
        "When code misbehaves you need to see what it is doing. Print, logging and the debugger are three ways "
        "to look inside, from the quickest to the most powerful.",
        ["Start by printing the value and its position just before the failing line, for example the loop index and "
         "the item. That shows which input breaks the code.",
         "`breakpoint()` pauses the program on that line and opens `pdb`, the built-in debugger, where you can "
         "inspect variables and run the code one line at a time.",
         "`logging` is print with levels: `DEBUG < INFO < WARNING < ERROR < CRITICAL`. Only messages at or above "
         "the logger's level are shown, and the default level is `WARNING`.",
         "For long unattended runs prefer logging: levels, timestamps and a log file are set up in one place "
         "instead of in every call. Make one logger per module with `logging.getLogger(__name__)`.",
         "Inside an `except` block, `logger.exception(\"load failed\")` logs at `ERROR` level and adds the full "
         "traceback. `logger.error(\"load failed\", exc_info=True)` does the same."],
        example="""
import logging, sys

log = logging.getLogger("lesson_demo")
log.addHandler(logging.StreamHandler(sys.stdout))
log.info("epoch 1 start")      # nothing: below WARNING
log.warning("lr looks high")   # lr looks high
log.setLevel(logging.INFO)
log.info("epoch 2 start")      # epoch 2 start
log.debug("batch 0 loss")      # nothing: below INFO
""",
        trap="`logging.debug(...)` and `logging.info(...)` print nothing by default and raise no error, because the "
             "default level is `WARNING`. Set the level, for example `logging.basicConfig(level=logging.INFO)`."),
    "exception-groups": lesson(
        "Sometimes several things fail at once, for example three downloads running in parallel. "
        "An `ExceptionGroup` carries all of those errors together so that none is lost.",
        ["An `ExceptionGroup` (Python 3.11 and later) is one exception that wraps a list of others: "
         "`ExceptionGroup(\"msg\", [ValueError(\"a\"), KeyError(\"b\")])`. The wrapped errors are in `.exceptions`.",
         "You meet groups mostly in concurrent code. `asyncio.TaskGroup` raises one when its tasks fail, holding "
         "the errors of all the failed tasks.",
         "`except* ValueError:` handles the `ValueError`s inside a group. Unlike plain `except`, every matching "
         "`except*` clause runs, each one for its own part of the group.",
         "In `except* ValueError as eg:`, the name `eg` is itself a group that holds only the matching errors. "
         "Any part that no clause handles is raised again after the handlers finish."],
        example="""
try:
    raise ExceptionGroup("batch failed", [
        ValueError("bad row"),
        KeyError("label"),
        ValueError("bad date"),
    ])
except* ValueError as eg:
    print(len(eg.exceptions), "value errors")
except* KeyError as eg:
    print("missing key:", eg.exceptions[0])
# 2 value errors
# missing key: 'label'
""",
        trap="A plain `except ValueError:` does not catch an `ExceptionGroup` that contains a `ValueError`. The group "
             "is a different type, so it passes straight through. Use `except* ValueError:` to reach inside."),
    "ml-patterns": lesson(
        "Data jobs and long training runs fail in ordinary ways: a bad row, a flaky network, a loss that turns "
        "into NaN. A few habits keep a pipeline running and keep it honest.",
        ["Handle bad data one item at a time: put `try`/`except ValueError` around the parsing of a single row "
         "inside the loop, so one bad row does not end the whole load.",
         "Never skip silently. Count and log what was skipped, and stop if too many rows fail. Otherwise the model "
         "trains on far less data than you think.",
         "Retry only errors that can go away on their own, such as `ConnectionError` or a timeout, and only a "
         "fixed number of times. A bad request or a wrong password fails the same way on every attempt.",
         "NaN and infinity are ordinary float values, so a NaN loss raises nothing and training carries on "
         "uselessly. Test each loss with `math.isfinite` and raise your own error at the first bad step.",
         "A relative path such as `data/train.csv` is looked up from the current working directory, so a sudden "
         "`FileNotFoundError` often means the code was started from a different folder."],
        example="""
import math

rows = ["120", "abc", "75", ""]
total, skipped = 0, []
for i, s in enumerate(rows):
    try:
        total += int(s)
    except ValueError:
        skipped.append(i)      # remember what was skipped
print(total, "skipped:", skipped)    # 195 skipped: [1, 3]
loss = float("nan")
print(loss == loss, math.isfinite(loss))   # False False
""",
        trap="`except Exception: continue` around every row hides real bugs as well as bad data. A typo in a column "
             "name then skips all the rows without a word. Catch the narrow error, count the skips and fail past a limit."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ L1
    mcq("A notebook cell crashes with the traceback below. What kind of error happened?",
        ["KeyError", "load_labels", "train.py", "line 12"], 0,
        "Most lines of a traceback say where. Which line says what went wrong?",
        "The last line is always `ErrorType: message`. Here it is KeyError: the dict has no key 'label'. "
        "The File/line entries above only tell you where.",
        code='Traceback (most recent call last):\n'
             '  File "train.py", line 30, in <module>\n'
             '    y = load_labels(rows)\n'
             '  File "train.py", line 12, in load_labels\n'
             '    return [r["label"] for r in rows]\n'
             "KeyError: 'label'",
        lang="text", topic="tracebacks", level=1),
    tf("In a Python traceback, the most recent call (where the error was actually raised) is printed at the bottom.", True,
       "Picture the last traceback you saw: which frame sat just above the error message?",
       "Python prints the call chain oldest-first, so the frame that raised is the last one, just above the error line. "
       "Read it bottom-up.",
       analogy="Like scrolling a chat: the newest message is at the bottom.",
       topic="tracebacks", level=1),
    out('scores = {"alice": 90}\nprint(scores["bob"])',
        ["KeyError", "None", "IndexError", "0"], 0,
        "Are square brackets as forgiving as `.get` when the key is missing?",
        "`d[key]` raises KeyError when the key is missing. It does not return None (that is what `.get` does).",
        topic="builtin-errors", level=1),
    out("nums = [10, 20, 30]\nprint(nums[3])",
        ["IndexError", "30", "KeyError", "None"], 0,
        "Python counts positions from 0.",
        "The valid positions are 0, 1, 2. Position 3 is past the end, so Python raises IndexError.",
        analogy="Like arr[3] on a 3-element array in Java (ArrayIndexOutOfBoundsException), except JavaScript would quietly give undefined.",
        diagram="index:  0    1    2\nvalue: 10   20   30\n               nums[3] -> off the end",
        topic="builtin-errors", level=1),
    out('print(int("3.5"))',
        ["ValueError", "3", "3.5", "TypeError"], 0,
        "What does `int` expect a piece of text to look like?",
        "int() parses the string as an integer literal; '3.5' isn't one, so ValueError. "
        "Use int(float('3.5')) if you want 3.",
        topic="builtin-errors", level=1),
    out('scores = {"alice": 90}\nprint(scores.get("bob"))',
        ["None", "KeyError", "0", "bob"], 0,
        ".get is the polite version of square brackets.",
        "`dict.get(key)` returns None (or the default you pass) instead of raising KeyError.",
        analogy="Like optional chaining `obj?.bob` in JavaScript: no crash, just nothing.",
        topic="builtin-errors", level=1),
    out('name = "ravi"\nprint(name.shout())',
        ["AttributeError", "NameError", "TypeError", "RAVI"], 0,
        "Which part of `name.shout()` is Python unable to find?",
        "Strings have no method called shout, so looking it up raises AttributeError. "
        "NameError is for a variable name that doesn't exist at all.",
        topic="builtin-errors", level=1),
    mcq("You type `print(totl)` but your variable is called `total`. Which error do you get?",
        ["NameError", "AttributeError", "ValueError", "SyntaxError"], 0,
        "Python is looking for a variable it has never seen.",
        "NameError: name 'totl' is not defined. A typo in a variable name is the most common cause.",
        topic="builtin-errors", level=1),
    out('try:\n    n = int("ten")\nexcept ValueError:\n    n = 0\nprint(n)',
        ["0", "ten", "10", "ValueError"], 0,
        "Does `int` succeed on 'ten'? Follow what runs next.",
        "int('ten') raises ValueError, the except block catches it and sets n = 0, then the program continues.",
        topic="try-except", level=1),
    out('try:\n    print("A")\n    x = int("5")\n    print("B")\nexcept ValueError:\n    print("C")',
        ["A\nB", "A\nC", "A\nB\nC", "C"], 0,
        "Does int('5') actually fail?",
        "'5' is a valid integer, so nothing is raised: both prints in try run and the except block is skipped.",
        topic="try-except", level=1),
    tf("If line 2 of a try block raises an error, lines 3 and 4 of that try block still run before the except block.", False,
       "Where does control go the moment line 2 raises?",
       "The moment a line raises, Python jumps straight to the matching except. The rest of the try block is skipped.",
       topic="try-except", level=1),
    fill("JavaScript and Java use `catch`. In Python the matching keyword is `_____`.", "except",
         "It's the word that follows a try block.",
         "Python spells it `try: ... except SomeError: ...`.",
         topic="try-except", level=1),
    mcq("Why do experienced developers avoid a bare `except:` (with no error type)?",
        ["It hides real bugs by catching everything, even Ctrl+C",
         "It catches only ValueError, so other errors slip past it",
         "It is a syntax error in Python 3, so the file won't run",
         "It makes the code inside the try block run more slowly"], 0,
        "What happens if the error is a bug you didn't expect?",
        "A bare except catches every exception, including NameError from typos and KeyboardInterrupt from Ctrl+C. "
        "Catch the specific error you can handle instead.",
        analogy="Like `catch (Throwable t) {}` in Java: it compiles, but it swallows things you never meant to swallow.",
        topic="catching", level=1),
    out('def set_age(age):\n    if age < 0:\n        raise ValueError("age must be >= 0")\n    return age\n\n'
        'try:\n    set_age(-1)\nexcept ValueError as e:\n    print(e)',
        ["age must be >= 0", "ValueError", "-1", "None"], 0,
        "What does printing an exception object show?",
        "raise creates the ValueError with a message; `print(e)` prints just that message.",
        topic="raising", level=1),
    fill("To signal an error yourself (like `throw` in JavaScript), you write `_____ ValueError(\"bad input\")`.", "raise",
         "Python doesn't use the word throw.",
         "`raise` is Python's throw: `raise ValueError('bad input')`.",
         topic="raising", level=1),
    mcq("What is the usual way to create your own error type?",
        ["class ConfigError(Exception): pass",
         "def ConfigError(Exception): raise",
         "ConfigError = Exception(\"config\")",
         "class ConfigError: raise Exception"], 0,
        "How would you expect ValueError itself to be defined?",
        "A custom exception is a class inheriting from Exception. `pass` is enough; it already has a message.",
        topic="custom-exceptions", level=1),
    mcq("What is the main benefit of `with open(\"data.csv\") as f:` over `f = open(\"data.csv\")`?",
        ["The file is closed when the block ends, even after an error",
         "The file is read faster, because it is opened in one step",
         "The whole file is loaded into memory before the block runs",
         "The file is created first if it doesn't exist on the disk"], 0,
        "What do people forget to call at the end?",
        "`with` guarantees f.close() runs when the indented block finishes, whether normally or by an exception.",
        analogy="Like Java try-with-resources: the resource is released for you.",
        topic="context-managers", level=1),
    out('import io\n\nwith io.StringIO("hello") as f:\n    print(f.read())\nprint(f.closed)',
        ["hello\nTrue", "hello\nFalse", "True", "hello"], 0,
        "StringIO behaves like a file that lives in memory. What does `with` do at the end?",
        "Inside the block we read 'hello'. Leaving the block closes the file-like object, so f.closed is True.",
        topic="context-managers", level=1),
    out('x = 5\nassert x > 0\nprint("ok")',
        ["ok", "AssertionError", "True", "nothing is printed"], 0,
        "What is the value of the condition here?",
        "x > 0 is True, so assert does nothing and the program continues.",
        topic="assert-warnings", level=1),
    out('x = -1\nassert x > 0, "x must be positive"\nprint("ok")',
        ["AssertionError", "ok", "ValueError", "x must be positive"], 0,
        "Check the condition, then ask what the text after the comma is for.",
        "A failing assert raises AssertionError (with the message after the comma), so 'ok' never prints.",
        topic="assert-warnings", level=1),
    mcq("What does putting `breakpoint()` on a line do when the script runs?",
        ["Pauses there and opens the pdb debugger",
         "Stops the program there with an error",
         "Prints every local variable and carries on",
         "Marks the line in the editor and does nothing else"], 0,
        "It's the Python version of the `debugger;` statement in JavaScript.",
        "breakpoint() starts pdb at that line. You can print variables (p x), step (n), continue (c) or quit (q).",
        topic="debugging", level=1),

    # ------------------------------------------------------------------ L2
    mcq("The traceback below comes from your training script. Where should you look first to fix the bug?",
        ["prep.py line 8, the last frame in your own code",
         "base.py line 3812, the frame that raised the error",
         "train.py line 40, the first frame of the traceback",
         "frame.py line 4102, the first frame inside pandas"], 0,
        "Which of these lines could contain the mistake, not just react to it?",
        "The error is raised deep inside pandas, but the cause is what your code passed in. "
        "Find the lowest frame that's in your file: there you asked for the column 'lable'.",
        code='Traceback (most recent call last):\n'
             '  File "train.py", line 40, in <module>\n'
             '    X = prep(df)\n'
             '  File "prep.py", line 8, in prep\n'
             '    return df["lable"]\n'
             '  File ".../pandas/core/frame.py", line 4102, in __getitem__\n'
             '  File ".../pandas/core/indexes/base.py", line 3812, in get_loc\n'
             "KeyError: 'lable'",
        lang="text", topic="tracebacks", level=2),
    out('try:\n    print("try")\nexcept ValueError:\n    print("except")\nelse:\n    print("else")\nfinally:\n    print("finally")',
        ["try\nelse\nfinally", "try\nfinally", "try\nexcept\nelse\nfinally", "try\nelse"], 0,
        "Nothing raises here. Which of the three extra blocks still run?",
        "No exception: except is skipped, else runs because try finished cleanly, finally always runs.",
        diagram="try --ok----> else ----+\n |                      +--> finally\n +--error--> except --+",
        topic="try-except", level=2),
    out('try:\n    print("try")\n    1 / 0\nexcept ZeroDivisionError:\n    print("except")\nelse:\n    print("else")\nfinally:\n    print("finally")',
        ["try\nexcept\nfinally", "try\nexcept\nelse\nfinally", "try\nelse\nfinally", "try\nfinally"], 0,
        "Did the `try` block finish cleanly?",
        "The division raises, so except runs; else is skipped because try did not finish cleanly; finally always runs.",
        topic="try-except", level=2),
    out('try:\n    int("x")\nexcept Exception:\n    print("general")\nexcept ValueError:\n    print("value")',
        ["general", "value", "general\nvalue", "ValueError"], 0,
        "Which clause does Python test first, and does a ValueError fit it?",
        "ValueError is a subclass of Exception, so the first clause matches and the second is unreachable. "
        "Always put the more specific exception first.",
        topic="catching", level=2),
    out('try:\n    [][0]\nexcept (KeyError, IndexError) as e:\n    print(type(e).__name__)',
        ["IndexError", "KeyError", "(KeyError, IndexError)", "LookupError"], 0,
        "Is `e` the tuple you listed, or the error that was actually raised?",
        "Indexing an empty list raises IndexError. `type(e).__name__` reports the real class, not the tuple.",
        topic="try-except", level=2),
    out('try:\n    1 / 0\nexcept ZeroDivisionError as e:\n    pass\nprint(e)',
        ["NameError", "division by zero", "None", "ZeroDivisionError"], 0,
        "Does the name `e` outlive its `except` block?",
        "At the end of an except block Python deletes `e` (to avoid a reference cycle with the traceback). "
        "Using it afterwards raises NameError. Copy it to another variable if you need it later.",
        topic="try-except", level=2),
    mcq("Which class is the direct parent of KeyboardInterrupt (raised when you press Ctrl+C)?",
        ["BaseException", "Exception", "RuntimeError", "SystemExit"], 0,
        "It's deliberately kept out of the normal 'error' family.",
        "KeyboardInterrupt, SystemExit and GeneratorExit inherit directly from BaseException, "
        "so `except Exception:` does not catch them and Ctrl+C still works.",
        diagram="BaseException\n|-- KeyboardInterrupt\n|-- SystemExit\n|-- GeneratorExit\n`-- Exception\n    |-- ValueError\n    |-- TypeError\n    `-- LookupError -> KeyError, IndexError",
        topic="catching", level=2),
    tf("`except Exception:` will catch a KeyboardInterrupt from pressing Ctrl+C.", False,
       "Look at where KeyboardInterrupt sits in the class tree.",
       "KeyboardInterrupt inherits from BaseException, not Exception, so `except Exception` lets it through. "
       "Only a bare `except:` or `except BaseException:` would swallow it.",
       topic="catching", level=2),
    out('def load():\n    try:\n        int("x")\n    except ValueError:\n        print("logging")\n        raise\n\n'
        'try:\n    load()\nexcept ValueError:\n    print("caller")',
        ["logging\ncaller", "logging", "caller", "logging\nValueError"], 0,
        "A bare `raise` inside except throws the same error again.",
        "load() logs and then re-raises the same ValueError, which the caller catches. "
        "Log-and-re-raise is the standard pattern when you can't fully handle an error.",
        topic="raising", level=2),
    tf("`raise ValueError` (no parentheses) is valid Python and raises a ValueError with an empty message.", True,
       "What is the difference between the class and an instance of it here?",
       "If you raise a class, Python calls it with no arguments. `raise ValueError()` and `raise ValueError` are equivalent.",
       topic="raising", level=2),
    out('class DataError(Exception):\n    pass\n\nclass MissingColumn(DataError):\n    pass\n\n'
        'try:\n    raise MissingColumn("label")\nexcept DataError as e:\n    print(type(e).__name__, e)',
        ["MissingColumn label", "DataError label", "MissingColumn", "MissingColumn: label"], 0,
        "How is MissingColumn related to the class named in `except`?",
        "MissingColumn is a DataError, so the clause matches. type(e) is still the real class, and str(e) is the message.",
        analogy="Like catching IOException in Java and receiving a FileNotFoundException.",
        topic="custom-exceptions", level=2),
    mcq("Why do libraries define one base exception (e.g. `class DataError(Exception)`) and several subclasses under it?",
        ["Callers can catch all of its errors, or just one kind",
         "Python can only raise errors that are two levels deep",
         "Subclasses add their parent's message to their own one",
         "Subclassed errors are quicker for the caller to catch"], 0,
        "Think about the person calling your code.",
        "A shared base lets callers write `except DataError` for 'anything from this library', "
        "while subclasses allow precise handling. requests (RequestException) and SQLAlchemy work this way.",
        topic="custom-exceptions", level=2),
    mcq("In `with ctx as x:`, what gets bound to `x`?",
        ["The value that ctx.__enter__() returns",
         "The value that ctx.__exit__() returns",
         "The value that ctx.__init__() returns",
         "The ctx object, whatever __enter__() does"], 0,
        "It's often the same object, but not always.",
        "`as x` receives the return value of __enter__. open() returns the file itself; other managers can return something else.",
        topic="context-managers", level=2),
    out('class Timer:\n    def __enter__(self):\n        print("enter")\n        return self\n'
        '    def __exit__(self, exc_type, exc, tb):\n        print("exit")\n\n'
        'with Timer():\n    print("body")',
        ["enter\nbody\nexit", "body\nenter\nexit", "enter\nexit\nbody", "enter\nbody"], 0,
        "One method runs on the way in, the other on the way out.",
        "`with` calls __enter__, runs the body, then calls __exit__.",
        topic="context-managers", level=2),
    out('class Guard:\n    def __enter__(self):\n        print("enter")\n'
        '    def __exit__(self, exc_type, exc, tb):\n        print("exit", exc_type.__name__)\n\n'
        'try:\n    with Guard():\n        raise KeyError("k")\nexcept KeyError:\n    print("caught")',
        ["enter\nexit KeyError\ncaught", "enter\ncaught", "enter\ncaught\nexit KeyError", "enter\nexit KeyError"], 0,
        "Does `__exit__` run when the body raises, and what does its return value do?",
        "__exit__ runs even when the body raises and receives the exception type. "
        "It returns None (falsy), so the KeyError keeps propagating to the outer except.",
        topic="context-managers", level=2),
    out("it = iter([])\nprint(next(it))",
        ["StopIteration", "None", "IndexError", "ValueError"], 0,
        "This is how a for loop knows an iterator is finished.",
        "next() on an exhausted iterator raises StopIteration. Use next(it, default) to get a default value instead.",
        topic="builtin-errors", level=2),
    out('open("no_such_file_for_quiz_9431.csv")',
        ["FileNotFoundError", "IOError", "ValueError", "None"], 0,
        "The name of the error says exactly what went wrong.",
        "Opening a missing file for reading raises FileNotFoundError (a subclass of OSError).",
        topic="builtin-errors", level=2),
    out('print(len(5))',
        ["TypeError", "ValueError", "1", "AttributeError"], 0,
        "Does an int have a length at all?",
        "len() needs something with a size (str, list, dict...). Passing an int is the wrong type: TypeError.",
        topic="builtin-errors", level=2),
    tf("`assert` is a good way to validate user input in a production web API.", False,
       "Can you count on an `assert` running in every environment?",
       "Running Python with -O removes every assert statement. Validate input with if + raise ValueError so the check can't disappear.",
       topic="assert-warnings", level=2),
    out('import logging, sys\n\nlog = logging.getLogger("quiz_default_level")\n'
        'log.addHandler(logging.StreamHandler(sys.stdout))\nlog.propagate = False\n\n'
        'log.debug("d")\nlog.info("i")\nlog.warning("w")',
        ["w", "d\ni\nw", "i\nw", "nothing is printed"], 0,
        "No level was set, so the logger inherits the root logger's default.",
        "The default level is WARNING, so debug and info are dropped and only 'w' prints. "
        "Call log.setLevel(logging.DEBUG) to see more.",
        topic="debugging", level=2),
    mcq("Which list is the logging levels from least to most severe?",
        ["DEBUG < INFO < WARNING < ERROR < CRITICAL",
         "INFO < DEBUG < WARNING < ERROR < CRITICAL",
         "DEBUG < WARNING < INFO < ERROR < CRITICAL",
         "TRACE < DEBUG < INFO < ERROR < FATAL"], 0,
        "Debug is the chattiest.",
        "DEBUG (10), INFO (20), WARNING (30), ERROR (40), CRITICAL (50). A logger shows its level and above.",
        topic="debugging", level=2),
    mcq("Why use `logging` instead of `print` in a training script that runs on a server overnight?",
        ["Level, format and destination are set in one place",
         "Each message is written faster than print can do it",
         "Print output can't be redirected to a file on a server",
         "Messages are saved to a file without any setup at all"], 0,
        "Think about turning noise up and down later.",
        "logging lets you filter by level, add timestamps and module names, and send output to files, all from one config. With print you'd have to edit or delete every line. By default logging writes to the screen, so the log file does need a line of setup.",
        topic="debugging", level=2),

    # ------------------------------------------------------------------ L3
    out('import traceback\n\ntry:\n    {}["x"]\nexcept KeyError:\n    text = traceback.format_exc()\n'
        'print(text.strip().splitlines()[-1])',
        ["KeyError: 'x'", "KeyError: x", "Traceback (most recent call last):", "KeyError"], 0,
        "format_exc returns the same text Python would have printed.",
        "traceback.format_exc() gives the full traceback as a string; its last line is `KeyError: 'x'` "
        "(KeyError shows the key with repr quotes). Handy for logging a caught error.",
        topic="tracebacks", level=3),
    mcq("A traceback contains two errors separated by: 'During handling of the above exception, another exception occurred:'. What happened?",
        ["An except block raised a new error while handling the first",
         "A loop raised the same error again on its second pass",
         "The second error was raised with `raise ... from` the first",
         "Two threads raised an error each at the same moment"], 0,
        "The second error is linked to the first automatically.",
        "Raising inside an except block chains the errors implicitly (__context__). "
        "With an explicit `raise New from old` the message says 'The above exception was the direct cause...' instead.",
        topic="tracebacks", level=3),
    out("count = 0\n\ndef inc():\n    count += 1\n\ninc()",
        ["UnboundLocalError", "NameError", "1", "TypeError"], 0,
        "Is `count` local or global inside `inc`?",
        "Because count is assigned inside inc, Python treats it as local, and `count += 1` reads it before it has a value. "
        "UnboundLocalError (a subclass of NameError). Fix with `global count` or, better, pass and return values.",
        topic="builtin-errors", level=3),
    out("print(issubclass(ModuleNotFoundError, ImportError), issubclass(KeyError, LookupError))",
        ["True True", "False True", "True False", "False False"], 0,
        "The built-in exceptions form a family tree.",
        "ModuleNotFoundError (no module of that name) is a subclass of ImportError; KeyError and IndexError are both LookupErrors.",
        topic="builtin-errors", level=3),
    out("def f(n):\n    return f(n + 1)\n\nf(0)",
        ["RecursionError", "StackOverflowError", "MemoryError", "RuntimeWarning"], 0,
        "Python has a guard against infinite recursion.",
        "When the call depth passes sys.getrecursionlimit() (about 1000), Python raises RecursionError, a subclass of RuntimeError.",
        topic="builtin-errors", level=3),
    out('d = {"a": 1, "b": 2}\nfor k in d:\n    d[k + "2"] = 0',
        ["RuntimeError", "KeyError", "nothing is printed", "TypeError"], 0,
        "What happens to the dict while the loop is walking it?",
        "Adding keys while iterating a dict raises RuntimeError: dictionary changed size during iteration. Loop over list(d) instead.",
        topic="builtin-errors", level=3),
    out('def f():\n    try:\n        return "try"\n    finally:\n        print("cleanup")\n\nprint(f())',
        ["cleanup\ntry", "try\ncleanup", "try", "cleanup"], 0,
        "finally runs before the function actually hands back its value.",
        "The return value is computed, then finally runs (printing 'cleanup'), and only then does f return 'try' to print.",
        topic="try-except", level=3),
    out('try:\n    try:\n        x = 1\n    except ValueError:\n        print("inner except")\n    else:\n        int("bad")\n'
        'except ValueError:\n    print("outer")',
        ["outer", "inner except", "inner except\nouter", "ValueError"], 0,
        "Is the else block protected by the except right above it?",
        "Errors in else are NOT caught by that try's except clauses; that's the point of else. "
        "The ValueError escapes to the outer handler.",
        topic="try-except", level=3),
    out('try:\n    try:\n        int("x")\n    except ValueError as e:\n        raise RuntimeError("bad config") from e\n'
        'except RuntimeError as err:\n    print(type(err.__cause__).__name__)',
        ["ValueError", "NoneType", "RuntimeError", "Exception"], 0,
        "`from e` records the original error on the new one.",
        "`raise X from e` sets X.__cause__ = e, so the root cause stays attached when you wrap a low-level error.",
        diagram="RuntimeError('bad config')\n   .__cause__   -> ValueError (explicit: raise ... from e)\n   .__context__ -> ValueError (set automatically)",
        analogy="Like Java's `new RuntimeException(\"bad config\", cause)`.",
        topic="raising", level=3),
    out('try:\n    try:\n        int("x")\n    except ValueError:\n        raise RuntimeError("bad config")\n'
        'except RuntimeError as err:\n    print(err.__cause__, type(err.__context__).__name__)',
        ["None ValueError", "ValueError ValueError", "None None", "ValueError None"], 0,
        "No `from` was used. Python still remembers something.",
        "Without `from`, __cause__ stays None, but Python automatically sets __context__ to the error being handled (implicit chaining).",
        topic="raising", level=3),
    mcq("What does `raise ConfigError(\"missing key\") from None` do?",
        ["Raises ConfigError and hides the original error in the traceback",
         "Raises ConfigError and drops its own message from the traceback",
         "Raises the original error and hides ConfigError in the traceback",
         "Raises ConfigError and names the original error as its cause"], 0,
        "It's about what the traceback shows.",
        "`from None` suppresses the 'During handling of the above exception' section, so users see only the clean error. "
        "Use it when the low-level error would just confuse them.",
        topic="raising", level=3),
    out('class HTTPError(Exception):\n    def __init__(self, status, msg):\n        super().__init__(msg)\n        self.status = status\n\n'
        'try:\n    raise HTTPError(404, "not found")\nexcept HTTPError as e:\n    print(e.status, e, e.args)',
        ["404 not found ('not found',)", "404 not found (404, 'not found')", "404 (404, 'not found') ('not found',)", "not found 404 ()"], 0,
        "args holds whatever was passed to super().__init__.",
        "The extra field lives on self.status. Only msg went to Exception.__init__, so str(e) is 'not found' and e.args is ('not found',).",
        topic="custom-exceptions", level=3),
    out('class Stop(BaseException):\n    pass\n\ntry:\n    try:\n        raise Stop()\n    except Exception:\n        print("caught by Exception")\n'
        'except BaseException:\n    print("escaped")',
        ["escaped", "caught by Exception", "caught by Exception\nescaped", "Stop"], 0,
        "Where does Stop sit in the tree relative to Exception?",
        "Stop inherits from BaseException, not Exception, so the inner clause doesn't match. "
        "That's why custom errors should subclass Exception: otherwise normal handlers miss them.",
        topic="custom-exceptions", level=3),
    out('class Quiet:\n    def __enter__(self):\n        return self\n    def __exit__(self, exc_type, exc, tb):\n        return True\n\n'
        'with Quiet():\n    1 / 0\nprint("after with")',
        ["after with", "ZeroDivisionError", "nothing is printed", "inf\nafter with"], 0,
        "What does a truthy return value from __exit__ mean?",
        "If __exit__ returns a truthy value, the exception is suppressed and execution continues after the with. "
        "Returning True by accident hides real errors.",
        topic="context-managers", level=3),
    out('from contextlib import contextmanager\n\n@contextmanager\ndef stage(name):\n    print("start", name)\n    try:\n        yield\n    finally:\n        print("end", name)\n\n'
        'with stage("load"):\n    print("working")',
        ["start load\nworking\nend load", "working\nstart load\nend load", "start load\nend load\nworking", "start load\nworking"], 0,
        "At which point in the generator does the `with` body run?",
        "@contextmanager turns a generator into a context manager: it runs up to yield, runs the body, then resumes after yield.",
        topic="context-managers", level=3),
    out('from contextlib import suppress\n\nd = {}\nwith suppress(KeyError):\n    d["x"]\n    print("inside")\nprint("continue")',
        ["continue", "inside\ncontinue", "KeyError", "inside"], 0,
        "suppress swallows the named error, but where does execution resume?",
        "d['x'] raises KeyError, which ends the with block immediately (skipping 'inside'). suppress swallows it, and the program continues after the block.",
        topic="context-managers", level=3),
    mcq("You run a script with `python -O train.py`. What happens to `assert batch.shape[0] > 0` inside it?",
        ["The assert is removed, so it is never checked",
         "The assert is still checked, but runs faster",
         "The assert prints a warning instead of failing",
         "The assert raises a SyntaxError at startup"], 0,
        "-O means 'optimise'. What is considered optional?",
        "With -O, Python sets __debug__ to False and compiles assert statements away. Asserts are for internal sanity checks, not required validation.",
        topic="assert-warnings", level=3),
    out('x = -1\nassert (x > 0, "x must be positive")\nprint("passed")',
        ["passed", "AssertionError", "x must be positive", "SyntaxError"], 0,
        "Look closely at the parentheses: what kind of object is being asserted?",
        "The parentheses make a 2-element tuple, and a non-empty tuple is always truthy, so this assert can never fail. "
        "Write `assert x > 0, \"msg\"` without the brackets.",
        topic="assert-warnings", level=3),
    out('import warnings\n\nwith warnings.catch_warnings(record=True) as caught:\n    warnings.simplefilter("always")\n'
        '    warnings.warn("old API", DeprecationWarning)\n    print("still running")\nprint(len(caught), caught[0].category.__name__)',
        ["still running\n1 DeprecationWarning", "DeprecationWarning", "still running\n0 DeprecationWarning", "1 DeprecationWarning"], 0,
        "A warning is not an exception: does the code stop?",
        "warnings.warn reports a problem but lets the program keep going. catch_warnings(record=True) collects them in a list.",
        topic="assert-warnings", level=3),
    mcq("When should you use `warnings.warn(...)` instead of `raise`?",
        ["When the result is still correct but the caller should change something",
         "When the input is invalid and the result returned would be wrong",
         "When a file that the program can't do without is missing from the disk",
         "When an error was caught and should now go up to the caller"], 0,
        "After a warning, the program keeps running. When is that acceptable?",
        "Warnings are for 'this works now but is risky or going away', e.g. a deprecated argument. NumPy and pandas warn this way before they remove a feature. If continuing would produce a wrong result, raise.",
        topic="assert-warnings", level=3),
    mcq("In the pdb debugger, what is the difference between `n` and `s`?",
        ["n runs the line in one step; s goes into the function it calls",
         "n goes into the function it calls; s runs the line in one step",
         "n runs the line in one step; s runs on until the function ends",
         "n goes into the function it calls; s skips the line completely"], 0,
        "The current line calls one of your functions. Which command shows you its body?",
        "n (next) steps over function calls; s (step) goes inside them. r (return) runs on until the current function returns, c continues to the next breakpoint, p x prints x, q quits.",
        topic="debugging", level=3),
    mcq("A Jupyter cell just crashed deep inside a function. What does running `%debug` in the next cell do?",
        ["Opens pdb at the frame that crashed, with its variables",
         "Re-runs the crashed cell with pdb active from the start",
         "Switches on debug-level logging for the whole notebook",
         "Restarts the kernel and re-runs the cells before the crash"], 0,
        "It's called post-mortem debugging.",
        "%debug starts a post-mortem pdb session on the last exception: you can `p` the variables of the frame that failed and move `u`/`d` through the stack.",
        topic="debugging", level=3),
    mcq("Inside `except` you call `logger.exception(\"failed to load batch\")`. What gets logged?",
        ["The message at ERROR level, plus the traceback",
         "The message at ERROR level, without the traceback",
         "The message at DEBUG level, plus the traceback",
         "The message at CRITICAL level, and then a re-raise"], 0,
        "It's meant to be called from inside an except block.",
        "logger.exception is logger.error with exc_info=True: the message plus the traceback, without stopping the program.",
        topic="debugging", level=3),
    mcq("Which style is called EAFP and is considered idiomatic Python?",
        ["try: value = d[key]\nexcept KeyError: value = default",
         "if key in d: value = d[key]\nelse: value = default",
         "value = d[key] if d else default",
         "assert key in d; value = d[key]"], 0,
        "EAFP = 'easier to ask forgiveness than permission'.",
        "EAFP tries the operation and handles the failure. LBYL (look before you leap) checks first, which can race "
        "when, for example, a file is deleted between the check and the open.",
        topic="catching", level=3),
    out('import sys\n\ntry:\n    sys.exit(1)\nexcept Exception:\n    print("A")\nexcept SystemExit as e:\n    print("exit", e.code)',
        ["exit 1", "A", "A\nexit 1", "nothing is printed"], 0,
        "How does `sys.exit` stop a program, and where does that class sit?",
        "sys.exit raises SystemExit, which inherits from BaseException, so `except Exception` skips it. "
        "This is why a bare except can stop a script from exiting.",
        topic="catching", level=3),
    out('def gen():\n    try:\n        yield 1\n    finally:\n        print("cleanup")\n\ng = gen()\nnext(g)\ng.close()\nprint("closed")',
        ["cleanup\nclosed", "closed", "closed\ncleanup", "GeneratorExit"], 0,
        "close() throws something into the paused generator.",
        "g.close() raises GeneratorExit at the paused yield, so finally runs. GeneratorExit is a BaseException, "
        "so an `except Exception` inside the generator won't accidentally swallow it.",
        topic="catching", level=3),
    mcq("What is an ExceptionGroup (Python 3.11+)?",
        ["One exception that carries several others inside it",
         "A tuple of types, as used in `except (A, B):`",
         "The base class that all the built-in errors share",
         "A logging handler that groups repeated errors"], 0,
        "Five downloads run at once and three fail. A plain raise can report only one.",
        "ExceptionGroup(msg, [e1, e2, ...]) bundles several exceptions so none are lost. asyncio.TaskGroup raises one when child tasks fail.",
        topic="exception-groups", level=3),
    out('eg = ExceptionGroup("batch", [ValueError("a"), TypeError("b")])\nprint(len(eg.exceptions), type(eg.exceptions[1]).__name__)',
        ["2 TypeError", "1 ExceptionGroup", "2 ValueError", "TypeError"], 0,
        "Creating an exception does not raise it.",
        "The group stores its members in .exceptions, in the order given.",
        topic="exception-groups", level=3),

    # ------------------------------------------------------------------ L4
    out("def f():\n    try:\n        return 1\n    finally:\n        return 2\n\nprint(f())",
        ["2", "1", "1\n2", "SyntaxError"], 0,
        "Which return statement runs last?",
        "finally runs after the try's return has been scheduled, and a return in finally replaces it. "
        "Python 3.14 even warns about this (PEP 765) because it is almost always a bug.",
        topic="try-except", level=4),
    out('def f():\n    try:\n        1 / 0\n    finally:\n        return "swallowed"\n\nprint(f())',
        ["swallowed", "ZeroDivisionError", "swallowed\nZeroDivisionError", "None"], 0,
        "A return in finally ends the function no matter what was in flight.",
        "The ZeroDivisionError is discarded silently because finally returns. This is how real bugs vanish.",
        diagram="try:     1 / 0      -> ZeroDivisionError in flight\nfinally: return ... -> replaces it with a normal return\ncaller:  sees 'swallowed', never the error",
        topic="try-except", level=4),
    out("def f():\n    x = [1]\n    try:\n        return x\n    finally:\n        x.append(2)\n\nprint(f())",
        ["[1, 2]", "[1]", "[2]", "None"], 0,
        "What exactly did `return x` save: a copy, or the object?",
        "return x captures a reference to the list; finally then mutates the same list before the caller sees it.",
        topic="try-except", level=4),
    out("def f():\n    x = 1\n    try:\n        return x\n    finally:\n        x = 2\n\nprint(f())",
        ["1", "2", "None", "1\n2"], 0,
        "Does `finally` change the object being returned, or only the name `x`?",
        "The value 1 was already evaluated for the return. Reassigning x in finally doesn't change what's returned (compare the list version).",
        topic="try-except", level=4),
    out('for i in range(3):\n    try:\n        raise ValueError("boom")\n    finally:\n        break\nprint("done", i)',
        ["done 0", "ValueError", "done 2", "done 0\nValueError"], 0,
        "What happens to the pending error when `finally` leaves the loop?",
        "The break in finally discards the in-flight ValueError and exits the loop on the first iteration.",
        topic="try-except", level=4),
    mcq("Inside `except ValueError as e:`, what is the practical difference between a bare `raise` and `raise e`?",
        ["`raise e` adds another traceback entry; bare `raise` doesn't",
         "`raise e` makes a new ValueError; bare `raise` keeps the old one",
         "`raise e` clears the error's __context__; bare `raise` keeps it",
         "`raise e` keeps the old traceback; bare `raise` starts a new one"], 0,
        "Print the traceback after each form and compare the two.",
        "Both raise the same exception instance. `raise e` appends the re-raise line to e.__traceback__, "
        "while bare `raise` leaves it untouched, which is why bare raise is preferred for log-and-re-raise.",
        topic="raising", level=4),
    out('try:\n    try:\n        int("x")\n    except ValueError:\n        raise KeyError("cfg") from None\n'
        'except KeyError as err:\n    print(err.__cause__, err.__context__ is not None, err.__suppress_context__)',
        ["None True True", "None False True", "None False False", "ValueError True True"], 0,
        "`from None` hides the context. Does it delete it?",
        "from None sets __cause__ = None and __suppress_context__ = True, but __context__ still holds the ValueError. "
        "Only the traceback display hides it.",
        topic="raising", level=4),
    out('try:\n    raise ValueError("bad row")\nexcept ValueError as e:\n    e.add_note("row 17 in train.csv")\n    print(e.__notes__, str(e))',
        ["['row 17 in train.csv'] bad row", "['row 17 in train.csv'] bad row row 17 in train.csv", "row 17 in train.csv bad row", "AttributeError"], 0,
        "Where would a note go: into the message, or somewhere of its own?",
        "Notes are kept in e.__notes__ and printed below the error in tracebacks; str(e) is unchanged.",
        topic="raising", level=4),
    out('import copy\n\nclass APIError(Exception):\n    def __init__(self, code, msg):\n        super().__init__(msg)\n        self.code = code\n\n'
        'e = APIError(500, "server down")\nprint(copy.copy(e).code)',
        ["TypeError", "500", "None", "AttributeError"], 0,
        "What is in `e.args`, and what does `__init__` require?",
        "e.args is ('server down',), so copying (or unpickling) calls APIError('server down') and the missing msg argument raises TypeError. "
        "This bites when errors cross process boundaries (multiprocessing, DataLoader workers). Pass all args to super().__init__.",
        topic="custom-exceptions", level=4),
    mcq("A team defines `class RetryableError(BaseException)` so that 'nobody accidentally swallows it'. What is the real effect?",
        ["`except Exception` handlers miss it, so it can crash the process",
         "`except Exception` handlers still catch it, so nothing changes",
         "No `except` clause can catch it, so it ends the process at once",
         "Only the main thread can raise it, so worker threads can't use it"], 0,
        "Which except clause do frameworks and retry wrappers usually write?",
        "Logging middleware, framework handlers and retry wrappers are written as `except Exception`, so they let this error through: a failure worth retrying ends the process and skips their cleanup. Only exit-like signals (KeyboardInterrupt, SystemExit, GeneratorExit, asyncio.CancelledError) should bypass `except Exception`. Application errors should subclass Exception.",
        topic="custom-exceptions", level=4),
    out('try:\n    {}["a"]\nexcept KeyError as e:\n    print(e, ValueError("a"))',
        ["'a' a", "a a", "'a' 'a'", "KeyError: 'a' a"], 0,
        "KeyError formats its message differently from other exceptions.",
        "KeyError.__str__ uses repr of the key (so an empty-string key is visible as ''), while ValueError's str is the plain message.",
        topic="builtin-errors", level=4),
    out('try:\n    open("no_such_file_for_quiz_9431.csv")\nexcept OSError as e:\n    print(type(e).__name__, e.errno)',
        ["FileNotFoundError 2", "OSError 2", "FileNotFoundError None", "IOError 2"], 0,
        "Must the class of the object you catch be the one named in `except`?",
        "OSError picks a subclass from the errno: ENOENT (2) becomes FileNotFoundError. "
        "Catching OSError covers FileNotFoundError, PermissionError, IsADirectoryError and friends.",
        topic="builtin-errors", level=4),
    out('from contextlib import contextmanager\n\n@contextmanager\ndef stage():\n    print("before")\n    yield\n    print("after")\n\n'
        'try:\n    with stage():\n        raise ValueError("boom")\nexcept ValueError:\n    print("caught")',
        ["before\ncaught", "before\nafter\ncaught", "before\nafter", "caught"], 0,
        "Where inside `stage` does the body's error show up?",
        "The exception is raised at the yield, so 'after' never runs. Wrap the yield in try/finally if cleanup must always happen.",
        topic="context-managers", level=4),
    out('from contextlib import ExitStack\n\nwith ExitStack() as stack:\n    stack.callback(print, "close first")\n    stack.callback(print, "close second")\n    print("body")',
        ["body\nclose second\nclose first", "body\nclose first\nclose second", "close first\nclose second\nbody", "body"], 0,
        "In what order do nested `with` blocks clean up?",
        "ExitStack runs registered callbacks in LIFO order when the block ends, just like nested with blocks would. "
        "Useful for opening a variable number of files.",
        diagram="push: close first\npush: close second\nexit: pop -> close second\n      pop -> close first",
        topic="context-managers", level=4),
    out('import warnings\n\nwith warnings.catch_warnings():\n    warnings.simplefilter("error")\n    try:\n        warnings.warn("lossy cast")\n'
        '    except UserWarning as w:\n        print("raised", type(w).__name__)',
        ["raised UserWarning", "lossy cast", "raised Warning", "nothing is printed"], 0,
        "The 'error' filter changes what warn() does.",
        "With simplefilter('error'), warnings become exceptions. warn() with no category uses UserWarning. "
        "`python -W error` does the same for a whole test run.",
        topic="assert-warnings", level=4),
    mcq("Why is `logger.debug(\"batch stats %s\", compute_stats(batch))` still slow even when DEBUG is off, and what is the fix?",
        ["compute_stats runs anyway; check logger.isEnabledFor first",
         "%s formatting is slow; build the message with an f-string",
         "The logger still writes to disk; remove its file handler",
         "debug() itself is slow; call print() behind a flag instead"], 0,
        "In which order does Python evaluate a call and its arguments?",
        "Python evaluates every argument before calling a function, so compute_stats(batch) always runs. Lazy %s formatting only skips building the string. For expensive values, guard the call with `if logger.isEnabledFor(logging.DEBUG):`. (An f-string would be worse: it also formats the string.)",
        topic="debugging", level=4),
    out('import logging, sys\n\nparent = logging.getLogger("quiz_app")\nparent.setLevel(logging.ERROR)\n'
        'parent.addHandler(logging.StreamHandler(sys.stdout))\nparent.propagate = False\n\n'
        'child = logging.getLogger("quiz_app.data")\nchild.warning("w")\nchild.error("e")',
        ["e", "w\ne", "nothing is printed", "w"], 0,
        "The child has no level or handler of its own.",
        "Loggers form a dotted hierarchy. The child's level is NOTSET, so its effective level comes from the parent (ERROR); "
        "the error record then propagates up to the parent's handler.",
        diagram="root\n `-- quiz_app        level=ERROR, handler -> stdout\n      `-- quiz_app.data   level=NOTSET (inherits)",
        topic="debugging", level=4),
    mcq("In a layered app (data loader -> service -> HTTP handler), where should a `FileNotFoundError` from the loader usually be caught?",
        ["The loader wraps it in a domain error; the HTTP layer answers it",
         "The loader returns None; the service carries on with empty data",
         "Every layer logs it and re-raises it; the HTTP layer logs it last",
         "No layer catches it; the server shows the user the traceback"], 0,
        "Which layer knows what the user should see, and what does it need to be told?",
        "Handle errors where there is enough context to act; otherwise translate them into meaningful domain errors with chaining (`raise DatasetMissing(...) from e`), and let one top-level boundary log and respond, here with a 404 or 500. Logging at every layer produces duplicate noise, and returning None hides the cause.",
        topic="catching", level=4),
    out('try:\n    raise ExceptionGroup("g", [ValueError("a"), TypeError("b"), ValueError("c")])\n'
        'except* ValueError as eg:\n    print("V", len(eg.exceptions))\nexcept* TypeError as eg:\n    print("T", len(eg.exceptions))',
        ["V 2\nT 1", "V 2", "V 1\nT 1\nV 1", "ExceptionGroup"], 0,
        "How many `except*` clauses can handle parts of one group?",
        "except* splits the group: the first clause gets a sub-group with both ValueErrors, the second gets the TypeError. Each runs once.",
        diagram="ExceptionGroup g: [ValueError a, TypeError b, ValueError c]\n  except* ValueError -> group [a, c]\n  except* TypeError  -> group [b]\n  leftover           -> nothing, so nothing re-raised",
        topic="exception-groups", level=4),
    out('try:\n    try:\n        raise ExceptionGroup("g", [ValueError("a"), TypeError("b")])\n    except* ValueError:\n        print("handled V")\n'
        'except Exception as rest:\n    print(type(rest).__name__, [type(x).__name__ for x in rest.exceptions])',
        ["handled V\nExceptionGroup ['TypeError']", "handled V", "handled V\nTypeError []", "ExceptionGroup ['ValueError', 'TypeError']"], 0,
        "What happens to the part of the group no clause matched?",
        "Unmatched exceptions are re-raised automatically, still wrapped in an ExceptionGroup containing only what's left.",
        topic="exception-groups", level=4),
    tf("You can mix plain `except ValueError:` and `except* TypeError:` clauses on the same try statement.", False,
       "With both kinds on one `try`, could Python tell how to treat a group?",
       "A try uses either except or except*, not both; mixing them is a SyntaxError. Also, `except* ExceptionGroup` is not allowed.",
       topic="exception-groups", level=4),
    # ------------------------------------------------------------------ extra tf / fill
    tf("`__exit__` still runs when the body of a `with` block raises an exception.", True,
       "Think about why people use `with` for files and locks.",
       "__exit__ is called on every exit path (normal end, exception, return, break) and receives the exception details.",
       topic="context-managers", level=2),
    tf("A `finally` block still runs when the try block executes `return`.", True,
       "Think about closing a file in a function that returns early.",
       "finally runs on every exit from the try: normal end, exception, return, break or continue.",
       topic="try-except", level=2),
    fill("To write a context manager as a generator function, you decorate it with `@contextlib._____`.", "contextmanager",
         "It lives in `contextlib`, next to `suppress` and `ExitStack`.",
         "@contextlib.contextmanager turns a function with one `yield` into a context manager.",
         topic="context-managers", level=2),
    fill("In `raise NewError() from old`, the `from old` part stores `old` in the attribute `new_error._____`.", "__cause__",
         "It is a double-underscore name, and not `__context__`.",
         "Explicit chaining sets __cause__; implicit chaining (raising inside except) sets __context__.",
         topic="raising", level=3),
    fill("In pdb, the one-letter command that continues running until the next breakpoint is `_____`.", "c",
         "Most pdb commands are the first letter of a word that says what they do.",
         "c continues; n next line; s step into; p expr prints; q quits; l lists source.",
         topic="debugging", level=3),
    tf("Calling `logging.basicConfig(level=logging.DEBUG)` a second time does nothing if the root logger already has handlers.", True,
       "What does basicConfig check before it configures anything?",
       "basicConfig is a no-op once the root logger has handlers (unless you pass force=True). "
       "In notebooks this is why changing the level 'doesn't work' after an earlier call.",
       topic="debugging", level=3),
    tf("`except Exception as e:` placed above `except KeyError:` means the KeyError clause can still run for KeyErrors.", False,
       "Which clause does a KeyError meet first?",
       "KeyError is an Exception, so the first clause always wins and the KeyError clause is dead code.",
       topic="catching", level=2),
    mcq("What is an exception in Python?",
        ["An error object that stops the normal flow unless it is caught",
         "A warning that is printed while the program carries on",
         "A function that runs when the program is about to end",
         "A return value that tells the caller that a call has failed"], 0,
        "Same idea as in Java or JavaScript.",
        "When something goes wrong Python raises an exception object. If no try/except handles it, the program stops and prints a traceback.",
        topic="builtin-errors", level=1),
    mcq("How is a SyntaxError different from errors like KeyError or TypeError?",
        ["It is raised before any line of the file runs",
         "It is raised when the faulty line is reached",
         "It is raised after the last line of the file runs",
         "It is raised when a function gets a bad argument"], 0,
        "Line 90 is missing a bracket. Does the print on line 1 appear?",
        "A SyntaxError (missing colon, unclosed bracket) is found before execution, and the caret ^ points at the spot. Other errors happen while lines run.",
        analogy="Like a TypeScript compile error versus an exception thrown at runtime.",
        topic="builtin-errors", level=2),
    mcq("What does `with torch.no_grad():` guarantee in an evaluation loop?",
        ["Tracking is off inside and restored on exit, even after an error",
         "Weights are frozen inside and stay frozen after the block ends",
         "GPU memory is freed on exit, even if tensors are still in use",
         "Errors raised inside are ignored, so that evaluation can finish"], 0,
        "It's a context manager. What do they always do on exit?",
        "The tracking is gradient tracking (autograd): no_grad's __enter__ turns it off and its __exit__ restores the previous setting on every exit path, so a crash can't leave autograd disabled.",
        topic="context-managers", level=2),
    mcq("When should you write `raise SomeError(...) from e` instead of plain `raise SomeError(...)` inside an except block?",
        ["When you wrap a low-level error on purpose and want it shown as the cause",
         "When you replace a low-level error and want it hidden from the traceback",
         "When the new error has nothing to do with the one being handled",
         "When the new error must have the same type as the one being handled"], 0,
        "Each form prints a different sentence between the two tracebacks.",
        "`from e` documents intent (direct cause). Without it the traceback says 'During handling ... another exception occurred', which reads like a bug in the handler.",
        topic="raising", level=3),
    tf("Since Python 3.8, `asyncio.CancelledError` inherits from BaseException, so a generic `except Exception:` does not swallow task cancellation.", True,
       "What would a retry loop with `except Exception` otherwise do to a cancelled task?",
       "It was moved out of Exception in 3.8 precisely because retry loops with except Exception kept cancelled tasks alive.",
       topic="catching", level=4),
    # ------------------------------------------------------------------ round 2: L1
    out('print(int(" 42 "), int("-7"))',
        ["42 -7", "ValueError", "42 7", " 42  -7"], 0,
        "What does `int` do with spaces around a number, and with a sign?",
        "int() strips leading and trailing whitespace and accepts a sign, so ' 42 ' and '-7' both parse. "
        "What it rejects is text inside the number, like '4 2' or '3.5'. Handy when reading CSV cells.",
        topic="builtin-errors", level=1),
    tf("`except ValueError:` will also catch a TypeError raised in the try block.", False,
       "Is TypeError a kind of ValueError?",
       "An except clause only matches that class and its subclasses. TypeError is not a ValueError, so it flies past "
       "and stops the program. List both if you need both: `except (ValueError, TypeError):`.",
       topic="catching", level=1),
    mcq("The last traceback line reads `ValueError: invalid literal for int() with base 10: 'abc'`. Which part is the message that explains what went wrong?",
        ["invalid literal for int() with base 10: 'abc'",
         "ValueError: invalid literal for int()",
         "ValueError, the word before the colon",
         "with base 10: 'abc'"], 0,
        "The line has two halves split by the first colon.",
        "Before the colon is the exception class (ValueError); after it is the message passed when the error was raised. "
        "The message usually names the bad value, here 'abc', which is often all you need to fix it.",
        topic="tracebacks", level=1),
    out('rows = ["1", "x", "3"]\nfor s in rows:\n    try:\n        print(int(s))\n    except ValueError:\n        print("skip")',
        ["1\nskip\n3", "1\nValueError", "1\nskip", "skip"], 0,
        "Where does the `try` sit: inside the loop, or around it?",
        "Each iteration has its own try/except: the bad row prints 'skip' and the loop moves on to the next row. "
        "If the try wrapped the whole loop instead, the first bad row would end the loop.",
        diagram="row '1' -> try ok    -> print 1\nrow 'x' -> try fails -> except -> skip\nrow '3' -> try ok    -> print 3",
        topic="ml-patterns", level=1),
    fill("The block that runs whether or not the try raised, often used to close files or free GPU memory, starts with the keyword `_____`.", "finally",
         "It's the last block in a try statement.",
         "finally runs on every way out of the try: success, caught error, uncaught error or return.",
         topic="try-except", level=1),
    mcq("Your loader reads 10,000 CSV rows and a handful are malformed. What is a sensible beginner approach?",
        ["Catch ValueError per row, log the bad rows and keep going",
         "Catch every error around the whole script and keep going",
         "Download the file again until every row parses correctly",
         "Rely on Python to skip the rows that it can't parse"], 0,
        "3 bad rows and 3,000 bad rows call for different reactions.",
        "Catch the specific parse error per row, record which rows failed, and continue. Logging the count tells you "
        "whether it's 3 rows (fine) or 3,000 (your parser is wrong).",
        analogy="Like a bulk API import that returns '9,997 succeeded, 3 failed' instead of rejecting the whole upload.",
        topic="ml-patterns", level=1),

    # ------------------------------------------------------------------ round 2: L2
    out("print(int(None))",
        ["TypeError", "ValueError", "0", "None"], 0,
        "Is None a bad value of the right kind, or the wrong kind of thing entirely?",
        "int() accepts strings and numbers. None is neither, so it's the wrong type: TypeError. "
        "Compare int('abc'): right type (str), bad value, so ValueError. Missing CSV cells often arrive as None.",
        topic="builtin-errors", level=2),
    tf("If the training loss becomes NaN, Python raises an exception so you notice immediately.", False,
       "What type is `float('nan')`, and does arithmetic on it complain?",
       "float('nan') is a valid number, so maths on it never raises; the loss silently stays NaN and the weights become garbage. "
       "Check it yourself, e.g. `if not math.isfinite(loss): raise RuntimeError(...)`, or torch.isfinite for tensors.",
       topic="ml-patterns", level=2),
    out('def parse(s):\n    try:\n        return int(s)\n    except ValueError:\n        return -1\n    finally:\n        print("done", s)\n\nprint(parse("x"))',
        ["done x\n-1", "-1\ndone x", "-1", "done x"], 0,
        "The `except` block has a `return`. Does `finally` still get a turn, and when?",
        "int('x') fails, the except block prepares return -1, then finally prints 'done x', and only after that does print show -1.",
        topic="try-except", level=2),
    mcq("A user calls your `make_optimizer(lr=-0.1)`. Which built-in exception should your function raise?",
        ["ValueError: a float is fine, but not this one",
         "TypeError: a negative number is the wrong type",
         "KeyError: lr is passed as a keyword argument",
         "RuntimeError: the call fails while it is running"], 0,
        "If the caller had passed lr='fast', would you raise the same error?",
        "ValueError means 'right kind of thing, unacceptable value'. If they passed the string 'fast' you'd raise TypeError. "
        "Picking the right one lets callers catch it precisely.",
        topic="raising", level=2),
    out('try:\n    try:\n        [1][5]\n    except KeyError:\n        print("inner")\nexcept LookupError as e:\n    print("outer", type(e).__name__)',
        ["outer IndexError", "inner", "outer LookupError", "IndexError"], 0,
        "The inner clause only handles one kind of lookup failure.",
        "[1][5] raises IndexError. The inner `except KeyError` doesn't match, so it escapes to the outer try, "
        "where LookupError (the parent of both KeyError and IndexError) catches it.",
        diagram="LookupError\n |-- KeyError     (inner handler: no match)\n `-- IndexError   (raised, caught by outer)",
        topic="catching", level=2),
    out('class CM:\n    def __init__(self, n):\n        self.n = n\n    def __enter__(self):\n        print("in", self.n)\n'
        '    def __exit__(self, *args):\n        print("out", self.n)\n\nwith CM(1), CM(2):\n    print("body")',
        ["in 1\nin 2\nbody\nout 2\nout 1", "in 1\nin 2\nbody\nout 1\nout 2", "in 1\nout 1\nin 2\nout 2\nbody", "in 1\nbody\nout 1"], 0,
        "Two managers on one line are the same as nesting them.",
        "`with A, B:` equals `with A:` then `with B:` inside it. They enter in order and exit in reverse, "
        "so a file opened second is closed first.",
        diagram="enter CM(1)\n  enter CM(2)\n    body\n  exit  CM(2)\nexit  CM(1)",
        topic="context-managers", level=2),
    tf("When an exception is never caught, Python prints the traceback and the script exits with a non-zero exit code.", True,
       "Think about how a CI job or a cron job knows the script failed.",
       "An uncaught exception ends the process with exit status 1. Schedulers, CI pipelines and shell `&&` chains use that code "
       "to mark the run as failed. A bare `except: pass` would hide the failure and report success.",
       topic="tracebacks", level=2),
    fill("To include the traceback in a regular `logger.error(\"load failed\", ...)` call, pass the keyword `_____=True`.", "exc_info",
         "It's the same flag that logger.exception sets for you.",
         "logger.error(msg, exc_info=True) logs the message plus the current traceback. logger.exception(msg) is a shortcut for exactly that.",
         topic="debugging", level=2),
    mcq("Which is a good use of `assert` in ML code?",
        ["Checking that the input to your own layer has 784 columns",
         "Checking that an age sent to a production API is positive",
         "Checking that a file exists before a live service opens it",
         "Checking that a download worked, and retrying if it did not"], 0,
        "Running with -O strips every assert. Which check could you afford to lose?",
        "assert states internal assumptions, such as `assert x.shape[1] == 784`, and catches your own wiring mistakes while developing. It can be stripped with -O, so it must never be the only guard on outside input; use if + raise for that.",
        topic="assert-warnings", level=2),
    out('calls = 0\n\ndef fetch():\n    global calls\n    calls += 1\n    if calls < 3:\n        raise ConnectionError("timeout")\n    return "ok"\n\n'
        'for attempt in range(5):\n    try:\n        print(fetch())\n        break\n    except ConnectionError:\n        print("retry", attempt)',
        ["retry 0\nretry 1\nok", "retry 0\nretry 1\nretry 2\nok", "ok", "retry 0\nok"], 0,
        "fetch fails on calls 1 and 2, then succeeds.",
        "The first two attempts raise and print retry 0 and retry 1; the third prints ok and break leaves the loop. "
        "This is the basic retry pattern for flaky network calls (dataset downloads, API calls); real code also sleeps between attempts.",
        topic="ml-patterns", level=2),

    # ------------------------------------------------------------------ round 2: L3
    out('import sys\n\ntry:\n    1 / 0\nexcept ZeroDivisionError:\n    t, v, tb = sys.exc_info()\n    print(t.__name__, v, tb is not None)',
        ["ZeroDivisionError division by zero True", "ZeroDivisionError None False", "None None False", "division by zero"], 0,
        "Inside an except block, Python can tell you what is being handled.",
        "sys.exc_info() returns (type, value, traceback) of the exception being handled. Python 3.11 added sys.exception() for just the value. "
        "Outside an except block both report nothing (None).",
        topic="tracebacks", level=3),
    mcq("Your DataLoader (num_workers=4) crashes with 'ValueError: Caught ValueError in DataLoader worker process 0. Original Traceback (most recent call last): ...'. What is the fastest way to find the bug?",
        ["Read the 'Original Traceback', or rerun with num_workers=0",
         "Read the last frame of the main process, or upgrade PyTorch",
         "Raise num_workers to 8, so that another worker takes the batch",
         "Wrap the loop in try/except ValueError, and skip the batch"], 0,
        "The error happened in another process and was re-raised in yours.",
        "Workers are separate processes; PyTorch captures the worker's traceback as text and re-raises it in the main process. The real frame, usually in your Dataset's __getitem__, is in the original traceback. With num_workers=0 the error happens in the main process, so you also get normal pdb/%debug access.",
        topic="ml-patterns", level=3),
    out("import torch\n\na = torch.zeros(2, 3)\nb = torch.zeros(4, 5)\nprint(a @ b)",
        ["RuntimeError", "ValueError", "TypeError", "IndexError"], 0,
        "Which built-in class have you seen at the end of a PyTorch traceback?",
        "PyTorch raises RuntimeError for shape mismatches ('mat1 and mat2 shapes cannot be multiplied (2x3 and 4x5)'), "
        "not ValueError. So `except ValueError` around model code won't catch them; read the shapes in the message.",
        diagram="(2 x 3) @ (4 x 5)\n     ^     ^\n     3 !=  4  -> inner sizes must match",
        topic="ml-patterns", level=3),
    mcq("Training crashes with `torch.cuda.OutOfMemoryError`. You want to catch it, halve the batch size and retry. Which statement is true?",
        ["It is a RuntimeError subclass, so catch it by its own name",
         "It is a BaseException subclass, so `except Exception` misses it",
         "It is Python's own MemoryError, so catch it by that name",
         "It is raised by the GPU driver, so Python code can't catch it"], 0,
        "Which other failures would your handler catch, and should those be retried?",
        "torch.cuda.OutOfMemoryError (its traceback says torch.OutOfMemoryError, the same class) subclasses RuntimeError. Catching it by name avoids treating a shape bug, also a RuntimeError, as 'retry with a smaller batch'. Leave the except block and drop references to the big tensors (then call torch.cuda.empty_cache()) before retrying.",
        topic="ml-patterns", level=3,
        diagram="""
 Exception
  |-- MemoryError              (Python's own, for RAM)
  |-- RuntimeError             (shape and dtype bugs)
        |-- OutOfMemoryError   (torch.cuda) <- catch this
"""),
    fill("In PyTorch 2.x, running out of GPU memory raises `torch.cuda._____`.", "OutOfMemoryError",
         "It is named for what ran out, and it ends the way many exception classes do.",
         "torch.cuda.OutOfMemoryError (also available as torch.OutOfMemoryError) is a RuntimeError subclass, so it can be caught by name.",
         topic="ml-patterns", level=3),
    out('try:\n    try:\n        1 / 0\n    except ZeroDivisionError:\n        print("handling")\n        int("x")\n    finally:\n        print("finally")\n'
        'except ValueError as e:\n    print("outer", type(e.__context__).__name__)',
        ["handling\nfinally\nouter ZeroDivisionError", "handling\nouter ZeroDivisionError\nfinally", "handling\nfinally\nouter NoneType", "handling\nfinally"], 0,
        "The handler itself blows up. Does finally still run, and is the first error forgotten?",
        "The new ValueError raised inside the handler still passes through finally on its way out, "
        "and Python links the ZeroDivisionError to it as __context__.",
        topic="try-except", level=3),
    out('errors = ()\n\ntry:\n    int("x")\nexcept errors:\n    print("caught")',
        ["ValueError", "caught", "TypeError", "SyntaxError"], 0,
        "What does an empty tuple of exception types match?",
        "`except ()` is valid but matches nothing, so the ValueError escapes. This bites when the tuple is built from config "
        "(e.g. a retry decorator's `retry_on=()` default).",
        topic="catching", level=3),
    mcq("You press Ctrl+C during a 6-hour training run. Which pattern saves a checkpoint and still lets the program stop?",
        ["try: train()\nexcept KeyboardInterrupt:\n    save_checkpoint()\n    raise",
         "try: train()\nexcept KeyboardInterrupt:\n    raise\n    save_checkpoint()",
         "try: train()\nexcept Exception:\n    save_checkpoint()\n    raise",
         "try: train()\nexcept KeyboardInterrupt:\n    save_checkpoint()\n    train()"], 0,
        "Which class does Ctrl+C raise, and what should happen after the save?",
        "KeyboardInterrupt is a BaseException, so except Exception never sees it. Catch it by name, save, then re-raise so the script still exits. Code after `raise` never runs, so the save must come first; calling train() again would carry on as if you had not pressed Ctrl+C.",
        topic="ml-patterns", level=3),
    out('class ShapeError(Exception):\n    def __init__(self, expected, got):\n        super().__init__(expected, got)\n        self.expected, self.got = expected, got\n'
        '    def __str__(self):\n        return f"expected {self.expected}, got {self.got}"\n\n'
        'try:\n    raise ShapeError((3,), (4,))\nexcept ShapeError as e:\n    print(e)',
        ["expected (3,), got (4,)", "((3,), (4,))", "ShapeError", "expected 3, got 4"], 0,
        "print(e) calls str(e). Which __str__ wins?",
        "The custom __str__ formats a readable message from the stored fields. Passing both values to super().__init__ "
        "keeps e.args complete, so the error can also be pickled or copied safely.",
        topic="custom-exceptions", level=3),
    out('class IgnoreKey:\n    def __enter__(self):\n        return self\n    def __exit__(self, exc_type, exc, tb):\n        return exc_type is KeyError\n\n'
        'with IgnoreKey():\n    {}["a"]\nprint("A")\nwith IgnoreKey():\n    [][0]\nprint("B")',
        ["A\nIndexError", "A\nB", "KeyError", "A"], 0,
        "__exit__ returns True only for one exception type.",
        "__exit__ sees the exception type and decides: True suppresses, False lets it propagate. KeyError is swallowed, IndexError is not. contextlib.suppress works the same way, except that it also accepts subclasses of the types you name.",
        topic="context-managers", level=3),
    out('from contextlib import contextmanager\n\n@contextmanager\ndef handled():\n    try:\n        yield\n    except ValueError as e:\n        print("handled", e)\n\n'
        'with handled():\n    raise ValueError("bad row")\nprint("after")',
        ["handled bad row\nafter", "ValueError", "handled bad row\nValueError", "after"], 0,
        "What does the `yield` line do when the `with` body fails?",
        "The ValueError appears at the yield, the generator's except catches it, and because the generator finishes "
        "without re-raising, the with statement treats it as handled.",
        topic="context-managers", level=3),
    tf("With the default warning filters, a warning raised from the same line inside a 1,000-step loop is printed 1,000 times.", False,
       "What does the default warning filter keep track of?",
       "The default action shows a warning once per location (module + line number). That's why a deprecation message appears only once "
       "even though the code ran many times. simplefilter('always') shows every occurrence.",
       topic="assert-warnings", level=3),
    mcq("Why do libraries call `warnings.warn(\"x is deprecated\", DeprecationWarning, stacklevel=2)`?",
        ["So the warning points at the caller's line, not the library's",
         "So the warning is shown for the first two calls and then stops",
         "So the warning turns into an error on the second call",
         "So the warning is logged at level 2, above normal messages"], 0,
        "Which file and line should the user go and fix?",
        "stacklevel=1 (the default) blames the line containing warn(), deep in the library. stacklevel=2 moves the blame one frame up, "
        "to the user's call, which is the line they actually need to change.",
        topic="assert-warnings", level=3),
    out('import logging, sys\n\nlog = logging.getLogger("quiz_lazy_fmt")\nh = logging.StreamHandler(sys.stdout)\n'
        'h.setFormatter(logging.Formatter("%(levelname)s:%(message)s"))\nlog.addHandler(h)\nlog.propagate = False\n'
        'log.setLevel(logging.INFO)\n\nlog.info("epoch %d loss %.2f", 3, 0.12345)',
        ["INFO:epoch 3 loss 0.12", "INFO:epoch %d loss %.2f", "epoch 3 loss 0.12345", "INFO:epoch 3 loss 0.12345"], 0,
        "logging fills in %-placeholders from the extra arguments.",
        "Arguments after the message are merged with %-formatting only if the record is actually emitted. "
        "The formatter adds the level name in front.",
        topic="debugging", level=3),
    out('import logging, sys\n\nlog = logging.getLogger("quiz_handler_level")\nh = logging.StreamHandler(sys.stdout)\nh.setLevel(logging.WARNING)\n'
        'log.addHandler(h)\nlog.propagate = False\nlog.setLevel(logging.DEBUG)\n\nlog.info("i")\nlog.error("e")',
        ["e", "i\ne", "nothing is printed", "i"], 0,
        "There are two filters: one on the logger and one on the handler.",
        "The logger (DEBUG) lets both records through, but the handler has its own level (WARNING) and drops 'i'. "
        "A common pattern: file handler at DEBUG, console handler at WARNING, from one logger.",
        diagram="record -> logger (DEBUG) -> handler (WARNING) -> out\ninfo     passes            dropped\nerror    passes            passes  -> 'e'",
        topic="debugging", level=3),
    out('try:\n    raise ExceptionGroup("g", [ValueError("a")])\nexcept ValueError:\n    print("V")\nexcept ExceptionGroup as eg:\n    print("group", len(eg.exceptions))',
        ["group 1", "V", "V\ngroup 1", "ValueError"], 0,
        "A plain except looks at the type of the object raised.",
        "The raised object is an ExceptionGroup, not a ValueError, so a plain `except ValueError` doesn't match. "
        "Use except* to match exceptions inside a group.",
        topic="exception-groups", level=3),
    out("def f():\n    raise\n\nf()",
        ["RuntimeError", "nothing is printed", "SyntaxError", "NameError"], 0,
        "A bare raise re-raises 'the current exception'. Is there one?",
        "Outside any except block there's nothing to re-raise: RuntimeError: No active exception to reraise. "
        "Bare raise only makes sense inside (or called from inside) an except block.",
        topic="raising", level=3),
    out("print(issubclass(UnicodeDecodeError, ValueError), issubclass(TimeoutError, OSError))",
        ["True True", "False True", "True False", "False False"], 0,
        "Some built-in errors live in surprising branches of the tree.",
        "UnicodeDecodeError (reading a file with the wrong encoding) is a ValueError, so `except ValueError` around parsing code also "
        "catches encoding problems. TimeoutError is an OSError, like most I/O failures.",
        topic="builtin-errors", level=3),
    fill("After an uncaught exception in the Python REPL, you can open the debugger at the crash with `import pdb; pdb._____()`.", "pm",
         "The function's name is only two letters long.",
         "pdb.pm() starts post-mortem debugging on the last uncaught exception. Jupyter's %debug does the same thing.",
         topic="debugging", level=3),
    mcq("A preprocessing loop uses `except Exception: continue` for every row. The model trains fine but scores badly. What is the most likely problem?",
        ["Many rows were dropped, and nobody saw how many",
         "Some rows were processed twice after `continue`",
         "The first error ended the loop before the last row",
         "The errors were raised again once the loop ended"], 0,
        "What does the script tell you about the rows that failed?",
        "A broad silent skip turns a bug (wrong column name, wrong dtype) into data loss, perhaps of every row of one class. Catch the specific error, count skips, and raise if the skip rate passes a threshold, e.g. 1%.",
        analogy="Like a payment service that swallows every exception and returns 200: the dashboard looks green while money disappears.",
        topic="ml-patterns", level=3),
    tf("`traceback.print_exc()` writes to standard output, so it appears alongside your print statements in a captured stdout log.", False,
       "Where does an uncaught traceback go, and does print_exc follow it?",
       "print_exc writes to sys.stderr by default. If your job runner only captures stdout, the traceback is lost. "
       "Use logger.exception, or traceback.print_exc(file=sys.stdout) when you really want stdout.",
       topic="tracebacks", level=3),

    # ------------------------------------------------------------------ round 2: L4
    out("def gen():\n    yield 1\n    raise StopIteration\n\nprint(list(gen()))",
        ["RuntimeError", "[1]", "StopIteration", "[]"], 0,
        "What does Python do with a StopIteration raised inside a generator body?",
        "PEP 479 converts a StopIteration raised inside a generator into RuntimeError('generator raised StopIteration'), "
        "so it can't silently truncate a loop. To finish a generator, just return.",
        topic="builtin-errors", level=4),
    out('try:\n    raise ValueError("x")\nexcept* ValueError as eg:\n    print(type(eg).__name__, len(eg.exceptions))',
        ["ExceptionGroup 1", "ValueError 1", "ValueError x", "TypeError"], 0,
        "What type is `eg` when a bare exception meets `except*`?",
        "A plain (naked) exception caught by except* is wrapped in an ExceptionGroup first, so eg is a group with one member. "
        "Code inside an except* block must treat eg as a group, not as the ValueError.",
        topic="exception-groups", level=4),
    out('import asyncio\n\nasync def bad(n):\n    raise ValueError(n)\n\nasync def main():\n    async with asyncio.TaskGroup() as tg:\n'
        '        tg.create_task(bad(1))\n        tg.create_task(bad(2))\n\ntry:\n    asyncio.run(main())\nexcept* ValueError as eg:\n    print(len(eg.exceptions))',
        ["2", "1", "0", "ValueError"], 0,
        "Do both tasks get to run before the group gives up?",
        "Both tasks run and fail, and TaskGroup collects every failure into one ExceptionGroup instead of keeping only the first. "
        "This is why except* exists: concurrent downloads or API calls can fail in several ways at once.",
        topic="exception-groups", level=4),
    out('eg = ExceptionGroup("g", [ValueError("a"), TypeError("b"), ValueError("c")])\nmatch, rest = eg.split(ValueError)\n'
        'print(len(match.exceptions), len(rest.exceptions))',
        ["2 1", "1 2", "3 0", "2 0"], 0,
        "split returns two groups: what matched and what didn't.",
        "eg.split(ValueError) returns (group of matches, group of the rest); either side is None if empty. "
        "except* uses this same splitting under the hood. eg.subgroup() returns only the matching side.",
        topic="exception-groups", level=4),
    out('try:\n    try:\n        raise ValueError("original")\n    finally:\n        raise KeyError("cleanup")\n'
        'except Exception as e:\n    print(type(e).__name__, type(e.__context__).__name__)',
        ["KeyError ValueError", "ValueError KeyError", "KeyError NoneType", "ValueError NoneType"], 0,
        "Two errors are raised. Which one travels on, and where does the other go?",
        "The cleanup error wins and the original becomes its __context__. In logs you see the cleanup failure first and must scroll up "
        "for the real cause. Keep finally blocks small and safe (e.g. guard close() calls).",
        diagram="try:     ValueError in flight\nfinally: KeyError raised\n         -> KeyError propagates\n            .__context__ = ValueError",
        topic="try-except", level=4),
    mcq("A training loop keeps every caught exception in a list (`errors.append(e)`) to report at the end. GPU memory keeps growing. Why?",
        ["Each exception's traceback keeps its frames' tensors alive",
         "Each exception is copied to the GPU when it is stored",
         "Each exception holds its own copy of the model's weights",
         "Each append() copies the list and keeps the old copies"], 0,
        "This is the same reason Python deletes `e` at the end of an except block.",
        "exception -> __traceback__ -> frame -> locals, so a stored exception pins every tensor in those frames. "
        "Store str(e) or traceback.format_exception(e) instead, or drop the traceback with e.with_traceback(None).",
        diagram="errors list\n  `-> ValueError\n        `-> __traceback__\n              `-> frame of train_step\n                    `-> locals: batch, logits (GPU)",
        topic="ml-patterns", level=4),
    out('try:\n    int("x")\nexcept ValueErorr:\n    print("caught")',
        ["NameError", "ValueError", "caught", "SyntaxError"], 0,
        "When is the expression after `except` evaluated?",
        "The except expression is only evaluated when an exception actually arrives. Then the typo `ValueErorr` raises NameError "
        "(with the ValueError as its context). Such typos hide until the rare failure finally happens, often in production.",
        topic="catching", level=4),
    out('try:\n    int("x")\nexcept [ValueError, TypeError]:\n    print("caught")',
        ["TypeError", "caught", "ValueError", "SyntaxError"], 0,
        "except accepts a class or a tuple of classes. Is a list either of those?",
        "A list is not allowed: when the ValueError arrives, Python raises TypeError: catching classes that do not inherit from "
        "BaseException is not allowed. Like the typo case, it only fails when an error actually occurs.",
        topic="catching", level=4),
    out('class GPU:\n    def __enter__(self):\n        print("enter")\n        raise OSError("no device")\n    def __exit__(self, *args):\n        print("exit")\n\n'
        'try:\n    with GPU():\n        print("body")\nexcept OSError:\n    print("caught")',
        ["enter\ncaught", "enter\nexit\ncaught", "enter\nbody\nexit\ncaught", "caught"], 0,
        "Did the `with` block ever get started?",
        "If __enter__ raises, the with block never started, so neither the body nor __exit__ runs. Anything __enter__ acquired "
        "before failing must be cleaned up inside __enter__ itself.",
        topic="context-managers", level=4),
    out('from contextlib import contextmanager\n\n@contextmanager\ndef device(use_gpu):\n    if use_gpu:\n        yield "cuda"\n\nwith device(False) as d:\n    print(d)',
        ["RuntimeError", "None", "cuda", "nothing is printed"], 0,
        "What does the generator do when `use_gpu` is False?",
        "The generator finished without yielding, so contextlib raises RuntimeError: generator didn't yield. "
        "Every code path must yield exactly once (yield 'cpu' in the else branch).",
        topic="context-managers", level=4),
    tf("A `DeprecationWarning` raised inside an imported library module is shown by default when a user runs their script with plain `python script.py`.", False,
       "Who is a DeprecationWarning meant for: the end user or the developer?",
       "By default DeprecationWarning is shown only when triggered by code in __main__; warnings from imported modules are ignored. "
       "Test runners like pytest enable them, which is why deprecations often show up only in CI. Use FutureWarning for messages end users must see.",
       topic="assert-warnings", level=4),
    out('class ConfigError(Exception):\n    pass\n\nclass MissingKey(ConfigError, KeyError):\n    pass\n\n'
        'try:\n    raise MissingKey("lr")\nexcept KeyError as e:\n    print("KeyError handler", e)',
        ["KeyError handler 'lr'", "KeyError handler lr", "ConfigError", "KeyError handler MissingKey"], 0,
        "Which parent supplies `__str__` for MissingKey?",
        "Multiple inheritance lets one error be caught as either ConfigError or KeyError, handy when replacing a dict with a config object. "
        "But KeyError's quoting __str__ is in the MRO before BaseException's, so the message shows 'lr' with quotes.",
        topic="custom-exceptions", level=4),
    mcq("You wrap dataset downloads in a retry-with-backoff helper. Which errors should it retry?",
        ["ConnectionError, TimeoutError and HTTP 503",
         "ValueError, TypeError and HTTP 400",
         "PermissionError, HTTP 401 and HTTP 403",
         "FileNotFoundError, KeyError and HTTP 404"], 0,
        "Will waiting a few seconds change the outcome?",
        "Retry only transient errors, which might succeed next time: dropped connections, timeouts, HTTP 429 and 503. Bad input, bad credentials (401/403) and a missing page (404) fail the same way every time, so retrying just multiplies the wait and the load. Use exponential backoff with jitter, cap the attempts, then re-raise the last error with chaining.",
        analogy="Like a payment client: retry a gateway timeout, never a 'card declined'.",
        topic="ml-patterns", level=4),
    mcq("Inside a Dataset's `__getitem__`, decoding image 4812 fails with an OSError. What gives the best error for whoever debugs it later?",
        ["Re-raise it with the index and path added to the error",
         "Return None, so that the batch simply has one item fewer",
         "Print it, then return a randomly chosen image instead",
         "Catch it silently and return the next image in the list"], 0,
        "Which of these lets someone find the broken file without running the job again?",
        "Adding context while keeping the original (e.add_note(f'index=4812 path=...') and re-raise, or raise DataError(...) from e) produces a traceback that says what failed and where. Returning None crashes later in collate with a far more confusing error, and returning another image hides the corrupt data.",
        topic="ml-patterns", level=4),
    # ------------------------------------------------------------------ round 2: concept questions
    tf("An exception raised inside a function can be caught by a try/except in a caller several levels up the call stack.", True,
       "What does a function do with an error it has no handler for?",
       "If a function has no matching handler, the exception leaves it and moves to its caller, then that caller's caller, "
       "until a matching except is found. Only if none exists does the program stop with a traceback.",
       diagram="main()            try/except ValueError  <- caught here\n  `-> train()     no handler, passes it up\n        `-> load()  no handler, passes it up\n              `-> int('x')  raises ValueError",
       topic="raising", level=1),
    mcq("Which name follows the usual convention for a custom exception class?",
        ["DatasetNotFoundError", "dataset_not_found", "DatasetNotFoundException_", "ERR_DATASET"], 0,
        "Look at the built-ins: ValueError, KeyError, TypeError.",
        "Exception classes use CamelCase and end in Error (PEP 8). Readers then know at a glance that `except DatasetNotFoundError` handles an error type.",
        topic="custom-exceptions", level=1),
    mcq("Which of these is a context manager you'll often see in PyTorch code?",
        ["torch.no_grad()",
         "torch.zeros(3)",
         "nn.Linear(4, 2)",
         "len(dataset)"], 0,
        "Which one is used after the word `with`?",
        "torch.no_grad() switches gradient tracking off on entry and back on at exit. Other common ones: open(), torch.autocast(), "
        "threading.Lock() and database sessions.",
        topic="context-managers", level=1),
    mcq("How much code should you put inside a `try` block?",
        ["Only the lines that can raise the error you handle",
         "The whole function, so that no line is left out",
         "The whole script, so that it can't stop half-way",
         "The lines that should run once the error is handled"], 0,
        "An `except KeyError` sits under 50 lines. Which KeyErrors does it handle?",
        "A narrow try means the except only handles the failure you expected. Wrap 50 lines in `try ... except KeyError` and a "
        "KeyError from an unrelated typo gets 'handled' as if it were the expected one.",
        analogy="Like a database transaction: keep it around only the statements that must succeed or fail together.",
        topic="try-except", level=2),
    mcq("You see `AttributeError: 'NoneType' object has no attribute 'shape'`. What usually happened?",
        ["A function returned None, and its result was used as an array",
         "An array was empty, so NumPy had not given it a shape yet",
         "NumPy was not imported, so its arrays had no attributes",
         "shape was written without parentheses, so it returned None"], 0,
        "Which object is actually missing .shape?",
        "The object is None. Common sources: a function without a return, `x = lst.sort()` (sort works in place and returns None), "
        "or cv2.imread on a wrong path. Trace back to where that variable was assigned.",
        analogy="Python's version of JavaScript's 'Cannot read properties of undefined'.",
        topic="builtin-errors", level=2),
    mcq("`TypeError: unhashable type: 'list'` comes from which line?",
        ["cache = {[1, 2]: \"a\"}", "cache = {(1, 2): \"a\"}", "cache = [[1, 2], \"a\"]", "cache = {\"a\": [1, 2]}"], 0,
        "Dict keys and set members must be hashable.",
        "Lists are mutable, so they can't be dict keys or set members. Convert to a tuple first: {(1, 2): 'a'}. "
        "A list as a dict value is fine.",
        topic="builtin-errors", level=2),
    mcq("Which error message will save the next person (maybe you, at 2 a.m.) the most time?",
        ["ValueError(f\"expected 3 channels, got {n}: {path}\")",
         "ValueError(\"wrong number of channels in an image\")",
         "ValueError(\"bad input: the image can't be processed\")",
         "Exception(f\"image loading failed at {time.time()}\")"], 0,
        "What would you need to know to fix it without rerunning?",
        "A good message says what was expected, what was actually received, and which item. "
        "That turns a long debug session into a one-line fix.",
        topic="raising", level=2),
    tf("Output from print() can be missing at the end of a log file after a crash, because stdout is buffered when it's redirected to a file.", True,
       "Where does the text wait before it reaches the file?",
       "When stdout isn't a terminal, Python buffers it in blocks, so the last lines may not be written if the process is killed. "
       "Use print(..., flush=True), run with `python -u`, or use logging, whose handlers flush every record.",
       topic="debugging", level=3),
    fill("In pdb, the one-letter command that prints the call stack is `_____`.", "w",
         "Think of the question you would ask when lost in nested calls.",
         "w (where) shows the stack with an arrow at the current frame; u and d move up and down it so you can inspect callers' variables.",
         topic="debugging", level=3),
    mcq("pandas warns `SettingWithCopyWarning` on `df[df.age > 30][\"flag\"] = 1`. What does it mean?",
        ["The write may go to a temporary copy; use one .loc call",
         "The DataFrame is read-only; call .copy() before writing",
         "The flag column already exists; drop it before writing",
         "The filter matched no rows; check the condition first"], 0,
        "How many objects do the two pairs of brackets work on?",
        "Chained indexing writes into an intermediate result that may be a copy, so df might not change; with a filter like this one it never does. The warning is pandas telling you your edit might be lost. Use a single call, df.loc[df.age > 30, \"flag\"] = 1, or call .copy() if you really want a separate frame.",
        topic="assert-warnings", level=3),
    tf("A CUDA error 'device-side assert triggered' during training often means an index was out of range, such as a class label >= num_classes passed to CrossEntropyLoss.", True,
       "Can a GPU kernel raise a normal Python IndexError?",
       "GPU kernels can't raise a normal IndexError, so a bad index triggers a device-side assert. Check labels.min() and labels.max() "
       "against num_classes (and embedding indices against vocab size), ideally on CPU first, where the error message is clear.",
       topic="ml-patterns", level=3),
    mcq("A CUDA error's traceback points at `loss.item()`, but that line looks fine. Why, and what helps?",
        ["CUDA runs asynchronously; set CUDA_LAUNCH_BLOCKING=1",
         ".item() fails on GPU tensors; use float(loss) instead",
         "GPU tracebacks are one line off; check the line above",
         "The loss is too big to copy; call .item() less often"], 0,
        "When does the CPU actually find out that a GPU kernel failed?",
        "The CPU queues kernels and moves on; failures surface at the next synchronisation (.item(), .cpu(), print). "
        "CUDA_LAUNCH_BLOCKING=1 makes every launch synchronous, so the traceback lands on the operation that failed.",
        diagram="CPU: launch A -> launch B (bad) -> launch C -> loss.item()\nGPU:    A ok      B fails ......................^\n                       error reported here, at the sync",
        topic="ml-patterns", level=4),

    # ---- round 3: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("`print(\"epochs: \" + 30)` crashes. Which error is it?",
        ["TypeError", "ValueError", "SyntaxError", "NameError"], 0,
        "A str and an int meet at the + sign.",
        "Python won't add a string and a number, so it raises TypeError: can only concatenate str (not \"int\") to str. JavaScript would quietly give 'epochs: 30'. "
        "Fix it with an f-string: f\"epochs: {30}\", or str(30). ValueError is for a right type with a bad value, like int('abc').",
        topic="builtin-errors", level=1),
    tf("`10 / 0` raises ZeroDivisionError, but `10 / 0.0` quietly returns infinity.", False,
       "JavaScript returns Infinity. Does Python?",
       "Both raise ZeroDivisionError in plain Python, ints and floats alike. NumPy and PyTorch behave differently: dividing an array by 0.0 gives inf, with only a RuntimeWarning in NumPy and silently in PyTorch. That is one way an inf or NaN loss sneaks into training without any exception.",
       topic="builtin-errors", level=1),
    mcq("An error inside `try:` is caught by a matching `except` block. What happens after the except block finishes?",
        ["The program carries on after the whole try statement",
         "The program stops, but without printing a traceback",
         "The rest of the try block runs from the failing line",
         "The same error is raised again below the except block"], 0,
        "Handled is handled: does Python need to go back, stop or move on?",
        "Once an except block handles the error, it's over: execution continues below the try statement. The rest of the try block (after the failing line) is skipped for good. "
        "If you want the error to keep going up, write a bare `raise` inside the except.",
        topic="try-except", level=1),
    fill("A Python traceback starts with the line `Traceback (most recent call _____):`.", "last",
         "Which end of the printout holds the line that failed?",
         "'most recent call last' means the calls are listed oldest first, so the frame that actually raised is at the bottom, just above the error line. "
         "Java stack traces put the failing method at the top; Python is the other way round.",
         topic="tracebacks", level=1),
    mcq("The last line of a traceback reads `KeyError: 'lable'`. What is the most likely fix?",
        ["Correct the typo in the key name, probably 'label'",
         "Wrap the line in try/except KeyError with a pass",
         "Convert the dict to a list and use an index instead",
         "Reinstall the library whose line raised the error"], 0,
        "Read the message: it tells you which key was missing.",
        "KeyError shows the exact key you asked for. 'lable' looks like a typo for 'label', so fix the spelling (print(row.keys()) to check). "
        "Silencing it with except: pass would hide the bug and your labels would just be missing.",
        topic="tracebacks", level=1),
    tf("Wrapping a whole script in `try: ... except: pass` makes it more reliable.", False,
       "What happens to the information about what went wrong?",
       "It hides every error, including typos and Ctrl+C, so the script 'succeeds' while producing nothing or garbage. Reliable code catches specific errors it can actually "
       "handle and lets the rest crash loudly with a traceback. A crash you can see is much cheaper than a wrong result you can't.",
       topic="catching", level=1),
    mcq("When should a function raise an error instead of returning `None`?",
        ["When it can't do its job and the caller mustn't carry on",
         "When the error comes from a library, not from your code",
         "When an input is unusual but the function can handle it",
         "When the caller is known to check the result for None"], 0,
        "What does the caller do with a None it didn't expect?",
        "A None result is easy to ignore and crashes later with a confusing AttributeError far from the cause. Raising ValueError('config has no model key') "
        "stops at the real problem with a clear message. It's the same reason REST APIs return 400 instead of 200 with an empty body.",
        topic="raising", level=1),
    mcq("Why define `class LabelMissingError(Exception): pass` instead of always raising `Exception(\"label missing\")`?",
        ["Callers can catch this one error by its own name",
         "Python doesn't allow Exception to be raised directly",
         "A custom error prints its message without a traceback",
         "A custom error isn't caught by `except Exception`"], 0,
        "Write the caller's except line for each version.",
        "`except LabelMissingError:` handles that case and lets real bugs pass through. With a plain Exception the caller has to catch everything and compare message strings, "
        "which breaks as soon as someone rewords the message. Like defining a NotFoundException in Java instead of throwing RuntimeException.",
        topic="custom-exceptions", level=1),
    fill("To open a file so that it is closed automatically when the block ends, you write `_____ open(\"data.csv\") as f:`.", "with",
         "It starts a block that manages a resource.",
         "The with statement makes sure the file is closed when the block ends, even if an error happens inside it. You'll see it with files, locks, "
         "database sessions and torch.no_grad(). Java's try-with-resources does the same job.",
         topic="context-managers", level=1),
    tf("`assert x > 0` raises AssertionError when the condition is False and does nothing when it is True.", True,
       "It's a quick self-check.",
       "assert is a sanity check: if the condition holds, the line has no effect; if not, it raises AssertionError (with your message, if you add one after a comma). "
       "Use it for 'this should never happen' checks in your own code, not for validating user input.",
       topic="assert-warnings", level=1),
    mcq("A loop over 10,000 rows crashes somewhere in the middle. What is the most useful thing to print first?",
        ["The index and content of the row, just before it fails",
         "The word 'here', at the start and the end of the script",
         "The number of rows in the dataset, before the loop starts",
         "The type of the rows list, as soon as it has been loaded"], 0,
        "The traceback already gives you the line of code. What is still missing?",
        "The traceback tells you which line failed but not which data caused it. Printing (or logging) the index and the row shows the bad input, so you can reproduce it "
        "with one row instead of 10,000. A `breakpoint()` inside the except lets you inspect it directly.",
        topic="debugging", level=1,
        diagram="""
 for i, s in enumerate(rows):
     try:
         int(s)
     except ValueError:
         print("bad row", i, repr(s))   # bad row 2 'x'
         raise
"""),
    mcq("A notebook that worked yesterday now fails with `FileNotFoundError: [Errno 2] No such file or directory: 'data/train.csv'`. What is the most likely cause?",
        ["The notebook now runs from a different folder",
         "The CSV file was damaged since yesterday",
         "The installed pandas version has changed",
         "The CSV file has grown too large to open"], 0,
        "A relative path is relative to what?",
        "'data/train.csv' is looked up from os.getcwd(), the current working directory. Starting Jupyter from another folder, or running the code as a script elsewhere, breaks it (so does moving the file). Print os.getcwd(), or build paths from a known root; in a script, pathlib.Path(__file__).parent. A corrupted file would raise a parse error, not FileNotFoundError.",
        topic="ml-patterns", level=1),

    # ---------------------------------------------------------------- level 2
    tf("Every `try` statement must have at least one `except` clause.", False,
       "What else can follow a `try` block?",
       "try/finally with no except is valid and common: the finally runs, and the error keeps going up to the caller. It's how you guarantee cleanup (release a lock, "
       "close a connection) without deciding how to handle the error. A try with neither except nor finally is a SyntaxError.",
       topic="try-except", level=2),
    mcq("Which error does `x, y = [1, 2, 3]` raise?",
        ["ValueError", "TypeError", "IndexError", "SyntaxError"], 0,
        "Would the same line fail if the list held two items?",
        "Unpacking checks the count: 'too many values to unpack (expected 2)', a ValueError. Too few gives 'not enough values to unpack'. "
        "You hit it with `for k, v in d:` (iterating a dict gives keys, not pairs) or when a function starts returning three values instead of two.",
        topic="builtin-errors", level=2),
    tf("`[1, 2, 3][10:20]` raises IndexError because the slice is out of range.", False,
       "Is a slice checked the same way as a single index?",
       "A slice clips to the list's length and returns [] here, with no error. Only a single index (lst[10]) raises IndexError. "
       "This can hide bugs: a batch slice past the end quietly returns an empty or short batch, so check len() when the size matters.",
       topic="builtin-errors", level=2),
    mcq("Which `except` clause catches both FileNotFoundError and PermissionError?",
        ["except (FileNotFoundError, PermissionError):",
         "except FileNotFoundError or PermissionError:",
         "except FileNotFoundError and PermissionError:",
         "except [FileNotFoundError, PermissionError]:"], 0,
        "What does `A or B` evaluate to when A is a class?",
        "Multiple types go in a tuple. `FileNotFoundError or PermissionError` evaluates to just FileNotFoundError (a class is truthy), so PermissionError slips through, "
        "and `and` gives just PermissionError. Both run without complaint, which is why the bug survives review. A list raises TypeError when an error arrives.",
        topic="catching", level=2,
        code='print(FileNotFoundError or PermissionError)\nprint(FileNotFoundError and PermissionError)'),
    fill("For `e = ValueError(\"bad lr\")`, the message is available as `str(e)` and also as `e._____[0]`.", "args",
         "It holds whatever the constructor was given.",
         "e.args holds whatever you passed to the constructor, here ('bad lr',). str(e) shows the single arg, or the whole tuple if there were several. "
         "copy and pickle rebuild exceptions from args, so custom exceptions should pass all their values to super().__init__.",
         topic="raising", level=2),
    tf("A custom exception that subclasses ValueError is also caught by `except ValueError:`.", True,
       "How does `except` decide whether a class matches?",
       "Matching uses isinstance, so `class BadLabel(ValueError)` is caught by except ValueError and except Exception too. "
       "Libraries use this on purpose: callers who only know the built-in still handle it, and callers who care can catch BadLabel specifically.",
       topic="custom-exceptions", level=2),
    mcq("After `with open(\"a.txt\") as f:` ends, what is true about `f`?",
        ["It still exists, but f.read() raises ValueError",
         "It is deleted, so f.read() raises NameError",
         "It is None, so f.read() raises AttributeError",
         "It is still open, so f.read() returns the text"], 0,
        "What does __exit__ do to the file, and what does it do to the name?",
        "with closes the file in __exit__ but doesn't remove the variable, so f is a closed file object: 'ValueError: I/O operation on closed file'. Reading after the block is a common bug when code is moved out of the indented block. Contrast with `except ... as e`, which does delete e.",
        topic="context-managers", level=2),
    tf("Calling `warnings.warn(\"slow path\")` stops the program the way an uncaught exception does.", False,
       "Think of a deprecation message you have seen. What did the program do next?",
       "warn prints a message to stderr (by default once per location) and execution continues. It's how libraries flag deprecated arguments or lossy conversions. "
       "You can turn warnings into real exceptions with warnings.simplefilter('error') or python -W error, which is useful in tests.",
       topic="assert-warnings", level=2),
    mcq("What is the recommended way to get a logger at the top of a module such as `data/loader.py`?",
        ["logger = logging.getLogger(__name__)",
         "logger = logging.Logger(\"loader\")",
         "logger = logging.basicConfig()",
         "logger = logging.StreamHandler()"], 0,
        "The logger's name should say where the message came from.",
        "getLogger(__name__) gives a logger named 'data.loader', so every line shows its source module and you can raise or lower the level per package. Creating Logger() directly skips the shared hierarchy; basicConfig() configures output once in the entry script and returns None; a StreamHandler only decides where messages go.",
        topic="debugging", level=2),
    mcq("Your loss sometimes turns into NaN. Which check stops training at the first bad step?",
        ["if not math.isfinite(loss): raise RuntimeError(step)",
         "if loss == float(\"nan\"): raise RuntimeError(step)",
         "if math.isinf(loss): raise RuntimeError(step)",
         "if loss is None: raise RuntimeError(step)"], 0,
        "What does nan == nan return?",
        "NaN is never equal to anything, itself included, so `loss == float('nan')` is always False. math.isfinite (or torch.isfinite) is False for both NaN and inf; math.isinf misses NaN. No exception ever fires on its own, which is why the check must be explicit; stopping early saves hours of training on garbage. A real message would give the loss and the step.",
        topic="ml-patterns", level=2,
        diagram="""
 loss                  nan    inf    0.5
 loss == float("nan")  False  False  False
 math.isinf(loss)      False  True   False
 math.isfinite(loss)   False  False  True
"""),
    mcq("A Jupyter traceback shows `Cell In[12], line 4`. What does that point to?",
        ["Line 4 of the cell that ran as execution number 12",
         "Line 4 of the 12th cell from the top of the notebook",
         "Line 12 of the notebook file, at column number 4",
         "Line 4 of a library file, called from cell number 12"], 0,
        "What happens to that number when you run the same cell again?",
        "In[12] is the execution count, not the cell's position, and the line number is within that cell. Re-running cells changes the count, so match it with the "
        "number next to the cell. Scripts show File \"train.py\", line 4 instead.",
        topic="tracebacks", level=2),
    fill("Instead of a bare `except:`, catch `except _____:`, the base class of the ordinary errors, which still lets Ctrl+C through.", "Exception",
         "Look one level below BaseException, beside KeyboardInterrupt.",
         "Almost every built-in and custom error inherits from Exception, while KeyboardInterrupt and SystemExit sit beside it under BaseException. "
         "So except Exception catches programming and data errors but doesn't swallow Ctrl+C or sys.exit(). Even better: catch the narrowest type you can handle.",
         topic="catching", level=2,
         diagram="""
 BaseException
  |-- KeyboardInterrupt   (Ctrl+C)
  |-- SystemExit          (sys.exit)
  |-- Exception           <- catch this, or narrower
        |-- ValueError, KeyError, OSError, ...
"""),

    # ---------------------------------------------------------------- level 3
    mcq("Why put `save_results(df)` in the `else:` block rather than at the end of the `try:` that loads the data?",
        ["So its errors aren't caught by the except meant for loading",
         "So its errors are caught by the same except as loading",
         "So it runs even when loading the data has failed",
         "So it runs before the loaded rows are assigned to a name"], 0,
        "Which errors should `except FileNotFoundError:` be responsible for?",
        "else runs only when the try finished without raising, and its own errors are not handled by that try's except clauses. That keeps the try block to the one "
        "operation you expect to fail. If saving raises FileNotFoundError (wrong output folder) inside the try, you'd log 'input missing' and chase the wrong bug.",
        topic="try-except", level=3,
        code='def load():\n    return [1, 2]\n\ntry:\n    rows = load()\nexcept FileNotFoundError:\n    print("input missing")\nelse:\n    print("saving", len(rows))'),
    tf("Inside an except block, both `raise New() from e` and a plain `raise New()` keep the original exception reachable from the new one.", True,
       "There are two attributes: __cause__ and __context__.",
       "A plain raise inside except stores the original in __context__ ('During handling of the above exception...'). `from e` sets __cause__ as well "
       "('The above exception was the direct cause...'), stating that the wrap is intentional. Only `from None` hides the original from the printed traceback.",
       topic="raising", level=3),
    mcq("`if os.path.exists(p): data = open(p).read()` still crashes now and then with FileNotFoundError. Why?",
        ["The file can vanish between the check and the open",
         "The check is accurate for folders but not for files",
         "The check needs an absolute path to find the file",
         "The check keeps its old answer for a few seconds"], 0,
        "For how long is the answer from os.path.exists guaranteed to stay true?",
        "Look-before-you-leap checks a state that can change before you act on it (a 'time of check to time of use' bug). Another process, a cleanup job or a sync tool "
        "can remove the file in between. Opening directly inside try/except FileNotFoundError has no gap, and the same reasoning applies to dict keys and network resources.",
        topic="catching", level=3,
        analogy="Checking that a seat is free on the website, then finding it taken at checkout: only the booking itself is the real check."),
    fill("When a `with` body finishes without an error, `__exit__(self, exc_type, exc, tb)` is called with `exc_type` equal to `_____`.", "None",
         "There's no exception type to report.",
         "On a clean exit all three arguments are None; on an error they hold the class, the instance and the traceback. That's how one __exit__ can commit "
         "a transaction on success and roll back on failure (SQLAlchemy sessions work this way).",
         topic="context-managers", level=3),
    mcq("RecursionError and NotImplementedError both inherit from which built-in exception?",
        ["RuntimeError", "ValueError", "SystemError", "ArithmeticError"], 0,
        "It's also the class PyTorch uses for most of its errors.",
        "Both are subclasses of RuntimeError (check RecursionError.__mro__). So a broad `except RuntimeError:` around a PyTorch call also catches "
        "recursion and not-implemented errors, and shape mismatches, CUDA errors and OOM too, which is why catching RuntimeError around training code is risky.",
        topic="builtin-errors", level=3),
    tf("`warnings.warn(\"message\")` with no category argument issues a UserWarning.", True,
       "Which category does `warn` fall back to?",
       "UserWarning is the default. Libraries should pass a specific category, such as DeprecationWarning, FutureWarning or RuntimeWarning, so users can filter them: "
       "warnings.filterwarnings('ignore', category=FutureWarning) silences only those.",
       topic="assert-warnings", level=3),
    mcq("What does `breakpoint()` offer over the older `import pdb; pdb.set_trace()`?",
        ["An environment variable can disable it or swap the debugger",
         "It also works inside functions, which set_trace() does not",
         "It runs faster, because it opens a much smaller debugger",
         "It is skipped by default when no terminal is attached"], 0,
        "Think about a breakpoint accidentally left in code that runs in CI.",
        "breakpoint() (Python 3.7+) calls sys.breakpointhook, which honours PYTHONBREAKPOINT: '0' makes it a no-op, and 'ipdb.set_trace' picks a different debugger, all without editing code. pdb.set_trace() always opens pdb. Either way, a stray one makes an unattended job hang waiting for input, or crash with BdbQuit if there is no input, so a lint rule against them is worth having.",
        topic="debugging", level=3),
    mcq("You validate 30 fields of a training config and want to report every bad field in one go, not just the first. Which approach fits?",
        ["Collect them in a list, then raise an ExceptionGroup",
         "Raise the first one, then let the user run it again",
         "Print each one, then return the config to the caller",
         "Assert each field, so that the run stops at a bad one"], 0,
        "The caller should get every problem at once, and must not get a bad config.",
        "ExceptionGroup carries a list of exceptions and prints all of them in one traceback; callers can handle parts with except*. Raising only the first makes users "
        "fix-and-rerun one field at a time. Pydantic does the same thing in its own way, with one ValidationError listing every failing field.",
        topic="exception-groups", level=3,
        code='def check(cfg):\n    if cfg["lr"] <= 0:\n        raise ValueError("lr must be > 0")\n    if cfg["epochs"] < 1:\n        raise ValueError("epochs must be >= 1")\n\ntry:\n    check({"lr": -1, "epochs": 0})\nexcept ValueError as e:\n    print(e)   # only the first problem',
        diagram="""
 errors = []
 if cfg["lr"] <= 0:
     errors.append(ValueError("lr must be > 0"))
 if cfg["epochs"] < 1:
     errors.append(ValueError("epochs must be >= 1"))
 if errors:
     raise ExceptionGroup("invalid config", errors)
"""),
    mcq("An eval loop wraps each batch in `try: ... except RuntimeError: continue` to skip batches that run out of GPU memory. What is the hidden risk?",
        ["Shape and dtype bugs are skipped too, without a trace",
         "OOM is not a RuntimeError, so the loop still crashes",
         "Skipped batches are run again later, so they count twice",
         "`continue` ends the loop, so later batches are not scored"], 0,
        "How specific is RuntimeError in PyTorch?",
        "PyTorch reports most failures as RuntimeError, and OutOfMemoryError is just one subclass. A broad catch could skip every batch after a code change and still "
        "report a (meaningless) score. Catch the specific class, log what you skipped, and fail if the skip count gets large.",
        topic="ml-patterns", level=3),

    # ---------------------------------------------------------------- level 4
    mcq("Why does Python delete `e` at the end of `except ValueError as e:`?",
        ["To break the cycle between the error, its traceback and the frame",
         "To free the name, so that a later except clause can use it",
         "To stop the same error object from being raised a second time",
         "To save the memory that the text of the error message takes up"], 0,
        "What does a traceback hold on to?",
        "The traceback keeps whole frames alive, and the frame's locals include e itself, so without the delete everything in the frame (big arrays, GPU tensors) "
        "would wait for the cycle collector. If you need the error later, store it under another name and accept that cost, or keep only str(e).",
        topic="try-except", level=4,
        diagram="""
 e --> e.__traceback__ --> frame --> f_locals
 ^                                     |
 +------------------- 'e' -------------+
"""),
    tf("Defining `class TimeoutError(Exception)` in your module means `except TimeoutError:` in that module no longer catches the built-in TimeoutError from sockets or asyncio.", True,
       "Which object does the name TimeoutError refer to inside the module now?",
       "Your class shadows the built-in name in that module, and it's unrelated to the real one, so built-in timeouts (socket.timeout is TimeoutError since 3.10) slip past. "
       "Pick a distinct name (FetchTimeout) and, if it fits, subclass the built-in: class FetchTimeout(TimeoutError).",
       topic="custom-exceptions", level=4),
    mcq("`with open(\"in.csv\") as src, open(\"out.csv\", \"w\") as dst:`. In what order are the files closed?",
        ["dst first, then src, in reverse order of opening",
         "src first, then dst, in the order of opening",
         "Both together, once the whole block has finished",
         "Only dst; src stays open until garbage collection"], 0,
        "Think of a stack.",
        "Multiple managers in one with behave like nested with blocks, so they unwind last-in, first-out, like ExitStack. Later resources often depend on earlier ones "
        "(a cursor on a connection), so they must close first. If dst's __exit__ raises, src is still closed.",
        topic="context-managers", level=4,
        diagram="""
 enter src -> enter dst -> body
 exit  dst <- exit  src   (reverse)
"""),
    tf("`eg.subgroup(TypeError)` returns None when no exception in the group matches, rather than an empty ExceptionGroup.", True,
       "Could there be such a thing as an empty ExceptionGroup?",
       "subgroup() and split() return None for the empty side, because ExceptionGroup('msg', []) raises ValueError. So check `if sub is not None:` before using it. "
       "split() returns a (match, rest) pair where either side may be None.",
       topic="exception-groups", level=4,
       code='eg = ExceptionGroup("batch", [ValueError("a")])\nprint(eg.subgroup(TypeError), len(eg.subgroup(ValueError).exceptions))'),
    mcq("A worker logs failures with `except Exception as e: logger.error(e)`. For a missing key the log line is just `'label'`. What's the best fix?",
        ["Use logger.exception(\"failed on sample %s\", idx)",
         "Use logger.critical(e), so that it stands out more",
         "Use logger.error(e.args), to get the full details",
         "Use print(e), which also shows the type of the error"], 0,
        "str() of a KeyError is only the repr of the key.",
        "logger.error(e) logs str(e), which drops the exception type and the traceback; for KeyError that's just the key in quotes. logger.exception adds both automatically "
        "(it's logger.error with exc_info=True), and the format arguments give the sample context. Lines like 'label' are what make 3 a.m. debugging slow.",
        topic="debugging", level=4,
        code='try:\n    {}["label"]\nexcept Exception as e:\n    print(str(e), repr(e))'),
    fill("Run `python -W _____ train.py` to turn every warning into an exception, so it fails with a traceback at the line that warned.", "error",
         "It is one of the filter actions, beside `ignore` and `always`.",
         "-W error installs a filter that raises warnings as exceptions, which shows exactly which line caused a DeprecationWarning or a pandas SettingWithCopyWarning. "
         "pytest has the same switch (-W error or filterwarnings = error) to keep a test suite warning-free before a library upgrade.",
         topic="assert-warnings", level=4),
    mcq("A `try` has `except ValueError:` and an `else:` block. The else block raises ValueError. What happens?",
        ["That except misses it; finally runs, then it propagates",
         "That except catches it, and then finally runs as usual",
         "That except misses it; it propagates and finally is skipped",
         "That except catches it after the try block has run again"], 0,
        "Which lines of the statement do its except clauses protect?",
        "else is outside the protected region: an error there skips this try's except clauses, but finally still runs. That's the point of else: success-only code "
        "whose failures shouldn't be confused with the expected one. To handle both, wrap the else code in its own try.",
        topic="try-except", level=4,
        code='def f():\n    try:\n        x = 1\n    except ValueError:\n        return "caught"\n    else:\n        raise ValueError("in else")\n    finally:\n        print("finally")\n\ntry:\n    f()\nexcept ValueError as e:\n    print("propagated:", e)'),
    tf("`OSError(2, \"No such file\")` actually creates a FileNotFoundError, because OSError picks a subclass based on the errno.", True,
       "What does the first argument, 2, mean to the operating system?",
       "OSError's constructor maps errno values to subclasses: ENOENT (2) gives FileNotFoundError, EACCES (13) PermissionError, ETIMEDOUT TimeoutError. "
       "So code that rebuilds OS errors from C libraries or subprocesses still works with `except FileNotFoundError:`. The errno is kept on e.errno.",
       topic="builtin-errors", level=4),
]
