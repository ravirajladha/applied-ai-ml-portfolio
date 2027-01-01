from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-dicts"

TOPICS = [
    ("crud", "Create, read, update, delete"),
    ("get-setdefault", "Safe lookup: get and setdefault"),
    ("iteration", "Iterating keys, values, items"),
    ("ordering", "Insertion order"),
    ("hashability", "What can be a key"),
    ("comprehensions", "Dict comprehensions"),
    ("merging", "Merging dicts"),
    ("collections", "defaultdict and Counter"),
    ("sets", "Sets"),
    ("complexity", "Time complexity"),
    ("internals", "How dicts work inside"),
    ("json-nested", "JSON and nested data"),
    ("ml-patterns", "Dicts in ML code: vocabularies, label maps, configs"),
]

LESSONS = {
    "crud": lesson(
        "A dict stores key -> value pairs, like a settings file where every value has a name. "
        "You look things up by key, not by position.",
        ["Write a dict as `{\"lr\": 0.01, \"epochs\": 10}`. `{}` is an empty dict, and `len(d)` counts the pairs.",
         "`d[k] = v` adds the key if it is new and replaces the value if the key is already there, because keys are unique.",
         "`d[k]` reads a value and raises `KeyError` if the key is missing. String keys must match exactly, including case.",
         "`k in d` checks the keys only, never the values.",
         "`del d[k]` removes a pair. `d.pop(k)` removes it and returns the value, and `d.pop(k, default)` does not raise "
         "when the key is missing."],
        example="""
cfg = dict(zip(["lr", "bs"], [0.1, 32]))
cfg["bs"] = 64              # replace a value
cfg["drop"] = 0.5           # add a new key
cfg.update({"lr": 0.01})    # change in place
print(cfg)     # {'lr': 0.01, 'bs': 64, 'drop': 0.5}
print("lr" in cfg, 64 in cfg)        # True False
print(cfg.pop("drop"))               # 0.5
print(cfg.pop("gpu", "none"))        # none
print(len(cfg))                      # 2
""",
        trap="`\"Asha\" in {\"name\": \"Asha\"}` is `False`, because `in` looks only at keys. "
             "Use `in d.values()` to search the values. Reading `d[\"missing\"]` raises `KeyError`."),
    "get-setdefault": lesson(
        "Real data has missing fields. `get` and `setdefault` let you read a key that may not be there "
        "without a crash.",
        ["`d.get(k)` returns the value, or `None` when the key is missing. It never raises and never changes the dict.",
         "`d.get(k, default)` returns your default instead of `None`, as in `counts.get(word, 0) + 1` when counting.",
         "`d.setdefault(k, v)` stores `v` only if `k` is missing, and always returns the value now stored under `k`.",
         "That makes `groups.setdefault(key, []).append(item)` a one-line way to group items into lists.",
         "Use `d[k]` for a key that must exist, so a missing one fails at once, and `get` for a field that is optional."],
        example="""
user = {"name": "Asha", "city": None}
print(user.get("email"))           # None
print(user.get("email", "-"))      # -
print(user.get("city", "Pune"))    # None
by_len = {}
for w in ["upi", "atm", "bank"]:
    by_len.setdefault(len(w), []).append(w)
print(by_len)      # {3: ['upi', 'atm'], 4: ['bank']}
print(by_len.setdefault(4, []))    # ['bank']
""",
        trap="The default is worked out before the call: `d.get(\"k\", expensive())` runs `expensive()` even when "
             "`\"k\"` exists. Also, a key stored with the value `None` gives back `None`, not your default."),
    "iteration": lesson(
        "Most dict code is a loop over the keys, the values, or both. Pick the right one and the loop "
        "reads like plain English.",
        ["Looping over a dict gives its keys, so `for k in d`, `list(d)` and `sorted(d)` all work on the keys.",
         "`d.values()` gives the values, and `d.items()` gives `(key, value)` pairs that unpack as `for k, v in d.items()`.",
         "Functions that take an iterable also see the keys: `max(d, key=d.get)` returns the key with the largest value.",
         "`sorted(d)` returns a new sorted list of keys and leaves the dict itself untouched.",
         "`keys()`, `values()` and `items()` are live views, not copies: they show later changes to the dict."],
        example="""
runs = {"virat": 82, "rohit": 45, "gill": 60}
print(list(runs))            # ['virat', 'rohit', 'gill']
print(list(runs.values()))   # [82, 45, 60]
print(sum(runs.values()))    # 187
for name, r in runs.items():
    if r > 50:
        print(f"{name}={r}") # virat=82 then gill=60
print(max(runs, key=runs.get))   # virat
print(sorted(runs))          # ['gill', 'rohit', 'virat']
""",
        trap="Adding or deleting keys inside `for k in d:` raises `RuntimeError: dictionary changed size during "
             "iteration`. Loop over a snapshot with `for k in list(d):`, or build a new dict."),
    "ordering": lesson(
        "A dict remembers the order in which its keys were added. That makes printed configs, logs and "
        "JSON output predictable.",
        ["Since Python 3.7 a dict keeps insertion order: looping or printing gives the keys in the order they were added.",
         "Insertion order is not sorted order: keys added as z, a, m come out as z, a, m.",
         "Assigning a new value to an existing key keeps that key in its original position.",
         "Deleting a key and adding it again puts it at the end.",
         "`==` between two dicts ignores order, and `dict(sorted(d.items()))` builds a new dict in key order."],
        example="""
d = {}
d["z"] = 1
d["a"] = 2
d["m"] = 3
d["z"] = 9             # overwrite: z stays first
print(list(d))         # ['z', 'a', 'm']
del d["z"]
d["z"] = 9             # re-insert: z goes last
print(list(d))         # ['a', 'm', 'z']
print(d == {"z": 9, "m": 3, "a": 2})   # True
""",
        trap="`sorted(d)` does not sort the dict. It returns a new list of keys, and `d` keeps its insertion order. "
             "Rebuild it with `dict(sorted(d.items()))` when you want a dict in key order."),
    "hashability": lesson(
        "Not every object can be a dict key. The rule behind it explains the `unhashable type` error "
        "and lets you build keys from more than one value.",
        ["A key must be hashable, meaning Python can compute a number from it (its hash) that never changes.",
         "Strings, numbers, and tuples of strings or numbers are hashable, so they work as keys.",
         "Lists, dicts and sets can change after they are created, so they are not hashable. Using one as a key raises `TypeError`.",
         "A tuple makes a good combined key, such as `(lat, lon)` or `(user_id, item_id)`, but only if everything inside it is hashable.",
         "Keys that are equal count as one key: `1`, `1.0` and `True` all land on the same entry."],
        example="""
city = {(12.97, 77.59): "Bengaluru"}
print(city[(12.97, 77.59)])      # Bengaluru
try:
    city[[19.07, 72.87]] = "Mumbai"
except TypeError:
    print("list: unhashable")    # list: unhashable
point = [19.07, 72.87]
city[tuple(point)] = "Mumbai"    # tuple works
print(len(city))                 # 2
print({1: "int", True: "bool"})  # {1: 'bool'}
""",
        trap="`d[[1, 2]] = x` raises `TypeError: unhashable type: 'list'`. Turn the list into a tuple first: "
             "`d[tuple(my_list)] = x`."),
    "comprehensions": lesson(
        "A dict comprehension builds a dict in one line from any loop. It is the usual way to filter, "
        "transform or flip a mapping.",
        ["The form is `{key: value for item in iterable}`: each pass of the loop adds one pair.",
         "An `if` at the end keeps only the items that pass the test, as in `{k: v for k, v in d.items() if k in allowed}`.",
         "Without the colon, `{k for k in d}` builds a set, not a dict.",
         "Each pair is stored like `d[k] = v`, so if the same key comes up twice, the last value wins.",
         "`{v: k for k, v in d.items()}` flips a dict, which is safe only when every value is different."],
        example="""
fare = {"bus": 30, "metro": 45, "auto": 120}
cheap = {k: v for k, v in fare.items() if v < 100}
print(cheap)       # {'bus': 30, 'metro': 45}
size = {w: len(w) for w in ["upi", "neft"]}
print(size)        # {'upi': 3, 'neft': 4}
flip = {v: k for k, v in size.items()}
print(flip)        # {3: 'upi', 4: 'neft'}
""",
        trap="Flipping a dict whose values repeat loses data with no error: `{\"amy\": \"user\", \"bob\": \"user\"}` "
             "flips to `{\"user\": \"bob\"}`. Group the keys into lists when values can repeat."),
    "merging": lesson(
        "Settings are usually built in layers: defaults first, then the user's overrides. Merging dicts "
        "is how the layers are combined.",
        ["`d1 | d2` (Python 3.9+) and `{**d1, **d2}` both build a new dict holding the pairs of both. The originals are unchanged.",
         "When both dicts have the same key, the right-hand one wins, so put the defaults first and the overrides last.",
         "`d1.update(d2)` and `d1 |= d2` change `d1` in place. `update` returns `None`, so `cfg = cfg.update(x)` loses the dict.",
         "A merge is shallow: a nested dict is not merged key by key. The right side's nested dict replaces the left's, "
         "and the result shares that inner dict with its source."],
        example="""
base = {"theme": "light", "lang": "hi"}
mine = {"theme": "dark"}
print(base | mine)   # {'theme': 'dark', 'lang': 'hi'}
print({**base, **mine} == base | mine)   # True
print(mine | base)   # {'theme': 'light', 'lang': 'hi'}
print(base)          # {'theme': 'light', 'lang': 'hi'}
base.update(mine)    # in place
print(base)          # {'theme': 'dark', 'lang': 'hi'}
""",
        trap="`{**a, **b}` copies only the top level. If `a[\"opt\"]` is a dict, the merged dict holds that same "
             "inner dict, so `merged[\"opt\"][\"lr\"] = 0.5` also changes `a`. Use `copy.deepcopy` for nested configs."),
    "collections": lesson(
        "Counting things and grouping things are the two most common dict jobs. `Counter` and "
        "`defaultdict` from the `collections` module do each in one line.",
        ["`Counter(items)` is a dict that counts how often each item appears: `Counter(\"aab\")` holds 2 for `\"a\"` and 1 for `\"b\"`.",
         "`c.most_common(n)` returns a list of the top `n` `(item, count)` pairs, highest count first.",
         "A `Counter` answers 0 for an item it has never seen. It does not raise `KeyError` and does not store the item.",
         "`defaultdict(list)` creates an empty list the first time a key is read with `d[k]`, so `d[k].append(x)` always works.",
         "The argument to `defaultdict` is a function to call for a missing key, such as `list` or `int`, not a value like `[]`."],
        example="""
from collections import Counter, defaultdict
votes = Counter(["dosa", "idli", "dosa", "vada"])
print(votes.most_common(1))    # [('dosa', 2)]
print(votes["poha"], len(votes))   # 0 3
by_city = defaultdict(list)
rows = [("Asha", "Pune"), ("Kiran", "Delhi"),
        ("Meera", "Pune")]
for name, c in rows:
    by_city[c].append(name)
print(by_city["Pune"])         # ['Asha', 'Meera']
""",
        trap="Reading a missing key with `d[k]` on a `defaultdict` inserts it: `if d[\"x\"]:` quietly adds `\"x\"` "
             "to the dict. Check with `\"x\" in d` or `d.get(\"x\")`, which do not insert."),
    "sets": lesson(
        "A set is a collection of unique items with a fast \"is x in here?\" check. Use it to remove "
        "duplicates and to compare two groups.",
        ["A set keeps one copy of each value: `set([3, 1, 3])` holds just 1 and 3, and adding an item that is already there changes nothing.",
         "`{}` is an empty dict. An empty set is written `set()`.",
         "Sets have no guaranteed order and no indexing, so wrap one in `sorted()` when you need a stable list.",
         "`a | b` is everything in either set, `a & b` is what is in both, `a - b` is what is in `a` but not `b`, "
         "and `a ^ b` is what is in exactly one.",
         "`s.add(x)` inserts an item. `s.discard(x)` removes `x` if it is there, while `s.remove(x)` raises `KeyError` when it is missing."],
        example="""
train = {101, 102, 103}
test = {103, 104}
print(sorted(train & test))    # [103]
print(sorted(train - test))    # [101, 102]
print(sorted(train | test))    # [101, 102, 103, 104]
print(sorted(train ^ test))    # [101, 102, 104]
seen = set()
seen.add("pan")
seen.add("pan")
seen.discard("aadhaar")        # missing: no error
print(len(seen))               # 1
""",
        trap="`seen = {}` makes a dict, not a set, so `seen.add(x)` fails with `AttributeError`. "
             "Start an empty set with `seen = set()`."),
    "complexity": lesson(
        "Dicts and sets stay fast however big they grow. Knowing why tells you when to move a lookup "
        "from a list to a dict or set.",
        ["Reading, adding and deleting a key take about the same time in a dict of 10 keys or 10 million. "
         "This is called O(1) on average: the cost does not grow with the size.",
         "The dict does not scan its keys. It computes the key's hash and jumps straight to where that key is stored.",
         "`x in my_list` compares items one by one, which is O(n): twice the items, twice the time. "
         "`x in my_set` and `k in my_dict` are O(1) on average.",
         "`len(d)` is also O(1), because the dict keeps a count of its entries.",
         "Only keys are indexed: `v in d.values()` has to look at every value, so it is O(n)."],
        example="""
1,000,000 blocked URLs, 1,000,000 URLs to check

blocked as a list:
  each `in` scans up to 1,000,000 items
  total: about 10^12 comparisons

blocked as a set:
  each `in` is one hash lookup on average
  total: about 10^6 steps
""",
        lang="text",
        trap="`x in list(d.keys())` throws the speed away: it copies every key into a list and then scans it. "
             "Write `x in d`. Also, O(1) is an average; if many keys collide on the same hash, a lookup slows toward O(n)."),
    "internals": lesson(
        "A dict is a hash table. A rough picture of how it works explains its speed, its rules for keys "
        "and why it keeps order.",
        ["`hash(key)` turns a key into an integer, and the dict uses that number to pick a slot in its table.",
         "Different keys can land on the same slot, so the dict confirms the match with `==` before it returns the value.",
         "For that to work, two objects that are equal must have the same hash. That is why `1`, `1.0` and `True` act as one key.",
         "An object with no hash, such as a list, cannot be filed in a slot at all, which is why it cannot be a key.",
         "CPython keeps the entries in a dense array in insertion order plus a sparse index table. When two keys want "
         "one slot it tries another slot in the same table, which is called open addressing."],
        example="""
print(hash(1) == hash(1.0) == hash(True))   # True
d = {1: "a"}
print(d[1.0], d[True])                      # a a
# same hash does not mean same key:
print(hash(-1), hash(-2))                   # -2 -2
print(-1 == -2)                             # False
print(len({-1: "x", -2: "y"}))              # 2
""",
        trap="An equal hash does not make two keys the same. In CPython `hash(-1)` and `hash(-2)` are both -2, "
             "yet they stay two separate keys, because `==` says they differ. The hash only says where to look."),
    "json-nested": lesson(
        "API responses, config files and LLM replies arrive as JSON. Python turns JSON into nested dicts "
        "and lists, and you read them one step at a time.",
        ["`json.loads(text)` parses JSON text: an object becomes a dict, an array a list, `true`/`false` become "
         "`True`/`False` and `null` becomes `None`.",
         "Read nested data one bracket per level: `data[\"user\"][\"name\"]` for a dict in a dict, and `[0]` for the "
         "first item of a list. Dot access like `data.user` does not work.",
         "`json.dumps(obj)` goes the other way and returns a `str` of JSON text with double quotes, `true` and `null`. "
         "Add `indent=2` for a readable layout.",
         "`json.load` and `json.dump` (no s) read from and write to an open file; the versions with s work on strings.",
         "For optional nested fields, chain `get` with an empty dict as the fallback: `resp.get(\"usage\", {}).get(\"tokens\", 0)`."],
        example="""
import json
text = '{"order": {"items": ["tea"]}, "paid": true}'
data = json.loads(text)
print(type(data).__name__)          # dict
print(data["order"]["items"][0])    # tea
print(data["paid"])                 # True
print(data.get("coupon", {}).get("code"))   # None
s = json.dumps({"paid": False, "tip": None})
print(s)           # {"paid": false, "tip": null}
""",
        trap="JSON object keys are always strings: `json.loads(json.dumps({1: \"a\"}))` gives `{'1': 'a'}`. "
             "JSON also needs double quotes, so `json.loads(\"{'a': 1}\")` raises `JSONDecodeError`."),
    "ml-patterns": lesson(
        "ML code is full of small dicts: a vocabulary, a label map, a config. Once you can spot these "
        "patterns, most training scripts become easier to read.",
        ["A vocabulary maps each token to an integer id, so text becomes the list of ids a model takes in. "
         "A dict makes each lookup O(1).",
         "A label map links class names and ids: `label2id` for training targets, and its flip `id2label` to turn a "
         "predicted id back into a name.",
         "`len(label2id)` is the number of classes, which is the number of outputs the model's last layer needs.",
         "A config dict gives each hyperparameter a name, and `f(**cfg)` passes every key as a keyword argument, "
         "the same as writing `f(lr=0.01, epochs=3)`.",
         "For a word that is not in the vocabulary, `vocab.get(tok, unk_id)` returns the unknown-token id without adding the word."],
        example="""
vocab = {"<unk>": 0, "chai": 1, "garam": 2}
words = ["garam", "chai", "lassi"]
print([vocab.get(w, 0) for w in words])   # [2, 1, 0]
label2id = {"spam": 0, "ham": 1}
id2label = {i: name for name, i in label2id.items()}
print(id2label[1], len(label2id))         # ham 2
def make_model(hidden, layers):
    return f"{layers} layers of {hidden}"
cfg = {"hidden": 64, "layers": 2}
print(make_model(**cfg))                  # 2 layers of 64
""",
        trap="`f(0.5, **cfg)` raises `TypeError` (multiple values) when `cfg` also has a key for that first "
             "parameter. A parameter can be filled only once: by position or from the dict, not both."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- level 1
    mcq("What is a dictionary in Python?",
        ["Values that you look up by key",
         "Values that you look up by position",
         "Values kept in alphabetical order",
         "Values that can't be changed later"], 0,
        "Think of a JSON object.",
        "A dict maps keys to values, e.g. {'lr': 0.01, 'epochs': 10}. You look things up by key, not by position.",
        topic="crud", level=1,
        analogy="A coat check: you hand over a ticket (the key) and get your coat (the value) back."),
    out('config = {"lr": 0.01, "epochs": 10}\nconfig["epochs"] = 20\nprint(config)',
        ["{'lr': 0.01, 'epochs': 20}", "{'lr': 0.01, 'epochs': 10, 'epochs': 20}", "{'lr': 0.01, 'epochs': 10}", "KeyError"], 0,
        "Assigning to a key that already exists...",
        "Keys are unique, so assigning to 'epochs' replaces the old value 10 with 20.",
        topic="crud", level=1,
        diagram="""
 before:  "lr" -> 0.01   "epochs" -> 10
 after:   "lr" -> 0.01   "epochs" -> 20   (same key, new value)
"""),
    out('scores = {"amy": 90, "bob": 75, "cat": 82}\nprint(len(scores))',
        ["3", "6", "247", "2"], 0,
        "len counts something per pair.",
        "len of a dict is the number of keys (pairs), here 3.",
        topic="crud", level=1),
    out('ages = {"amy": 30, "bob": 25}\nprint("amy" in ages, 30 in ages)',
        ["True False", "True True", "False True", "False False"], 0,
        "`in` on a dict only looks at one side.",
        "`in` checks the KEYS. 'amy' is a key; 30 is a value, not a key, so it's False. Use 30 in ages.values() to search values.",
        topic="crud", level=1,
        diagram="""
   keys        values
  "amy"  ->    30
  "bob"  ->    25
   ^ `in` looks only in this column
"""),
    out('d = {"a": 1, "b": 2}\ndel d["a"]\nprint(d)',
        ["{'b': 2}", "{'a': 1}", "{'a': None, 'b': 2}", "{}"], 0,
        "What does del take out of the dict?",
        "del d['a'] deletes the key 'a' and its value.",
        topic="crud", level=1),
    out('user = {"name": "Ravi"}\nprint(user.get("email"))',
        ["None", "KeyError", "''", "email"], 0,
        "What does get hand back when the key isn't there and no fallback was given?",
        "get returns None when the key is missing and you don't pass a default.",
        topic="get-setdefault", level=1,
        analogy='Like optional chaining user?.email in JS: you get an empty answer instead of a crash.'),
    out('stock = {"apple": 3, "pear": 5}\nfor fruit in stock:\n    print(fruit)',
        ["apple\npear", "3\n5", "apple 3\npear 5", "('apple', 3)\n('pear', 5)"], 0,
        "Looping a dict directly gives you one side of each pair.",
        "Iterating a dict gives its keys. Use .values() for values or .items() for pairs.",
        topic="iteration", level=1,
        diagram="""
 for k in d          -> "apple", "pear"
 for v in d.values() -> 3, 5
 for k, v in d.items() -> ("apple", 3), ("pear", 5)
"""),
    out('prices = {"tea": 20, "coffee": 30}\nprint(list(prices.values()))',
        ["[20, 30]", "['tea', 'coffee']", "[('tea', 20), ('coffee', 30)]", "50"], 0,
        ".values() is the right-hand side of each pair.",
        ".values() gives the values; wrapping in list() shows them as [20, 30].",
        topic="iteration", level=1),
    tf("A dict gives no guarantee about order, even in modern Python: keys can come out in any order.", False,
       "Print a dict after adding keys in some order.",
       "Insertion order is a language guarantee since 3.7: looping or printing gives keys in the order you added them.",
       topic="ordering", level=1),
    out('d = {}\nd["z"] = 1\nd["a"] = 2\nd["m"] = 3\nprint(list(d))',
        ["['z', 'a', 'm']", "['a', 'm', 'z']", "['m', 'a', 'z']", "[1, 2, 3]"], 0,
        "Dicts are not sorted; what else might they remember?",
        "Keys come out in insertion order: z, a, m. list(d) gives the keys.",
        topic="ordering", level=1),
    mcq("Which of these can NOT be used as a dictionary key?",
        ["[1, 2]", "'name'", "42", "(1, 2)"], 0,
        "Keys must be something that can't change.",
        "Lists are mutable, so they can't be keys (TypeError). Strings, numbers and tuples of them are fine.",
        topic="hashability", level=1),
    out('nums = [3, 1, 3, 2, 1]\nprint(sorted(set(nums)))',
        ["[1, 2, 3]", "[1, 1, 2, 3, 3]", "[3, 1, 2]", "{1, 2, 3}"], 0,
        "A set keeps only one copy of each value.",
        "set() removes duplicates; sorted() turns the result into a sorted list.",
        topic="sets", level=1,
        analogy='A guest list where each name can be written only once, however many times someone signs up.'),
    out('x = {}\nprint(type(x).__name__)',
        ["dict", "set", "list", "NoneType"], 0,
        "How would you write an empty set?",
        "{} is an empty dict. An empty set must be written set().",
        topic="sets", level=1),
    mcq("What does a set give you that a list doesn't?",
        ["No duplicates, and fast membership checks",
         "Insertion order, and access by position",
         "Lists as items, and sorted iteration",
         "Repeated items, and a count for each one"], 0,
        "Think 'unique tags'.",
        "A set stores unique items with hashing, so membership is fast. It has no order and no indexing.",
        topic="sets", level=1),
    out('tags = {"ml", "python"}\ntags.add("ml")\nprint(len(tags))',
        ["2", "3", "1", "TypeError"], 0,
        "Adding something already present...",
        "'ml' is already in the set, so add does nothing and the size stays 2.",
        topic="sets", level=1),
    fill("Complete the code so it prints the 'gpu' setting, or 0 if it is missing, without ever changing `cfg`: `print(cfg.____('gpu', 0))`", "get",
         "The method that takes a fallback.",
         "cfg.get('gpu', 0) returns 0 instead of raising KeyError.",
         topic="get-setdefault", level=1),

    # ---------------------------------------------------------------- level 2
    out('d = {"a": 1}\nprint(d.pop("a"), d.pop("zz", "none"), d)',
        ["1 none {}", "1 None {}", "KeyError", "1 none {'a': 1}"], 0,
        "pop accepts a default, like get.",
        "pop('a') removes and returns 1; pop('zz', 'none') returns the default instead of raising. d ends up empty.",
        topic="crud", level=2),
    out('keys = ["lr", "epochs"]\nvals = [0.1, 5]\nprint(dict(zip(keys, vals)))',
        ["{'lr': 0.1, 'epochs': 5}", "[('lr', 0.1), ('epochs', 5)]", "{'lr': 'epochs', 0.1: 5}", "TypeError"], 0,
        "zip pairs items by position; dict() accepts pairs.",
        "zip gives ('lr', 0.1) and ('epochs', 5); dict() turns those pairs into a dict.",
        topic="crud", level=2,
        diagram="""
 keys:  "lr"    "epochs"
          |        |
 vals:   0.1       5
 dict:  {"lr": 0.1, "epochs": 5}
"""),
    out('cfg = {"lr": 0.1, "bs": 32}\ncfg.update({"lr": 0.01, "drop": 0.5})\nprint(cfg)',
        ["{'lr': 0.01, 'bs': 32, 'drop': 0.5}", "{'bs': 32, 'lr': 0.01, 'drop': 0.5}", "{'lr': 0.1, 'bs': 32, 'drop': 0.5}", "None"], 0,
        "update overwrites existing keys and adds new ones.",
        "'lr' is overwritten in its original position; 'drop' is new and goes at the end.",
        topic="crud", level=2),
    out('groups = {}\nfor word in ["apple", "avocado", "banana"]:\n    groups.setdefault(word[0], []).append(word)\nprint(groups)',
        ["{'a': ['apple', 'avocado'], 'b': ['banana']}", "{'a': ['avocado'], 'b': ['banana']}", "{'a': [], 'b': []}", "KeyError"], 0,
        "setdefault returns the list stored under the key.",
        "setdefault inserts [] only the first time it sees a letter, then returns the stored list so append adds to it.",
        topic="get-setdefault", level=2,
        analogy='A filing cabinet: you create a folder for a letter the first time you need it, then keep dropping papers into it.',
        diagram="""
 "apple":   'a' missing -> store [] -> ['apple']
 "avocado": 'a' exists  -> reuse   -> ['apple', 'avocado']
 "banana":  'b' missing -> store [] -> ['banana']
"""),
    out('d = {"a": 1}\nv = d.setdefault("a", 100)\nw = d.setdefault("b", 2)\nprint(v, w, d)',
        ["1 2 {'a': 1, 'b': 2}", "100 2 {'a': 100, 'b': 2}", "1 None {'a': 1, 'b': 2}", "None None {'a': 1}"], 0,
        "setdefault only writes when the key is missing.",
        "'a' exists, so its value 1 is returned and nothing changes. 'b' is missing, so 2 is stored and returned.",
        topic="get-setdefault", level=2),
    out('scores = {"amy": 90, "bob": 75}\nfor name, s in scores.items():\n    print(f"{name}={s}")',
        ["amy=90\nbob=75", "amy\nbob", "('amy', 90)\n('bob', 75)", "name=s\nname=s"], 0,
        ".items() yields pairs you can unpack.",
        "Each pair unpacks into name and s, then the f-string formats them.",
        topic="iteration", level=2),
    out('votes = {"red": 3, "blue": 7, "green": 5}\nprint(max(votes, key=votes.get))',
        ["blue", "7", "red", "green"], 0,
        "max iterates the keys but compares using key=.",
        "max loops over keys and ranks each by votes.get(key), so the key with the biggest value, 'blue', wins.",
        topic="iteration", level=2),
    out('d = {"x": 1, "y": 2}\nd["x"] = 10\nprint(list(d.items()))',
        ["[('x', 10), ('y', 2)]", "[('y', 2), ('x', 10)]", "[('x', 1), ('y', 2), ('x', 10)]", "[('x', 10)]"], 0,
        "Overwriting is not re-inserting.",
        "Updating an existing key keeps its original position; only the value changes.",
        topic="ordering", level=2),
    out('loc = {(12.9, 77.5): "Bengaluru"}\nprint(loc[(12.9, 77.5)])',
        ["Bengaluru", "KeyError", "TypeError", "(12.9, 77.5)"], 0,
        "Can a tuple be a key?",
        "Tuples of hashable values are hashable, so they make good composite keys (like a (lat, lon) pair).",
        topic="hashability", level=2,
        analogy='Like a composite primary key (lat, lon) in a SQL table.'),
    out('d = {}\nd[["a"]] = 1',
        ["TypeError", "KeyError", "ValueError", "Nothing; d becomes {['a']: 1}"], 0,
        "Lists are mutable.",
        "A list is unhashable, so using it as a key raises TypeError: unhashable type: 'list'.",
        topic="hashability", level=2),
    out('squares = {n: n * n for n in range(4) if n % 2 == 1}\nprint(squares)',
        ["{1: 1, 3: 9}", "{0: 0, 2: 4}", "{1: 1, 2: 4, 3: 9}", "[1, 9]"], 0,
        "The if keeps only some n.",
        "Only odd n (1 and 3) pass the filter, giving {1: 1, 3: 9}.",
        topic="comprehensions", level=2),
    out('defaults = {"lr": 0.1, "bs": 32}\nuser = {"lr": 0.01}\nprint(defaults | user)',
        ["{'lr': 0.01, 'bs': 32}", "{'lr': 0.1, 'bs': 32}", "{'bs': 32, 'lr': 0.01}", "TypeError"], 0,
        "On a clash, which side wins?",
        "d1 | d2 (Python 3.9+) builds a new dict and the right-hand side wins conflicts. Key order follows the left dict.",
        topic="merging", level=2,
        diagram="""
 defaults: {lr: 0.1,  bs: 32}
 user:     {lr: 0.01}
 result:   {lr: 0.01, bs: 32}   right side wins
""",
        analogy="Like JS {...defaults, ...user}: later spreads override earlier ones."),
    out('a = {"x": 1}\nb = {"x": 2, "y": 3}\nprint({**a, **b}, a)',
        ["{'x': 2, 'y': 3} {'x': 1}", "{'x': 1, 'y': 3} {'x': 1}", "{'x': 2, 'y': 3} {'x': 2, 'y': 3}", "SyntaxError"], 0,
        "** unpacks a dict into the new literal, in order.",
        "b's x overwrites a's; the result is a brand-new dict, so a is unchanged.",
        topic="merging", level=2),
    out('from collections import Counter\nwords = "the cat the dog the end".split()\nprint(Counter(words).most_common(1))',
        ["[('the', 3)]", "[('the', 3), ('cat', 1)]", "('the', 3)", "{'the': 3}"], 0,
        "most_common(n) returns a list of (item, count) pairs.",
        "'the' appears 3 times; most_common(1) gives a one-item list [('the', 3)].",
        topic="collections", level=2,
        analogy='A tally sheet at a vote count, with a button that reads out the winner.'),
    out('from collections import defaultdict\nby_label = defaultdict(list)\nfor x, y in [(1, "cat"), (2, "dog"), (3, "cat")]:\n    by_label[y].append(x)\nprint(dict(by_label))',
        ["{'cat': [1, 3], 'dog': [2]}", "KeyError", "{'cat': [3], 'dog': [2]}", "{'cat': 2, 'dog': 1}"], 0,
        "A missing key gets a fresh empty list automatically.",
        "defaultdict(list) calls list() to create [] the first time a label is seen, so append always works.",
        topic="collections", level=2),
    out('a = {1, 2, 3}\nb = {2, 3, 4}\nprint(sorted(a & b), sorted(a - b), sorted(a ^ b))',
        ["[2, 3] [1] [1, 4]", "[2, 3] [1, 4] [1]", "[1, 2, 3, 4] [1] [4]", "[2, 3] [4] [1, 4]"], 0,
        "& is 'in both', - is 'in a but not b', ^ is 'in exactly one'.",
        "Intersection {2, 3}, difference {1}, symmetric difference {1, 4}.",
        topic="sets", level=2,
        analogy='Two club member lists: & is people in both clubs, - is people only in the first, ^ is people in exactly one.',
        diagram="""
   a          b
 ( 1  ( 2 3 )  4 )
   ^    ^^^    ^
  a-b   a&b   b-a      a^b = {1, 4}
"""),
    out('s = {1, 2}\ns.discard(5)\nprint("ok")\ns.remove(5)',
        ["ok\nKeyError", "ok\nValueError", "KeyError", "ok"], 0,
        "One of these is the forgiving version.",
        "discard ignores a missing item; remove raises KeyError (not ValueError like list.remove).",
        topic="sets", level=2),
    mcq("What is the average time complexity of `d[key]` for a dict with n keys?",
        ["O(1)", "O(n)", "O(log n)", "O(n log n)"], 0,
        "It doesn't scan the keys.",
        "Dict lookup hashes the key and jumps to a slot, so on average it's constant time regardless of size.",
        topic="complexity", level=2),

    # ---------------------------------------------------------------- level 3
    out('d = {"a": 1, "b": 2, "c": 3}\nprint(d.popitem(), d)',
        ["('c', 3) {'a': 1, 'b': 2}", "('a', 1) {'b': 2, 'c': 3}", "3 {'a': 1, 'b': 2}", "KeyError"], 0,
        "Which end of the insertion order does popitem take from?",
        "dict.popitem() removes and returns the most recently inserted pair (LIFO).",
        topic="crud", level=3,
        diagram="""
 insert order:  a -> b -> c
                          ^ popitem() takes the newest
"""),
    out('d = dict.fromkeys(["a", "b"], [])\nd["a"].append(1)\nprint(d)',
        ["{'a': [1], 'b': [1]}", "{'a': [1], 'b': []}", "{'a': 1, 'b': []}", "TypeError"], 0,
        "How many lists did fromkeys create?",
        "fromkeys uses the SAME value object for every key, so both keys share one list. Use {k: [] for k in keys} instead.",
        topic="crud", level=3,
        analogy='Handing every employee a pointer to the same shared notebook: a note from one appears for all.',
        diagram="""
 "a" --+
       +--> [ ]  one list, two keys
 "b" --+
"""),
    out('def expensive():\n    print("computing")\n    return 0\n\nd = {"k": 5}\nprint(d.get("k", expensive()))',
        ["computing\n5", "5", "computing\n0", "0"], 0,
        "When is expensive() evaluated: before get runs, or only if get needs it?",
        "Python evaluates expensive() before calling get, even though the key exists. For costly defaults use `d[k] if k in d else expensive()`.",
        topic="get-setdefault", level=3,
        analogy='Ordering a backup meal before checking whether your first order has already arrived.'),
    out('d = {"a": 1}\nks = d.keys()\nd["b"] = 2\nprint(list(ks))',
        ["['a', 'b']", "['a']", "RuntimeError", "dict_keys(['a'])"], 0,
        "Is ks a snapshot or a window?",
        "keys(), values() and items() return live views; they reflect later changes to the dict. Wrap in list() for a snapshot.",
        topic="iteration", level=3,
        diagram="""
 d ----> { a: 1, b: 2 }
          ^
 ks -----+   a view: a window, not a copy
"""),
    out('prices = {"tea": 20, "juice": 50, "coffee": 30}\nby_price = sorted(prices.items(), key=lambda kv: kv[1], reverse=True)\nprint(by_price[0])',
        ["('juice', 50)", "('tea', 20)", "50", "('coffee', 30)"], 0,
        "Sort the pairs by their second element.",
        "items() gives (name, price) pairs; key=kv[1] sorts by price; reverse=True puts the highest first.",
        topic="iteration", level=3),
    out('d = {"a": 1, "b": 2}\ndel d["a"]\nd["a"] = 1\nprint(list(d), d == {"a": 1, "b": 2})',
        ["['b', 'a'] True", "['a', 'b'] True", "['b', 'a'] False", "['a', 'b'] False"], 0,
        "Deleting forgets the position. Does == care about order?",
        "Re-inserting a deleted key puts it at the end. Plain dict equality ignores order, so they're still equal.",
        topic="ordering", level=3),
    out('d = {1: "int", 1.0: "float", True: "bool"}\nprint(d)',
        ["{1: 'bool'}", "{1: 'int', 1.0: 'float', True: 'bool'}", "{True: 'bool'}", "{1.0: 'bool'}"], 0,
        "1 == 1.0 == True, and they hash the same.",
        "All three are the same key. The first key object (1) is kept and each later assignment overwrites the value, so 'bool' wins.",
        topic="hashability", level=3,
        diagram="""
 1    -> hash 1 -> slot X   (store key 1)
 1.0  -> hash 1 -> slot X   (1.0 == 1: overwrite value)
 True -> hash 1 -> slot X   (True == 1: overwrite value)
 result: {1: 'bool'}
"""),
    out('key = (1, [2])\nd = {key: "x"}',
        ["TypeError", "KeyError", "Nothing is printed; d is created", "ValueError"], 0,
        "Look at everything the tuple holds.",
        "hash() of a tuple hashes each item; the list inside is unhashable, so TypeError.",
        topic="hashability", level=3),
    out('fs = frozenset([1, 2])\nd = {fs: "pair"}\nprint(d[frozenset([2, 1])])',
        ["pair", "KeyError", "TypeError", "None"], 0,
        "frozenset is the immutable set, and sets ignore order.",
        "frozenset is hashable and {1, 2} == {2, 1}, so the lookup finds the same key.",
        topic="hashability", level=3),
    out('role_of = {"amy": "admin", "bob": "user", "cat": "user"}\nby_role = {role: name for name, role in role_of.items()}\nprint(by_role)',
        ["{'admin': 'amy', 'user': 'cat'}", "{'admin': 'amy', 'user': ['bob', 'cat']}", "{'admin': 'amy', 'user': 'bob'}", "ValueError"], 0,
        "Two items map to the same new key.",
        "When inverting, duplicate values become duplicate keys and the last one wins, so 'bob' is silently lost. Group into lists if values repeat.",
        topic="comprehensions", level=3,
        diagram="""
 amy -> admin       admin -> amy
 bob -> user   =>   user  -> bob  (then overwritten)
 cat -> user        user  -> cat
"""),
    out('print({len(w): w for w in ["hi", "yo", "hey"]})',
        ["{2: 'yo', 3: 'hey'}", "{2: 'hi', 3: 'hey'}", "{2: ['hi', 'yo'], 3: ['hey']}", "{'hi': 2, 'yo': 2, 'hey': 3}"], 0,
        "Same key twice in a comprehension...",
        "'hi' and 'yo' both have length 2; the later one overwrites, giving {2: 'yo', 3: 'hey'}.",
        topic="comprehensions", level=3),
    out('base = {"opt": {"lr": 0.1}}\nmerged = {**base}\nmerged["opt"]["lr"] = 0.5\nprint(base)',
        ["{'opt': {'lr': 0.5}}", "{'opt': {'lr': 0.1}}", "{'opt': {'lr': 0.1, 'lr': 0.5}}", "TypeError"], 0,
        "Is the inner dict copied?",
        "Merging is shallow: merged['opt'] is the same inner dict object as base['opt'], so the change shows in base. Use copy.deepcopy for nested configs.",
        topic="merging", level=3,
        diagram="""
 base   --> { "opt": * }
                     |
                     v
                  {"lr": ...}   <- one inner dict
                     ^
 merged --> { "opt": * }
"""),
    out('a = {"x": 1}\nalias = a\na |= {"y": 2}\nprint(alias)',
        ["{'x': 1, 'y': 2}", "{'x': 1}", "{'y': 2}", "TypeError"], 0,
        "Does |= build a new dict, or change the one that is there?",
        "a |= other updates a in place (like update), so every alias sees the new key. a = a | other would make a new dict.",
        topic="merging", level=3,
        analogy='Like Object.assign(a, other) in JS, which mutates a, versus {...a, ...other}, which builds a new object.'),
    out('from collections import defaultdict\nseen = defaultdict(int)\nif seen["x"] == 0:\n    pass\nprint(len(seen), "y" in seen, seen.get("z"), len(seen))',
        ["1 False None 1", "0 False None 0", "1 False 0 2", "0 False 0 0"], 0,
        "Only one kind of access triggers the factory.",
        "seen['x'] on a missing key creates and inserts 0. `in` and .get() never call the factory, so they don't insert.",
        topic="collections", level=3),
    out('from collections import Counter\nc = Counter("aab")\nprint(c["z"], "z" in c, len(c))',
        ["0 False 2", "KeyError", "0 True 3", "None False 2"], 0,
        "Counter answers missing keys politely.",
        "Counter returns 0 for a missing key but (unlike defaultdict) doesn't insert it. Only 'a' and 'b' are stored.",
        topic="collections", level=3),
    out('print(len({1, 1.0, True}), len({0, False, 0.0, ""}))',
        ["1 2", "3 4", "1 1", "1 4"], 0,
        "Which of these are equal to each other?",
        "1 == 1.0 == True, so the first set has one item. 0 == False == 0.0, but '' is a different value, so 2 items.",
        topic="sets", level=3),
    out('s = {[1, 2], [3]}',
        ["TypeError", "Nothing; s holds two lists", "ValueError", "SyntaxError"], 0,
        "Set items have the same rule as dict keys.",
        "Set items must be hashable; lists aren't, so TypeError. Use tuples instead.",
        topic="sets", level=3),
    mcq("You have 1 million known-bad URLs and must check 1 million incoming URLs. Which is the best choice for the known-bad collection?",
        ["A set, as each check is O(1) on average",
         "A list, as it keeps the URLs in order",
         "A tuple, as it's immutable and so faster",
         "A sorted list, scanned with a for loop"], 0,
        "How many steps does one `in` check take in each container?",
        "A set lookup is O(1) average, so a million checks is about a million steps. With a list it's around 10^12 comparisons.",
        topic="complexity", level=3,
        analogy='A blocklist at a firewall: you need an instant yes/no per request, not a read through the whole list.'),
    tf("A dict finds a key by computing hash(key) to pick a slot, then confirming with == because different keys can share a hash.", True,
       "What happens if two keys land on the same slot?",
       "The hash narrows down where to look; == confirms the match. That's why keys need consistent __hash__ and __eq__.",
       topic="internals", level=3),

    # ---------------------------------------------------------------- level 4
    out('d = {"a": 1, "b": 2}\nfor k in d:\n    if k == "a":\n        del d[k]',
        ["RuntimeError", "Nothing is printed; d is {'b': 2}", "KeyError", "ValueError"], 0,
        "What is the loop walking over while del runs?",
        "Changing the number of keys during iteration raises RuntimeError: dictionary changed size during iteration. Loop over list(d) instead.",
        topic="iteration", level=4,
        analogy="Like a Java ConcurrentModificationException: you can't restructure a collection while an iterator walks it."),
    out('a = {"x": 1, "y": 2, "z": 3}\nb = {"y": 0, "w": 9}\nprint(sorted(a.keys() & b.keys()), sorted(a.keys() - b))',
        ["['y'] ['x', 'z']", "['y'] ['w']", "TypeError", "['w', 'x', 'y', 'z'] ['x', 'z']"], 0,
        "keys() views behave like sets.",
        "Key views support set operators directly: common keys ['y'], keys only in a ['x', 'z']. No conversion to set needed.",
        topic="iteration", level=4),
    out('from collections import OrderedDict\na = OrderedDict(x=1, y=2)\nb = OrderedDict(y=2, x=1)\nprint(a == b, dict(a) == dict(b), a == dict(b))',
        ["False True True", "True True True", "False False False", "False True False"], 0,
        "For each comparison, ask whether both sides care about order.",
        "Two OrderedDicts are equal only if order matches; comparing with a plain dict (or two plain dicts) ignores order.",
        topic="ordering", level=4),
    out('class P:\n    def __init__(self, x):\n        self.x = x\n    def __eq__(self, other):\n        return self.x == other.x\n\nprint({P(1): "a"})',
        ["TypeError", "{<__main__.P object>: 'a'}", "KeyError", "AttributeError"], 0,
        "Defining __eq__ changes what Python assumes about __hash__.",
        "If a class defines __eq__ but not __hash__, Python sets __hash__ to None, making instances unhashable. Add __hash__ (or use a frozen dataclass).",
        topic="hashability", level=4),
    out('class Key:\n    def __init__(self, v):\n        self.v = v\n    def __hash__(self):\n        return hash(self.v)\n    def __eq__(self, o):\n        return self.v == o.v\n\nk = Key(1)\nd = {k: "found"}\nk.v = 2\nprint(d.get(k), d.get(Key(1)))',
        ["None None", "found found", "found None", "None found"], 0,
        "After the change, k hashes to a new slot. Key(1) hashes to the old slot, but is it == to what's stored?",
        "Looking up k now probes the slot for hash(2) and finds nothing. Key(1) probes the right slot, but the stored key now has v=2, so == fails. The entry is unreachable: never mutate a key.",
        topic="hashability", level=4,
        analogy='Changing your locker number after storing your bag: the attendant now looks in the wrong locker.',
        diagram="""
 stored in slot for hash(1):  k (now v=2)
 d.get(k)      -> looks in slot for hash(2) -> empty
 d.get(Key(1)) -> slot for hash(1) -> k == Key(1)? no
"""),
    out('x = float("nan")\nd = {x: 1}\nprint(d[x], float("nan") in d)',
        ["1 False", "1 True", "KeyError", "False False"], 0,
        "How would a dict find a key that isn't equal even to itself?",
        "The lookup with the same object x succeeds because dicts check `is` first. A different NaN object is not equal (nan != nan), so it isn't found.",
        topic="hashability", level=4),
    out('from collections import Counter\na = Counter(cat=3, dog=1)\nb = Counter(cat=1, dog=4)\nprint(a - b, a + b)',
        ["Counter({'cat': 2}) Counter({'dog': 5, 'cat': 4})", "Counter({'cat': 2, 'dog': -3}) Counter({'dog': 5, 'cat': 4})", "Counter({'cat': 2, 'dog': 0}) Counter({'dog': 5, 'cat': 4})", "TypeError"], 0,
        "What should a count of -3 mean in a tally? See what subtraction does with it.",
        "a - b gives cat 2 and dog -3, and the -3 is dropped. a + b gives cat 4, dog 5 (printed most common first). Use a.subtract(b) to keep negatives.",
        topic="collections", level=4,
        diagram="""
        cat  dog
 a       3    1
 b       1    4
 a - b   2   -3 -> dropped
 a + b   4    5
"""),
    out('class Defaulting(dict):\n    def __missing__(self, key):\n        return key.upper()\n\nd = Defaulting(a="x")\nprint(d["a"], d["b"], d.get("c"), len(d))',
        ["x B None 1", "x B C 1", "x B None 2", "KeyError"], 0,
        "Which of these lookups go through __getitem__?",
        "dict.__getitem__ calls __missing__ for absent keys (this is how defaultdict works). .get() doesn't use it, and this __missing__ doesn't store anything.",
        topic="collections", level=4),
    mcq("Why can printing a set of strings show a different order each time you start Python, while a set of small ints looks stable?",
        ["String hashes are salted per process, int hashes aren't",
         "Strings are stored in insertion order, ints in sorted order",
         "Strings are hashed again at each print, ints only once",
         "Strings are ordered by memory address, ints by their size"], 0,
        "What does hash('a') depend on?",
        "Since 3.3, str/bytes hashes are salted per process to resist hash-flooding attacks (setting PYTHONHASHSEED fixes the salt). Small ints hash to themselves, hash(5) == 5, so int sets keep a predictable layout.",
        topic="sets", level=4,
        analogy="Like seats being reshuffled at every concert: the audience is the same, the seating plan isn't."),
    out('print(hash(-1), hash(-2), hash(-1) == hash(-2))',
        ["-2 -2 True", "-1 -2 False", "1 2 False", "-2 -1 False"], 0,
        "In CPython's C code, -1 is reserved as an error signal from hash functions.",
        "CPython can't return -1 from a hash function (it means 'error'), so hash(-1) is remapped to -2. Collisions are normal; == sorts them out.",
        topic="internals", level=4),
    mcq("Which statement best describes the CPython (3.6+) dict layout?",
        ["A sparse index table into a dense array of entries",
         "A balanced search tree, ordered by the keys",
         "An array of linked lists, as in Java's HashMap",
         "A sorted array of keys, read by binary search"], 0,
        "Order preservation fell out of this design.",
        "The compact dict keeps its (hash, key, value) entries densely in insertion order and uses a separate sparse table of small ints, with open addressing, to point at them. That saves memory and makes iteration order = insertion order.",
        topic="internals", level=4,
        diagram="""
 indices: [ -, 1, -, 0, -, 2, -, - ]   (sparse, by hash)
                |     |     |
 entries: 0: (h, "lr",  0.1)          (dense, in insert
          1: (h, "bs",  32)            order)
          2: (h, "ep",  10)
"""),
    mcq("A dict lookup is O(1) on average. When does it degrade toward O(n)?",
        ["When many keys have colliding hashes",
         "When it holds more than 2^16 keys",
         "When its keys are very long strings",
         "When it was built by a comprehension"], 0,
        "What makes probing long?",
        "With pathological keys that share hashes, every lookup walks a long probe sequence. That's the hash-flooding attack string-hash randomisation defends against.",
        topic="complexity", level=4,
        diagram="""
 good hashes:  [k1][  ][k2][  ][k3]   1 probe each
 collisions:   [k1][k2][k3][k4][k5]   probe, probe, probe...
"""),
    tf("CPython resizes a dict's hash table when it becomes about two-thirds full, to keep probe sequences short.", True,
       "Open addressing gets slow as the table fills up.",
       "The usable fraction is about 2/3; past that the table grows. Like list over-allocation, this makes inserts amortised O(1).",
       topic="complexity", level=4),
    out('import sys\nd = {"a": 1}\ns = {"a"}\nl = ["a"]\nprint(sys.getsizeof(d) > sys.getsizeof(l), sys.getsizeof(s) > sys.getsizeof(l))',
        ["True True", "False False", "True False", "False True"], 0,
        "Hash tables keep empty slots on purpose.",
        "Dicts and sets reserve spare slots and store hashes, so even a one-item dict or set is bigger than a one-item list. O(1) lookup is paid for in memory.",
        topic="complexity", level=4),
    fill("When two keys hash to the same slot, CPython dicts find another slot in the same table instead of chaining a linked list. This strategy is called open ____ (one word).", "addressing",
         "The opposite of 'separate chaining'.",
         "Open addressing probes other slots in the same array (CPython uses a perturbed pseudo-random probe sequence).",
         topic="internals", level=4),
    tf("Inverting a dict with `{v: k for k, v in d.items()}` is lossless as long as every value in d is hashable.", False,
       "Hashable isn't the only requirement for a clean inversion.",
       "Values must also be unique; duplicate values collapse into one key and earlier keys are silently dropped.",
       topic="comprehensions", level=4),
    out('def deep_merge(a, b):\n    out = dict(a)\n    for k, v in b.items():\n        if isinstance(v, dict) and isinstance(out.get(k), dict):\n            out[k] = deep_merge(out[k], v)\n        else:\n            out[k] = v\n    return out\n\nbase = {"opt": {"lr": 0.1, "mom": 0.9}, "bs": 32}\nprint(deep_merge(base, {"opt": {"lr": 0.01}}) == (base | {"opt": {"lr": 0.01}}))',
        ["False", "True", "TypeError", "RecursionError"], 0,
        "What does | do to the nested 'opt' dict?",
        "| replaces the whole 'opt' value, losing 'mom'. deep_merge merges recursively and keeps mom=0.9, so the results differ. That's why config libraries ship a deep merge.",
        topic="merging", level=4,
        diagram="""
 base | override:  opt -> {lr: 0.01}            (mom lost)
 deep_merge:       opt -> {lr: 0.01, mom: 0.9}  (merged)
"""),

    # ================================================================ second set
    # ---------------------------------------------------------------- level 1
    out('labels = {0: "cat", 1: "dog"}\npred = 1\nprint(labels[pred])',
        ["dog", "cat", "1", "KeyError"], 0,
        "The model outputs a number; the dict turns it into a name.",
        "Keys can be ints too. A classifier predicts class id 1, and the label map turns it into 'dog'. Every image or text classifier has a map like this.",
        topic="ml-patterns", level=1,
        diagram="""
 model output -> 1 -> labels[1] -> "dog"
 labels:  0 -> "cat"
          1 -> "dog"
"""),
    mcq('An API returns the JSON text `{"user": {"name": "Asha"}}`. After `data = json.loads(text)`, how do you read the name?',
        ['data["user"]["name"]', "data.user.name", 'data["user.name"]', 'data["name"]'], 0,
        "JSON objects become dicts, and a dict inside a dict is reached in two steps.",
        "json.loads turns JSON objects into Python dicts, nested the same way. Python dicts don't support dot access like JS objects do.",
        topic="json-nested", level=1,
        analogy="Like reading data.user.name on a parsed JS object, but with square brackets and quoted keys."),
    tf("Dict keys ignore case, so `d['Name']` and `d['name']` reach the same entry.", False,
       "What does a dict compare when it looks a key up?",
       "String keys must match exactly, case included. A config key typed as 'LR' instead of 'lr' is simply a different (missing) key.",
       topic="crud", level=1),
    fill("Complete the loop so you get each key and value together: `for k, v in d.____():`", "items",
         "The method name is a plural noun.",
         "d.items() yields (key, value) pairs that unpack into k and v. Looping over d alone gives only keys.",
         topic="iteration", level=1),
    out('vocab = {"<pad>": 0, "hello": 1, "world": 2}\nprint([vocab[w] for w in ["hello", "world"]])',
        ["[1, 2]", "['hello', 'world']", "[0, 1]", "KeyError"], 0,
        "Look up each word's id.",
        "A vocabulary maps tokens to integer ids, so 'hello world' becomes [1, 2]. That list of ids is what a language model actually receives.",
        topic="ml-patterns", level=1),

    # ---------------------------------------------------------------- level 2
    out('import json\ndata = json.loads(\'{"model": "gpt", "params": {"temp": 0.7}}\')\nprint(data["params"]["temp"], type(data).__name__)',
        ["0.7 dict", "0.7 str", "'0.7' dict", "KeyError"], 0,
        "loads = load from a String.",
        "json.loads parses JSON text into Python objects: objects become dicts and numbers become floats/ints. Request bodies and LLM API replies arrive like this.",
        topic="json-nested", level=2,
        diagram="""
 data -+- "model"  -> "gpt"
       +- "params" --- "temp" -> 0.7
"""),
    out('import json\nprint(json.dumps({"ok": True, "x": None}))',
        ['{"ok": true, "x": null}', "{'ok': True, 'x': None}", '{"ok": True, "x": None}', "TypeError"], 0,
        "dumps writes JSON, which has its own spelling for booleans and null.",
        "True becomes true, None becomes null, and keys get double quotes. That's valid JSON for a JS frontend; printing the dict itself would not be.",
        topic="json-nested", level=2),
    out('resp = {"choices": []}\nprint(resp.get("usage", {}).get("tokens", 0))',
        ["0", "None", "KeyError", "AttributeError"], 0,
        "Follow the chain: what does the first get hand to the second?",
        "'usage' is missing, so the first get returns {}; {}.get('tokens', 0) returns 0. Chaining .get with {} defaults reads optional nested fields without crashing.",
        topic="json-nested", level=2),
    out('resp = {"choices": [{"message": {"content": "hi"}}]}\nprint(resp["choices"][0]["message"]["content"])',
        ["hi", "{'content': 'hi'}", "KeyError", "TypeError"], 0,
        "Dict, then list, then dict, then dict.",
        "'choices' is a list, so [0] picks its first item, a dict. This is the exact shape of a chat-completion API response.",
        topic="json-nested", level=2),
    tf("After `d2 = d.copy()`, running `d2['a'] = 99` also changes `d['a']`.", False,
       "How many dicts exist after the copy?",
       "copy() makes a new outer dict, so assigning a key in the copy only touches the copy. (Only shared mutable VALUES, like nested lists, would still be visible from both: copy() is shallow.)",
       topic="crud", level=2),
    out('label2id = {"cat": 0, "dog": 1}\nid2label = {v: k for k, v in label2id.items()}\nprint(id2label[1])',
        ["dog", "cat", "1", "KeyError"], 0,
        "The comprehension swaps each pair.",
        "Swapping keys and values gives the reverse map. Hugging Face model configs store both label2id and id2label for exactly this reason.",
        topic="ml-patterns", level=2),
    out('def train(lr, epochs):\n    return f"lr={lr} epochs={epochs}"\n\ncfg = {"lr": 0.01, "epochs": 3}\nprint(train(**cfg))',
        ["lr=0.01 epochs=3", "lr={'lr': 0.01, 'epochs': 3} epochs=None", "TypeError", "lr=lr epochs=epochs"], 0,
        "** spreads a dict into keyword arguments.",
        "train(**cfg) is the same as train(lr=0.01, epochs=3). Configs loaded from YAML/JSON are passed into functions and model constructors this way.",
        topic="ml-patterns", level=2,
        analogy="Like spreading props in React: <Train {...cfg} /> passes each key as a named prop."),
    tf("Sets keep items in insertion order, just like dicts do.", False,
       "Only one of the two got an ordering guarantee in 3.7.",
       "Dicts guarantee insertion order; sets don't guarantee any order. If you need unique items in order, use dict.fromkeys(items).",
       topic="sets", level=2),
    out('from collections import Counter\nc = Counter(["a", "b", "a"])\nc["a"] += 1\nprint(c["a"], c["z"])',
        ["3 0", "2 0", "3 KeyError", "3 None"], 0,
        "What does a Counter answer for something it never counted?",
        "'a' was counted twice, +1 makes 3. 'z' was never seen, and a Counter answers 0 instead of raising KeyError.",
        topic="collections", level=2),
    out('d = {"a": 3, "b": 1}\nprint(sorted(d), sorted(d.values()))',
        ["['a', 'b'] [1, 3]", "[('a', 3), ('b', 1)] [1, 3]", "['b', 'a'] [1, 3]", "TypeError"], 0,
        "sorted() of a dict sees only its keys.",
        "Iterating a dict gives keys, so sorted(d) sorts the keys. sorted(d.values()) sorts the values. Both return lists, not dicts.",
        topic="iteration", level=2),
    out('d = {"b": 2, "a": 1}\nprint(dict(sorted(d.items())))',
        ["{'a': 1, 'b': 2}", "[('a', 1), ('b', 2)]", "{'b': 2, 'a': 1}", "TypeError"], 0,
        "Sort the pairs, then build a dict from them.",
        "sorted(d.items()) sorts the (key, value) pairs by key; dict() rebuilds them, and the new dict keeps that order because dicts remember insertion order.",
        topic="ordering", level=2),
    mcq("You have sets `train_ids` and `test_ids` of example ids. What does `train_ids & test_ids` being non-empty tell you?",
        ["The same example is in both splits: data leakage",
         "Every test example is new to the model: a clean split",
         "The test split is larger than the training split",
         "The two splits were merged into one set of all ids"], 0,
        "& keeps only items found in both sets.",
        "The intersection lists ids that appear in both train and test. Any overlap means the model is tested on data it trained on, so the test scores look too good. A one-line leakage check.",
        topic="sets", level=2),

    # ---------------------------------------------------------------- level 3
    out('import json\nd = {1: "a"}\nback = json.loads(json.dumps(d))\nprint(back, back == d)',
        ["{'1': 'a'} False", "{1: 'a'} True", "{'1': 'a'} True", "TypeError"], 0,
        "What type can an object key have once it is JSON text?",
        "dumps turns the int key 1 into the string '1', and loads keeps it a string, so the round trip changes the dict. A saved id2label read back has '1', not 1, as keys.",
        topic="json-nested", level=3,
        diagram="""
 {1: "a"} -dumps-> '{"1": "a"}' -loads-> {'1': 'a'}
  int key          JSON text           str key
"""),
    out('import json\nprint(json.loads(json.dumps({"shape": (2, 3)})))',
        ["{'shape': [2, 3]}", "{'shape': (2, 3)}", "TypeError", "{'shape': '(2, 3)'}"], 0,
        "Which JSON type can a tuple be written as?",
        "Tuples are written as JSON arrays and come back as lists. Code that later uses the value as a dict key or compares it to a tuple will break.",
        topic="json-nested", level=3),
    out('import json\njson.dumps({"tags": {"a", "b"}})',
        ["TypeError", "ValueError", "Nothing is printed; it works", "KeyError"], 0,
        "Which Python types have a JSON equivalent?",
        "json only knows dict, list, tuple, str, int, float, bool and None. A set raises TypeError: convert it first, e.g. sorted(tags).",
        topic="json-nested", level=3),
    out('import json\njson.loads("{\'a\': 1}")',
        ["JSONDecodeError", "Nothing is printed; it returns {'a': 1}", "SyntaxError", "KeyError"], 0,
        "JSON is stricter than Python's dict syntax.",
        "JSON requires double quotes. Models often reply with Python-style single-quoted dicts, which json.loads rejects with JSONDecodeError (a subclass of ValueError).",
        topic="json-nested", level=3),
    mcq("An LLM is asked to reply in JSON. What is the safest way to turn its reply into a dict?",
        ["Parse with json.loads, catch errors, check the fields",
         "Parse with eval, which also accepts single quotes",
         "Split the text on ':' and build the dict from the parts",
         "Call json.loads alone, as models return valid JSON"], 0,
        "Model output is untrusted input.",
        "Treat the reply like a request body: parse strictly, catch json.JSONDecodeError (retry or repair), and validate the keys and types you need. eval would run any code the text contains.",
        topic="json-nested", level=3,
        analogy="Same as validating a POST body in an API handler before touching the database."),
    out('import json\nprint(json.loads(\'{"a": 1, "a": 2}\'))',
        ["{'a': 2}", "{'a': 1}", "{'a': [1, 2]}", "JSONDecodeError"], 0,
        "Keys are unique, so one of the two must win.",
        "Duplicate keys are accepted and the last one silently wins, the same as in a dict literal. A hand-edited config with a repeated key loses the first value without any error.",
        topic="json-nested", level=3),
    out('sd = {"enc.w": 1, "enc.b": 2, "head.w": 3}\nenc = {k.removeprefix("enc."): v for k, v in sd.items() if k.startswith("enc.")}\nprint(enc)',
        ["{'w': 1, 'b': 2}", "{'enc.w': 1, 'enc.b': 2}", "{'w': 1, 'b': 2, 'head.w': 3}", "AttributeError"], 0,
        "Filter by prefix, then rename the key.",
        "This is how you pull one sub-module's weights out of a PyTorch state_dict, whose keys are dotted names like 'encoder.layer.0.weight'.",
        topic="ml-patterns", level=3),
    out('def f(lr, **kw):\n    return lr\n\ncfg = {"lr": 0.1}\nprint(f(0.5, **cfg))',
        ["TypeError", "0.5", "0.1", "{'lr': 0.1}"], 0,
        "lr arrives once by position and once from the dict.",
        "f() got multiple values for argument 'lr': the same parameter can't be filled twice. Remove the key from the dict or stop passing it by position.",
        topic="ml-patterns", level=3),
    out('logs = [{"loss": 0.5}, {"loss": 0.3, "acc": 0.9}]\nprint(sorted(set().union(*logs)))',
        ["['acc', 'loss']", "['loss', 'acc']", "[0.3, 0.5, 0.9]", "TypeError"], 0,
        "Iterating a dict yields its keys, and union accepts any iterables.",
        "set().union(*logs) collects every key seen across the logs: the full list of metric columns, even when some steps didn't log some metrics.",
        topic="ml-patterns", level=3),
    mcq("A tokenizer stores its vocabulary as a list and looks up ids with `vocab.index(token)` for every token in a 1-million-token corpus. What's the fix?",
        ["Build a dict from token to id once, and look up in it",
         "Sort the list first, so that index() finds words sooner",
         "Store the vocabulary as a tuple instead of a list",
         "Pass index() a start argument to skip some tokens"], 0,
        "list.index scans from the front.",
        "Each index() is O(V) for a vocabulary of V words, so the corpus costs O(N x V). A dict turns that into O(N). That's why real tokenizers keep token -> id dicts.",
        topic="ml-patterns", level=3),
    out('d = {}\nd.update([("x", 1)], y=2)\nprint(d)',
        ["{'x': 1, 'y': 2}", "TypeError", "{('x', 1): None, 'y': 2}", "{'x': 1}"], 0,
        "What kinds of argument can update take, and can it take two at once?",
        "update takes a dict or any iterable of (key, value) pairs, plus keyword arguments, and applies them all in place.",
        topic="crud", level=3),
    out('d = {"k": None}\nprint(d.get("k", "default"))',
        ["None", "default", "KeyError", "k"], 0,
        "What does the default cover: a missing key, or an empty-looking value?",
        "'k' exists; its value just happens to be None, so get returns None. JSON nulls arrive like this; handle them with `d.get('k') or 'default'` or an explicit None check.",
        topic="get-setdefault", level=3),
    out('d = {"n": 0}\nprint(d.get("n") or 10)',
        ["10", "0", "None", "True"], 0,
        "What does `or` do with a falsy value?",
        "get returns 0, which is falsy, so `or` falls back to 10. If 0 is a valid setting (like dropout=0), use d.get('n', 10) instead.",
        topic="get-setdefault", level=3),
    tf("Assigning a new value to an existing key inside `for k in d:` raises RuntimeError, because the dict changed during the loop.", False,
       "What does the iterator actually watch?",
       "Reassigning d[k] keeps the key set the same, so iteration is fine. Inserting or deleting keys during the loop raises 'dictionary changed size during iteration'.",
       topic="iteration", level=3),
    out('d = {"a": 1, "b": 2, "c": 3}\nfor k in list(d):\n    if d[k] < 2:\n        del d[k]\nprint(d)',
        ["{'b': 2, 'c': 3}", "RuntimeError", "{'a': 1}", "{'c': 3}"], 0,
        "Which object does the for loop iterate: d, or something built from it?",
        "Looping over a list copy of the keys lets you delete from the dict safely. Alternatively build a new dict: {k: v for k, v in d.items() if v >= 2}.",
        topic="iteration", level=3),
    fill("Get the first key of a dict without building a whole list: `next(____(d))`", "iter",
         "Make an iterator, then take one step.",
         "iter(d) is an iterator over the keys in insertion order, and next() takes the first. list(d)[0] works too but copies every key.",
         topic="ordering", level=3),
    out('d = {"a": 1, "b": 2, "c": 3}\nprint(list(reversed(d)), d.popitem())',
        ["['c', 'b', 'a'] ('c', 3)", "TypeError", "['c', 'b', 'a'] ('a', 1)", "['a', 'b', 'c'] ('c', 3)"], 0,
        "Dicts are ordered, so 'reverse order' means something.",
        "Since 3.8 reversed() works on dicts and their views. popitem() also takes from the end (last inserted).",
        topic="ordering", level=3),
    out('d = {0.3: "x"}\nprint(d.get(0.1 + 0.2))',
        ["None", "x", "KeyError", "0.3"], 0,
        "Is 0.1 + 0.2 exactly 0.3?",
        "0.1 + 0.2 is 0.30000000000000004, a different float, so the key isn't found. Don't use computed floats as keys; round them or use ints (e.g. 'lr_1e-3' strings).",
        topic="hashability", level=3),
    out('words = ["a", "bb", "a"]\nprint({w: words.count(w) for w in words})',
        ["{'a': 2, 'bb': 1}", "{'a': 1, 'bb': 1, 'a': 1}", "{'a': 2, 'bb': 1, 'a': 2}", "[2, 1, 2]"], 0,
        "Repeated keys collapse.",
        "The result is right, but each count() scans the whole list, so this is O(n^2). Counter(words) gives the same counts in one pass.",
        topic="comprehensions", level=3),
    out('print({k: v for k, v in zip("abc", range(3)) if v})',
        ["{'b': 1, 'c': 2}", "{'a': 0, 'b': 1, 'c': 2}", "{'a': 0}", "{}"], 0,
        "`if v` tests truthiness. What is 0?",
        "The pair ('a', 0) is dropped because 0 is falsy. Filtering with `if v` silently removes zero counts or zero scores; write `if v is not None` when 0 is valid.",
        topic="comprehensions", level=3),
    out('from collections import ChainMap\ndefaults = {"lr": 0.1, "bs": 32}\ncli = {"lr": 0.01}\ncfg = ChainMap(cli, defaults)\nprint(cfg["lr"], cfg["bs"])',
        ["0.01 32", "0.1 32", "KeyError", "0.01 KeyError"], 0,
        "ChainMap looks through the dicts left to right and stops at the first hit.",
        "cli is searched first, so its lr wins; bs is only in defaults. Unlike |, no merged copy is made, so later changes to defaults show through.",
        topic="merging", level=3,
        analogy="Like config layers: command-line flags override env vars, which override the defaults file.",
        diagram="""
 lookup "lr":  cli {lr: 0.01}  -> found, stop
 lookup "bs":  cli {}  -> miss -> defaults {bs: 32} -> found
"""),
    out('from collections import Counter\nc = Counter(a=1)\nc.update({"a": 5})\nd = {"a": 1}\nd.update({"a": 5})\nprint(c["a"], d["a"])',
        ["6 5", "5 5", "6 6", "1 5"], 0,
        "Counter.update has a different meaning from dict.update.",
        "Counter.update ADDS counts (1 + 5 = 6); dict.update REPLACES values. Mixing them up double-counts or loses counts in word-frequency code.",
        topic="collections", level=3,
        analogy="Counter.update is adding tally marks; dict.update is erasing the board and writing a new number."),
    out('from collections import defaultdict\nd = defaultdict(lambda: "<unk>")\nprint(d["xyz"], dict(d))',
        ["<unk> {'xyz': '<unk>'}", "<unk> {}", "KeyError", "None {}"], 0,
        "Does reading a missing key only return a value, or store it too?",
        "The lambda supplies '<unk>' for the missing key AND stores it. A vocabulary lookup built like this grows with every unknown word it sees.",
        topic="collections", level=3),
    out('from collections import defaultdict\nd = defaultdict([])',
        ["TypeError", "Nothing is printed; it works", "ValueError", "KeyError"], 0,
        "What would defaultdict do with this argument when a key is missing?",
        "The argument must be a callable such as list, int or a lambda, not an instance like []. defaultdict(list) calls list() each time a key is missing.",
        topic="collections", level=3),
    out('print({1, 2} <= {1, 2, 3}, {1, 2} < {1, 2}, {1, 2}.isdisjoint({3}))',
        ["True False True", "True True True", "False False True", "True False False"], 0,
        "<= is subset, < is proper (strict) subset.",
        "{1, 2} is inside {1, 2, 3}; a set is not a strict subset of itself; {1, 2} and {3} share nothing. Handy for 'are all required columns present?' checks.",
        topic="sets", level=3),
    out('s = {1, 2}\nfor x in s:\n    s.add(x + 10)',
        ["RuntimeError", "Nothing is printed; s grows to 4 items", "Nothing is printed; the loop never ends", "TypeError"], 0,
        "Sets have the same rule as dicts.",
        "Adding to a set while looping over it raises 'Set changed size during iteration'. Loop over a copy (for x in list(s)) or collect the new items separately.",
        topic="sets", level=3),
    mcq("Why can `if 0.9 in scores.values():` be slow for a dict with a million entries?",
        ["Values aren't hashed, so they are scanned one by one",
         "values() copies the whole dict before the search",
         "Floats are compared digit by digit, which is slow",
         "Values are sorted first, so that `in` can search them"], 0,
        "How does a dict find a key, and does that help with a value?",
        "Keys are in the hash table; values are just stored. `in d.values()` is a linear scan. If you search by value often, keep a reverse dict.",
        topic="complexity", level=3),
    mcq("`Tag('Cat') == Tag('cat')` is True, yet this prints False. Why does the lookup miss the stored key?",
        ["The two hashes differ, so the lookup never gets to ==",
         "The lookup compares keys with `is`, so == is never used",
         "The dict stored a copy of the key, which has no __eq__",
         "The dict matches keys of built-in types only, not a Tag"], 0,
        "What does a dict ask a key for before it compares the key with anything?",
        "A lookup starts from hash(key), and == is only tried on entries with that same hash. hash('Cat') and hash('cat') differ, so the equal key is never compared. "
        "Objects that compare equal must have equal hashes: here __hash__ should return hash(self.name.lower()). It's the same rule that makes 1, 1.0 and True share one hash, and the reason Python sets __hash__ to None in a class that defines only __eq__.",
        code='class Tag:\n    def __init__(self, name):\n        self.name = name\n    def __eq__(self, other):\n        return self.name.lower() == other.name.lower()\n    def __hash__(self):\n        return hash(self.name)\n\nd = {Tag("Cat"): 1}\nprint(Tag("cat") in d)',
        topic="internals", level=3),

    # ---------------------------------------------------------------- level 4
    out('from collections import defaultdict\ntree = lambda: defaultdict(tree)\nt = tree()\nt["a"]["b"]["c"] = 1\nprint(t["a"]["b"]["c"], len(t), "x" in t)',
        ["1 1 False", "KeyError", "1 3 False", "1 1 True"], 0,
        "Each missing key creates another tree.",
        "The factory returns a new defaultdict of the same kind, so any depth of nesting is created on demand ('autovivification'). `in` doesn't trigger the factory.",
        topic="json-nested", level=4),
    out('d = {"a": 1}\nd |= [("b", 2)]\nprint(d)\nprint({"a": 1} | [("b", 2)])',
        ["{'a': 1, 'b': 2}\nTypeError", "TypeError", "{'a': 1, 'b': 2}\n{'a': 1, 'b': 2}", "{'a': 1}\nTypeError"], 0,
        "Are |= and | equally strict about what sits on the right?",
        "d |= accepts anything update accepts, including a list of pairs. d | other requires other to be a dict. The same split as list += (any iterable) vs + (lists only).",
        topic="merging", level=4),
    out('import json\nprint(json.dumps({"loss": float("nan")}))',
        ['{"loss": NaN}', '{"loss": null}', "ValueError", '{"loss": "nan"}'], 0,
        "Python's json module is lenient by default.",
        "It writes NaN, which is NOT valid JSON: a JavaScript dashboard's JSON.parse will reject the whole payload. Pass allow_nan=False to fail early, or replace NaN with None.",
        topic="json-nested", level=4),
    out('import json\ns = json.dumps({1: "a", "1": "b"})\nprint(s, json.loads(s))',
        ['{"1": "a", "1": "b"} {\'1\': \'b\'}', '{"1": "b"} {\'1\': \'b\'}', "TypeError", '{"1": "a", "1": "b"} {1: \'a\', \'1\': \'b\'}'], 0,
        "What happens to an int key when it is written as JSON?",
        "dumps converts the int key to '1' and writes duplicate keys without complaint; loads keeps the last. Mixed int/str keys silently lose data on a JSON round trip.",
        topic="json-nested", level=4),
    mcq("In a hot loop over millions of rows, what does `groups.setdefault(key, []).append(row)` waste compared with `defaultdict(list)`?",
        ["It builds a new empty list on every call",
         "It rehashes all of the keys on every call",
         "It copies the existing list before appending",
         "It scans the whole dict to find the key"], 0,
        "When is the second argument evaluated?",
        "The [] default is created (and then thrown away) on every call. defaultdict only calls list() for a genuinely missing key, so it's faster and clearer for grouping.",
        topic="get-setdefault", level=4),
    out('d = {"x": 1}\nprint(d.values() == d.values(), d.keys() == {"x"}, sorted(d.items() & {("x", 1)}))',
        ["False True [('x', 1)]", "True True [('x', 1)]", "False False []", "True False [('x', 1)]"], 0,
        "Which of the three views can behave like a set?",
        "Values may be unhashable and repeated, so values views have no set behaviour and == falls back to identity: two separate views are never equal. Compare list(d.values()) instead.",
        topic="iteration", level=4),
    out('d = {"a": 1}\nfor k in d:\n    del d[k]\n    d["b"] = 2',
        ["RuntimeError", "Nothing is printed; d is {'b': 2}", "KeyError", "The loop never ends"], 0,
        "The size stayed at 1. Does Python still notice?",
        "Python 3.8+ also tracks key changes, raising 'dictionary keys changed during iteration'. Deleting one key and adding another doesn't fool it.",
        topic="iteration", level=4),
    out('from collections import OrderedDict\ncache = OrderedDict()\nfor k in ["a", "b", "c"]:\n    cache[k] = 1\ncache.move_to_end("a")\ncache.popitem(last=False)\nprint(list(cache))',
        ["['c', 'a']", "['b', 'c']", "['a', 'b']", "['b', 'c', 'a']"], 0,
        "move_to_end marks 'a' as recently used; popitem(last=False) evicts from the front.",
        "After the move the order is b, c, a; evicting the oldest removes b. That's an LRU cache in a few lines, a classic interview question.",
        topic="ordering", level=4,
        analogy="Like a browser cache: whatever you used last moves to the 'fresh' end, and the stalest entry is evicted first.",
        diagram="""
 insert:       [a, b, c]
 move_to_end:  [b, c, a]     (a = most recent)
 evict front:  [c, a]        (b was least recent)
"""),
    out('from dataclasses import dataclass\n\n@dataclass(frozen=True)\nclass K:\n    x: int\n\n@dataclass\nclass M:\n    x: int\n\nprint({K(1): "a"}[K(1)])\nhash(M(1))',
        ["a\nTypeError", "TypeError", "a\na", "KeyError"], 0,
        "A dataclass with eq=True (the default) must decide what to do about __hash__.",
        "frozen=True makes instances immutable and generates __hash__ from the fields, so they work as keys. A plain dataclass defines __eq__, so __hash__ is set to None: unhashable.",
        topic="hashability", level=4),
    tf("A frozen dataclass is hashable even if one of its fields holds a list.", False,
       "The generated __hash__ hashes a tuple of the field values.",
       "hash() of the instance hashes (field1, field2, ...), and a list inside raises TypeError at that moment. frozen only blocks reassigning fields; it doesn't make the values themselves immutable.",
       topic="hashability", level=4),
    out('fns = {k: (lambda: k) for k in "ab"}\nprint(fns["a"]())',
        ["b", "a", "k", "NameError"], 0,
        "When does the lambda look up k: when it's made, or when it's called?",
        "Closures capture the variable, not its value. By the time fns['a']() runs, the loop has finished and k is 'b'. Bind it early with lambda k=k: k.",
        topic="comprehensions", level=4,
        analogy="The same bug as JS closures created in a `var` loop, which all see the final i."),
    out('i = iter(range(4))\nprint({next(i): next(i) for _ in range(2)})',
        ["{0: 1, 2: 3}", "{1: 0, 3: 2}", "{0: 0, 2: 2}", "StopIteration"], 0,
        "In a dict comprehension, is the key or the value evaluated first?",
        "Since Python 3.8 the key is evaluated before the value (matching dict literals), so each step pulls key then value: {0: 1, 2: 3}.",
        topic="comprehensions", level=4),
    out('from collections import Counter\nc = Counter(a=2, b=1)\nc.subtract(Counter(a=3))\nprint(c["a"], +c)',
        ["-1 Counter({'b': 1})", "0 Counter({'b': 1})", "-1 Counter({'a': -1, 'b': 1})", "TypeError"], 0,
        "Can a count go below zero here, and what does the unary + do with it?",
        "subtract() works in place and allows negative counts (a = -1). +c returns a new Counter with zero and negative counts removed.",
        topic="collections", level=4),
    fill("Since Python 3.10, `Counter(\"aab\").____()` returns 3, the sum of all the counts.", "total",
         "It's an adjective meaning 'whole sum'.",
         "total() adds up all counts. Before 3.10 you wrote sum(c.values()). Handy for turning counts into frequencies: c[w] / c.total().",
         topic="collections", level=4),
    out('s = {frozenset({1, 2})}\nprint({1, 2} in s)',
        ["True", "False", "TypeError", "KeyError"], 0,
        "What could `in` do with a probe that can't be hashed?",
        "set.__contains__ has a special case: if the probe is an unhashable set, it retries with a temporary frozenset of it. A dict lookup with a set key would still raise TypeError.",
        topic="sets", level=4),
    tf("Deleting most of the keys from a huge dict immediately shrinks the memory it uses.", False,
       "What must a hash table do with the slot of a deleted key?",
       "CPython leaves 'dummy' markers and doesn't shrink on delete; the table only resizes during later inserts. To reclaim memory from a big filtered dict, build a new one.",
       topic="internals", level=4),
    mcq("Why do 100,000 instances of the same class use less memory for their attribute dicts than 100,000 separate plain dicts would?",
        ["Instances share one table of keys and store only values",
         "Instances keep their attributes in a list, not a dict",
         "Python compresses dicts that have the same number of keys",
         "Python merges the dicts of instances that compare equal"], 0,
        "What do the attribute dicts of two instances have in common?",
        "PEP 412 key-sharing dicts let instances of a class share the key/hash part and keep only values per object. __slots__ goes further by removing the dict.",
        topic="internals", level=4),
    out('class E:\n    def __eq__(self, o):\n        print("eq called")\n        return True\n    def __hash__(self):\n        return 1\n\nk = E()\nd = {k: "v"}\nprint(d[k])\nprint(d[E()])',
        ["v\neq called\nv", "eq called\nv\neq called\nv", "v\nv", "v\nKeyError"], 0,
        "Is __eq__ needed when the stored key and the lookup key are the same object?",
        "Looking up the very same object short-circuits on `is`, so __eq__ never runs. A different object with the same hash needs __eq__ to confirm.",
        topic="internals", level=4,
        diagram="""
 d[key]:  hash(key) -> slot
          stored is key?  -- yes --> found (no __eq__)
                |no
          stored == key?  -- yes --> found
"""),
    mcq("Loading a checkpoint fails with: Missing keys 'fc.weight' ... Unexpected keys 'module.fc.weight'. What's the usual fix?",
        ["Strip the 'module.' prefix from every key",
         "Add a 'module.' prefix to every saved key",
         "Call load_state_dict a second time",
         "Retrain the model with the current code"], 0,
        "Compare the two key names character by character.",
        "Models saved while wrapped in DataParallel/DDP get 'module.' in every key. {k.removeprefix('module.'): v for k, v in sd.items()} makes the names match; run it before load_state_dict.",
        topic="ml-patterns", level=4),
    out('cfg = {"lr": 0.1, "bs": 32}\nresults = {tuple(sorted(cfg.items())): 0.91}\nsame = {"bs": 32, "lr": 0.1}\nprint(results[tuple(sorted(same.items()))])',
        ["0.91", "KeyError", "TypeError", "None"], 0,
        "After sorting, does the order in which the settings were written still matter?",
        "Sorting the items makes the key independent of insertion order, and the tuple is hashable. That's how you cache experiment results per hyperparameter setting.",
        topic="ml-patterns", level=4),
    out('import json\nimport numpy as np\nprint(json.dumps({"a": np.float64(0.5)}))\njson.dumps({"b": np.float32(0.5)})',
        ['{"a": 0.5}\nTypeError', "TypeError", '{"a": 0.5}\n{"b": 0.5}', '{"a": np.float64(0.5)}\nTypeError'], 0,
        "Which of these two types would json accept as a Python float?",
        "np.float64 subclasses float, so json accepts it; np.float32 doesn't, giving 'Object of type float32 is not JSON serializable'. Convert metrics with float(x) before logging.",
        topic="ml-patterns", level=4),

    # ---------------------------------------------------------------- concept checks
    mcq("Which line creates an empty dictionary?",
        ["d = {}", "d = []", "d = ()", "d = set()"], 0,
        "Curly braces are for dicts (and, with items, sets).",
        "{} is an empty dict, [] an empty list, () an empty tuple and set() an empty set. In ML code you'd start a metrics log like this: metrics = {}.",
        topic="crud", level=1),
    tf("A tokenizer's vocabulary, which maps each token to a number, is naturally stored as a dict.", True,
       "You look up a token and want its id back fast.",
       "token -> id is a key -> value lookup, and dicts do it in O(1). Tokenizers keep this dict plus the reverse (id -> token) to decode.",
       topic="ml-patterns", level=1,
       diagram="""
 "the"  -> 1
 "cat"  -> 2      "the cat" -> [1, 2]
 "<unk>"-> 0      (unknown words)
"""),
    mcq("When is `d[k]` a better choice than `d.get(k)`?",
        ["When the key must exist, so that a KeyError shows the bug",
         "When the key is optional and is often left out",
         "When the dict may be empty and None is an acceptable value",
         "When the key is a string rather than a number"], 0,
        "What does each of them do when the key is missing?",
        "get hides a missing required key behind None, and the crash shows up later somewhere unrelated. Use d[k] for required fields and get for truly optional ones.",
        topic="get-setdefault", level=2,
        analogy="Like a required field in an API schema: reject the request at once rather than storing a null and failing in a report a week later."),
    mcq("What's the difference between `json.load` and `json.loads`?",
        ["load reads from an open file, loads from a string",
         "load reads from a string, loads from an open file",
         "load reads one JSON file, loads reads several files",
         "load returns a dict, loads returns a list of dicts"], 0,
        "An open file and an HTTP response body: which function takes which?",
        "The s stands for 'string'. json.load(f) reads JSON from a file object; json.loads(text) parses text you already have (e.g. an HTTP response body). The same pair exists for writing: dump and dumps.",
        topic="json-nested", level=2),
    fill("To write readable, indented JSON, call `json.dumps(cfg, ____=2)`.", "indent",
         "The keyword describes how far each level is pushed in.",
         "indent=2 puts each key on its own line with two spaces per level, the usual format for config files you commit to git.",
         topic="json-nested", level=2),
    mcq("What is the average cost of building a dict from n (key, value) pairs?",
        ["O(n), as each insert is O(1) on average",
         "O(n^2), as each insert scans all the keys",
         "O(n log n), as the keys are kept sorted",
         "O(1), as the pairs are only stored on use"], 0,
        "What does one insert cost on average, and how many are there?",
        "Each insert hashes the key and drops it in a slot. Resizes double the table, so their cost spreads out (amortised), just like list appends.",
        topic="complexity", level=3),
    tf("`{**a, **b}` works in Python 3.5+, while `a | b` needs Python 3.9 or newer.", True,
       "The | operator for dicts was added by PEP 584.",
       "Unpacking in dict literals came first (PEP 448, 3.5); the merge operators | and |= arrived in 3.9. Older servers and Colab images may still matter.",
       topic="merging", level=3),
    mcq("Which set expression gives the tokens that appear in the test set but never in training (out-of-vocabulary tokens)?",
        ["test_tokens - train_tokens", "train_tokens - test_tokens", "test_tokens & train_tokens", "test_tokens | train_tokens"], 0,
        "In test, and not in train.",
        "a - b keeps what's in a but not in b. A high OOV rate warns you that the model will see many words it never learned.",
        topic="sets", level=3,
        diagram="""
   train         test
 (  ....  ( both )  OOV )
                    ^^^
          test_tokens - train_tokens
"""),
    mcq("Why do larger projects move configs from plain dicts to dataclasses or pydantic models?",
        ["A misspelt setting name is caught when the config loads",
         "A config can then be saved to JSON, which a dict can't be",
         "A setting is then read much faster than from a plain dict",
         "A setting can then hold a list, unlike in a plain dict"], 0,
        "When would you notice the line cfg['lerning_rate'] = 0.1?",
        "A dict accepts any key, so a typo creates a new key (on write) or a KeyError deep inside training (on read). A dataclass rejects an unknown name as soon as it's created. pydantic also checks types and ranges up front, and rejects unknown names when the model sets extra='forbid' (by default it ignores them).",
        topic="ml-patterns", level=4,
        analogy="Like moving from untyped JS objects to TypeScript interfaces."),
    tf("In Python 3, `for k, v in d.items():` first copies every pair into a new list, as Python 2 did.", False,
       "What does items() return in Python 3?",
       "items() returns a view, a lightweight window over the dict, with no copy. That's why it's cheap, and also why changing the dict's size during the loop is an error.",
       topic="iteration", level=4),

    # ---- round 3: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq('What happens when you read `d["missing"]` and that key isn\'t in the dict?',
        ["It raises KeyError", "It returns None", "It returns an empty string", "It raises IndexError"], 0,
        "Square brackets insist that the key exists.",
        "d[k] raises KeyError for a missing key (IndexError is the list version). d.get(k) returns None instead. "
        "In a web backend an unhandled KeyError on a request field becomes a 500 error, so validate required fields and use get for optional ones.",
        topic="crud", level=1),
    tf("A dict can't hold the same value under two keys, so `{\"amy\": 90, \"bob\": 90}` keeps only one entry.", False,
       "Which side must be unique: keys or values?",
       "Keys are unique; values can repeat freely. That's why there's no built-in lookup by value, "
       "and why flipping a dict (value -> key) can lose entries when values repeat.",
       topic="crud", level=1),
    mcq('Why store hyperparameters as `{"lr": 0.001, "batch_size": 32}` rather than as the list `[0.001, 32]`?',
        ["Each value has a name, so its meaning is clear",
         "Each value takes less memory than in a list",
         "Each value keeps its type, unlike in a list",
         "Each value can be a float, unlike in a list"], 0,
        "What would you have to remember to use the list correctly?",
        "cfg['lr'] says what it is; with the list you must remember that position 0 means learning rate. Named keys also make a config order-independent: adding a new setting doesn't shift the others. That's why YAML/JSON configs, Hugging Face model configs and experiment trackers all use key -> value mappings.",
        topic="ml-patterns", level=1,
        analogy="Like named query parameters ?lr=0.001&batch_size=32 instead of a positional URL like /0.001/32."),
    fill("To get all the keys of `d` as a list, write `list(d.____())`.", "keys",
         "The plural of the thing you look values up by.",
         "d.keys() returns a view of the keys and list() turns it into a list. list(d) gives the same result, because iterating a dict yields its keys.",
         topic="crud", level=1),
    tf("A set can hold the same value twice.", False,
       "What is a set's main job?",
       "A set keeps at most one copy of each value; adding a duplicate does nothing. "
       "That's why len(set(user_ids)) is the quick way to count unique users.",
       topic="sets", level=1),
    mcq("After `json.loads`, what Python type does a JSON array such as `[1, 2, 3]` become?",
        ["list", "tuple", "dict", "set"], 0,
        "JSON arrays are ordered and allow duplicates.",
        "JSON objects become dicts and JSON arrays become lists. JSON has no tuples or sets, so even a tuple you dumped comes back as a list.",
        topic="json-nested", level=1),

    # ---------------------------------------------------------------- level 2
    fill("Count words without a KeyError, reading with a method that never changes the dict itself: `counts[w] = counts.____(w, 0) + 1`.", "get",
         "The method that takes a fallback value.",
         "counts.get(w, 0) gives the current count, or 0 the first time a word appears, then the +1 result is stored. "
         "For big jobs Counter(words) does the same in one call and adds most_common().",
         topic="get-setdefault", level=2),
    tf("`for k in d:` loops over (key, value) pairs, while `for k in d.keys():` loops over keys only.", False,
       "What does iterating a dict give you?",
       "Iterating a dict yields its keys, so .keys() is redundant in a plain loop (linters flag it). .keys() earns its place when you want the view object itself, e.g. for set operations like d.keys() & other.keys(). For pairs, loop over d.items().",
       topic="iteration", level=2),
    mcq("You merge default settings with a user's overrides. Which expression lets the user's values win?",
        ["{**defaults, **user}", "{**user, **defaults}", "user | defaults", "dict(zip(defaults, user))"], 0,
        "On a clash, which value is kept: the first or the last?",
        "Later entries overwrite earlier ones, so the defaults go first and the overrides last. defaults | user is the 3.9+ spelling of the same thing; "
        "user | defaults lets the defaults win and silently ignores what the user chose. zip pairs up keys with keys.",
        topic="merging", level=2,
        analogy="Like CSS: a later rule for the same property overrides an earlier one."),
    mcq("When is `Counter` a better fit than `defaultdict(int)`?",
        ["When you need tallies and most_common()",
         "When each value must be a list of items",
         "When the keys have to be kept sorted",
         "When a missing key must raise KeyError"], 0,
        "How would you get the three most frequent words out of a defaultdict(int)?",
        "Both start missing counts at 0, but Counter adds counting tools: most_common(n), + and - between counters, total(), and reads of missing keys that don't insert them. "
        "defaultdict(int) is the general tool when the counts are just one part of a bigger structure.",
        topic="collections", level=2),
    fill("`list(dict.____(items))` removes duplicates from a list while keeping the first-seen order.", "fromkeys",
         "It builds a dict from an iterable of keys.",
         "dict.fromkeys(items) makes each item a key (with value None); duplicates collapse and the dict keeps insertion order. "
         "list(set(items)) also de-duplicates but loses the order, which matters for things like a list of class names.",
         topic="sets", level=2),
    tf("Checking `key in d` takes about the same time whether `d` has 10 keys or 10 million.", True,
       "Does a hash lookup scan the keys?",
       "On average a dict membership test is O(1): hash the key, jump to its slot, confirm with ==. A list `in` is O(n), so over that range it gets about a million times slower. "
       "That's the reason to keep lookup tables (vocabularies, caches, blocklists) in dicts or sets.",
       topic="complexity", level=2),
    mcq("Why can a tuple be a dict key while a list can't?",
        ["A tuple can't change, so its hash stays the same",
         "A tuple has a fixed length, as every key must have",
         "A tuple is turned into a string before it's stored",
         "A tuple is kept in sorted order, as keys must be"], 0,
        "What would happen if a key changed after it was stored?",
        "The dict files each key under its hash. If a list key were mutated, its hash would change and lookups would go to the wrong slot, so Python refuses lists outright "
        "(TypeError: unhashable type). A tuple of hashable items can't change, so its hash is stable.",
        topic="hashability", level=2,
        analogy="Like a primary key in a database table: rows aren't allowed to change it after insert.",
        diagram="""
 d[(1, 2)] = "x"
 hash((1, 2)) -> slot 5 -> stored
 tuple can't change -> always slot 5 -> found
 a list could change -> new hash -> wrong slot
"""),
    mcq("An API should keep only the allowed fields from a client's JSON body. Which line does that?",
        ["{k: v for k, v in payload.items() if k in ALLOWED}",
         "{k for k in payload if k in ALLOWED}",
         "[v for k, v in payload.items() if k in ALLOWED]",
         "{k: v for k in ALLOWED for v in payload}"], 0,
        "You want a dict back, filtered by key.",
        "A dict comprehension with an if filters pairs by key. {k for ...} without a value builds a set of names, square brackets give a list of values, and looping over ALLOWED and payload separately pairs keys with the wrong values. Allow-listing fields like this stops a client sneaking in keys such as is_admin (a 'mass assignment' bug). Make ALLOWED a set so each check is O(1).",
        topic="comprehensions", level=2),
    tf("`json.dumps` sorts the keys alphabetically by default.", False,
       "Dicts remember insertion order. Does dumps keep it?",
       "dumps writes keys in the dict's insertion order. Pass sort_keys=True when you need a stable, canonical text, "
       "e.g. to hash a config or to keep diffs of committed JSON files small.",
       topic="json-nested", level=2),
    mcq("A tokenizer meets a word that isn't in `vocab`. Which lookup maps it to the unknown-token id without changing the vocab?",
        ["vocab.get(tok, UNK_ID)",
         "vocab[tok] or UNK_ID",
         "vocab.setdefault(tok, UNK_ID)",
         "UNK_ID if tok in vocab.values() else vocab[tok]"], 0,
        "One option raises, and one quietly writes to the vocab.",
        "get returns the fallback without inserting anything. vocab[tok] raises KeyError before `or` ever runs. setdefault stores the word, so the vocab grows with every typo seen at inference. Testing `tok in vocab.values()` searches the ids instead of the tokens and then indexes a missing key.",
        topic="ml-patterns", level=2),

    # ---------------------------------------------------------------- level 3
    mcq("When can't you build a dict with the keyword form, as in `dict(lr=0.1)`?",
        ["When a key isn't a valid Python name",
         "When one of the values is a float",
         "When there are more than 255 keys",
         "When the dict will be dumped to JSON"], 0,
        "What does Python take the lr in lr=0.1 to be?",
        "dict(a=1) turns keyword argument names into string keys, so each key must be a legal identifier: no dashes, no keywords like class, no ints. "
        "A literal {'learning-rate': 0.1, 1: 'dog'} has no such limit. Related: dict(**cfg) and f(**cfg) raise TypeError ('keywords must be strings') when cfg has non-string keys.",
        topic="crud", level=3),
    mcq("This memoisation attempt calls `compute` on every pass (calls ends at 3). Why, and what's the fix?",
        ["compute runs before setdefault; test `k not in cache` first",
         "setdefault empties the dict; call cache.update() instead",
         "setdefault needs a defaultdict; make cache one of those",
         "A str key is never cached; use an int or a tuple instead"], 0,
        "When are a function's arguments evaluated?",
        "Python evaluates compute('a') first and only then calls setdefault, which throws the value away when 'a' already exists. The expensive work repeats every time and the cache does nothing. "
        "Check membership first (if k not in cache: cache[k] = compute(k)), or use functools.lru_cache for pure functions.",
        topic="get-setdefault", level=3,
        code='calls = 0\n\ndef compute(k):\n    global calls\n    calls += 1\n    return k * 2\n\ncache = {}\nfor _ in range(3):\n    cache.setdefault("a", compute("a"))\nprint(calls)',
        analogy="Like cooking a meal and only then checking the fridge, where yesterday's portion was waiting.",
        diagram="""
 cache.setdefault("a", compute("a"))
                       ^ runs FIRST, every time
 then: "a" in cache? yes -> new value thrown away
"""),
    tf("`(\"lr\", 0.1) in cfg.items()` has to scan the pairs one by one, just like `0.1 in cfg.values()`.", False,
       "What could the view do with the key before looking at any value?",
       "An items view checks membership by looking the key up in the hash table and then comparing the stored value with ==, so it's O(1) on average "
       "and works even when the values are unhashable. By contrast `0.1 in cfg.values()` has no index and scans every value.",
       topic="iteration", level=3),
    mcq("A frontend team's code depends on the key order of the JSON your Python API returns. Is that safe?",
        ["No: JSON objects are unordered by spec, so send an array",
         "No: json.dumps writes the keys in random order, so sort them",
         "Yes: the JSON spec guarantees the order of an object's keys",
         "Yes: every JSON parser has to keep the order it receives"], 0,
        "There are two layers: what Python does, and what JSON promises.",
        "Your side is stable: dicts keep insertion order and dumps writes keys in that order. But the JSON standard (RFC 8259) treats objects as unordered, "
        "and other serialisers, gateways or languages may reorder them. If the order means something (a ranking, pipeline steps), send a list.",
        topic="ordering", level=3,
        analogy="Like relying on SQL rows coming back in insertion order without an ORDER BY: it usually works, until it doesn't."),
    tf("Dict insertion order is a language guarantee from Python 3.7; CPython 3.6 already kept the order, but only as an implementation detail.", True,
       "What is the difference between what CPython happens to do and what the language promises?",
       "3.6 introduced the compact dict layout, which kept order as a side effect; 3.7 made it part of the language spec, so every Python implementation must do it. "
       "Code for 3.5 and older couldn't rely on it, which is why OrderedDict is so common in older ML code.",
       topic="ordering", level=3),
    mcq("A label map built from user-entered data ends up with the keys 'Cat', 'cat' and 'cat '. What's the robust fix?",
        ["Normalise every key in one helper, on write and on read",
         "Normalise the key on read, and store it as it was typed",
         "Sort the keys, so that the variants end up side by side",
         "Use a frozenset of the variants as the key for each label"], 0,
        "To a dict these are three different strings.",
        "String keys match exactly, so case and whitespace variants become separate classes and split your training data. One helper (e.g. key.strip().lower()), used at write time and read time, keeps training, serving and analytics in agreement. Doing it on one side only still misses: a lookup for 'cat' never finds a stored 'Cat'. The same applies to email addresses as user ids in a backend.",
        topic="hashability", level=3),
    mcq("You want to invert `role_of` without losing anyone. Which line completes the code?",
        ["for n, r in role_of.items(): by_role[r].append(n)",
         "for n, r in role_of.items(): by_role[r] = n",
         "by_role = dict(zip(role_of.values(), role_of))",
         "by_role = {r: n for n, r in role_of.items()}"], 0,
        "What happens to bob when cat has the same role?",
        "With repeated values, a one-to-one inversion keeps only the last name per role, whether it's a plain assignment, zip or a comprehension: bob is lost. "
        "Grouping into lists keeps everyone: {'admin': ['amy'], 'user': ['bob', 'cat']}. Pick based on whether the mapping is really one-to-one (label2id) or many-to-one (user -> role).",
        topic="comprehensions", level=3,
        code='from collections import defaultdict\nrole_of = {"amy": "admin", "bob": "user", "cat": "user"}\nby_role = defaultdict(list)'),
    mcq("Config layers: built-in defaults, then a config file, then environment variables, then command-line flags, with later layers winning. Which expression builds the final config?",
        ["defaults | file_cfg | env_cfg | cli_cfg",
         "cli_cfg | env_cfg | file_cfg | defaults",
         "{**cli_cfg, **defaults}",
         "defaults & file_cfg & env_cfg & cli_cfg"], 0,
        "With |, which side is kept when both have the key?",
        "| works left to right and the right side wins, so the most important layer goes last. Remember it's shallow: a nested 'optimizer' dict in cli_cfg replaces "
        "the whole nested dict from the lower layers, which is why config tools like Hydra and OmegaConf deep-merge. & isn't defined for dicts at all.",
        topic="merging", level=3,
        diagram="""
 defaults  {lr: 0.1,  bs: 32, epochs: 10}
 file_cfg  {bs: 64}
 env_cfg   {epochs: 3}
 cli_cfg   {lr: 0.01}
 result    {lr: 0.01, bs: 64, epochs: 3}
"""),
    tf("`json.dumps(defaultdict(list, a=[1]))` works, because defaultdict is a subclass of dict.", True,
       "Does json check for exactly dict, or for any dict subclass?",
       "json serialises any dict subclass, so defaultdict, Counter and OrderedDict all dump as plain JSON objects. The default factory isn't saved, though: "
       "json.loads gives back a plain dict, so code that relied on auto-created keys hits KeyError after a reload.",
       topic="collections", level=3),
    mcq("`set(rows)` on a list of dict rows raises TypeError. How does the snippet de-duplicate them?",
        ["It stores each row's sorted items as a hashable fingerprint",
         "It turns each row into a set and compares it with the others",
         "It stores a frozenset of each row's keys in the seen set",
         "It sorts the rows first, so that equal rows are neighbours"], 0,
        "What goes into `seen`, and can that be hashed?",
        "Dicts can't go in a set, so each row gets a hashable fingerprint, tuple(sorted(r.items())), and only rows with a new fingerprint are kept. Sorting the items makes rows with the same fields in a different order count as duplicates (2 unique rows here). If rows have a real id, de-duplicate on that instead. Nested dict values need a deeper fingerprint, such as json.dumps(r, sort_keys=True).",
        topic="sets", level=3,
        code='rows = [{"id": 1, "x": 5}, {"x": 5, "id": 1}, {"id": 2, "x": 7}]\nseen, unique = set(), []\nfor r in rows:\n    key = tuple(sorted(r.items()))\n    if key not in seen:\n        seen.add(key)\n        unique.append(r)\nprint(len(unique))'),
    mcq("Why is `x in d.keys()` as fast as `x in d`, while `x in list(d.keys())` is slow?",
        ["The keys view uses the hash table; a list is scanned",
         "The keys view is sorted; a list has to be sorted first",
         "The keys view stops at a match; a list is read to the end",
         "The keys view is stored on disk; a list is kept in memory"], 0,
        "What does list() build?",
        "A keys view is a thin window onto the dict, so membership is a hash lookup. Wrapping it in list() costs O(n) to copy and O(n) per search. "
        "The habit comes from Python 2, where keys() returned a list, and it can make a hot loop quadratic.",
        topic="complexity", level=3,
        diagram="""
 x in d.keys()        -> hash(x) -> slot -> done   O(1)
 x in list(d.keys())  -> copy n keys, then
                         compare one by one        O(n)
"""),
    fill("The built-in function a dict calls on a key to decide which slot to look in is ____().", "hash",
         "It's the function that fails with 'unhashable type'.",
         "hash(key) returns an integer; the dict uses some of its bits to pick a slot, then == confirms the match. "
         "Objects whose __hash__ is None (lists, dicts, sets) can't be keys for exactly this reason.",
         topic="internals", level=3),
    mcq('An endpoint returns `{"created": datetime.now()}` and `json.dumps` raises TypeError. What\'s the usual fix?',
        ["Convert it to a string with dt.isoformat()",
         "Convert it to bytes with pickle.dumps(dt)",
         "Convert it to a one-item list, as in [dt]",
         "Convert it to a dict by calling vars(dt)"], 0,
        "JSON has no date type.",
        "JSON only has strings, numbers, booleans, null, arrays and objects, so dates travel as strings. isoformat() gives '2026-01-01T00:00:00', which every client can parse. Passing json.dumps the hook default=str is a quick catch-all for logs; for an API be explicit so the format stays stable. Frameworks such as FastAPI do this conversion for you. Never send pickle to clients.",
        topic="json-nested", level=3,
        analogy="The same as JS, where JSON.stringify(new Date()) turns the date into an ISO string."),
    mcq("Training builds `label2id = {lab: i for i, lab in enumerate(set(labels))}`, and the serving process rebuilds it the same way. Served predictions come out as the wrong classes. Why?",
        ["The order of a set of strings differs between processes",
         "enumerate starts from 1 in the process that serves",
         "set() drops a label when two labels share a hash",
         "A dict comprehension creates its keys in a random order"], 0,
        "Which step here gives no promise about order?",
        "String hashes are salted per process, so the set's iteration order, and therefore every id, can differ between training and serving. The fix is sorted(set(labels)), which gives a deterministic order, and saving label2id / id2label next to the weights (as Hugging Face configs do), which removes the guesswork.",
        topic="ml-patterns", level=3,
        diagram="""
 training: set -> ['dog', 'cat'] -> dog=0, cat=1
 serving:  set -> ['cat', 'dog'] -> cat=0, dog=1
 model says 0 (meant dog) -> served as "cat"
"""),

    # ---------------------------------------------------------------- level 4
    mcq("Why do both lookups find the float key?",
        ["Numbers that compare equal also have equal hashes",
         "Numeric keys are converted to float when stored",
         "Fraction and Decimal are subclasses of float",
         "Lookups compare the text of the keys, from str()"], 0,
        "What are the two steps of a lookup, and what does each one need here?",
        "Python defines numeric hashing so that x == y implies hash(x) == hash(y) across int, float, Fraction and Decimal. The lookup lands in the right slot and == confirms it. "
        "It's the same rule that collapses 1, 1.0 and True into one key, where the first key object inserted is the one kept.",
        topic="hashability", level=4,
        code='from fractions import Fraction\nfrom decimal import Decimal\nd = {0.5: "half"}\nprint(d[Fraction(1, 2)], d[Decimal("0.5")])'),
    mcq("Two equal users end up as two separate keys. Which rule does this class break?",
        ["Objects that compare equal must have equal hashes",
         "__eq__ must first check the type of the other object",
         "__hash__ must be defined above __eq__, not below it",
         "Dict keys must be of a built-in, immutable type"], 0,
        "Equal values, but where does each one get filed?",
        "object.__hash__ is based on identity, so the two equal users land in different slots and == never gets a chance to compare them. "
        "Fix it with def __hash__(self): return hash(self.uid), or a frozen dataclass. Python disables hashing when you define only __eq__ precisely to prevent this; re-attaching object.__hash__ brings the bug back.",
        topic="internals", level=4,
        code='class User:\n    def __init__(self, uid):\n        self.uid = uid\n    def __eq__(self, other):\n        return self.uid == other.uid\n    __hash__ = object.__hash__\n\nseen = {User(1): "a", User(1): "b"}\nprint(len(seen))',
        diagram="""
 User(1) #A -> hash(identity A) -> slot 3
 User(1) #B -> hash(identity B) -> slot 6
               (== is never asked)
 result: 2 "equal" keys
"""),
    tf("When a CPython dict grows, it calls `__hash__` again on every key to place it in the new table.", False,
       "What would a resize cost for millions of long string keys?",
       "Each entry holds (hash, key, value). A resize rebuilds the index table from the stored hashes, so a key's __hash__ runs once on insert (and once per lookup), never during growth. "
       "It's also why a key whose hash changes after insertion is lost: the dict trusts the stored value.",
       topic="internals", level=4),
    tf("`(k, v) in d.items()` works when a value in `d` is a list, but `set(d.items())` raises TypeError.", True,
       "What does each operation have to do with the value itself?",
       "set() hashes every (key, value) tuple, and a tuple holding a list is unhashable. Membership is different: it looks the key up and compares the value with ==, so the value is never hashed. Set operators such as & on an items view are promised only for hashable values: with lists among them they may work or raise, depending on the other operand. keys() views never have the problem.",
       topic="iteration", level=4),
    mcq("A plain dict (not an OrderedDict) serves as a small LRU cache. How do you mark key `k` as most recently used?",
        ["d[k] = d.pop(k)",
         "d[k] = d[k]",
         "d.move_to_end(k)",
         "d.update({k: d[k]})"], 0,
        "Overwriting a key keeps its position. What actually moves it?",
        "Assigning to an existing key (directly or via update) keeps its old position, and plain dicts have no move_to_end (AttributeError). Popping and re-inserting puts it at the end, "
        "and next(iter(d)) is then the least recently used key to evict. OrderedDict.move_to_end does the same, and functools.lru_cache already does all of it for function results.",
        topic="ordering", level=4,
        diagram="""
 d: [a, b, c]
 d["a"] = d["a"]       -> [a, b, c]   (no move)
 d["a"] = d.pop("a")   -> [b, c, a]   (a = newest)
 evict next(iter(d))   -> "b"
"""),
    mcq("What does `|` mean between two Counters, e.g. `Counter(a=3, b=1) | Counter(a=1, b=2)`?",
        ["The larger count per key: a is 3, b is 2",
         "The right side's count: a is 1, b is 2",
         "The sum of the counts: a is 4, b is 3",
         "The smaller count per key: a is 1, b is 1"], 0,
        "Counter treats | and & as multiset union and intersection.",
        "Counter overrides | to take the larger count per key and & to take the smaller one, while + adds counts. So the dict intuition 'right side wins' is wrong for Counters. "
        "Merging token counts from two corpora needs +; | gives the highest count seen in either.",
        topic="collections", level=4),
    mcq('Your API returns `{"id": 12345678901234567890}` from a Python int. Python reads it back exactly, but the JavaScript frontend shows a different id. Why, and what\'s the usual fix?',
        ["JS numbers are exact only to 2**53; send ids as strings",
         "json.dumps keeps only 15 digits; send the id as a float",
         "JSON ints are signed 64-bit; send the id in two halves",
         "HTTP trims very long numbers; send the reply compressed"], 0,
        "Python ints have unlimited precision. Do JavaScript numbers?",
        "json.dumps writes the exact digits and Python's json.loads reads them back exactly. JSON.parse, however, turns every number into a double, which holds integers exactly only up to 2**53 "
        "(about 9e15), so the last digits change. Big public APIs ship an extra string id field for exactly this. Snowflake and bigint ids are the usual victims.",
        topic="json-nested", level=4,
        analogy="Like pasting a 20-digit card number into a spreadsheet cell formatted as a number: the last digits silently turn into zeros."),
    mcq("This immutable-update style is common in React reducers. In Python, what does the loop cost for n keys?",
        ["O(n^2), as each step copies the whole dict",
         "O(n), as unpacking a dict costs nothing",
         "O(n), as only the new key has to be stored",
         "O(n log n), as the keys are sorted each time"], 0,
        "What does {**state, ...} build on every pass?",
        "Each iteration builds a brand-new dict holding all previous keys, so step i costs O(i) and the loop costs O(n^2), with lots of garbage for the allocator. "
        "In-place state[k] = v is O(1) on average. Keep copy-on-write for boundaries where sharing matters, such as handing a config to callers, not inside hot loops.",
        topic="complexity", level=4,
        code='state = {}\nfor i in range(5):\n    state = {**state, f"k{i}": i}\nprint(len(state))',
        analogy="Like recopying a whole notebook by hand every time you want to add one line.",
        diagram="""
 step 1: copy 0 keys  + add 1
 step 2: copy 1 key   + add 1
 step n: copy n-1     + add 1
 total ~ n^2 / 2 key copies
"""),
    mcq('`@functools.lru_cache` on `def build_model(cfg: dict)` raises TypeError. Which cache key works for nested configs like `{"opt": {"lr": 0.1}}`?',
        ["json.dumps(cfg, sort_keys=True)",
         "tuple(sorted(cfg.items()))",
         "id(cfg)",
         "frozenset(cfg)"], 0,
        "The key must be hashable, independent of key order, and cover nested values.",
        "lru_cache hashes its arguments, and dicts are unhashable. tuple(sorted(cfg.items())) works for flat configs, but the tuple contains the inner dict, so hashing it raises TypeError. "
        "id(cfg) differs for equal copies and can be reused after an object is freed (wrong hits). frozenset(cfg) ignores the values. A sort_keys JSON string is canonical and nested-safe "
        "(as long as the values are JSON-serialisable), and doubles as an experiment id.",
        topic="ml-patterns", level=4),
    fill("If a class defines `__eq__` but not `__hash__`, Python sets its `__hash__` attribute to ____.", "None",
         "It's a built-in constant, not a method.",
         "__hash__ = None marks instances as unhashable, so using one as a key raises TypeError instead of silently breaking the 'equal objects have equal hashes' rule. "
         "Define __hash__ from the same fields as __eq__, or use @dataclass(frozen=True).",
         topic="hashability", level=4),

    # ---- round 3 pass 2: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("How do you add a new setting `dropout` with the value 0.1 to the dict `cfg`?",
        ['cfg["dropout"] = 0.1', 'cfg.add("dropout", 0.1)', 'cfg.append({"dropout": 0.1})', 'cfg.insert("dropout", 0.1)'], 0,
        "The same syntax you use to change an existing value.",
        "Assigning to a key adds it if it's missing and overwrites it if it's there. Dicts have no add, append or insert methods "
        "(those belong to sets and lists), so the other options raise AttributeError.",
        topic="crud", level=1),
    tf("A dict's values can be any type, including lists and other dicts.", True,
       "The restriction you may have heard about applies to keys.",
       "Values have no rules at all: numbers, strings, lists, functions, other dicts. Only keys must be hashable. That's why a JSON API response, "
       "with lists and objects nested inside each other, maps so naturally onto Python dicts.",
       topic="crud", level=1),
    mcq("Which loop gives you only the values of the dict `prices`?",
        ["for v in prices.values():", "for v in prices:", "for v in prices.keys():", "for v in prices.items():"], 0,
        "Looping over a dict directly gives you something else.",
        "values() yields just the values. Looping over the dict itself (or over keys()) yields the keys, and items() yields (key, value) pairs. "
        "For a total, sum(prices.values()) does it in one line.",
        topic="iteration", level=1,
        diagram="""
 prices = {"tea": 20, "coffee": 30}
 for x in prices          -> "tea", "coffee"
 for x in prices.values() -> 20, 30
 for x in prices.items()  -> ("tea", 20), ("coffee", 30)
"""),
    fill("Remove the key 'tmp' from `d` and get its value back in one step: `v = d.____('tmp')`.", "pop",
         "Same name as the list method that removes and returns an item.",
         "d.pop(k) deletes the key and returns its value; it raises KeyError if the key is missing unless you pass a default, d.pop(k, None). "
         "`del d[k]` also removes the key but gives you nothing back.",
         topic="crud", level=1),
    mcq("Which expression gives every tag that appears in set `a`, set `b`, or both?",
        ["a | b", "a & b", "a - b", "a + b"], 0,
        "You want the combination of the two sets.",
        "| is union (everything in either set). & is intersection (only the shared items), - is 'in a but not b', and + isn't defined for sets "
        "(TypeError). Duplicates disappear automatically, because a set holds each value once.",
        topic="sets", level=1,
        diagram="""
   a       b
 ( x  ( y ) z )      a | b -> x, y, z   (union)
                     a & b -> y         (intersection)
                     a - b -> x
"""),
    tf("Strings, numbers and tuples of strings or numbers can all be used as dict keys.", True,
       "What do these types have in common?",
       "All of them are immutable and hashable, so their hash never changes while they sit in the dict. Tuples are handy for composite keys, "
       "such as (user_id, item_id) in a recommendation table.",
       topic="hashability", level=1),
    mcq("What does `json.dumps(cfg)` return?",
        ["A str of JSON text",
         "A dict copied from cfg",
         "A bytes object of JSON",
         "None, after writing a file"], 0,
        "Could you put the result straight into a log line?",
        "dumps = 'dump to string': it returns JSON text you can log, send in an HTTP body or store in a database. "
        "json.dump (no s) writes to an open file instead, and json.loads goes the other way, from text back to a dict.",
        topic="json-nested", level=1),
    mcq("A classifier uses `label_map = {'cat': 0, 'dog': 1, 'bird': 2}`. What does `len(label_map)` usually tell you?",
        ["The number of classes the model predicts",
         "The number of training examples it has seen",
         "The number of letters in the label names",
         "The number of features in each example"], 0,
        "What does len() count in a dict, and what is each of those here?",
        "Each key is one class, so len(label_map) is 3 and the final layer needs 3 outputs (logits). "
        "Building the model from len(label_map) instead of a hard-coded 3 keeps the two in sync when a class is added.",
        topic="ml-patterns", level=1),
    fill("`from collections import ____` gives a dict subclass that counts how often each item appears.", "Counter",
         "Its name says what it does; it starts with a capital letter.",
         "Counter(['a', 'b', 'a']) gives Counter({'a': 2, 'b': 1}), and missing items count as 0 instead of raising KeyError. "
         "most_common(k) returns the top k, e.g. the most frequent predicted labels.",
         topic="collections", level=1),
    mcq("Why would you read a value with `d.get('k', default)` rather than `d['k']`?",
        ["A missing key gives the default, not a KeyError",
         "A missing key is added to the dict for next time",
         "A nested key is found without a second lookup",
         "A value is read faster, as d['k'] makes a copy"], 0,
        "What happens with each one when the key isn't there?",
        "d['k'] raises KeyError for a missing key; get returns None, or the default you pass. Use get for optional fields, and d['k'] "
        "when the key must exist, so a missing one fails loudly. get never changes the dict.",
        topic="get-setdefault", level=1,
        analogy="Like Java's `map.getOrDefault(key, fallback)`: a missing key gives you the fallback instead of an error."),

    # ---------------------------------------------------------------- level 2
    mcq("A cleanup step removes the key 'debug' from `cfg`, which may or may not have it. Which line never raises?",
        ['cfg.pop("debug", None)', 'del cfg["debug"]', 'cfg.pop("debug")', 'cfg.remove("debug")'], 0,
        "One of these takes a fallback value.",
        "pop with a default returns that default when the key is missing instead of raising KeyError. `del` and pop without a default both raise for a "
        "missing key, and dicts have no remove method (that's for lists and sets). The pop(k, None) idiom makes the cleanup idempotent.",
        topic="crud", level=2,
        analogy="Like an idempotent DELETE endpoint that returns 204 whether or not the resource still existed."),
    mcq("You want to print a dict's keys in alphabetical order without changing the dict. Which loop does that?",
        ["for k in sorted(d):", "for k in d.sort():", "for k in d.keys().sort():", "for k in sorted(d.values()):"], 0,
        "Dicts and key views have no sort method.",
        "sorted() accepts any iterable, and iterating a dict gives its keys, so sorted(d) is a new sorted list of keys; d itself is untouched. "
        "d.sort() and d.keys().sort() raise AttributeError, and sorted(d.values()) sorts the values, not the keys.",
        topic="iteration", level=2),
    tf("When a key appears twice in a dict comprehension's input, the dict keeps the last value seen for that key.", True,
       "Think of each pair as `d[k] = v`, run in order.",
       "A comprehension assigns each pair in turn, so a later pair overwrites an earlier one, and the key keeps its original position. "
       "When you build a label map from raw rows, duplicates vanish silently: compare len(d) with the number of rows if that matters.",
       topic="comprehensions", level=2),
    mcq("`cfg = cfg.update(overrides)` leaves `cfg` as None. Why?",
        ["update changes the dict in place and returns None",
         "update returns a copy, and the copy is empty",
         "overrides must be a list of pairs",
         "update deletes keys that aren't in overrides"], 0,
        "What do list.sort() and list.append() return?",
        "Methods that change an object in place return None, and the assignment then throws away your dict. Write `cfg.update(overrides)` on its own line, "
        "or build a new dict with `cfg = cfg | overrides` (Python 3.9+).",
        topic="merging", level=2),
    mcq("Which is the cleanest way to group training examples by their label?",
        ["d = defaultdict(list), then d[y].append(x)",
         "d = dict.fromkeys(labels, []), then d[y].append(x)",
         "d = Counter(labels), then d[y].append(x)",
         "d = set(), then d.add((y, x)) for each pair"], 0,
        "Each label needs a list of its own.",
        "Here x is an example and y its label. defaultdict(list) creates a new empty list the first time a label is seen, so the append always works. dict.fromkeys(labels, []) gives every label the SAME list, so all the groups end up identical. Counter holds numbers, which have no append, and a set of pairs loses the grouping (and duplicates). A plain {} raises KeyError on the first append for each label.",
        topic="collections", level=2,
        diagram="""
 pairs:  (1,cat) (2,dog) (3,cat)
 by_label:
   cat -> [1, 3]
   dog -> [2]
"""),
    fill("`{}` is an empty dict, so an empty set has to be written as ____.", "set()",
         "Call the type itself.",
         "Curly braces with nothing inside were dicts long before sets existed, so {} stays a dict. {1, 2} is a set because it has items and no colons. "
         "`seen = {}` followed by `seen.add(x)` fails with AttributeError, a common first bug in de-duplication code.",
         topic="sets", level=2),
    tf("`len(d)` has to count the keys one by one, so it is slower for a bigger dict.", False,
       "What might a dict keep up to date as you add and delete keys?",
       "A dict keeps track of how many entries it holds, so len() is O(1). The same goes for lists, sets and strings. "
       "Note the difference with `v in d.values()`, which does have to look at every value.",
       topic="complexity", level=2),
    mcq("After `data = json.loads('{\"done\": true, \"err\": null}')`, what are `data['done']` and `data['err']`?",
        ["True and None", "'true' and 'null'", "1 and 0", "True and 'null'"], 0,
        "json converts JSON values into the matching Python objects.",
        "JSON true/false become Python True/False and null becomes None, so `if data['err'] is None:` works as expected. "
        "Going the other way, json.dumps writes True as true and None as null.",
        topic="json-nested", level=2),
    tf("In PyTorch, `model.state_dict()` is a dict-like mapping from parameter names such as 'fc.weight' to tensors.", True,
       "Checkpoints are saved and loaded by name.",
       "It's an OrderedDict of names to tensors, which is why checkpoint errors talk about 'missing keys' and 'unexpected keys'. "
       "Because it's a dict, you can inspect it with .keys(), filter it with a comprehension or rename keys before loading.",
       topic="ml-patterns", level=2),
    mcq("`d = {'b': 2, 'a': 1}`. After `keys = sorted(d)`, what is true?",
        ["keys is ['a', 'b'], and d still starts with 'b'",
         "keys is ['a', 'b'], and d now starts with 'a'",
         "keys is ['b', 'a'], and d still starts with 'b'",
         "keys is {'a': 1, 'b': 2}, and d is left as it was"], 0,
        "What type does sorted() always return?",
        "sorted() always returns a new list, here of the keys, and never touches the original. To get a dict in key order, rebuild it: "
        "dict(sorted(d.items())). Insertion order is what d keeps; sorted ignores it.",
        topic="ordering", level=2),

    # ---------------------------------------------------------------- level 3
    mcq("In `cache`, None is a legitimate stored value. Which single lookup tells 'key missing' apart from 'key stored as None'?",
        ["cache.get(k, S) is S, where S = object()",
         "cache.get(k, S) is S, where S = None",
         "cache.get(k) is None, with no default given",
         "not cache.get(k), with no default given"], 0,
        "You need a default that can never be a real value.",
        "A fresh object() is a unique sentinel: no stored value can be that exact object, so `is S` is true only for a missing key. In real code it gets a name such as _MISSING. get(k) returns None both ways, get(k, None) is the same as get(k), and `not cache.get(k)` also fires for 0 and ''. `k in cache` works too, at the cost of a second lookup.",
        topic="get-setdefault", level=3,
        diagram="""
 cache = {"a": None}
 get("a", _MISSING) -> None        (stored, value None)
 get("b", _MISSING) -> _MISSING    (missing)
 get("a") / get("b") -> None / None (can't tell)
"""),
    tf("`list(d.keys())` and `list(d.values())` are guaranteed to line up position by position, as long as `d` isn't changed in between.", True,
       "What would have to be true of how the two views walk the dict?",
       "The docs guarantee that keys, values and items iterate in the same order when there are no changes in between, so zip(d.keys(), d.values()) "
       "rebuilds the pairs. Still, d.items() says what you mean and can't drift if someone adds a line between the two calls.",
       topic="iteration", level=3),
    mcq("`words = ['<pad>', 'hello', 'world']`. Which builds the token-to-id vocabulary `{'<pad>': 0, 'hello': 1, 'world': 2}`?",
        ["{w: i for i, w in enumerate(words)}",
         "dict(enumerate(words))",
         "{i: w for i, w in enumerate(words)}",
         "{w: i for i, w in enumerate(words, 1)}"], 0,
        "enumerate yields (index, item). Which side should be the key?",
        "The comprehension swaps the pair so the token is the key. dict(enumerate(words)) and {i: w ...} build the reverse map, id-to-token, which you also need for decoding. Starting enumerate at 1 shifts every id, so '<pad>' would get 1. {w: words.index(w) for w in words} gives the right ids too, but each index() call is an O(n) scan, which makes the build O(n^2).",
        topic="comprehensions", level=3),
    mcq("`merged = dict(defaults, **overrides)` raises TypeError for some `overrides`. Which ones?",
        ["Ones with non-string keys, e.g. {1: 'a'}",
         "Ones with nested values, e.g. {'a': {}}",
         "Ones that share a key with defaults",
         "Ones with no items at all, i.e. {}"], 0,
        "What does ** do with each key in a function call?",
        "Keyword arguments must be strings, so dict({}, **{1: 'a'}) fails with 'keywords must be strings'. Shared keys are fine (overrides win), and so are nested "
        "values (they're shared, not copied). `defaults | overrides` or `{**defaults, **overrides}` accept any hashable keys.",
        topic="merging", level=3),
    tf("`Counter.most_common()` with no argument returns every item sorted by count, and items with equal counts keep the order they were first seen in.", True,
       "What decides the order among items whose counts tie?",
       "most_common() sorts by count with a stable sort, so ties stay in first-seen order: Counter('abcab').most_common() gives [('a', 2), ('b', 2), ('c', 1)]. "
       "If ties must be broken by name instead, for reproducible reports, sort yourself: sorted(c.items(), key=lambda kv: (-kv[1], kv[0])).",
       topic="collections", level=3),
    mcq("You cache the similarity of two documents, and sim(a, b) is the same as sim(b, a). Which cache key stores each pair once?",
        ["frozenset((a, b))",
         "tuple((a, b))",
         "set((a, b))",
         "str(a) + str(b)"], 0,
        "The key must be hashable and ignore order.",
        "A frozenset is hashable and order-free, so (a, b) and (b, a) map to one entry. A plain tuple stores both orders separately (twice the work), a set is unhashable (TypeError), and joined strings depend on the order and can collide: 'ab' + 'c' equals 'a' + 'bc'. tuple(sorted((a, b))) also works when the ids are comparable.",
        topic="sets", level=3,
        analogy="Like a friendship table keyed by an unordered pair: Asha-Ravi and Ravi-Asha are the same row."),
    tf("`min(d, key=d.get)` looks at every key, so it's O(n) even though each `d.get` call is O(1).", True,
       "How many values does min() have to compare?",
       "A dict is unordered by value, so finding the smallest value means checking every one. Doing this inside a loop, e.g. picking the lowest-loss "
       "run after every epoch, makes the loop O(n^2); keep a running best, or a heap (heapq) when you need repeated minimums.",
       topic="complexity", level=3),
    fill("Load a checkpoint even though the new head has different keys: `model.load_state_dict(sd, ____=False)`.", "strict",
         "The keyword that controls whether every key must match.",
         "With strict=False, PyTorch loads the keys that match and returns lists of missing and unexpected keys instead of raising. "
         "Always look at those lists: a typo such as a 'module.' prefix can make strict=False load nothing at all, silently.",
         topic="ml-patterns", level=3),
    mcq("`json.dumps({(0, 1): 0.93})` fails, though the dict itself is fine in Python. Why?",
        ["JSON keys are strings, and json won't convert a tuple",
         "Tuples can't be hashed, so json can't look the key up",
         "Floats must be turned into strings before dumping",
         "Keys must be sorted, and tuples can't be put in order"], 0,
        "What can a key in JSON text be?",
        "JSON keys are always strings. json converts int, float, bool and None keys to strings for you, but a tuple raises TypeError ('keys must be str, int, float, "
        "bool or None'). Encode composite keys yourself, e.g. '0,1', or store a list of records like {'pair': [0, 1], 'score': 0.93}.",
        topic="json-nested", level=3),
    mcq("A feature dict per example is turned into a model input vector. Why use `[feats.get(name, 0.0) for name in FEATURE_ORDER]` instead of `list(feats.values())`?",
        ["Each position must hold the same feature every time",
         "values() runs more slowly than a list comprehension",
         "values() leaves out the features whose value is 0",
         "values() gives the names of the features instead"], 0,
        "What if two examples had their dicts filled in a different order?",
        "Dict order follows insertion, so two sources that build the same features in a different order, or skip a missing one, shift every column. "
        "A fixed FEATURE_ORDER list saved with the model, plus a default for missing features, keeps training and serving aligned.",
        topic="ml-patterns", level=3),
    mcq("Why doesn't looking up the same long string key over and over re-hash all its characters each time?",
        ["A str keeps its hash after computing it once",
         "A str is hashed on its first 8 characters only",
         "A dict keeps its keys sorted, with no hashing",
         "A dict remembers the last key it looked up"], 0,
        "What could an object that never changes safely remember about itself?",
        "CPython computes a str's hash once and stores it in the string object. Later lookups reuse it and only pay for comparing with the stored key, which "
        "starts with a pointer check. Hashing still covers every character the first time, so it's O(len) once per string object.",
        topic="internals", level=3),

    # ---------------------------------------------------------------- level 4
    mcq("A data pipeline assigns users to train/test with `hash(user_id) % 10 < 8`. Each run puts different users in the test set. Why, and what's the fix?",
        ["str hashes are salted per run; use a hashlib digest",
         "All hashes change per run; sort the users first",
         "Negative hashes break the modulo; wrap it in abs()",
         "Dict order changes per run; use an OrderedDict"], 0,
        "Run `python -c \"print(hash('a'))\"` twice.",
        "Since Python 3.3, str and bytes hashes are salted with a random per-process seed (unless PYTHONHASHSEED is set), so the split reshuffles on every run and test users leak into training over time. Not all hashes change: small ints hash to themselves. A negative hash is no problem either, since % 10 gives 0 to 9 in Python. A hashlib digest is stable across processes, machines and versions: int(hashlib.md5(user_id.encode()).hexdigest(), 16) % 10.",
        topic="ml-patterns", level=4,
        diagram="""
 run 1: hash('user_42') % 10 -> 9  (test)
 run 2: hash('user_42') % 10 -> 2  (train)   <- leak
 md5('user_42') % 10        -> same every run
"""),
    mcq("Why does CPython randomise str hashes for each process?",
        ["To stop attackers from sending keys that all collide",
         "To stop programs from relying on the order of a set",
         "To spread keys more evenly than a fixed hash would",
         "To keep two processes from sharing the same dict"], 0,
        "Which input to a web server ends up as dict keys?",
        "With a fixed, known hash, an attacker can post thousands of keys that land in the same probe chain, turning parsing into O(n^2) work and pinning the CPU. "
        "A secret per-process seed (SipHash) makes collisions impossible to predict. The changing set order is a side effect, not the goal.",
        topic="internals", level=4,
        analogy="Like rate-limiting a login endpoint: the feature isn't for normal users, it's there so one malicious client can't take the server down."),
    tf("Since Python 3.10, `Counter(a=1, b=0) == Counter(a=1)` is True, because missing items count as zero.", True,
       "Is a missing element different from one with a count of zero?",
       "In 3.10+, Counter equality treats a missing element as having count 0, so an explicit b=0 doesn't make the counters differ (before 3.10 it did, like a plain dict). "
       "The b=0 entry is still stored and shows up in len() and iteration; use +c to drop zero and negative counts.",
       topic="collections", level=4),
    mcq("For `d = defaultdict(list)`, `d.get('x')` returns None but `d['x']` returns []. Why?",
        ["Only d[k] calls __missing__, which runs the factory",
         "Only d[k] reads the dict; get() reads an empty cache",
         "defaultdict overrides get() to give None on purpose",
         "d['x'] returns one shared list, made along with d"], 0,
        "Which method does dict call when [] doesn't find a key?",
        "dict.__getitem__ calls __missing__ on a miss, and defaultdict's __missing__ builds the default and inserts it. get(), `in` and pattern matching never call it, "
        "so they have no side effects. That's handy for read-only checks, and a trap if you expect get() to create the list.",
        topic="collections", level=4,
        code='from collections import defaultdict\n\nd = defaultdict(list)\nprint(d.get("x"), dict(d))\nprint(d["x"], dict(d))'),
    mcq("`cfg = ChainMap(cli, defaults)`. What happens on `cfg['lr'] = 0.5`, and on `del cfg['bs']` when 'bs' exists only in defaults?",
        ["The write goes into cli; the del raises KeyError",
         "The write goes into defaults; the del works there",
         "The write goes into both; the del works in defaults",
         "The write and the del both raise a TypeError"], 0,
        "Reads search every layer. Do writes?",
        "ChainMap looks keys up through each mapping in order, but writes, updates and deletes only apply to maps[0]. So the defaults stay untouched (good for layered config), "
        "and deleting a key that lives only in a lower layer raises KeyError. To change a default, write to cfg.maps[-1] explicitly.",
        topic="merging", level=4,
        analogy="Like a copy-on-write overlay filesystem in Docker: reads fall through to the lower layers, writes land only in the top layer.",
        diagram="""
 read cfg['bs']:  cli? no -> defaults? yes -> 32
 cfg['lr'] = 0.5: write -> cli only
 del cfg['bs']:   cli only -> not there -> KeyError
"""),
    fill("Read every JSON float as an exact Decimal to avoid binary rounding: `json.loads(s, ____=Decimal)`.", "parse_float",
         "The hook is named after the kind of number it handles.",
         "json.loads calls parse_float with the original digit text, so '0.1' becomes Decimal('0.1') instead of the nearest binary float. Useful for money and IDs "
         "in API payloads; parse_int is the matching hook for integers.",
         topic="json-nested", level=4),
    mcq("A sweep builds `configs = [dict(base) for _ in range(3)]` from `base = {'lr': 0.1, 'optim': {'name': 'adam'}}`, then sets `configs[0]['optim']['name'] = 'sgd'`. What happens?",
        ["All four dicts say 'sgd', as they share one inner dict",
         "Only configs[0] says 'sgd', as dict() copies every level",
         "All three configs say 'sgd', but base still says 'adam'",
         "Only base and configs[0] say 'sgd', the others say 'adam'"], 0,
        "How deep does dict(base) copy?",
        "dict(base), base.copy() and {**base} are shallow: new outer dicts holding references to the same inner objects. The fix is copy.deepcopy(base) for each config. "
        "In sweeps this bug quietly runs every trial with the last config's settings, so the results table lies.",
        topic="ml-patterns", level=4,
        analogy="Like spreading a JS object `{...base}`: the outer object is new, but nested objects are still the same references.",
        diagram="""
 base       -> {'lr': 0.1, 'optim': --+
 configs[0] -> {'lr': 0.1, 'optim': --+--> {'name': 'sgd'}
 configs[1] -> {'lr': 0.1, 'optim': --+     (one shared dict)
"""),
    fill("`sys.____(s)` returns a single shared copy of the string s, so repeated dict keys can be matched by identity before comparing characters.", "intern",
         "The word for keeping one canonical copy of a string.",
         "Interned strings are stored once; a lookup with an interned key finds the stored key by pointer comparison straight away. CPython already interns "
         "identifiers and attribute names. Interning millions of repeated tokens or column names can also save memory.",
         topic="internals", level=4),
    tf("Python 3.12 inlined comprehensions (PEP 709), so a dict comprehension's loop variable now leaks into the surrounding function.", False,
       "What did PEP 709 set out to change?",
       "PEP 709 removed the hidden function call behind list, dict and set comprehensions, but it keeps their isolation: after `{k: 1 for k in 'ab'}`, k is still "
       "undefined outside. Only Python 2 list comprehensions leaked. What did change: tracebacks no longer show a separate comprehension frame, and locals() inside one also lists the enclosing function's names.",
       topic="comprehensions", level=4),
]
