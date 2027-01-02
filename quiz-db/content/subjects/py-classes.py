from helpers import mcq, tf, out, fill, lesson

SUBJECT = "py-classes"

TOPICS = [
    ("class-instance", "Class vs instance, __init__ and self"),
    ("attributes", "Instance vs class attributes"),
    ("methods", "Methods, @classmethod, @staticmethod"),
    ("property-encapsulation", "@property and encapsulation (_x, __x)"),
    ("inheritance", "Inheritance, super() and MRO"),
    ("dunder", "Dunder (special) methods"),
    ("dataclasses", "Dataclasses"),
    ("duck-typing", "Duck typing, protocols and ABCs"),
    ("composition", "Composition vs inheritance"),
    ("internals", "__slots__ and descriptors"),
    ("nn-module", "The nn.Module pattern"),
    ("iteration", "Making classes iterable: __iter__ and __next__"),
    ("copying", "Identity, aliasing and copying objects"),
]

LESSONS = {
    "class-instance": lesson(
        "A class is a blueprint and an instance is one object built from it. Once this is clear, "
        "you can read any model, dataset or config class.",
        ["Calling the class like a function, `Point(2, 3)`, creates a new object and then runs "
         "`__init__` on it to fill in its data. There is no `new` keyword.",
         "`self` is the object the method was called on. It must be the first parameter of every "
         "regular method, and Python passes it for you.",
         "Each instance keeps its own values for whatever `__init__` stores on `self`, so changing "
         "one object does not touch another.",
         "Inside a method, data on the object is read as `self.name`. A bare `name` is only a "
         "parameter of `__init__`, and it is gone once `__init__` returns.",
         "`Point` without parentheses is the class itself, not an instance. `type(p).__name__` "
         "gives an object's class name as a string."],
        example="""
class Dog:
    def __init__(self, name):
        self.name = name
    def greet(self):
        return "hi " + self.name

a = Dog("Rex")
b = Dog("Bo")
a.name = "Max"
print(a.greet())           # hi Max
print(b.name)              # Bo
print(type(a).__name__)    # Dog
""",
        trap="Leaving `self` out of a method definition (`def hi():`) breaks the call `obj.hi()` "
             "with `TypeError: takes 0 positional arguments but 1 was given`, because Python still "
             "passes the object."),
    "attributes": lesson(
        "Some data belongs to one object and some is shared by the whole class. Mixing the two up "
        "causes bugs where objects seem to change each other.",
        ["An instance attribute is set on `self`, usually in `__init__`, and belongs to one object. "
         "A class attribute is written in the class body and exists once, shared by all instances.",
         "Reading `obj.x` looks on the instance first and then on the class, so a class attribute "
         "can be read through `self.x`, through any instance or through the class name.",
         "Assigning through an instance (`a.n = 5`) creates an instance attribute that hides the "
         "class one for `a` only. The class value is unchanged, and `del a.n` uncovers it again.",
         "To change the shared value, assign through the class, as in `User.count += 1`.",
         "An ordinary object accepts new attributes at any time, so a typo in an assignment "
         "silently creates a new attribute, while reading a name that does not exist raises "
         "`AttributeError`."],
        example="""
class C:
    n = 0
    items = []           # one list for every C

a, b = C(), C()
a.n = 5                  # new attribute on a only
print(C.n, a.n, b.n)     # 0 5 0
a.items.append("x")      # changes the shared list
print(b.items)           # ['x']
del a.n
print(a.n)               # 0
""",
        trap="A mutable class attribute such as `layers = []` is one list shared by every instance, "
             "so appending through one object shows up in all of them. Create per-object lists in "
             "`__init__` with `self.layers = []`."),
    "methods": lesson(
        "Methods are the functions that live in a class. Knowing the three kinds tells you what "
        "each one can reach: the object, the class, or neither.",
        ["A method is a function defined in a class. `d.bark()` is shorthand for `Dog.bark(d)`, "
         "which is how the object arrives as `self`.",
         "An instance method reads or changes the object's data through `self`, and calls other "
         "methods of the same object as `self.other()`.",
         "`@classmethod` receives the class as `cls` instead of an object. It is the usual way to "
         "write an alternative constructor such as `Config.from_json(path)`.",
         "`cls` is whichever class the call was made on, so `cls(...)` inside a classmethod builds "
         "a subclass object when the method is called on a subclass.",
         "`@staticmethod` receives neither `self` nor `cls`. It is a plain helper function kept in "
         "the class namespace, and it can be called on the class or on an instance."],
        example="""
class Temp:
    def __init__(self, c):
        self.c = c
    @classmethod
    def from_k(cls, k):          # alternative constructor
        return cls(k - 273)
    @staticmethod
    def is_hot(c):               # needs no self or cls
        return c > 35

t = Temp.from_k(313)
print(t.c, Temp.is_hot(t.c))     # 40 True
""",
        trap="Calling an instance method on the class, `Model.predict([1])`, binds nothing: the "
             "list becomes `self` and `x` is missing, so you get a `TypeError`. Create the object "
             "first: `Model().predict([1])`."),
    "property-encapsulation": lesson(
        "A property lets callers write `c.area` while code runs behind it, and underscores signal "
        "what is internal. Together they are how Python hides details without a `private` keyword.",
        ["`@property` turns a method into something read like an attribute, with no parentheses. "
         "It runs on every read, so the value always reflects the current data.",
         "A property with no setter is read-only: assigning to it raises `AttributeError`.",
         "A setter is a second method with the same name, decorated `@name.setter`. It runs on "
         "`obj.name = value` and is the place to validate, keeping the real value in `self._name`.",
         "One leading underscore (`_balance`) means internal by convention only. Python does not "
         "stop anyone from reading or changing it.",
         "Two leading underscores (`__balance`) are name-mangled: inside class `Account` the "
         "attribute is stored as `_Account__balance`, so `a.__balance` from outside raises "
         "`AttributeError`."],
        example="""
class Temp:
    def __init__(self, c):
        self._c = c
    @property
    def c(self):
        return self._c
    @c.setter
    def c(self, v):
        self._c = max(v, -273)   # never below -273
t = Temp(20)
t.c = -500                       # runs the setter
print(t.c)                       # -273
""",
        trap="A property is read without parentheses. `c.area()` first gets the value, say 12, and "
             "then tries to call it, which fails with `TypeError: 'int' object is not callable`."),
    "inheritance": lesson(
        "Inheritance lets a new class reuse and adjust an existing one. Every PyTorch model does "
        "this with `class Net(nn.Module)`.",
        ["`class Dog(Animal):` makes `Dog` a subclass (child) of `Animal`. It gets all of Animal's "
         "methods, including `__init__` if it defines none, and it can add new ones.",
         "Overriding means defining a method with the same name in the child. The child's version "
         "is found first for the child's objects.",
         "`super().method(...)` calls the parent's version, so you can extend behaviour instead of "
         "copying it.",
         "When the child defines its own `__init__`, Python does not run the parent's for you. "
         "Call `super().__init__(...)` so the parent's attributes get set.",
         "`isinstance(obj, Animal)` is True for objects of subclasses too, and "
         "`issubclass(Dog, Animal)` asks the same about classes. `Dog.__mro__` shows the order in "
         "which classes are searched."],
        example="""
class Animal:
    def __init__(self, name):
        self.name = name
    def speak(self):
        return "..."
class Dog(Animal):
    def __init__(self, name, age):
        super().__init__(name)    # sets self.name
        self.age = age
d = Dog("Rex", 3)
print(d.name, d.age, d.speak())   # Rex 3 ...
print(isinstance(d, Animal))      # True
""",
        trap="If a child `__init__` forgets `super().__init__()`, creating the object still works. "
             "The `AttributeError` comes later, at the first line that reads an attribute the "
             "parent would have set."),
    "dunder": lesson(
        "Dunder methods (double underscore, like `__len__`) plug your class into Python's own "
        "syntax: `len(x)`, `print(x)`, `x[i]`, `x == y` and `x(...)`.",
        ["You define dunder methods but rarely call them yourself: `len(obj)` calls `__len__`, "
         "`obj[i]` calls `__getitem__`, `a + b` calls `__add__` and `obj(x)` calls `__call__`.",
         "`print(obj)` uses `__str__`, the text meant for people. `__repr__` is the text meant for "
         "developers, used by the REPL and for items shown inside a list.",
         "If only `__repr__` exists, `print` uses it too, so write `__repr__` first. With neither, "
         "you see something like `<__main__.User object at 0x...>`.",
         "`sorted`, `min` and `max` compare with `<`, which calls `__lt__`. Without it, sorting "
         "your objects raises `TypeError` unless you pass `key=`.",
         "`x in obj` calls `__contains__`, and `with obj:` calls `__enter__` at the start and "
         "`__exit__` at the end, even if the block raised an error."],
        example="""
class Data:
    def __init__(self, rows):
        self.rows = rows
    def __len__(self):
        return len(self.rows)
    def __getitem__(self, i):
        return self.rows[i]
    def __repr__(self):
        return f"Data({len(self)} rows)"
d = Data([10, 20, 30])
print(len(d), d[1], d, [d])
# 3 20 Data(3 rows) [Data(3 rows)]
""",
        trap="Two objects with the same fields compare `==` False unless the class defines "
             "`__eq__`, because the default compares identity. Defining `__eq__` alone also makes "
             "the objects unhashable, so they cannot go in a set until you add `__hash__`."),
    "dataclasses": lesson(
        "A dataclass is a class that mainly holds data, such as a training config. One decorator "
        "writes the repetitive methods for you.",
        ["`@dataclass` treats the annotated lines in the class body (`lr: float`) as fields and "
         "generates `__init__`, a readable `__repr__` and `__eq__` from them.",
         "A field with a default (`epochs: int = 10`) becomes an optional parameter. Fields without "
         "a default must come before fields with one.",
         "The generated `__eq__` compares fields, so two instances with equal fields are `==`. "
         "Comparing with `<` works only if you pass `order=True`.",
         "Annotations are not checked at runtime, so `Config(lr=\"fast\")` is stored as given. A "
         "line with no annotation (`lr = 0.01`) is an ordinary class attribute, not a field.",
         "`asdict(obj)` turns an instance into a dict for logging, `replace(obj, lr=0.01)` makes a "
         "changed copy, and `frozen=True` blocks assignment after creation."],
        example="""
from dataclasses import dataclass, field, asdict

@dataclass
class Config:
    lr: float = 0.01
    epochs: int = 10
    tags: list = field(default_factory=list)

c = Config(epochs=5)
print(c)   # Config(lr=0.01, epochs=5, tags=[])
print(c == Config(epochs=5))      # True
print(asdict(c)["epochs"])        # 5
""",
        trap="A mutable default such as `tags: list = []` raises `ValueError` when the class is "
             "defined. Write `tags: list = field(default_factory=list)` so each instance gets its "
             "own fresh list."),
    "duck-typing": lesson(
        "Python cares about what an object can do, not which class it is. This is why your own "
        "class can stand in for a file, a dataset or a scikit-learn estimator.",
        ["Duck typing means code works with any object that has the methods it uses: a function "
         "that calls `src.read()` accepts a real file, an `io.StringIO` or a fake object in a test.",
         "No shared base class or interface is needed. Two unrelated classes that both have a "
         "`speak` method can be used in the same loop.",
         "The check happens only when the method is used. A wrong object fails at that line with "
         "`AttributeError`, or with `TypeError` when `len()` or `for` needs a dunder method that "
         "is missing.",
         "Type hints such as `x: list` are not enforced when the program runs. Tools like mypy "
         "and your editor read them to warn you earlier.",
         "The usual style is EAFP: try the operation and handle the exception, instead of checking "
         "first. For an enforced contract, an abstract base class refuses to create objects that "
         "lack an abstract method."],
        example="""
class Dog:
    def speak(self):
        return "woof"
class Robot:
    def speak(self):
        return "beep"
for thing in [Dog(), Robot()]:
    print(thing.speak())       # woof, then beep
try:
    len(Dog())                 # Dog has no __len__
except TypeError as e:
    print(e)   # object of type 'Dog' has no len()
""",
        trap="A type hint does not protect you: `def fit(x: list)` accepts a tuple or a string "
             "without complaint. The mistake shows up later, at the first line that uses "
             "something the object does not have."),
    "composition": lesson(
        "There are two ways to reuse code: be a kind of something (inheritance) or hold something "
        "(composition). Choosing well keeps classes small and easy to test.",
        ["Composition is a has-a relationship: the object stores another object in an attribute, "
         "as in `self.engine = engine`, and uses it through that attribute.",
         "Inheritance is an is-a relationship. Use it only when the child can stand in for the "
         "parent everywhere and keeps the same contract.",
         "Passing parts in through `__init__` makes them swappable: a `Trainer` that is given its "
         "logger or loss can take a fake logger in a test or a new loss, with no change to its code.",
         "Inheriting only to borrow a method exposes the parent's whole API. A `Logger(list)` also "
         "gets `sort`, `clear` and `pop`, which callers can use to damage the log.",
         "Forwarding work to a held object, as in `self.logger.log(msg)`, is called delegation."],
        example="""
class Logger:
    def log(self, msg):
        print("[log]", msg)

class Trainer:
    def __init__(self, logger):
        self.logger = logger          # has-a
    def fit(self):
        self.logger.log("epoch 1")    # delegates

Trainer(Logger()).fit()               # [log] epoch 1
""",
        trap="Inheriting from several helper classes to collect their features, such as a `Trainer` "
             "that is a Model, an Optimizer and a Logger at once, mixes unrelated APIs into one "
             "class. Hold each part as an attribute instead."),
    "internals": lesson(
        "Normally every object stores its attributes in its own dict. `__slots__` and descriptors "
        "are the two tools that change how attributes are stored and looked up.",
        ["An ordinary instance keeps its attributes in `obj.__dict__`, which is why you can add "
         "a new attribute at any time.",
         "`__slots__ = ('x', 'y')` in the class body fixes the allowed attribute names. Instances "
         "then have no `__dict__`, which saves memory when you create millions of small objects.",
         "A descriptor is an object stored on the class that defines `__get__`, and maybe "
         "`__set__`. Python calls it whenever that attribute is accessed on an instance. "
         "`property` works this way.",
         "A data descriptor, one that defines `__set__`, wins over the instance `__dict__`. One "
         "with only `__get__` loses to an instance attribute of the same name.",
         "`functools.cached_property` has no `__set__`: it computes once, saves the result in the "
         "instance `__dict__`, and later reads find that saved value first."],
        example="""
class P:
    __slots__ = ("x", "y")
    def __init__(self, x, y):
        self.x, self.y = x, y

p = P(1, 2)
print(hasattr(p, "__dict__"))     # False
try:
    p.z = 3                       # not in __slots__
except AttributeError:
    print("z was refused")        # z was refused
""",
        trap="A class with `__slots__` cannot take new attributes: `p.z = 3` raises "
             "`AttributeError` because there is no `__dict__` to put `z` in. List every attribute "
             "the class needs in `__slots__`."),
    "nn-module": lesson(
        "Every PyTorch model is a class that inherits from `nn.Module`. The pattern is always the "
        "same, so learning it once lets you read any model.",
        ["Create the layers in `__init__`, after calling `super().__init__()`, and write how the "
         "input becomes the output in `forward(self, x)`.",
         "Assigning a layer to `self` registers it. That is how `model.parameters()`, "
         "`model.to(device)` and `state_dict()` find its weights without any extra code from you.",
         "Run the model with `model(x)`, not `model.forward(x)`. `nn.Module` defines `__call__`, "
         "which runs any hooks and calls your `forward`.",
         "Parameters are named by attribute path, such as `fc.weight` and `fc.bias`. These names "
         "are the `state_dict` keys, so renaming an attribute breaks loading an old checkpoint.",
         "A map-style `Dataset` is the same idea for data: `__len__` returns the number of "
         "samples and `__getitem__(i)` returns one sample. The `DataLoader` builds the batches."],
        example="""
import torch
import torch.nn as nn
class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc = nn.Linear(4, 2)
    def forward(self, x):
        return self.fc(x)
torch.manual_seed(0)
net = Net()
print(net(torch.ones(3, 4)).shape)  # torch.Size([3, 2])
print(sum(p.numel() for p in net.parameters()))  # 10
""",
        trap="A plain tensor stored as `self.mask = torch.ones(3)` is not a parameter or a buffer, "
             "so `model.to('cuda')` leaves it on the CPU and it is not saved in `state_dict()`. "
             "Use `self.register_buffer('mask', ...)` for such tensors."),
    "iteration": lesson(
        "A `for` loop works on any object that follows the iteration protocol. Two small methods "
        "let your own class, such as a batch loader, be looped over.",
        ["An iterable is anything a `for` loop can go over: a list, a string, a dict, a "
         "DataLoader. Your class becomes iterable by defining `__iter__`.",
         "`for x in obj` first calls `obj.__iter__()` to get an iterator, then calls `__next__` on "
         "that iterator for each item.",
         "An iterator returns one item per `__next__` call and raises `StopIteration` when nothing "
         "is left. The `for` loop catches that and ends.",
         "The easiest `__iter__` is a generator, a function written with `yield`. Every new loop "
         "then gets a fresh generator, so the object can be looped over again.",
         "An iterator's own `__iter__` returns itself, so `iter(it) is it`. That is why a "
         "generator, like any iterator, is used up after one pass."],
        example="""
class Countdown:
    def __init__(self, n):
        self.n = n
    def __iter__(self):
        for i in range(self.n, 0, -1):
            yield i

c = Countdown(3)
print(list(c), list(c))           # [3, 2, 1] [3, 2, 1]
it = iter(c)
print(next(it), iter(it) is it)   # 3 True
print(list(it), list(it))         # [2, 1] []
""",
        trap="An object whose `__iter__` returns `self` is a one-shot iterator: the first loop uses "
             "it up and a second loop silently gets nothing. Have `__iter__` return a fresh "
             "iterator, most simply by writing it with `yield`."),
    "copying": lesson(
        "Assignment in Python never copies an object. Knowing when two names share one object, and "
        "how to make a real copy, prevents data that changes behind your back.",
        ["`b = a` gives the same object a second name, so a change made through `b` is visible "
         "through `a`.",
         "`a is b` asks whether both names point to the very same object. `a == b` asks whether "
         "the values are equal, which for your own classes depends on `__eq__`.",
         "`copy.copy(obj)` makes a shallow copy: a new outer object whose attributes still point "
         "to the same inner lists and dicts.",
         "`copy.deepcopy(obj)` copies all the way down, so the result shares nothing mutable with "
         "the original. Use it to keep a snapshot of a model or its weights.",
         "A method that returns an internal list hands out a live reference. Return a copy such as "
         "`list(self._items)` if callers must not change the object's state."],
        example="""
import copy

class Run:
    def __init__(self):
        self.cfg = {"lr": 0.1}

a = Run()
same, shallow, deep = a, copy.copy(a), copy.deepcopy(a)
shallow.cfg["lr"] = 0.5           # inner dict is shared
print(same is a, shallow is a)    # True False
print(a.cfg["lr"], deep.cfg["lr"])   # 0.5 0.1
""",
        trap="`copy.copy(obj)` does not protect inner lists and dicts: both copies still share "
             "them, so a change through one shows in the other. Use `copy.deepcopy` when the "
             "object holds mutable data."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ L1
    out('class Point:\n    def __init__(self, x, y):\n        self.x = x\n        self.y = y\n\np = Point(2, 3)\nprint(p.x + p.y)',
        ["5", "23", "(2, 3)", "TypeError"], 0,
        "__init__ stored both numbers on the object.",
        "Point(2, 3) runs __init__, which saves x=2 and y=3 on p. p.x + p.y is 5.",
        topic="class-instance", level=1),
    mcq("When does `__init__` run?",
        ["Each time you create an object, e.g. Point(2, 3)",
         "Each time you call a method, e.g. p.move(2, 3)",
         "Once, when Python reads the class definition",
         "Once, when the first object of the class is made"], 0,
        "It's Python's constructor.",
        "Calling the class creates a fresh object and immediately runs __init__ on it to fill in its data.",
        analogy="Like a Java/TypeScript constructor, but always named __init__.",
        topic="class-instance", level=1),
    out('class Dog:\n    def __init__(self, name):\n        self.name = name\n\na = Dog("Rex")\nb = Dog("Bo")\na.name = "Max"\nprint(b.name)',
        ["Bo", "Max", "Rex", "AttributeError"], 0,
        "How many separate `name` values exist here?",
        "Each instance has its own name. Changing a.name doesn't touch b.",
        diagram="Dog (class)\n  |-- a: name='Rex' -> 'Max'\n  `-- b: name='Bo'",
        topic="class-instance", level=1),
    out('class Greeter:\n    def hi():\n        return "hi"\n\nprint(Greeter().hi())',
        ["TypeError", "hi", "NameError", "None"], 0,
        "How many arguments does `Greeter().hi()` really pass to `hi`?",
        "obj.hi() is really Greeter.hi(obj), but hi takes no parameters, so: TypeError: takes 0 positional arguments but 1 was given. "
        "Add self: def hi(self).",
        topic="class-instance", level=1),
    fill("By convention, the first parameter of every regular method (the object itself) is named `_____`.", "self",
         "Java and JavaScript call it `this`.",
         "Python passes the instance as the first argument; everyone names it self.",
         topic="class-instance", level=1),
    tf("In Python you need the `new` keyword to create an object: `p = new Point(2, 3)`.", False,
       "How do you call a class to get an object?",
       "You just call the class like a function: p = Point(2, 3).",
       topic="class-instance", level=1),
    out('class Cart:\n    def __init__(self):\n        self.items = []\n    def add(self, item):\n        self.items.append(item)\n'
        '    def count(self):\n        return len(self.items)\n\nc = Cart()\nc.add("pen")\nc.add("book")\nprint(c.count())',
        ["2", "0", "1", "['pen', 'book']"], 0,
        "What does each `add` call change on `c`?",
        "Methods read and change the object's data through self. Two adds, so count() returns 2.",
        topic="methods", level=1),
    out('class Dog:\n    species = "canine"\n\nprint(Dog.species, Dog().species)',
        ["canine canine", "canine AttributeError", "AttributeError", "Dog canine"], 0,
        "Where is `species` defined, and who can see it from there?",
        "species is a class attribute: readable from the class and from any instance.",
        topic="attributes", level=1),
    mcq("What is the difference between `self.name = name` in `__init__` and `species = \"canine\"` in the class body?",
        ["self.name is one per object; species is shared by the class",
         "self.name is shared by the class; species is one per object",
         "self.name is public; species is private to the class",
         "self.name can change later; species is a constant"], 0,
        "One is written on `self`, the other on the class.",
        "Instance attributes live on each object. Class attributes live once on the class and every instance can read them.",
        analogy="Class attribute = a static field in Java.",
        topic="attributes", level=1),
    mcq("A class has an attribute named `_balance` (one leading underscore). What does the underscore mean?",
        ["Internal by convention: outside code can still read it",
         "Private by rule: outside code gets an AttributeError",
         "Constant by convention: nobody should assign it again",
         "Protected by rule: only subclasses are able to read it"], 0,
        "Does Python have a private keyword?",
        "A single underscore is only a signal to other developers. obj._balance still works. Python has no private keyword.",
        topic="property-encapsulation", level=1),
    out('class Animal:\n    def speak(self):\n        return "..."\n\nclass Dog(Animal):\n    pass\n\nprint(Dog().speak())',
        ["...", "AttributeError", "None", "Dog"], 0,
        "Dog doesn't define speak. Where does Python look next?",
        "Dog inherits from Animal, so Dog().speak() finds Animal.speak.",
        topic="inheritance", level=1),
    out('class Animal:\n    def speak(self):\n        return "..."\n\nclass Dog(Animal):\n    def speak(self):\n        return "woof"\n\nprint(Dog().speak())',
        ["woof", "...", "...woof", "AttributeError"], 0,
        "Which class's `speak` does Python find first?",
        "Dog overrides speak, and Python uses the child's version first.",
        topic="inheritance", level=1),
    mcq("How do you say 'Dog inherits from Animal' in Python?",
        ["class Dog(Animal):", "class Dog extends Animal:", "class Dog : Animal", "class Dog inherits Animal:"], 0,
        "It looks a little like passing an argument.",
        "Python puts the parent class in parentheses after the class name. There is no extends keyword.",
        topic="inheritance", level=1),
    out('class Animal:\n    pass\n\nclass Dog(Animal):\n    pass\n\nprint(isinstance(Dog(), Animal))',
        ["True", "False", "Dog", "TypeError"], 0,
        "Is every Dog also an Animal?",
        "isinstance checks the whole family tree, so a Dog counts as an Animal too.",
        topic="inheritance", level=1),
    mcq("What are 'dunder' methods like `__init__` and `__len__`?",
        ["Special methods that Python calls for you, e.g. for len(x)",
         "Private methods that only the class itself may call",
         "Special methods that a subclass is not able to override",
         "Old methods that are kept so Python 2 code still runs"], 0,
        "Dunder = double underscore.",
        "Dunder (magic) methods hook your class into Python's syntax: __init__ for creation, __len__ for len(), __str__ for print, and so on. For example, len(x) calls x.__len__().",
        topic="dunder", level=1),
    out('class Batch:\n    def __len__(self):\n        return 32\n\nprint(len(Batch()))',
        ["32", "1", "TypeError", "0"], 0,
        "What does `len()` call on the object?",
        "len() calls the object's __len__ method, which returns 32.",
        topic="dunder", level=1),
    out('class User:\n    def __init__(self, name):\n        self.name = name\n    def __str__(self):\n        return "User: " + self.name\n\nprint(User("ravi"))',
        ["User: ravi", "ravi", "<User object>", "User"], 0,
        "print looks for one particular dunder method.",
        "print() calls __str__ to get a readable string. Without it you'd see something like <__main__.User object at 0x...>.",
        topic="dunder", level=1),
    out('from dataclasses import dataclass\n\n@dataclass\nclass Point:\n    x: int\n    y: int\n\nprint(Point(1, 2))',
        ["Point(x=1, y=2)", "<Point object>", "(1, 2)", "TypeError"], 0,
        "@dataclass writes some methods for you.",
        "@dataclass generates __init__ and a readable __repr__ from the annotated fields, so you get Point(x=1, y=2) for free.",
        analogy="Like a Java record or a Lombok @Data class.",
        topic="dataclasses", level=1),
    mcq("What does 'duck typing' mean in Python?",
        ["An object is usable if it has the methods you need",
         "An object is usable if it inherits from the right class",
         "A variable's type is declared once and then checked",
         "A value is converted to the type an operation needs"], 0,
        "'If it walks like a duck and quacks like a duck...'",
        "Python checks behaviour at the moment of use: anything with .read() can be treated like a file, anything with __len__ works with len().",
        analogy="Like JavaScript: you call obj.render() without checking what class obj is.",
        topic="duck-typing", level=1),
    mcq("A `Car` holds an `Engine` object in `self.engine`. Which relationship is this?",
        ["Composition: a Car has an Engine",
         "Inheritance: a Car is an Engine",
         "Duck typing: a Car acts like an Engine",
         "Aliasing: a Car is a new name for an Engine"], 0,
        "Has-a or is-a?",
        "Storing another object as an attribute is composition (has-a). Inheritance is for is-a: a Dog is an Animal.",
        topic="composition", level=1),
    mcq("In a PyTorch model class, which method do you write to describe how the input turns into the output?",
        ["forward", "__init__", "predict", "run"], 0,
        "Training has a backward pass. What comes before it?",
        "Layers are created in __init__; the actual computation goes in forward(self, x).",
        topic="nn-module", level=1),

    # ------------------------------------------------------------------ L2
    out('class Model:\n    layers = []\n    def add(self, layer):\n        self.layers.append(layer)\n\na = Model()\nb = Model()\na.add("conv")\nprint(b.layers)',
        ["['conv']", "[]", "AttributeError", "None"], 0,
        "Where does the list actually live?",
        "layers is a class attribute: one list shared by every Model. Appending through a changes the list b sees too. "
        "Create per-object lists in __init__: self.layers = [].",
        diagram="Model.layers ---> [ 'conv' ]\n   ^        ^\n   a        b    (both read the same list)",
        analogy="Like a static List field in Java: one copy for all instances.",
        topic="attributes", level=2),
    out('class C:\n    n = 0\n\na = C()\na.n = 5\nprint(C.n, a.n)',
        ["0 5", "5 5", "0 0", "5 0"], 0,
        "Where does the assignment `a.n = 5` store the value?",
        "a.n = 5 creates an instance attribute on a that hides the class attribute. C.n is still 0.",
        topic="attributes", level=2),
    out('class User:\n    count = 0\n    def __init__(self):\n        User.count += 1\n\nUser()\nUser()\nUser()\nprint(User.count)',
        ["3", "1", "0", "AttributeError"], 0,
        "Is `count` stored once, or once per object?",
        "Writing User.count changes the shared class attribute, so it counts every instance created.",
        topic="attributes", level=2),
    out('class Temp:\n    def __init__(self, c):\n        self.c = c\n\n    @classmethod\n    def from_f(cls, f):\n        return cls((f - 32) * 5 / 9)\n\nprint(Temp.from_f(212).c)',
        ["100.0", "100", "212", "TypeError"], 0,
        "Work out the formula for 212, and mind the type that `/` returns.",
        "A classmethod receives the class as cls; it's the usual way to write alternative constructors. / always gives a float, so 100.0.",
        topic="methods", level=2),
    out('class MathU:\n    @staticmethod\n    def add(a, b):\n        return a + b\n\nprint(MathU.add(2, 3), MathU().add(2, 3))',
        ["5 5", "5 TypeError", "TypeError", "None None"], 0,
        "A staticmethod doesn't receive self or cls.",
        "A staticmethod is a plain function living in the class namespace. It works the same whether called on the class or an instance.",
        topic="methods", level=2),
    mcq("You want `Config.from_json(path)` that returns a new Config, and it should also work for subclasses. Which decorator?",
        ["@classmethod", "@staticmethod", "@property", "No decorator, a normal method"], 0,
        "Which decorator tells the method which class it was called on?",
        "@classmethod passes cls, so SubConfig.from_json(...) builds a SubConfig. A staticmethod would hard-code the class name.",
        topic="methods", level=2),
    out('class Circle:\n    def __init__(self, r):\n        self.r = r\n\n    @property\n    def area(self):\n        return 3 * self.r ** 2\n\nprint(Circle(2).area)',
        ["12", "<bound method>", "TypeError", "36"], 0,
        "What does reading `area` without brackets do here?",
        "area is computed on access. 3 * 2**2 = 12 (** binds tighter than *).",
        analogy="Like a getter in JavaScript: get area() { ... }.",
        topic="property-encapsulation", level=2),
    out('class Circle:\n    def __init__(self, r):\n        self.r = r\n\n    @property\n    def area(self):\n        return 3 * self.r ** 2\n\nc = Circle(2)\nc.area = 50',
        ["AttributeError", "nothing is printed", "TypeError", "ValueError"], 0,
        "Did the class say how to set area?",
        "A property without a setter is read-only, so assigning to it raises AttributeError.",
        topic="property-encapsulation", level=2),
    out('class Circle:\n    def __init__(self, r):\n        self.r = r\n\n    @property\n    def area(self):\n        return 3 * self.r ** 2\n\nprint(Circle(2).area())',
        ["TypeError", "12", "AttributeError", "<bound method>"], 0,
        "What does `Circle(2).area` give before the `()` is applied?",
        "c.area evaluates to 12, and 12() fails with TypeError: 'int' object is not callable. Properties are used without parentheses.",
        topic="property-encapsulation", level=2),
    out('class Account:\n    def __init__(self):\n        self._balance = 0\n\n    @property\n    def balance(self):\n        return self._balance\n\n'
        '    @balance.setter\n    def balance(self, value):\n        if value < 0:\n            raise ValueError("negative")\n        self._balance = value\n\n'
        'a = Account()\na.balance = 50\ntry:\n    a.balance = -5\nexcept ValueError:\n    print("rejected", a.balance)',
        ["rejected 50", "rejected -5", "rejected 0", "ValueError"], 0,
        "The setter runs on every assignment to a.balance.",
        "The first assignment passes validation; the second raises in the setter before changing anything, so the balance stays 50.",
        topic="property-encapsulation", level=2),
    out('class Account:\n    def __init__(self):\n        self.__balance = 100\n\na = Account()\nprint(a.__balance)',
        ["AttributeError", "100", "None", "SyntaxError"], 0,
        "What do two leading underscores do to a name inside a class?",
        "Inside the class, __balance is stored as _Account__balance (name mangling), so a.__balance doesn't exist from outside.",
        topic="property-encapsulation", level=2),
    out('class Base:\n    def __init__(self, name):\n        self.name = name\n\nclass Child(Base):\n    def __init__(self, name, age):\n        super().__init__(name)\n        self.age = age\n\nc = Child("ana", 3)\nprint(c.name, c.age)',
        ["ana 3", "None 3", "AttributeError", "ana None"], 0,
        "super().__init__ runs the parent's setup.",
        "Child first lets Base set name, then sets its own age.",
        topic="inheritance", level=2),
    out('class Base:\n    def __init__(self):\n        self.name = "base"\n\nclass Child(Base):\n    def __init__(self, age):\n        self.age = age\n\nprint(Child(3).name)',
        ["AttributeError", "base", "None", "3"], 0,
        "Which `__init__` methods actually run when `Child(3)` is created?",
        "Child.__init__ never calls super().__init__(), so Base never sets name: AttributeError. "
        "Unlike Java, Python doesn't call the parent constructor for you.",
        topic="inheritance", level=2),
    out('class P:\n    def __repr__(self):\n        return "P(1)"\n    def __str__(self):\n        return "point 1"\n\np = P()\nprint(p)\nprint([p])',
        ["point 1\n[P(1)]", "point 1\n[point 1]", "P(1)\n[P(1)]", "point 1\n['point 1']"], 0,
        "A list shows its items with a different dunder than print uses.",
        "print(p) uses __str__ (for humans). Containers display their items with __repr__ (for developers).",
        topic="dunder", level=2),
    out('class Point:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n\nprint(Point(1, 2) == Point(1, 2))',
        ["False", "True", "TypeError", "None"], 0,
        "Without __eq__, what does == compare?",
        "The default __eq__ compares identity (same object in memory), like == on objects in Java. Two separate objects are not equal.",
        topic="dunder", level=2),
    out('class Dataset:\n    def __init__(self):\n        self.data = [10, 20, 30]\n    def __len__(self):\n        return len(self.data)\n'
        '    def __getitem__(self, i):\n        return self.data[i] * 2\n\nds = Dataset()\nprint(ds[1], len(ds))',
        ["40 3", "20 3", "40 6", "TypeError"], 0,
        "ds[1] calls __getitem__(1).",
        "Square brackets call __getitem__, len calls __len__. This pair is exactly what a PyTorch map-style Dataset needs.",
        topic="dunder", level=2),
    out('class Scale:\n    def __init__(self, k):\n        self.k = k\n    def __call__(self, x):\n        return x * self.k\n\ndouble = Scale(2)\nprint(double(21))',
        ["42", "21", "TypeError", "Scale"], 0,
        "Which dunder makes an object usable like a function?",
        "Defining __call__ lets you write obj(args). PyTorch layers work this way: layer(x).",
        topic="dunder", level=2),
    out('from dataclasses import dataclass\n\n@dataclass\nclass Point:\n    x: int\n    y: int\n\nprint(Point(1, 2) == Point(1, 2))',
        ["True", "False", "TypeError", "None"], 0,
        "@dataclass writes more than just __init__.",
        "Dataclasses generate __eq__ that compares the fields in order, so two points with equal fields are equal.",
        topic="dataclasses", level=2),
    out('from dataclasses import dataclass\n\n@dataclass\nclass Config:\n    lr: float = 0.01\n    epochs: int = 10\n\nprint(Config(epochs=5))',
        ["Config(lr=0.01, epochs=5)", "Config(lr=5, epochs=10)", "Config(epochs=5)", "TypeError"], 0,
        "Which fields does the call leave at their defaults?",
        "Fields with defaults become optional __init__ parameters. epochs=5 overrides one, lr keeps its default.",
        topic="dataclasses", level=2),
    out('class Dog:\n    def speak(self):\n        return "woof"\n\nclass Robot:\n    def speak(self):\n        return "beep"\n\nfor thing in [Dog(), Robot()]:\n    print(thing.speak())',
        ["woof\nbeep", "woof", "TypeError", "beep\nwoof"], 0,
        "The two classes share no parent. Does Python care?",
        "Python only needs each object to have a speak method when it's called. No shared base class or interface is required.",
        topic="duck-typing", level=2),
    out('class Box:\n    pass\n\nprint(len(Box()))',
        ["TypeError", "0", "AttributeError", "1"], 0,
        "len() needs a particular dunder method.",
        "Box has no __len__, so len() raises TypeError: object of type 'Box' has no len().",
        topic="duck-typing", level=2),
    mcq("You need a `Trainer` that uses a model, an optimiser and a logger. Which design is usually best?",
        ["Store the three as attributes: self.model, self.logger, ...",
         "Inherit from all three: class Trainer(Model, Optimizer, Logger)",
         "Inherit from Logger and store the other two as attributes",
         "Keep the three as global variables that Trainer reads"], 0,
        "A trainer HAS a model; it isn't one.",
        "Composition keeps each part swappable and testable (pass in a fake logger). Inheriting from all three mixes unrelated APIs into one class.",
        topic="composition", level=2),
    out('import torch\nimport torch.nn as nn\n\nclass Net(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.fc = nn.Linear(4, 2)\n'
        '    def forward(self, x):\n        return self.fc(x)\n\ntorch.manual_seed(0)\nnet = Net()\nprint(net(torch.zeros(3, 4)).shape)',
        ["torch.Size([3, 2])", "torch.Size([4, 2])", "torch.Size([3, 4])", "torch.Size([2])"], 0,
        "What does each of the two numbers in `Linear(4, 2)` describe?",
        "The batch of 3 rows passes through Linear(4 -> 2), giving shape (3, 2). net(x) calls forward(x) for you.",
        diagram="x: (3, 4) --> Linear(4 -> 2) --> (3, 2)\n   3 rows       per row: 4 in, 2 out",
        topic="nn-module", level=2),
    mcq("Why do PyTorch users write `model(x)` instead of `model.forward(x)`?",
        ["model(x) runs registered hooks as well as forward",
         "model(x) turns off gradients before it runs forward",
         "model(x) moves x to the model's device before forward",
         "model(x) checks the shape of x before it runs forward"], 0,
        "Which dunder method makes model(x) work?",
        "nn.Module defines __call__, which handles hooks around your forward. Calling forward directly skips them.",
        topic="nn-module", level=2),
    tf("Methods defined in a class are shared by all its instances, while the values stored on `self` belong to each instance.", True,
       "Where does the function live, and where does the data live?",
       "Methods are class attributes (one function object); self.x data is per instance. a.f() just passes a as self.",
       topic="class-instance", level=2),

    # ------------------------------------------------------------------ L3
    out('class Bag:\n    def __init__(self, items=[]):\n        self.items = items\n\na = Bag()\nb = Bag()\na.items.append(1)\nprint(b.items)',
        ["[1]", "[]", "None", "AttributeError"], 0,
        "When is the default value [] created?",
        "Default values are evaluated once, when the function is defined, so every Bag() without an argument shares one list. "
        "Use items=None and self.items = items if items is not None else [].",
        topic="attributes", level=3),
    out('class C:\n    x = 1\n    def __init__(self):\n        self.y = 2\n\nprint(C().__dict__)',
        ["{'y': 2}", "{'x': 1, 'y': 2}", "{'x': 1}", "{}"], 0,
        "Where does `x` live: on the class, or on the object?",
        "An instance's __dict__ contains its own attributes. x lives in C.__dict__, and instance lookup falls back to the class.",
        topic="attributes", level=3),
    out('class C:\n    n = 0\n\na = C()\na.n += 1\nprint(C.n, a.n)',
        ["0 1", "1 1", "0 0", "1 0"], 0,
        "a.n += 1 means a.n = a.n + 1. Where does the assignment go?",
        "Reading a.n finds the class's 0, then assigning creates an instance attribute a.n = 1. Integers are immutable, so the class value is untouched "
        "(compare appending to a class list, which mutates the shared object).",
        topic="attributes", level=3),
    out('class Base:\n    @classmethod\n    def create(cls):\n        return cls()\n\nclass Sub(Base):\n    pass\n\nprint(type(Sub.create()).__name__)',
        ["Sub", "Base", "type", "NoneType"], 0,
        "Through which class was `create` called?",
        "Called as Sub.create(), cls is Sub, so it builds a Sub. This is why alternative constructors are classmethods.",
        topic="methods", level=3),
    out('class A:\n    def f(self):\n        return "f"\n\na = A()\nm = a.f\nprint(m.__self__ is a, A.f(a), m())',
        ["True f f", "False f f", "True f TypeError", "TypeError"], 0,
        "a.f is a 'bound method': the function plus the object.",
        "Looking up a.f binds the function to a (stored in m.__self__). Calling m() is the same as A.f(a).",
        topic="methods", level=3),
    out('class C:\n    def __new__(cls):\n        print("new")\n        return super().__new__(cls)\n    def __init__(self):\n        print("init")\n\nC()',
        ["new\ninit", "init\nnew", "init", "new"], 0,
        "One creates the object, the other fills it in.",
        "__new__ creates and returns the instance, then Python calls __init__ on it. You rarely need __new__ (immutable types, singletons).",
        topic="class-instance", level=3),
    out('class A:\n    def who(self):\n        return "A"\nclass B(A):\n    def who(self):\n        return "B"\nclass C(A):\n    def who(self):\n        return "C"\nclass D(B, C):\n    pass\n\n'
        'print(D().who(), [k.__name__ for k in D.__mro__])',
        ["B ['D', 'B', 'C', 'A', 'object']", "C ['D', 'C', 'B', 'A', 'object']", "B ['D', 'B', 'A', 'C', 'object']", "A ['D', 'B', 'C', 'A', 'object']"], 0,
        "Which classes must come before `A` in the search order?",
        "The C3 linearisation puts A after both B and C: D, B, C, A, object. The first who found is B's.",
        diagram="      A\n     / \\\n    B   C\n     \\ /\n      D      MRO: D -> B -> C -> A -> object",
        topic="inheritance", level=3),
    out('class A:\n    def __init__(self):\n        print("A")\nclass B(A):\n    def __init__(self):\n        print("B")\n        super().__init__()\n'
        'class C(A):\n    def __init__(self):\n        print("C")\n        super().__init__()\nclass D(B, C):\n    def __init__(self):\n        print("D")\n        super().__init__()\n\nD()',
        ["D\nB\nC\nA", "D\nB\nA\nC\nA", "D\nB\nA", "D\nC\nB\nA"], 0,
        "Write out the MRO of `D` first.",
        "With cooperative super(), every __init__ runs exactly once in MRO order: D, B, C, A. A runs once, not twice.",
        topic="inheritance", level=3),
    mcq("Why is `isinstance(x, Animal)` usually preferred over `type(x) == Animal`?",
        ["isinstance is also True for a subclass, such as Dog",
         "isinstance is True only for the exact class Animal",
         "type() raises a TypeError when x is None",
         "type() doesn't work on classes that you define yourself"], 0,
        "What does each say for a Dog?",
        "isinstance respects inheritance (substitutability). type(x) == Animal is False for a Dog, which usually breaks subclasses.",
        topic="inheritance", level=3),
    out('class P:\n    def __init__(self, x):\n        self.x = x\n    def __eq__(self, other):\n        return self.x == other.x\n\nprint(len({P(1)}))',
        ["TypeError", "1", "0", "AttributeError"], 0,
        "What happens to __hash__ when you define only __eq__?",
        "Defining __eq__ without __hash__ sets __hash__ to None, so instances are unhashable and can't go in a set or be dict keys.",
        topic="dunder", level=3),
    out('class Vec:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n    def __add__(self, o):\n        return Vec(self.x + o.x, self.y + o.y)\n'
        '    def __repr__(self):\n        return f"Vec({self.x}, {self.y})"\n\nprint(Vec(1, 2) + Vec(3, 4))',
        ["Vec(4, 6)", "Vec(1, 2, 3, 4)", "TypeError", "<Vec object>"], 0,
        "a + b calls a.__add__(b).",
        "Operator overloading: + calls __add__, which returns a new Vec. print falls back to __repr__ because there is no __str__.",
        topic="dunder", level=3),
    out('class P:\n    def __init__(self, x):\n        self.x = x\n    def __eq__(self, other):\n        if not isinstance(other, P):\n            return NotImplemented\n'
        '        return self.x == other.x\n\nprint(P(1) == P(1), P(1) == 1)',
        ["True False", "True TypeError", "True NotImplemented", "False False"], 0,
        "What does Python do when a comparison returns `NotImplemented`?",
        "Returning NotImplemented lets Python try int's __eq__ and finally fall back to identity, giving False instead of crashing on other.x.",
        topic="dunder", level=3),
    out('class Dataset:\n    def __init__(self):\n        self.data = [10, 20, 30]\n    def __getitem__(self, i):\n        return self.data[i] * 2\n\nprint(list(Dataset()))',
        ["[20, 40, 60]", "TypeError", "[10, 20, 30]", "IndexError"], 0,
        "There's no __iter__. Python has an older fallback.",
        "Without __iter__, iteration calls __getitem__(0), (1), (2)... until IndexError, which ends the loop quietly.",
        topic="dunder", level=3),
    out('class Batch:\n    def __init__(self, items):\n        self.items = items\n    def __len__(self):\n        return len(self.items)\n\nprint(bool(Batch([])), bool(Batch([1])))',
        ["False True", "True True", "False False", "TypeError"], 0,
        "With no __bool__, truthiness falls back to another dunder.",
        "If __bool__ is missing, Python uses __len__: length 0 is falsy. So `if batch:` means 'not empty'.",
        topic="dunder", level=3),
    out('from dataclasses import dataclass\n\n@dataclass\nclass Run:\n    tags: list = []',
        ["ValueError", "nothing is printed", "TypeError", "AttributeError"], 0,
        "What would every instance share if `[]` were accepted as written?",
        "@dataclass refuses list, dict and set defaults (ValueError: mutable default ... use default_factory) to stop instances sharing one list.",
        topic="dataclasses", level=3),
    out('from dataclasses import dataclass, field\n\n@dataclass\nclass Run:\n    tags: list = field(default_factory=list)\n\na = Run()\nb = Run()\na.tags.append("baseline")\nprint(b.tags)',
        ["[]", "['baseline']", "None", "ValueError"], 0,
        "When is `list` called here: once, or for each object?",
        "field(default_factory=list) calls list() per instance, so each Run gets its own list.",
        topic="dataclasses", level=3),
    out('from dataclasses import dataclass\n\n@dataclass(frozen=True)\nclass Point:\n    x: int\n\np = Point(1)\ntry:\n    p.x = 2\nexcept Exception as e:\n    print(type(e).__name__)',
        ["FrozenInstanceError", "AttributeError", "TypeError", "nothing is printed"], 0,
        "frozen means immutable.",
        "frozen=True makes assignment raise dataclasses.FrozenInstanceError (a subclass of AttributeError). Frozen dataclasses are also hashable.",
        topic="dataclasses", level=3),
    out('from dataclasses import dataclass, field\n\n@dataclass\nclass Split:\n    total: int\n    train_frac: float = 0.8\n    n_train: int = field(init=False)\n\n'
        '    def __post_init__(self):\n        self.n_train = int(self.total * self.train_frac)\n\nprint(Split(1000))',
        ["Split(total=1000, train_frac=0.8, n_train=800)", "Split(total=1000, train_frac=0.8)", "TypeError", "Split(total=1000, n_train=800)"], 0,
        "Which of the generated methods does `init=False` affect?",
        "init=False keeps n_train out of the constructor, __post_init__ computes it, and it still appears in the repr.",
        topic="dataclasses", level=3),
    out('from dataclasses import dataclass\n\n@dataclass\nclass Point:\n    x: int\n\nprint(hash(Point(1)))',
        ["TypeError", "1", "a large integer", "AttributeError"], 0,
        "@dataclass generated __eq__. What does that do to __hash__?",
        "A plain @dataclass has eq=True, which sets __hash__ = None. Use frozen=True (or unsafe_hash=True) to make it hashable.",
        topic="dataclasses", level=3),
    out('from typing import Protocol, runtime_checkable\n\n@runtime_checkable\nclass Sized(Protocol):\n    def __len__(self) -> int: ...\n\n'
        'print(isinstance([1, 2], Sized), isinstance(5, Sized))',
        ["True False", "False False", "TypeError", "True True"], 0,
        "list never inherits from this Sized. Does that matter for a Protocol?",
        "A Protocol is structural: any object with the right methods matches. list has __len__, int doesn't.",
        analogy="Like TypeScript interfaces: shape matters, not the declared class.",
        topic="duck-typing", level=3),
    out('from abc import ABC, abstractmethod\n\nclass Model(ABC):\n    @abstractmethod\n    def predict(self, x): ...\n\nModel()',
        ["TypeError", "nothing is printed", "NotImplementedError", "AttributeError"], 0,
        "What's the point of an abstract class?",
        "A class with unimplemented abstract methods can't be instantiated: TypeError. Subclasses must implement predict first.",
        analogy="Like an abstract class in Java.",
        topic="duck-typing", level=3),
    out('class Account:\n    def __init__(self):\n        self.__balance = 100\n\na = Account()\nprint(a._Account__balance)',
        ["100", "AttributeError", "None", "SyntaxError"], 0,
        "What did name mangling rename the attribute to?",
        "__balance inside class Account is stored as _Account__balance. Mangling avoids name clashes in subclasses; it isn't real privacy.",
        topic="property-encapsulation", level=3),
    mcq("Why do many style guides say 'prefer composition over inheritance'?",
        ["Changing a parent class can silently break its subclasses",
         "Calling an inherited method is far slower than a normal call",
         "Python gives a subclass only some of the parent's methods",
         "Objects of a subclass need twice the memory of other objects"], 0,
        "Think about what happens when the parent class changes.",
        "Inheritance couples you to the whole parent API and its implementation details, so a change in the base class can break subclasses without any error there (the 'fragile base class' problem). Composition depends only on the interface of the part you hold, and each part can be swapped independently.",
        topic="composition", level=3),
    mcq("What is `__slots__ = (\"x\", \"y\")` in a class body for?",
        ["It replaces the per-instance __dict__ to save memory",
         "It makes x and y private to the class's own methods",
         "It makes x and y class attributes shared by all objects",
         "It makes x and y read-only once __init__ has run"], 0,
        "Where does an ordinary object keep its attributes?",
        "Slots replace the per-instance dict with fixed storage for exactly the names you list. That saves memory when you create millions of small objects; side effect: you can't add other attributes.",
        topic="internals", level=3),
    out('import torch.nn as nn\n\nclass Net(nn.Module):\n    def __init__(self):\n        self.fc = nn.Linear(4, 2)\n\nNet()',
        ["AttributeError", "nothing is printed", "TypeError", "RuntimeError"], 0,
        "Something is missing at the top of __init__.",
        "Without super().__init__(), nn.Module's internal registries don't exist yet, so assigning a layer fails: "
        "AttributeError: cannot assign module before Module.__init__() call.",
        topic="nn-module", level=3),
    out('import torch\nimport torch.nn as nn\n\ntorch.manual_seed(0)\nlayer = nn.Linear(4, 2)\nprint(sum(p.numel() for p in layer.parameters()))',
        ["10", "8", "6", "2"], 0,
        "Count the weight matrix and the bias.",
        "The weight is 2x4 = 8 numbers and the bias has 2: 10 parameters.",
        topic="nn-module", level=3),
    out('import torch.nn as nn\n\nclass A(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.layers = [nn.Linear(2, 2), nn.Linear(2, 2)]\n\n'
        'class B(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.layers = nn.ModuleList([nn.Linear(2, 2), nn.Linear(2, 2)])\n\n'
        'print(len(list(A().parameters())), len(list(B().parameters())))',
        ["0 4", "4 4", "2 2", "0 2"], 0,
        "How does `nn.Module` come to know that a layer exists?",
        "A plain Python list is invisible to nn.Module, so A has no parameters: the optimiser won't train them and .to(device) won't move them. "
        "ModuleList registers both layers (weight + bias each = 4 tensors).",
        topic="nn-module", level=3),

    # ------------------------------------------------------------------ L4
    out('class C:\n    def __new__(cls):\n        return 42\n    def __init__(self):\n        print("init")\n\nprint(C())',
        ["42", "init\n42", "init\n<C object>", "TypeError"], 0,
        "What does `__new__` hand back here, and would `__init__` make sense on it?",
        "Python calls __init__ only when __new__ returns an instance of cls. Here it returns an int, so __init__ is skipped and C() is 42.",
        topic="class-instance", level=4),
    out('class C:\n    n = 1\n\na = C()\nC.n = 5\nprint(a.n)',
        ["5", "1", "AttributeError", "None"], 0,
        "Does `a` hold its own `n`?",
        "a has no own n, so every a.n lookup goes to the class at that moment. Changing C.n is visible through all instances (that don't shadow it).",
        topic="attributes", level=4),
    out('class Plugin:\n    registry = []\n    def __init_subclass__(cls, **kwargs):\n        super().__init_subclass__(**kwargs)\n        Plugin.registry.append(cls.__name__)\n\n'
        'class CSVLoader(Plugin):\n    pass\n\nclass JSONLoader(Plugin):\n    pass\n\nprint(Plugin.registry)',
        ["['CSVLoader', 'JSONLoader']", "[]", "['Plugin', 'CSVLoader', 'JSONLoader']", "TypeError"], 0,
        "When is `__init_subclass__` called, and for which classes?",
        "__init_subclass__ is called once per subclass definition, so a base class can auto-register plugins without decorators or metaclasses.",
        topic="methods", level=4),
    out('class A:\n    def hi(self):\n        return "A"\nclass B(A):\n    def hi(self):\n        return "B>" + super().hi()\nclass C(A):\n    def hi(self):\n        return "C>" + super().hi()\n'
        'class D(B, C):\n    def hi(self):\n        return "D>" + super().hi()\n\nprint(D().hi())',
        ["D>B>C>A", "D>B>A", "D>B>A>C>A", "D>C>B>A"], 0,
        "Inside B, does super() mean A?",
        "super() means 'next in the MRO of the actual object' (D, B, C, A). So B's super() goes to C, a class B doesn't even know about.",
        topic="inheritance", level=4),
    out('class A:\n    pass\nclass B(A):\n    pass\nclass C(A, B):\n    pass',
        ["TypeError", "nothing is printed", "RecursionError", "SyntaxError"], 0,
        "Can Python put A both before B (as listed) and after B (B is A's child)?",
        "C3 can't build a consistent order (A must come before B as listed, but after B as B's parent): TypeError: Cannot create a consistent method resolution order.",
        topic="inheritance", level=4),
    out('class A:\n    def __init__(self):\n        self.__x = 1\n\nclass B(A):\n    def get(self):\n        return self.__x\n\nprint(B().get())',
        ["AttributeError", "1", "None", "SyntaxError"], 0,
        "What name does `self.__x` become in `A`, and what in `B`?",
        "In A, self.__x becomes self._A__x. In B, self.__x becomes self._B__x, which doesn't exist. That's the point: subclasses can't clash with it by accident.",
        topic="property-encapsulation", level=4),
    out('class P:\n    def __init__(self, x):\n        self.x = x\n    def __eq__(self, o):\n        return self.x == o.x\n    def __hash__(self):\n        return hash(self.x)\n\n'
        'p = P(1)\ns = {p}\np.x = 2\nprint(p in s, P(1) in s)',
        ["False False", "True True", "True False", "False True"], 0,
        "Which hash was used to file `p`, and which one is used to look it up?",
        "After the mutation p hashes to a different bucket, so p isn't found. P(1) lands in the right bucket but isn't equal (p.x is now 2). "
        "Hash only immutable state.",
        diagram="insert: hash(1) -> bucket 1 holds p\nmutate: p.x = 2\nlookup p:    hash(2) -> bucket 2 (empty)\nlookup P(1): bucket 1 -> p, but p.x != 1",
        topic="dunder", level=4),
    out('class Cfg:\n    lr = 0.1\n    def __getattr__(self, name):\n        return "missing " + name\n\nc = Cfg()\nprint(c.lr, c.epochs)',
        ["0.1 missing epochs", "missing lr missing epochs", "0.1 AttributeError", "AttributeError"], 0,
        "When does Python call `__getattr__`?",
        "__getattr__ is only called when normal lookup fails. __getattribute__ is the one that intercepts every access.",
        topic="dunder", level=4),
    out('class Vec:\n    def __init__(self, x):\n        self.x = x\n    def __add__(self, o):\n        return Vec(self.x + o.x)\n\nprint(sum([Vec(1), Vec(2)]).x)',
        ["TypeError", "3", "AttributeError", "0"], 0,
        "What is the very first addition that `sum` performs?",
        "int.__add__(Vec) returns NotImplemented, so Python tries Vec.__radd__, which doesn't exist: TypeError. "
        "Add `def __radd__(self, o): return self if o == 0 else self + o`, or call sum(vs, start=Vec(0)).",
        topic="dunder", level=4),
    out('from dataclasses import dataclass\n\n@dataclass\nclass Base:\n    name: str = "run"\n\n@dataclass\nclass Child(Base):\n    epochs: int',
        ["TypeError", "nothing is printed", "ValueError", "AttributeError"], 0,
        "In what order would the generated `__init__` list its parameters?",
        "Child's __init__ would be (name='run', epochs), a required parameter after a default one: TypeError: non-default argument 'epochs' follows default argument. "
        "Fix with a default or @dataclass(kw_only=True).",
        topic="dataclasses", level=4),
    mcq("`typing.Protocol` and `abc.ABC` can both describe 'something with a predict method'. What is the key difference?",
        ["A Protocol matches by methods; an ABC by inheritance or registration",
         "A Protocol matches by inheritance or registration; an ABC by methods",
         "A Protocol is checked only at runtime; an ABC only by type checkers",
         "A Protocol may contain method bodies; an ABC only method names"], 0,
        "Does a third-party class have to know about your type?",
        "A Protocol is structural typing: any class with the right methods fits, so you can type existing code (e.g. sklearn estimators) without changing it. An ABC is nominal typing: a class must inherit from it or be registered, but in return it can enforce abstract methods at instantiation. A few built-in ABCs, such as collections.abc.Iterable, are an exception: they also accept any class that has the right method.",
        topic="duck-typing", level=4),
    mcq("`class Square(Rectangle)` overrides `set_width` and `set_height` so that each one changes both sides. Code that does `r.set_width(5); r.set_height(2); assert r.area() == 10` fails for a Square. What principle is broken, and what's the usual fix?",
        ["Liskov substitution; make Square and Rectangle separate classes",
         "Encapsulation; make width and height private in Rectangle",
         "Don't repeat yourself; move both setters into one helper",
         "Single responsibility; move area() out into its own class"], 0,
        "Can a Square be used everywhere a Rectangle is?",
        "Liskov substitution says a subclass must work wherever the parent is expected. A Square ends up 2 x 2 here, because set_height(2) changes the width as well, so it breaks Rectangle's behavioural contract and isn't a true is-a. Separate classes, maybe sharing a Shape interface with area(), avoid the broken substitution.",
        topic="composition", level=4),
    out('class Wrapper:\n    def __init__(self, inner):\n        self._inner = inner\n    def __getattr__(self, name):\n        return getattr(self._inner, name)\n    def append(self, x):\n        self._inner.append(x * 10)\n\n'
        'w = Wrapper([])\nw.append(1)\nprint(w.count(10), len(w._inner))',
        ["1 1", "0 1", "AttributeError", "1 0"], 0,
        "Which of `append` and `count` does `Wrapper` define itself?",
        "append is found on Wrapper and stores 10. count isn't, so __getattr__ forwards it to the list. Delegation like this is composition with a thin proxy. "
        "Note: len(w) would still fail, because dunders are looked up on the type, not via __getattr__.",
        topic="composition", level=4),
    out('class P:\n    __slots__ = ("x",)\n    def __init__(self, x):\n        self.x = x\n\np = P(1)\np.y = 2',
        ["AttributeError", "nothing is printed", "TypeError", "KeyError"], 0,
        "What does `__slots__` leave out of each instance?",
        "With __slots__ there's no per-instance __dict__, so assigning an undeclared attribute raises AttributeError.",
        topic="internals", level=4),
    out('class P:\n    __slots__ = ("x",)\n\nclass Q:\n    pass\n\nprint(hasattr(P(), "__dict__"), hasattr(Q(), "__dict__"))',
        ["False True", "True True", "False False", "True False"], 0,
        "Where would a slotted instance keep a dict?",
        "Slotted instances store attributes in fixed slots (descriptors on the class) and have no __dict__, which is where the memory saving comes from.",
        topic="internals", level=4),
    out('class Positive:\n    def __set_name__(self, owner, name):\n        self.name = "_" + name\n    def __get__(self, obj, objtype=None):\n        return getattr(obj, self.name)\n'
        '    def __set__(self, obj, value):\n        if value <= 0:\n            raise ValueError(self.name)\n        setattr(obj, self.name, value)\n\n'
        'class Opt:\n    lr = Positive()\n\no = Opt()\no.lr = 0.1\ntry:\n    o.lr = -1\nexcept ValueError as e:\n    print("bad", e, o.lr)',
        ["bad _lr 0.1", "bad lr -1", "bad _lr -1", "ValueError"], 0,
        "Positive sits on the class and intercepts o.lr reads and writes.",
        "A descriptor (object with __get__/__set__ as a class attribute) controls attribute access. __set_name__ tells it the field name. "
        "This is how @property, Django model fields and dataclass fields work.",
        topic="internals", level=4),
    out('class Circle:\n    def __init__(self, r):\n        self.r = r\n    @property\n    def area(self):\n        return 3 * self.r ** 2\n\nc = Circle(1)\nc.__dict__["area"] = 99\nprint(c.area)',
        ["3", "99", "AttributeError", "TypeError"], 0,
        "A property is a data descriptor. Who wins: it or the instance dict?",
        "Data descriptors (with __set__ or __delete__, like property) take priority over the instance __dict__, so the property still computes 3.",
        topic="internals", level=4),
    out('from functools import cached_property\n\nclass Data:\n    @cached_property\n    def stats(self):\n        print("computing")\n        return 4\n\nd = Data()\nprint(d.stats)\nprint(d.stats)\nprint("stats" in d.__dict__)',
        ["computing\n4\n4\nTrue", "computing\n4\ncomputing\n4\nFalse", "computing\n4\n4\nFalse", "4\n4\nTrue"], 0,
        "Where could the first result be kept for next time?",
        "The first access computes and stores the result in the instance __dict__. Later lookups find the dict entry first, so it never recomputes.",
        topic="internals", level=4),
    mcq("How does `nn.Module` know that `self.fc = nn.Linear(4, 2)` in your `__init__` is a layer whose parameters must be trained?",
        ["nn.Module's __setattr__ records the layer as you assign it",
         "nn.Module scans the source of __init__ for nn.* calls",
         "nn.Linear adds itself to a global list when it is created",
         "The first call to forward() records the layers it uses"], 0,
        "print(net) lists fc before forward() has ever run. When was it recorded?",
        "Module.__setattr__ checks the type of the value and files Modules and Parameters into internal dicts (_modules, _parameters), which .parameters() walks. That's why super().__init__() must come first and why a plain list of layers is invisible.",
        topic="nn-module", level=4),
    out('import torch\nimport torch.nn as nn\n\nclass Net(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.drop = nn.Dropout(0.5)\n'
        '    def forward(self, x):\n        return self.drop(x)\n\nnet = Net()\nnet.eval()\nprint(net.training, net.drop.training)',
        ["False False", "False True", "True True", "True False"], 0,
        "Does `eval()` affect only the module you call it on?",
        "eval() is train(False), which sets .training on the module and recursively on every registered child, so dropout turns off everywhere.",
        topic="nn-module", level=4),
    out('import torch\nimport torch.nn as nn\n\ntorch.manual_seed(0)\nnet = nn.Linear(2, 2)\ncalls = []\nnet.register_forward_hook(lambda m, inp, out: calls.append(1))\n\n'
        'x = torch.zeros(1, 2)\nnet(x)\nnet.forward(x)\nprint(len(calls))',
        ["1", "2", "0", "TypeError"], 0,
        "The layer is run in two ways here. Do both do the same extra work?",
        "net(x) goes through Module.__call__, which runs forward and then the forward hooks. Calling forward directly bypasses hooks, "
        "which breaks tools built on them (feature extraction, some profilers).",
        topic="nn-module", level=4),

    # ------------------------------------------------------------------ extra concept questions
    tf("The attributes that `__init__` sets on `self` are shared by every object of the class, so changing one object changes them all.", False,
       "How many times does `__init__` run when you create three objects?",
       "Each call to the class runs `__init__` on a brand-new object, so `self.x = ...` creates a separate value for each instance. What is shared is a class attribute, one written directly in the class body.",
       topic="class-instance", level=1),
    fill("The decorator that writes `__init__` and `__repr__` for you from type-annotated fields is `@_____`.", "dataclass",
         "It lives in the dataclasses module.",
         "from dataclasses import dataclass, then put @dataclass above the class.",
         topic="dataclasses", level=1),
    fill("To run the parent class's constructor from a subclass, you write `_____().__init__(...)`.", "super",
         "It is a built-in, usually called with no arguments inside a method.",
         "super().__init__(...) runs the parent's __init__ on the same object.",
         topic="inheritance", level=2),
    mcq("For an instance `d` of class `Dog`, what is `d.bark()` shorthand for?",
        ["Dog.bark(d)", "bark(Dog, d)", "Dog.bark()", "d.bark(Dog)"], 0,
        "Where does self come from?",
        "Python looks up bark on the class and passes the instance as the first argument. That's all self is.",
        diagram="d.bark()\n  -> lookup 'bark' on type(d) = Dog\n  -> Dog.bark(d)     # d becomes self",
        topic="methods", level=2),
    tf("Python enforces privacy: an attribute named `_secret` cannot be read from outside the class.", False,
       "Python's motto: 'we are all consenting adults'.",
       "Single underscore is only a convention. Even __secret is just renamed to _Class__secret, not locked.",
       topic="property-encapsulation", level=2),
    mcq("Which dunder method does `\"cat\" in my_vocab` call on your object?",
        ["__contains__", "__in__", "__getitem__ only", "__has__"], 0,
        "The name describes what the object does: it ___ things.",
        "`x in obj` calls obj.__contains__(x). If it's missing, Python falls back to iterating via __iter__ or __getitem__.",
        topic="dunder", level=2),
    mcq("Which is a good use of inheritance?",
        ["class CSVLoader(BaseLoader), usable wherever a BaseLoader is",
         "class Trainer(Logger), to reuse the log() method of Logger",
         "class Config(dict), to attach training code to a dict",
         "class Model(list), because the model has several layers"], 0,
        "Use the is-a test, and ask whether it is substitutable.",
        "Inheritance fits a true is-a with the same contract. Inheriting just to borrow a method (Trainer from Logger) is better done by holding a logger.",
        topic="composition", level=2),
    mcq("You start with a plain attribute `self.lr`. Later you need validation every time it's set. What does @property buy you?",
        ["Callers keep writing obj.lr = 0.1, and your setter checks it",
         "Callers switch to obj.set_lr(0.1), and that method checks it",
         "Callers keep writing obj.lr = 0.1, and Python checks its type",
         "Callers switch to obj.lr(0.1), and the decorator checks it"], 0,
        "In Java you write getters up front just in case. Why don't Python devs?",
        "Because a property keeps attribute syntax, Python code starts with plain attributes and upgrades to properties only when needed.",
        topic="property-encapsulation", level=3),
    tf("Ideally `__repr__` returns a string that looks like the Python expression that would recreate the object, e.g. `Point(x=1, y=2)`.", True,
       "repr is for developers in a debugger or REPL.",
       "That's the convention (dataclasses follow it). __str__ is the friendly version for end users; when it's missing, print uses __repr__.",
       topic="dunder", level=3),
    fill("The class attribute that holds the method resolution order as a tuple is `ClassName._____`.", "__mro__",
         "It is a double-underscore name.",
         "D.__mro__ (or D.mro()) shows the order Python searches for methods and super() follows.",
         topic="inheritance", level=3),
    mcq("Which two methods must a PyTorch map-style `Dataset` subclass implement so a DataLoader can use it?",
        ["__len__ and __getitem__", "__iter__ and __next__", "forward and __call__", "__init__ and __repr__"], 0,
        "The DataLoader asks 'how many?' and 'give me item i'.",
        "A map-style Dataset is just the sequence protocol: len(ds) and ds[i]. The DataLoader picks indices, calls ds[i], and batches the results.",
        topic="nn-module", level=3),
    mcq("When is a `@staticmethod` a better choice than a module-level function?",
        ["The helper belongs with the class but needs no self or cls",
         "The helper belongs with the class and reads data from self",
         "The helper creates objects of whichever class it is called on",
         "The helper is called so often that its speed matters"], 0,
        "It's about organisation, not capability.",
        "A staticmethod has no access to instance or class; it's namespacing, and it lets a subclass override the helper. It isn't faster than a function. Many Python devs simply use a module function unless grouping really helps.",
        topic="methods", level=3),
    tf("Assigning `obj.__len__ = lambda: 5` on one instance makes `len(obj)` return 5.", False,
       "Where does Python look up special methods for built-in operations?",
       "Implicit dunder lookups (len, +, ==, iteration) go to the type, not the instance dict. You must define __len__ on the class.",
       topic="internals", level=4),
    tf("A plain function defined in a class body is a descriptor: its `__get__` is what turns `a.f` into a bound method with `a` as self.", True,
       "Think about what `a.f` has to add to the plain function.",
       "Accessing a.f calls f.__get__(a, A), which returns a bound method. That is the whole mechanism behind self.",
       topic="internals", level=4),
    # ------------------------------------------------------------------ round 2: L1
    out('class Counter:\n    def __init__(self, start=0):\n        self.n = start\n\nc = Counter()\nd = Counter(10)\nprint(c.n, d.n)',
        ["0 10", "10 10", "0 0", "TypeError"], 0,
        "__init__ can have default values, like any function.",
        "Counter() uses the default start=0; Counter(10) passes 10. Each object stores its own n. "
        "Defaults in __init__ are how configs get sensible values without every caller spelling them out.",
        topic="class-instance", level=1),
    tf("Inside a method, you can call another method of the same object by writing just `other_method()`, without `self.`.", False,
       "Where does Python look for a bare name used inside a method?",
       "A bare name is looked up as a local, enclosing-function, global or built-in name, never on the object, so `other_method()` raises NameError. Write `self.other_method()`: `self` is the object whose method you want.",
       topic="methods", level=1),
    mcq("A class defines neither `__str__` nor `__repr__`. What does `print(obj)` show?",
        ["The class name and an address: <__main__.User object at 0x...>",
         "The class name and its data: User(name='Asha', age=30)",
         "The data as a dictionary: {'name': 'Asha', 'age': 30}",
         "The word None, because the class defines no text to show"], 0,
        "Python has a default it falls back to.",
        "object's default __repr__ shows the module, class name and address. That's why debugging output often looks useless "
        "until you add a __repr__ (or use @dataclass, which writes one).",
        topic="dunder", level=1),
    out('class Animal:\n    def __init__(self, name):\n        self.name = name\n\nclass Dog(Animal):\n    def bark(self):\n        return self.name + " says woof"\n\nprint(Dog("Rex").bark())',
        ["Rex says woof", "AttributeError", "TypeError", "None says woof"], 0,
        "Dog has no __init__ of its own. Which one runs?",
        "A child without __init__ inherits the parent's, so Dog('Rex') runs Animal.__init__ and sets name. "
        "bark is a new method only Dogs have.",
        topic="inheritance", level=1),
    mcq("In a PyTorch model class, where do you create the layers like `nn.Linear(784, 10)`?",
        ["In __init__, stored as attributes on self",
         "In forward, created again on every call",
         "At the top of the file, as global variables",
         "In the class body, as class attributes"], 0,
        "Layers hold weights that must persist between calls.",
        "Layers are created once in __init__, after super().__init__(), so their weights persist and get registered. Creating them in forward would make fresh random weights on every call, so nothing could ever be learned. Globals and class attributes are not registered with the model.",
        topic="nn-module", level=1),
    out('class Box:\n    pass\n\na = Box()\nb = a\nb.label = "x"\nprint(a.label)',
        ["x", "AttributeError", "None", "Box"], 0,
        "How many `Box` objects are created here?",
        "Assignment copies the reference, not the object, so a and b are two names for one Box. A change through b shows up through a.",
        analogy="Same as JavaScript: const b = a; for an object gives you a second pointer, not a clone.",
        diagram="a ---+\n     +--> Box { label: 'x' }\nb ---+",
        topic="copying", level=1),

    # ------------------------------------------------------------------ round 2: L2
    out('import copy\n\nclass Run:\n    def __init__(self):\n        self.tags = []\n\na = Run()\nb = copy.copy(a)\nb.tags.append("v2")\nprint(a.tags)',
        ["['v2']", "[]", "AttributeError", "None"], 0,
        "copy.copy makes a new object, but what about the list inside it?",
        "A shallow copy creates a new Run whose attributes point to the same inner objects, so both share one tags list. "
        "copy.deepcopy(a) would also copy the list.",
        diagram="a.tags ---+\n          +--> [ 'v2' ]   (one list)\nb.tags ---+",
        topic="copying", level=2),
    out('from dataclasses import dataclass\n\n@dataclass\nclass P:\n    x: int\n\na = P(1)\nb = P(1)\nprint(a == b, a is b)',
        ["True False", "True True", "False False", "False True"], 0,
        "What does each of the two operators compare for these objects?",
        "The dataclass __eq__ compares fields, so a == b. They are still two separate objects, so a is b is False. "
        "Use `is` only for identity checks like `x is None`.",
        topic="copying", level=2),
    out('class Batches:\n    def __init__(self, data, size):\n        self.data, self.size = data, size\n    def __iter__(self):\n'
        '        for i in range(0, len(self.data), self.size):\n            yield self.data[i:i + self.size]\n\nprint(list(Batches([1, 2, 3, 4, 5], 2)))',
        ["[[1, 2], [3, 4], [5]]", "[[1, 2], [3, 4]]", "[1, 2, 3, 4, 5]", "TypeError"], 0,
        "An __iter__ written with yield produces one value per loop step.",
        "Writing __iter__ as a generator is the easiest way to make a class loopable. The last slice is shorter, like a final "
        "incomplete batch in a DataLoader (drop_last=False).",
        topic="iteration", level=2),
    fill("A `for` loop over your object first calls the dunder method `_____` to get an iterator.", "__iter__",
         "Think about which built-in turns a list into an iterator.",
         "for x in obj calls iter(obj), which calls obj.__iter__(); then it calls next() on the result until StopIteration.",
         topic="iteration", level=2),
    fill("To get the next item, `next(it)` calls the dunder method `_____` on the iterator.", "__next__",
         "Think about which built-in you call to pull one item.",
         "An iterator implements __next__, returning one item per call and raising StopIteration when it has no more.",
         topic="iteration", level=2),
    out('class Run:\n    def __init__(self, loss):\n        self.loss = loss\n    def __lt__(self, other):\n        return self.loss < other.loss\n'
        '    def __repr__(self):\n        return f"Run({self.loss})"\n\nprint(sorted([Run(0.3), Run(0.1), Run(0.2)]))',
        ["[Run(0.1), Run(0.2), Run(0.3)]", "[Run(0.3), Run(0.1), Run(0.2)]", "TypeError", "[Run(0.3), Run(0.2), Run(0.1)]"], 0,
        "Which comparison does sorting need, and does this class have it?",
        "sorted, min and max use <, which calls __lt__. Defining just __lt__ is enough to sort; functools.total_ordering can fill in the rest.",
        topic="dunder", level=2),
    tf("`sorted()` works on a list of your own objects even if the class defines no comparison methods.", False,
       "How would Python know which object is 'smaller'?",
       "Without __lt__, sorted raises TypeError: '<' not supported between instances. Either define __lt__ or pass a key: "
       "sorted(runs, key=lambda r: r.loss), which is usually simpler.",
       topic="dunder", level=2),
    out('class Cfg:\n    pass\n\nc = Cfg()\nfor k, v in {"lr": 0.1, "epochs": 3}.items():\n    setattr(c, k, v)\nprint(c.lr, getattr(c, "batch", 32), hasattr(c, "batch"))',
        ["0.1 32 False", "0.1 32 True", "0.1 None False", "AttributeError"], 0,
        "Does `getattr` with a default add anything to the object?",
        "setattr(obj, name, value) is obj.name = value with a string name. getattr's default doesn't create the attribute, "
        "so hasattr is still False. This is how config loaders turn a dict into attributes.",
        topic="attributes", level=2),
    out('class User:\n    def __init__(self, name):\n        self.name = name\n    def greet(self):\n        return "hi " + name\n\nprint(User("ana").greet())',
        ["NameError", "hi ana", "AttributeError", "hi name"], 0,
        "Inside a method, how do you reach data stored on the object?",
        "name was a parameter of __init__ and disappeared when it finished. Data on the object must be read as self.name. "
        "Unlike Java's `this`, Python never adds self. for you.",
        topic="class-instance", level=2),
    out('class Base:\n    def describe(self):\n        return "base"\n\nclass Child(Base):\n    def describe(self):\n        return super().describe() + "+child"\n\nprint(Child().describe())',
        ["base+child", "+child", "base", "RecursionError"], 0,
        "What does `super().describe()` return here?",
        "Overriding replaces the parent method, but super().describe() still calls it, so you can extend behaviour instead of copying it.",
        topic="inheritance", level=2),
    out('from dataclasses import dataclass, asdict\n\n@dataclass\nclass Cfg:\n    lr: float = 0.1\n    epochs: int = 3\n\nprint(asdict(Cfg(epochs=5)))',
        ["{'lr': 0.1, 'epochs': 5}", "Cfg(lr=0.1, epochs=5)", "{'epochs': 5}", "[0.1, 5]"], 0,
        "Which fields does the result hold: only the ones you passed, or all of them?",
        "asdict is how you log a config to JSON, MLflow or W&B, or save it next to a checkpoint. It recurses into nested dataclasses too.",
        topic="dataclasses", level=2),
    out('from dataclasses import dataclass, replace\n\n@dataclass(frozen=True)\nclass Cfg:\n    lr: float = 0.1\n    epochs: int = 3\n\na = Cfg()\nb = replace(a, lr=0.01)\nprint(a.lr, b.lr)',
        ["0.1 0.01", "0.01 0.01", "FrozenInstanceError", "0.1 0.1"], 0,
        "Does `replace` change `a`, or build something new?",
        "dataclasses.replace builds a new instance with some fields changed and leaves the original alone. "
        "Ideal for hyperparameter sweeps: one frozen base config, many variants.",
        analogy="Like the spread pattern in JavaScript: const b = {...a, lr: 0.01}.",
        topic="dataclasses", level=2),
    tf("Type hints like `def fit(x: list) -> None` make Python raise a TypeError if you pass a tuple.", False,
       "Who reads type hints: Python at runtime, or your tools?",
       "Hints are not checked at runtime; the tuple is accepted and duck typing decides what happens. mypy, pyright and your IDE "
       "use them. Libraries like pydantic add runtime checks on purpose.",
       analogy="Like TypeScript types erased at compile time: the running JavaScript never sees them.",
       topic="duck-typing", level=2),
    out('class Logger:\n    def log(self, msg):\n        print("[log]", msg)\n\nclass Trainer:\n    def __init__(self, logger):\n        self.logger = logger\n'
        '    def fit(self):\n        self.logger.log("epoch 1")\n\nTrainer(Logger()).fit()',
        ["[log] epoch 1", "epoch 1", "AttributeError", "TypeError"], 0,
        "Trainer doesn't log by itself. It asks the object it holds.",
        "Trainer receives a logger and delegates to it. In a test you can pass a fake logger that records messages, "
        "without touching Trainer's code.",
        analogy="Dependency injection, as in Spring or NestJS: the collaborator is handed in through the constructor.",
        topic="composition", level=2),
    out('class Rect:\n    def __init__(self, w, h):\n        self.w, self.h = w, h\n    @property\n    def area(self):\n        return self.w * self.h\n\nr = Rect(2, 3)\nr.w = 10\nprint(r.area)',
        ["30", "6", "AttributeError", "TypeError"], 0,
        "When does the body of `area` run?",
        "area runs again on each access, so it always reflects the current w and h. Had __init__ stored self.area = w * h, it would "
        "still say 6 after the change.",
        topic="property-encapsulation", level=2),
    out('import torch.nn as nn\n\nclass Net(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.fc1 = nn.Linear(2, 3)\n        self.fc2 = nn.Linear(3, 1)\n\n'
        'print([name for name, _ in Net().named_parameters()])',
        ["['fc1.weight', 'fc1.bias', 'fc2.weight', 'fc2.bias']", "['fc1', 'fc2']", "['weight', 'bias', 'weight', 'bias']", "[]"], 0,
        "How would you tell the two layers' weights apart by name?",
        "named_parameters walks registered submodules and names each tensor attribute.parameter. The same names become the "
        "keys of model.state_dict(), which is why renaming an attribute breaks loading an old checkpoint.",
        topic="nn-module", level=2),

    # ------------------------------------------------------------------ round 2: L3
    out('class Countdown:\n    def __init__(self, n):\n        self.n = n\n    def __iter__(self):\n        return self\n    def __next__(self):\n'
        '        if self.n == 0:\n            raise StopIteration\n        self.n -= 1\n        return self.n + 1\n\nc = Countdown(3)\nprint(list(c), list(c))',
        ["[3, 2, 1] []", "[3, 2, 1] [3, 2, 1]", "[2, 1, 0] []", "TypeError"], 0,
        "What does `__iter__` return, and what is left after the first `list(c)`?",
        "An object that is its own iterator is used up after one pass. A DataLoader instead returns a fresh iterator from __iter__ "
        "each epoch, which is why you can loop over it again and again.",
        diagram="iterable (DataLoader): __iter__ -> NEW iterator each loop\niterator (Countdown):  __iter__ -> self (state shared)\n  pass 1: 3, 2, 1   pass 2: (already at 0) -> []",
        topic="iteration", level=3),
    tf("A class whose `__iter__` is written with `yield` can be looped over many times, getting a fresh iterator each time.", True,
       "What does calling a generator function return?",
       "Each call to a generator function creates a new generator object, so every for loop starts from the beginning. "
       "That makes 'generator __iter__' the simplest way to build a reusable iterable.",
       topic="iteration", level=3),
    out('class Base:\n    unit = "m"\n    @classmethod\n    def label(cls):\n        return cls.unit\n\nclass Feet(Base):\n    unit = "ft"\n\nprint(Base.label(), Feet.label(), Feet().label())',
        ["m ft ft", "m m m", "m ft m", "TypeError"], 0,
        "Which class is `cls` in each of the three calls?",
        "label reads cls.unit, so a subclass changes the result just by overriding the class attribute. Calling through an instance "
        "passes type(instance) as cls.",
        topic="methods", level=3),
    out('class LR:\n    def __init__(self, v):\n        self.value = v\n    @property\n    def value(self):\n        return self._v\n    @value.setter\n    def value(self, v):\n'
        '        if v <= 0:\n            raise ValueError("lr must be > 0")\n        self._v = v\n\nLR(-1)',
        ["ValueError", "nothing is printed", "AttributeError", "TypeError"], 0,
        "What code runs when `__init__` assigns `self.value`?",
        "Assigning through the property in __init__ runs the setter, so the object can't even be created with a bad value. "
        "Writing self._v = v directly in __init__ would skip that check.",
        topic="property-encapsulation", level=3),
    out('class T:\n    @property\n    def value(self):\n        return self.value\n\nT().value',
        ["RecursionError", "None", "AttributeError", "TypeError"], 0,
        "What does self.value do inside the value property?",
        "self.value calls the property again, which calls it again, until RecursionError. The stored data needs a different name, "
        "conventionally self._value.",
        topic="property-encapsulation", level=3),
    out('class Base:\n    def run(self):\n        return "start " + self.step()\n    def step(self):\n        return "base"\n\nclass Child(Base):\n    def step(self):\n        return "child"\n\nprint(Child().run())',
        ["start child", "start base", "AttributeError", "start base child"], 0,
        "Which object is `self` while `run` executes?",
        "self.step() is looked up on the actual object, so the child's override is used even from parent code. "
        "This 'template method' pattern is how nn.Module.__call__ ends up running your forward.",
        analogy="Like a framework base class (React class component, Django view) that calls hooks you override.",
        topic="inheritance", level=3),
    out('class DS:\n    def __getitem__(self, i):\n        return i\n\nprint(DS()[2:5])',
        ["slice(2, 5, None)", "[2, 3, 4]", "TypeError", "2"], 0,
        "What object does Python pass to __getitem__ for the syntax [2:5]?",
        "obj[2:5] calls __getitem__(slice(2, 5, None)). If your Dataset should support slicing, check isinstance(i, slice); "
        "otherwise code like self.data[i] * 2 behaves differently than you expect.",
        topic="dunder", level=3),
    out('class B:\n    def __len__(self):\n        return 2.5\n\nprint(len(B()))',
        ["TypeError", "2.5", "2", "ValueError"], 0,
        "len() has rules about what __len__ may return.",
        "__len__ must return a non-negative int. A float gives TypeError and a negative int gives ValueError. "
        "Use int(...) when the length comes from a calculation like n / batch_size.",
        topic="dunder", level=3),
    out('class V:\n    def __init__(self, x):\n        self.x = x\n    def __add__(self, o):\n        return V(self.x + o.x)\n\na = V(1)\nb = a\na += V(1)\nprint(a.x, b.x, a is b)',
        ["2 1 False", "2 2 True", "1 1 True", "TypeError"], 0,
        "There is no __iadd__, so += falls back to something else.",
        "Without __iadd__, a += x becomes a = a + x: a new V is created and only the name a moves to it. "
        "Lists define __iadd__ and change in place, which is why += on a list shared between names changes both.",
        topic="dunder", level=3),
    out('from dataclasses import dataclass\n\n@dataclass(order=True)\nclass Run:\n    loss: float\n    name: str\n\nprint(sorted([Run(0.3, "b"), Run(0.1, "a")])[0].name)',
        ["a", "b", "TypeError", "Run"], 0,
        "Which field is compared first?",
        "order=True generates <, <=, >, >= that compare (loss, name) in field order, so the lowest loss comes first. "
        "Field order therefore matters: put the main sort key first.",
        topic="dataclasses", level=3),
    out('from dataclasses import dataclass\n\n@dataclass\nclass Cfg:\n    lr: float = 0.1\n    seed = 42\n\nprint(Cfg())',
        ["Cfg(lr=0.1)", "Cfg(lr=0.1, seed=42)", "TypeError", "Cfg(seed=42)"], 0,
        "@dataclass finds fields by looking for one thing in the class body.",
        "Only annotated names become fields. seed has no type hint, so it's a plain class attribute: not in __init__, __repr__ or __eq__, "
        "and Cfg(seed=1) would fail. Write seed: int = 42.",
        topic="dataclasses", level=3),
    out('from dataclasses import dataclass\n\n@dataclass\nclass A:\n    x: int\n\n@dataclass\nclass B:\n    x: int\n\nprint(A(1) == B(1), A(1) == A(1))',
        ["False True", "True True", "False False", "TypeError"], 0,
        "The generated __eq__ checks something before comparing fields.",
        "Dataclass __eq__ returns NotImplemented unless both objects are the same class, so different classes with equal fields are not equal.",
        topic="dataclasses", level=3),
    out('from abc import ABC, abstractmethod\n\nclass Model(ABC):\n    @abstractmethod\n    def predict(self, x): ...\n\nclass Good(Model):\n    def predict(self, x):\n        return x\n\n'
        'class Bad(Model):\n    pass\n\nprint(Good().predict(3))\nBad()',
        ["3\nTypeError", "3", "3\nNotImplementedError", "TypeError"], 0,
        "When does an ABC complain about a missing method?",
        "The check happens when you create an instance: Good implements predict, Bad doesn't, so Bad() raises TypeError. "
        "The error shows up at construction, not later when predict is finally called.",
        topic="duck-typing", level=3),
    mcq("What is a 'mixin' class, as in `class Model(SerializeMixin, BaseModel)`?",
        ["A small class that adds one ability to classes inheriting it",
         "A class whose attributes are partly shared, partly per object",
         "A class that is built at runtime by calling type()",
         "A class that can't be used until its methods are overridden"], 0,
        "What would you mix it into, and why?",
        "Mixins bundle one focused piece of behaviour (a to_json method, logging, comparison) that many classes can add through multiple inheritance; they aren't meant to be used on their own. They sit on the left of the bases so their methods run first and call super().",
        topic="composition", level=3),
    out('import torch\nimport torch.nn as nn\n\nclass M(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.a = nn.Parameter(torch.zeros(3))\n        self.b = torch.zeros(3)\n\n'
        'print(len(list(M().parameters())))',
        ["1", "2", "0", "6"], 0,
        "nn.Module only registers some kinds of values.",
        "nn.Parameter is registered and trained; a plain tensor attribute is ignored by .parameters(), the optimiser and even .to(device). "
        "For non-trainable state that should still move with the model (running means, masks), use self.register_buffer.",
        topic="nn-module", level=3),
    tf("Calling `model.eval()` turns off gradient tracking, so you don't need `torch.no_grad()` during evaluation.", False,
       "What does `eval()` change, and is gradient tracking part of that?",
       "eval() only sets training=False, which switches dropout and batch norm to inference behaviour. Gradients are still tracked "
       "(wasting memory) unless you also use torch.no_grad() or torch.inference_mode().",
       topic="nn-module", level=3),
    out('class A:\n    def f(self):\n        return "class"\n\na = A()\na.f = lambda: "instance"\nprint(a.f(), A().f())',
        ["instance class", "class class", "instance instance", "TypeError"], 0,
        "A plain function on the class is a non-data descriptor. Who wins: it or the instance dict?",
        "Functions only have __get__, so an entry in the instance __dict__ wins over them. That's the opposite of a property. "
        "The lambda isn't bound, so it takes no self.",
        topic="internals", level=3),
    out('class C:\n    def __init__(self):\n        return 5\n\nC()',
        ["TypeError", "5", "nothing is printed", "SyntaxError"], 0,
        "What is `__init__` allowed to return?",
        "__init__ must return None; returning anything else raises TypeError: __init__() should return None. "
        "To control what the constructor gives back, use a classmethod factory (or __new__).",
        topic="class-instance", level=3),
    out('class Base:\n    registry = {}\n\nclass A(Base):\n    pass\n\nA.registry["a"] = 1\nprint(Base.registry)',
        ["{'a': 1}", "{}", "AttributeError", "{'A': {'a': 1}}"], 0,
        "Does A have its own registry, or is it reading Base's?",
        "A.registry finds Base's dict through inheritance, and mutating it changes the one shared dict. Only an assignment "
        "(A.registry = {}) would give A its own. Subclasses sharing a mutable class attribute is a classic plugin-registry bug.",
        topic="attributes", level=3),
    tf("`runs.copy()` on a list of Run objects gives you a list of new, independent Run objects.", False,
       "What does the new list actually contain?",
       "list.copy() (and runs[:]) makes a new list holding references to the same Run objects. Changing runs_copy[0].lr changes the original. "
       "Use copy.deepcopy when the items themselves must be independent.",
       topic="copying", level=3),

    # ------------------------------------------------------------------ round 2: L4
    out('import torch\nimport torch.nn as nn\n\ntorch.manual_seed(0)\nm = nn.Linear(1, 1)\nbest = m.state_dict()\n\nwith torch.no_grad():\n    m.weight.fill_(5.0)\n\nprint(best["weight"].item())',
        ["5.0", "-0.007486820220947266", "0.0", "RuntimeError"], 0,
        "Does state_dict() copy the tensors or point at them?",
        "state_dict returns references to the live tensors, so 'saving the best weights' this way silently tracks the latest ones. "
        "Use best = copy.deepcopy(m.state_dict()) or {k: v.clone() for k, v in ...}; torch.save to disk is fine because it serialises.",
        diagram="best['weight'] ---+\n                   +--> tensor storage (now 5.0)\nm.weight ----------+",
        topic="copying", level=4),
    out('class Weird:\n    def __eq__(self, other):\n        return False\n\nw = Weird()\nprint(w == w, w in [w])',
        ["False True", "False False", "True True", "TypeError"], 0,
        "list membership checks something before it calls __eq__.",
        "`x in list` checks identity first (x is item) and only then ==. So an object that is never equal to itself is still found. "
        "float('nan') behaves the same: nan == nan is False, but nan in [nan] is True for the same object.",
        topic="dunder", level=4),
    out('import torch\nimport torch.nn as nn\n\nclass Norm(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.register_buffer("mean", torch.zeros(3))\n\n'
        'm = Norm()\nprint(len(list(m.parameters())), list(m.state_dict().keys()))',
        ["0 ['mean']", "1 ['mean']", "0 []", "1 []"], 0,
        "Two separate lists: what the optimiser updates, and what a checkpoint saves.",
        "Buffers aren't returned by parameters(), so the optimiser leaves them alone, but they are saved in state_dict and moved by .to(device). "
        "BatchNorm's running_mean and running_var are buffers.",
        topic="nn-module", level=4),
    out('class P:\n    __slots__ = ("x",)\n\nclass Q(P):\n    pass\n\nq = Q()\nq.y = 1\nprint(q.y)',
        ["1", "AttributeError", "None", "TypeError"], 0,
        "The subclass doesn't declare __slots__ of its own.",
        "A subclass without __slots__ gets a normal __dict__ again, so new attributes work and the memory saving is lost. "
        "Every class in the chain must define __slots__ (even an empty tuple) to stay dict-free.",
        topic="internals", level=4),
    out('class S:\n    __slots__ = ("x",)\n    x = 0',
        ["ValueError", "nothing is printed", "AttributeError", "TypeError"], 0,
        "Where on the class would the slot `x` be kept?",
        "Each slot becomes a class-level descriptor called x, which clashes with the class attribute x = 0: "
        "ValueError: 'x' in __slots__ conflicts with class variable. Set defaults in __init__ instead.",
        topic="internals", level=4),
    out('class A:\n    def f(self):\n        pass\n\na = A()\nprint(a.f is a.f, a.f == a.f)',
        ["False True", "True True", "False False", "True False"], 0,
        "What is built each time you write `a.f`?",
        "Every access creates a new bound-method object, so `is` is False; bound methods compare equal when they wrap the same function "
        "and the same instance. This matters for callbacks: removing a handler only works by ==, never by is.",
        topic="methods", level=4),
    out('class Base:\n    def save(self):\n        return ["base"]\n\nclass LogMixin:\n    def save(self):\n        return ["log"] + super().save()\n\n'
        'class Model(LogMixin, Base):\n    pass\n\nclass Wrong(Base, LogMixin):\n    pass\n\nprint(Model().save(), Wrong().save())',
        ["['log', 'base'] ['base']", "['log', 'base'] ['log', 'base']", "['base'] ['log', 'base']", "AttributeError"], 0,
        "Write out the MRO of each class first.",
        "Model's MRO is Model, LogMixin, Base, so the mixin runs and super() continues to Base. In Wrong, Base comes first and its save "
        "stops the chain, so the mixin never runs. Mixins go on the left.",
        diagram="Model: Model -> LogMixin -> Base -> object\n                 log  + super() -> base\nWrong: Wrong -> Base -> LogMixin -> object\n                 base (no super(), chain stops)",
        topic="inheritance", level=4),
    out('import copy\n\nclass Wrapper:\n    def __init__(self, inner):\n        self.inner = inner\n    def __getattr__(self, name):\n        return getattr(self.inner, name)\n\ncopy.copy(Wrapper([1]))',
        ["RecursionError", "nothing is printed", "AttributeError", "TypeError"], 0,
        "Does the new copy have `inner` yet when things are looked up on it?",
        "The bare copy has no self.inner, so any attribute lookup goes to __getattr__, which reads self.inner, which calls __getattr__ again... "
        "RecursionError. The same bug crashes DataLoader workers that pickle such wrappers. Guard it: if name == 'inner': raise AttributeError(name).",
        topic="dunder", level=4),
    out('from dataclasses import dataclass\n\n@dataclass(frozen=True)\nclass Cfg:\n    lr: float\n    def __post_init__(self):\n        self.lr = float(self.lr)\n\nCfg("0.1")',
        ["FrozenInstanceError", "nothing is printed", "TypeError", "ValueError"], 0,
        "Does `frozen=True` treat assignments inside the class differently?",
        "Even __post_init__ can't assign normally to a frozen instance. To normalise fields, use object.__setattr__(self, 'lr', float(self.lr)), "
        "which is what the generated __init__ does internally.",
        topic="dataclasses", level=4),
    out('from typing import Protocol, runtime_checkable\n\n@runtime_checkable\nclass Predictor(Protocol):\n    def predict(self, x): ...\n\nclass Fake:\n    predict = 5\n\n'
        'print(isinstance(Fake(), Predictor))',
        ["True", "False", "TypeError", "AttributeError"], 0,
        "How deeply does a runtime protocol check look?",
        "runtime_checkable isinstance only checks that the attribute exists, not that it's callable or has the right signature. "
        "It's a cheap shape check; a static type checker (mypy, pyright) is what verifies signatures.",
        topic="duck-typing", level=4),
    out('class LowerDict(dict):\n    def __setitem__(self, k, v):\n        super().__setitem__(k.lower(), v)\n\nd = LowerDict(A=1)\nd["B"] = 2\nd.update(C=3)\nprint(sorted(d))',
        ["['A', 'C', 'b']", "['a', 'b', 'c']", "['A', 'B', 'C']", "['b']"], 0,
        "Which of the three ways of adding a key goes through your `__setitem__`?",
        "Built-in dict methods don't route through your __setitem__, so only d['B'] got lowercased. Subclassing built-ins is fragile; "
        "use collections.UserDict, or wrap a dict (composition) and control every entry point.",
        topic="composition", level=4),
    out('class Single:\n    _inst = None\n    def __new__(cls):\n        if cls._inst is None:\n            cls._inst = super().__new__(cls)\n        return cls._inst\n'
        '    def __init__(self):\n        print("init")\n\na = Single()\nb = Single()\nprint(a is b)',
        ["init\ninit\nTrue", "init\nTrue", "init\ninit\nFalse", "True"], 0,
        "__new__ returns the existing object. Does that stop __init__?",
        "__init__ runs after __new__ whenever __new__ returns an instance of cls, even an old one, so it runs on every call and "
        "could reset state. A module-level object or functools.cache on a factory is usually the simpler 'singleton' in Python.",
        topic="class-instance", level=4),
    out('class C:\n    base = 10\n    vals = [base + i for i in range(3)]',
        ["NameError", "nothing is printed", "AttributeError", "[10, 11, 12]"], 0,
        "Can the comprehension's expression see `base`?",
        "Names defined in a class body are not visible inside nested scopes, including comprehensions and methods. "
        "So base is unknown in the comprehension's expression: NameError. The same reason methods must write self.base or C.base.",
        topic="attributes", level=4),
    # ------------------------------------------------------------------ round 2: concept questions
    mcq("What is an 'instance' of a class?",
        ["One object built from the class, e.g. p = Point(2, 3)",
         "One method defined by the class, e.g. Point.move",
         "A class built from another class, e.g. Point3D(Point)",
         "A second name for the same class, e.g. P = Point"], 0,
        "The class is the plan; what do you get when you use the plan?",
        "The class describes what every object will have; each object you create from it is an instance with its own data. "
        "Point is the class; p and q are two Point instances.",
        analogy="A class is a cookie cutter; each cookie you cut is an instance.",
        topic="class-instance", level=1),
    tf("Any object you can use in a `for` loop (lists, strings, dicts, a DataLoader) is called an iterable.", True,
       "The word describes what you can do with it: iterate.",
       "An iterable is anything for can loop over. Your own classes become iterable by defining __iter__.",
       topic="iteration", level=1),
    fill("The built-in that checks whether an object is an instance of a class, or of one of its subclasses, is `_____(obj, Cls)`.", "isinstance",
         "Unlike comparing `type()` results, it also accepts subclasses.",
         "isinstance(d, Animal) is True for a Dog too. Prefer it over type(d) == Animal, which ignores inheritance.",
         topic="inheritance", level=1),
    mcq("What does `class Net(nn.Module):` give your model for free?",
        ["parameters(), to(device), state_dict() and calls like net(x)",
         "A forward() method that already connects your layers",
         "Pretrained weights for the layers that you create",
         "A training loop with a default loss and optimizer"], 0,
        "Inheritance means you get the parent's methods.",
        "By inheriting from nn.Module you get the machinery that finds your layers, moves them to the GPU, switches .train()/.eval() mode and saves the weights. You only add __init__ (layers) and forward (maths).",
        analogy="Like extending a framework base class (React.Component, Django's View): the lifecycle comes with it.",
        topic="nn-module", level=1),
    mcq("A `Scaler` stores `self.mean` in `fit()`, and `transform(x)` subtracts it. What kind of method should `transform` be?",
        ["An instance method, because it reads self.mean",
         "A static method, because it only does maths",
         "A class method, because all scalers share it",
         "A property, because it returns a computed value"], 0,
        "Does transform need data that belongs to one particular scaler?",
        "Anything that reads or writes self.something must be an instance method. staticmethod fits only helpers that need neither the "
        "object nor the class. This is exactly sklearn's fit/transform design.",
        topic="methods", level=2),
    mcq("You want `model.num_params` (no parentheses) to always reflect the current layers. What do you use?",
        ["A @property that counts the parameters when read",
         "An attribute that __init__ sets to the count",
         "A @staticmethod that counts the parameters",
         "A class attribute that stores the count"], 0,
        "Layers may be added later. When should the counting happen?",
        "A property runs code on every access, so it stays correct after layers change, while callers still write model.num_params. An attribute set in __init__ would go stale. The body can be sum(p.numel() for p in self.parameters()).",
        topic="property-encapsulation", level=2),
    mcq("If you only have time to write one of `__repr__` and `__str__` for a class, which should it be, and why?",
        ["__repr__, because str() and print() fall back to it",
         "__str__, because repr() falls back to it when missing",
         "__repr__, because print() never looks for __str__",
         "__str__, because lists and debuggers show that one"], 0,
        "One of them is the fallback for the other.",
        "Without __str__, str(obj) uses __repr__; the reverse isn't true. Containers and the REPL always show __repr__, "
        "so defining it improves every debugging view at once.",
        topic="dunder", level=2),
    mcq("`Child.__init__(self, name, age)` forgets to call `super().__init__(name)`. When does the bug usually show up?",
        ["Later, when some method reads self.name",
         "Immediately, when Child(...) is called",
         "Never, since Python runs the parent's __init__",
         "At import time, when Python reads the class"], 0,
        "Which code runs while the object is being created?",
        "Creating the object runs only Child.__init__, which succeeds, so the AttributeError appears far away, wherever self.name is first used. Python never calls the parent constructor for you; in nn.Module this mistake fails earlier, on the first layer assignment.",
        topic="inheritance", level=2),
    mcq("Your own class with `fit`, `predict`, `get_params` and `set_params` works in sklearn's `cross_val_score(model, X, y, scoring=\"accuracy\")`, though it doesn't inherit from any sklearn class. What makes this possible?",
        ["Duck typing: sklearn just calls the methods it needs",
         "Registration: sklearn records every class that has fit",
         "Conversion: sklearn wraps the class in a BaseEstimator",
         "Inheritance: Python adds BaseEstimator as a hidden parent"], 0,
        "What does sklearn actually do with the estimator?",
        "sklearn relies on a convention (the estimator API: fit, predict, get_params, ...), not on a check of the class. Inheriting from BaseEstimator is still the safe choice: it writes get_params/set_params for you and adds the extra hooks that newer sklearn versions look for. With no scoring argument, cross_val_score calls the estimator's own score() method, so then the class needs that too.",
        analogy="Like an HTTP client that accepts any server responding to the right endpoints, whatever language it's written in.",
        topic="duck-typing", level=2),
    mcq("After `model.to(\"cuda\")`, which tensors are on the GPU?",
        ["All registered parameters and buffers, but no plain tensor attributes",
         "All registered parameters, buffers and plain tensor attributes",
         "All registered parameters, but no buffers or plain tensor attributes",
         "All tensors created after the call, but none of the earlier ones"], 0,
        "to() walks the same registry that parameters() uses.",
        "Module.to moves what it knows about: parameters, buffers and child modules. A tensor stored as self.mask = torch.ones(3) "
        "stays on the CPU and causes 'expected all tensors to be on the same device'; register it as a buffer.",
        topic="nn-module", level=2),
    tf("`copy.deepcopy(model)` creates a new model with its own independent copy of every weight tensor.", True,
       "How far down does a deep copy go?",
       "deepcopy copies the module and all its tensors, so training one doesn't change the other. That's how EMA models, teacher "
       "models in distillation and 'keep the best model' snapshots are usually made.",
       topic="copying", level=2),
    fill("To give each dataclass instance its own empty list, write `tags: list = field(_____=list)`.", "default_factory",
         "You pass something to be called, not a ready-made value.",
         "default_factory is called once per new instance, so each object gets a fresh list instead of one shared one.",
         topic="dataclasses", level=2),
    mcq("Which design signals that inheritance was the wrong choice?",
        ["The subclass overrides parent methods to disable them",
         "The subclass adds several methods that the parent lacks",
         "The subclass calls super().__init__() before its own setup",
         "The subclass overrides __repr__ to show its own fields"], 0,
        "A subclass should be usable wherever the parent is.",
        "Turning off inherited behaviour (an override that raises NotImplementedError or does nothing) means the child isn't really an is-a: code that expects the parent will break. Holding the other object (composition) and exposing only what you need is the cleaner design.",
        topic="composition", level=3),
    mcq("PyTorch's `IterableDataset` (for streaming data) implements which method instead of `__getitem__`?",
        ["__iter__", "__next__ only", "forward", "__call__"], 0,
        "Streams can't be indexed by position, only walked through.",
        "A map-style Dataset answers ds[i]; an IterableDataset yields samples from __iter__, which suits logs, web data or huge files "
        "you read sequentially. With several workers, each needs its own shard or you get duplicates.",
        topic="iteration", level=3),
    mcq("For a plain attribute read `obj.x` (no properties involved), in what order does Python look?",
        ["The instance, its class, the base classes, then __getattr__",
         "The class, its base classes, the instance, then __getattr__",
         "The instance, __getattr__, its class, then the base classes",
         "The base classes, the class, the instance, then __getattr__"], 0,
        "Instance data should be able to hide class defaults.",
        "Instance attributes shadow class ones, and inheritance is searched along the MRO. __getattr__, if defined, is the last resort; without it you get AttributeError. Data descriptors such as property are the exception: they win over the instance dict.",
        diagram="obj.x\n  1. obj.__dict__        (instance data)\n  2. type(obj).__dict__  (class)\n  3. bases, in __mro__ order\n  4. __getattr__(name)   if defined\n  5. AttributeError",
        topic="attributes", level=3),
    mcq("`callbacks.append(trainer.on_epoch_end)` stores a bound method. What does that keep alive?",
        ["The trainer, and everything that it references",
         "The function's code, but not the trainer",
         "The Trainer class, but not this trainer object",
         "A copy of the trainer, made at that moment"], 0,
        "How does the stored method know what to pass as self later?",
        "A bound method keeps a reference to its object in __self__. As long as the callback list exists, the trainer can't be garbage collected, and neither can its model and optimiser. Event systems use weakref.WeakMethod to avoid this kind of leak.",
        topic="methods", level=3),
    mcq("Your training config is loaded from a user-supplied YAML file and must reject `lr: \"fast\"`. Which tool fits best?",
        ["A pydantic model, which checks types at runtime",
         "A plain @dataclass, which checks its type hints",
         "A NamedTuple, which checks its field types",
         "A TypedDict, which checks its values when built"], 0,
        "Which of these actually checks types when the object is created?",
        "Dataclass, NamedTuple and TypedDict hints aren't enforced, so a dataclass accepts Cfg(lr='fast') silently. pydantic validates (and converts '0.1' to 0.1) when building the object. Dataclasses are fine for internal config you build yourself.",
        topic="dataclasses", level=3),
    mcq("Your `Token` class defines `__eq__` comparing `self.text`. You want Tokens as dict keys. What else must you do?",
        ["Define __hash__ to return hash(self.text)",
         "Define __hash__ to return id(self)",
         "Define __lt__ to compare self.text as well",
         "Define no more methods: __eq__ is enough"], 0,
        "Equal objects must have equal hashes.",
        "Defining __eq__ sets __hash__ to None. The new __hash__ must use the same fields as __eq__ (id(self) would break that rule), "
        "and those fields mustn't change while the object is a key. @dataclass(frozen=True) does all this for you.",
        topic="dunder", level=3),
    mcq("When does a model need a custom `forward` instead of `nn.Sequential`?",
        ["When the data branches, skips layers or has several inputs",
         "When the model has more layers than Sequential can hold",
         "When the model has to be trained on a GPU, not a CPU",
         "When the layers have different input and output sizes"], 0,
        "Sequential feeds each layer's output into the next one. That's all it can do.",
        "Sequential is perfect for a straight pipeline. A ResNet block needs `out = self.conv(x) + x`, which only a hand-written forward can express.",
        diagram="Sequential:  x -> A -> B -> C -> out\nresidual:    x -> A -> B -+-> out\n             |            |\n             +----- + ----+",
        topic="nn-module", level=3),
    mcq("How is `@property` implemented under the hood?",
        ["As a class: its instance is a descriptor with __get__",
         "As a keyword: the parser adds the brackets for you",
         "As a rewrite: obj.area becomes obj.area() in the source",
         "As a cache: values sit in a hidden dict on the class"], 0,
        "@property is just a decorator, and decorators return objects.",
        "@property replaces the function with a property object on the class. Attribute access finds that descriptor and calls its __get__, which runs your function; assignment goes through its __set__ to your setter. You can write your own descriptors with the same protocol.",
        topic="internals", level=3),
    fill("The decorator `@functools._____` computes a value on first access and stores it on the instance, so later reads skip the work.", "cached_property",
         "It lives in `functools` and is read like an attribute, with no parentheses.",
         "cached_property stores the result in the instance __dict__. Delete it (del obj.stats) to force a recompute. "
         "It doesn't work with __slots__ classes, since there's no __dict__.",
         topic="internals", level=3),
    tf("`isinstance(obj, collections.abc.Iterable)` is True for a class that defines only `__getitem__`, even though `for` loops over it fine.", False,
       "The ABC checks for one specific method.",
       "Iterable's check looks for __iter__ only. The old __getitem__ protocol still works with for and iter(), so the reliable test "
       "is to call iter(obj) and catch TypeError.",
       code="from collections.abc import Iterable\n\nclass D:\n    def __getitem__(self, i):\n        if i > 2:\n            raise IndexError\n        return i\n\nprint(isinstance(D(), Iterable), list(D()))",
       topic="iteration", level=4),
    mcq("In cooperative multiple inheritance, why do classes often write `def __init__(self, a, **kwargs): super().__init__(**kwargs)`?",
        ["Each class keeps its own arguments and passes the rest along",
         "Each class must accept **kwargs, or Python rejects the class",
         "Each class drops unknown arguments, so that no call can fail",
         "Each class stops super() from reaching object.__init__"], 0,
        "In D(B, C), B's super() call goes to C, a class B was never written against.",
        "Since super() follows the MRO of the actual object, a class's 'next' can change. Passing leftover keywords along lets every "
        "class in the chain pick out its own arguments, and object.__init__ finally receives none.",
        topic="inheritance", level=4),
    mcq("Why do subclasses of immutable built-ins such as `class Celsius(float)` customise `__new__` rather than `__init__` to change the value?",
        ["The value is fixed in __new__, before __init__ runs",
         "The value is fixed in __init__, before __new__ runs",
         "Subclasses of built-ins may not define an __init__",
         "Subclasses of built-ins never have their __init__ called"], 0,
        "When does an immutable object get its value?",
        "For float, str, tuple and int the data goes in at creation in __new__. So converting or validating the value means overriding __new__ and calling super().__new__(cls, converted_value). By the time __init__ runs, the object exists and its value can't change.",
        topic="class-instance", level=4),
    mcq("You saved a model with `torch.save(model, \"m.pt\")`. After moving the `Net` class to another module, `torch.load` fails. Why does saving `model.state_dict()` avoid this?",
        ["It stores names and tensors, not a path to the class",
         "It stores the source code of the class with the tensors",
         "It stores a path to the class that PyTorch can update",
         "It stores the class by name only, without its module"], 0,
        "What does pickle store for an object of your own class?",
        "Pickle records 'module.ClassName' plus the attributes and re-imports that path when loading. A state_dict holds only parameter "
        "names and tensors, and you rebuild Net in code. Recent PyTorch defaults to weights_only=True when loading, which also blocks pickled classes for safety.",
        topic="nn-module", level=4),
    mcq("What is the danger of `@dataclass(unsafe_hash=True)` on a mutable class?",
        ["A field can change, and then a set can't find the object",
         "Every instance has the same hash, and lookups become slow",
         "The generated __eq__ is lost, and equal objects differ",
         "The class becomes frozen, and assigning a field fails"], 0,
        "Why is it called unsafe?",
        "unsafe_hash generates __hash__ from the fields without freezing them. Mutate one and the object sits in the wrong hash bucket. "
        "Prefer frozen=True, which makes the hash safe because the fields can't change.",
        topic="dataclasses", level=4),
    mcq("Why do most fine-tuning codebases write `self.backbone = resnet50(weights=...)` instead of `class MyNet(ResNet)`?",
        ["So the backbone can be swapped or frozen as one part",
         "So the backbone runs faster on a GPU than a subclass",
         "So pretrained weights load, which a subclass can't do",
         "So PyTorch accepts it: ResNet can't be subclassed"], 0,
        "Is your model a ResNet, or does it have one?",
        "Holding the backbone keeps a clean boundary: self.backbone.requires_grad_(False) freezes it, and replacing it with a ViT is a one-line change. "
        "Subclassing ties you to ResNet's private attribute names and forward details.",
        topic="composition", level=3),
    tf("`__getattribute__` runs on every attribute access, so a bug in an override can break even `self.__dict__` lookups inside the class.", True,
       "Compare with __getattr__, which only runs when normal lookup fails.",
       "__getattribute__ intercepts all lookups, including self.__dict__ and method access. Overrides must delegate to "
       "object.__getattribute__(self, name), or they recurse forever. That's why __getattr__ is almost always the right hook.",
       topic="internals", level=4),
    fill("To control how `copy.deepcopy` copies your object (e.g. skip a huge cache), define the dunder method `_____`.", "__deepcopy__",
         "It follows the pattern of most special methods, named after an operation.",
         "__deepcopy__(self, memo) returns the copy. memo is a dict of already-copied objects, which handles cycles. "
         "__copy__ does the same for shallow copies.",
         topic="copying", level=4),

    # ---- round 3: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("Which method definition correctly returns the object's name?",
        ["def show(self): return self.name",
         "def show(): return self.name",
         "def show(self): return name",
         "function show() { return this.name }"], 0,
        "What does d.show() pass to the function, and where is the name stored?",
        "Python passes the object as the first parameter (self), and you read its data as self.name. Without self in the parameter list the call fails with TypeError; a bare `name` is looked up as a local or global variable and raises NameError. The `function show()` form is JavaScript: Python has no implicit `this`.",
        topic="class-instance", level=1,
        analogy="self is Java's `this`, except Python makes you write it in the parameter list and in every attribute access."),
    tf("By convention, Python class names use CamelCase (`TrainingConfig`) while functions and variables use snake_case (`load_config`).", True,
       "Think about how class names look in libraries you use.",
       "PEP 8 says CapWords for classes and lower_case_with_underscores for functions, methods and variables. It's only a convention, but it lets readers tell "
       "`Model(...)` (creating an object) from `model(...)` (calling something) at a glance, exactly as in Java or TypeScript.",
       topic="class-instance", level=1),
    mcq("A class body contains `MAX_RETRIES = 3`. Inside one of its methods, how do you read that value?",
        ["self.MAX_RETRIES",
         "MAX_RETRIES",
         "this.MAX_RETRIES",
         "super.MAX_RETRIES"], 0,
        "A method's body can't see the class body's names directly.",
        "Class attributes are reached through the instance (self.MAX_RETRIES) or the class (Fetcher.MAX_RETRIES). A bare MAX_RETRIES inside a method raises NameError, "
        "because the class body is not an enclosing scope for its methods. Java lets you skip `this.`; Python never does.",
        topic="attributes", level=1,
        diagram="class Fetcher:\n    MAX_RETRIES = 3\n\n    def limit(self):\n        return self.MAX_RETRIES\n\nFetcher().limit()    # 3\nFetcher.MAX_RETRIES  # 3"),
    mcq("What is the difference between a function and a method?",
        ["A method belongs to a class and is called on an object",
         "A method can change its arguments; a function can't",
         "A method always returns a value; a function may not",
         "A method is built into Python; a function is your own"], 0,
        "Where is it defined, and how do you call it?",
        "A method is just a function that lives in a class; calling it on an object (cart.add(item)) passes that object in as self. "
        "len(x) is a function; x.append(1) is a method. Same idea as methods on a JS class versus standalone functions.",
        topic="methods", level=1),
    fill("The decorator that lets callers read a method like a plain attribute, `c.area` with no parentheses, is `@_____`.", "property",
         "It turns a getter method into something that looks like a field.",
         "@property runs the method each time the attribute is read, so `c.area` is always computed from the current radius. "
         "It's Python's version of a TypeScript `get area()` accessor; calling it with brackets (`c.area()`) is a common mistake.",
         topic="property-encapsulation", level=1),
    mcq("`Dog(Animal)` defines its own `speak()` method, and so does `Animal`. What is this called?",
        ["Overriding: Dog's version replaces Animal's for Dogs",
         "Overloading: Python picks a version by argument types",
         "Chaining: both versions run, starting with Animal's",
         "Clashing: Python raises an error when Dog is defined"], 0,
        "Which version does a Dog object get?",
        "When a subclass defines a method with the same name, its version is found first for its own objects. Animal objects still use Animal's speak(). "
        "Python has no overloading by argument types (the later def simply replaces the earlier one), and only one speak() runs unless Dog calls super().speak().",
        topic="inheritance", level=1),
    tf("You normally call dunder methods yourself, writing `batch.__len__()` rather than `len(batch)`.", False,
       "Who is supposed to call them?",
       "Dunder methods are hooks for Python's own syntax and built-ins: len(batch) calls __len__, print(x) calls __str__, a + b calls __add__. "
       "You write them; Python calls them. Calling them directly works but reads oddly and can skip extra logic the built-in adds.",
       topic="dunder", level=1),
    mcq("Which line inside a `@dataclass` body declares a field that becomes an `__init__` parameter?",
        ["lr: float = 0.01", "lr = 0.01", "self.lr = 0.01", "var lr: float = 0.01"], 0,
        "How does the decorator tell a field from an ordinary class attribute?",
        "@dataclass builds __init__ from annotated class variables (name: type = default). `lr = 0.01` without an annotation is an ordinary class attribute, "
        "not a field, so it silently stays out of __init__ and __repr__. `self` doesn't exist in the class body, and `var` is not Python.",
        topic="dataclasses", level=1,
        diagram="@dataclass\nclass Config:\n    lr: float = 0.01   # a field\n    seed = 0           # not a field\n\nConfig(lr=0.1)   # Config(lr=0.1)\nConfig(seed=1)   # TypeError"),
    mcq("`def load(src): return src.read()`. Which objects can you pass as `src`?",
        ["Any object with a read() method, even a fake one",
         "Any file from open(), but no object of your own class",
         "Any object that inherits from io.IOBase, but no other",
         "Any string with a file path, but no file that is open"], 0,
        "Python checks what the object can do, not what it is.",
        "That's duck typing: the function only needs .read() to exist. A real file, an in-memory io.StringIO and a fake object in a unit test all work. "
        "In TypeScript terms it's structural typing, checked at runtime instead of at compile time.",
        topic="duck-typing", level=1,
        analogy="If it walks like a duck and quacks like a duck, the function treats it as a duck."),
    fill("The standard-library module that provides the `copy()` and `deepcopy()` functions is `_____`.", "copy",
         "You import it before calling either function.",
         "import copy, then copy.copy(x) for a shallow copy (inner objects shared) or copy.deepcopy(x) for a full copy. "
         "Plain assignment (b = a) never copies; it only adds a second name for the same object.",
         topic="copying", level=1),
    tf("A PyTorch model class usually inherits from `nn.Module`, as in `class Net(nn.Module):`.", True,
       "What would you get for free from that base class?",
       "Subclassing nn.Module gives your model parameter tracking, .to(device), .train()/.eval() and state_dict() saving for free. "
       "You add the layers in __init__ and the computation in forward. Think of it as extending a framework base class, like a React component extending Component.",
       topic="nn-module", level=1),
    tf("A `Trainer` that stores `self.optimizer = optimizer` in `__init__` is using composition: it has an optimizer rather than being one.", True,
       "Has-a or is-a?",
       "Holding another object in an attribute is composition. The Trainer uses the optimizer through self.optimizer.step() and can be handed SGD, Adam or a fake in tests. "
       "Inheriting (class Trainer(Adam)) would claim a Trainer IS an optimizer, which makes no sense and locks you to one choice.",
       topic="composition", level=1,
       analogy="Dependency injection in Spring or NestJS: the service receives its repository instead of extending it."),

    # ---------------------------------------------------------------- level 2
    mcq("`TypeError: Point.__init__() missing 1 required positional argument: 'y'`. What happened?",
        ["Point got one argument fewer than __init__ needs",
         "Point got one argument more than __init__ accepts",
         "__init__ doesn't list self as its first parameter",
         "__init__ never stores y as an attribute on self"], 0,
        "Compare the call with the parameter list of __init__.",
        "The message names the parameter that never got a value. With __init__(self, x, y), Point(2) fills x with 2 and leaves y empty, so Python stops before the body of __init__ runs. self is filled in automatically, which is why it never appears in this message. Give y a default (`y=0`) if callers may leave it out. Forgetting self gives a different message: 'takes 2 positional arguments but 3 were given'.",
        topic="class-instance", level=2),
    tf("On an ordinary class, `obj.anything = 1` raises AttributeError unless `__init__` already created `anything`.", False,
       "Does Python check attribute names against a declared list?",
       "Instances store attributes in a dict, so any new name can be added at any time. That's flexible, and it's also why a typo such as "
       "`self.leraning_rate = 0.1` silently creates a second attribute instead of failing. __slots__, frozen dataclasses or a linter catch this; TypeScript would flag it at compile time.",
       topic="attributes", level=2),
    mcq("`class Model:` has `def predict(self, x): return x`. What does `Model.predict([1])` do, called on the class instead of an object?",
        ["Raises TypeError, because [1] is taken as self",
         "Returns [1], because Python makes a temporary Model",
         "Returns None, because there is no object to use",
         "Raises AttributeError, because the class has no predict"], 0,
        "On the class, predict is a plain function with two parameters.",
        "Through the class, nothing is bound automatically, so the first argument becomes self and x is missing. `Model().predict([1])` or `Model.predict(m, [1])` works. "
        "This error is common after forgetting the brackets when creating an object: `m = Model` instead of `m = Model()`.",
        topic="methods", level=2),
    fill("To add a setter to the property `lr`, you decorate the second `def lr(self, value)` with `@lr._____`.", "setter",
         "The property object itself provides the decorator.",
         "@property makes `lr` a property; @lr.setter attaches the method that runs on `obj.lr = value`, which is the place to validate (raise ValueError for a negative lr). "
         "Both methods must have the same name. Without a setter, the property is read-only and assignment raises AttributeError.",
         topic="property-encapsulation", level=2),
    mcq("What is the difference between `issubclass(Dog, Animal)` and `isinstance(rex, Animal)`?",
        ["issubclass takes a class first; isinstance takes an object",
         "issubclass takes an object first; isinstance takes a class",
         "issubclass follows inheritance; isinstance ignores it",
         "issubclass checks direct parents only; isinstance checks all"], 0,
        "Is rex a class or an object?",
        "issubclass(Dog, Animal) is about the class tree; isinstance(rex, Animal) is about one object. Both follow inheritance, so a Dog is an Animal for both. "
        "Passing an object to issubclass raises TypeError: issubclass() arg 1 must be a class.",
        topic="inheritance", level=2),
    tf("If a class defines `__repr__` but not `__str__`, `print(obj)` shows the default `<... object at 0x...>` text.", False,
       "What does the default __str__ do?",
       "object.__str__ simply calls __repr__, so `print(obj)` shows your repr. One good __repr__ covers print, f-strings, logs and the REPL. The reverse is not true: defining only __str__ leaves containers and the debugger showing <Point object at 0x...>.",
       topic="dunder", level=2),
    mcq("You want `Point(1, 2) == Point(1, 2)` to be True. Which method do you implement?",
        ["__eq__", "__equals__", "__is__", "__cmp__"], 0,
        "Java calls it equals(); Python uses a dunder.",
        "`==` calls __eq__. Without it, Python falls back to identity, so two separate objects with equal fields compare False. "
        "__cmp__ was removed in Python 3, and __equals__ / __is__ are not hooks at all (`is` can't be overridden). A @dataclass writes __eq__ for you.",
        topic="dunder", level=2),
    tf("`@dataclass` checks field types at runtime, so `Config(lr=\"fast\")` raises TypeError when `lr: float`.", False,
       "Are type hints enforced anywhere in plain Python?",
       "Dataclasses use annotations only to find the fields; the values are stored as given, so lr is happily the string 'fast'. "
       "Use a static checker (mypy, Pyright) for your own code, and pydantic or a __post_init__ check for untrusted input such as config files.",
       topic="dataclasses", level=2),
    mcq("`for x in batch:` fails with `TypeError: 'Batch' object is not iterable`. What is the class missing?",
        ["An __iter__ method",
         "A __len__ method",
         "A __contains__ method",
         "A __call__ method"], 0,
        "What does a for loop ask the object for first?",
        "for calls iter(batch), which needs __iter__ (or falls back to __getitem__ with 0, 1, 2 ... until IndexError). __len__ alone isn't enough, "
        "and you don't need to inherit from list: any class with the right method works, which is duck typing.",
        topic="duck-typing", level=2),
    mcq("A teammate writes `class Logger(list)` so the logger can `.append()` messages. What is the main problem?",
        ["Callers can also sort, clear or pop the messages",
         "append() on a subclass of list raises a TypeError",
         "Each append() copies the whole list of messages",
         "All Logger objects share one list of messages"], 0,
        "Is a logger a kind of list, or does it only use one?",
        "Inheriting exposes everything the parent can do, so callers can reorder or wipe the log, and you can never change the storage later. "
        "Composition (self._lines = []) with a small log() method keeps the API to what you mean. It's the classic 'prefer composition' case.",
        topic="composition", level=2),
    fill("To count a model's trainable weights you loop over `model._____()` and add up `p.numel()`.", "parameters",
         "It's the same method you pass to the optimizer.",
         "model.parameters() yields every nn.Parameter registered by the module and its submodules. `sum(p.numel() for p in model.parameters() if p.requires_grad)` "
         "is the usual one-liner, and the same call feeds `torch.optim.Adam(model.parameters())`.",
         topic="nn-module", level=2),
    tf("Calling `iter()` on something that is already an iterator, such as a generator, returns that same object.", True,
       "What should `iter()` give for something that already knows where it is?",
       "Iterators implement __iter__ as `return self`, so iter(gen) is gen. That's why a generator is consumed once: a second for loop asks for an iterator, gets the same "
       "exhausted object back, and loops zero times. Lists are iterables, not iterators: iter(list) gives a fresh iterator each time.",
       topic="iteration", level=2,
       diagram="""
 list   --iter()--> new list_iterator (fresh each time)
 gen    --iter()--> gen itself (same object, one pass only)
"""),

    # ---------------------------------------------------------------- level 3
    mcq("Each epoch updates one `metrics` dict in place and appends it to `history`. After training, every entry in `history` shows the last epoch. Why?",
        ["history holds the same dict object three times",
         "history keeps only the last copy that append made",
         "history is emptied at the start of each epoch",
         "history can't hold more than one dict at a time"], 0,
        "How many distinct dict objects exist at the end?",
        "append stores a reference, not a snapshot. Three appends of one dict give a list holding the same object three times, and updating it shows everywhere. "
        "The same bug appears with `best = model.state_dict()`. Create a fresh dict per epoch, or copy before storing.",
        topic="copying", level=3,
        code="metrics = {}\nhistory = []\nfor epoch in range(3):\n    metrics[\"loss\"] = 1.0 / (epoch + 1)\n    history.append(metrics)\nprint([round(h[\"loss\"], 2) for h in history])",
        diagram="""
 history: [ ref, ref, ref ]
             \\    |    /
              { "loss": 0.33 }   <- one dict
"""),
    mcq("What does `type(Point)` return for a class `Point`?",
        ["type",
         "Point",
         "object",
         "class"], 0,
        "If a class is an object, what is its class?",
        "In Python, classes are runtime objects: you can pass them to functions, store them in a dict registry ({'resnet': ResNet}) and create instances later. "
        "Their class is `type` (the metaclass). object is the base class of Point, not its type. That's why `cls()` inside a classmethod works.",
        topic="class-instance", level=3),
    tf("`vars(obj)` returns a copy of `obj.__dict__`, so changing the result leaves the object as it was.", False,
       "Does `vars()` build anything new?",
       "vars(obj) returns obj.__dict__ itself, so writing to it changes the object's attributes. It fails with TypeError for objects that have no __dict__ (built-ins like int, or classes using __slots__). Use dict(vars(obj)) for a snapshot, for example when logging a config.",
       topic="attributes", level=3),
    mcq("`Config` has `@classmethod def load(cls, path)`. Which calls work?",
        ["Config.load(p) and Config().load(p); cls is Config in both",
         "Config.load(p) and Config().load(p); cls differs between them",
         "Config.load(p) only; on an object it raises a TypeError",
         "Config().load(p) only; on the class it raises a TypeError"], 0,
        "What does the classmethod decorator bind the first argument to?",
        "A classmethod always receives the class, whether you call it on the class or on an instance (it uses type(instance)). "
        "So `run_cfg.load(p)` on a subclass instance gives a subclass object. The usual style is still to call it on the class, like a Java static factory.",
        topic="methods", level=3),
    mcq("`A` and `B` both inherit from `Base`, and `class C(A, B)`. What does Python's C3 method resolution order guarantee?",
        ["C, A, B, Base, object: children before parents",
         "C, A, Base, B, object: depth first, left to right",
         "Base, A, B, C, object: parents before children",
         "C, B, A, Base, object: the last base comes first"], 0,
        "Base is shared. Should it be checked before B has had its say?",
        "C3 linearisation merges the parents' orders so a shared base appears once, after all its children. Depth-first would reach Base before B and skip B's override. "
        "This is what makes cooperative super() in mixins work. Check any class with Cls.__mro__.",
        topic="inheritance", level=3,
        diagram="""
        Base
       /    \\
      A      B
       \\    /
         C      MRO: C -> A -> B -> Base -> object
"""),
    tf("When `a` and `b` are of unrelated types, `a + b` first tries `a.__add__(b)`; if that is missing or returns NotImplemented, Python tries `b.__radd__(a)`.", True,
       "How does `2 * vector` work when int knows nothing about vectors?",
       "Returning NotImplemented means 'I can't handle this type, ask the other side'. That's how `0 + Vec(1)` (and so sum()) can work if Vec defines __radd__. "
       "Returning False or raising TypeError yourself would block the fallback. NumPy arrays and tensors use the same protocol with scalars.",
       topic="dunder", level=3),
    fill("To validate or derive values right after the generated `__init__` of a dataclass runs, define the method `_____`.", "__post_init__",
         "The generated `__init__` calls it as its last step.",
         "The generated __init__ calls self.__post_init__() at the end if it exists, so you can raise ValueError for a bad lr or compute a field marked field(init=False). "
         "In a frozen dataclass you have to use object.__setattr__ there, since normal assignment is blocked.",
         topic="dataclasses", level=3),
    mcq("A class inherits from `collections.abc.Sequence` and defines only `__getitem__` and `__len__`. What else does it get?",
        ["in, iteration, reversed(), index() and count()",
         "append(), insert(), pop(), remove() and sort()",
         "==, hash() and ordering based on the items",
         "Only a check that both of the methods exist"], 0,
        "What can be worked out from t[i] and len(t) alone?",
        "Sequence implements __contains__, __iter__, __reversed__, index and count on top of your two abstract methods. It also makes isinstance(x, Sequence) True. That's the trade-off versus pure duck typing: inherit a little, get a lot of consistent behaviour. Methods that change the items, such as append(), come from MutableSequence, which asks you for more methods.",
        topic="duck-typing", level=3,
        code="from collections.abc import Sequence\n\nclass Tokens(Sequence):\n    def __init__(self, items):\n        self.items = items\n    def __getitem__(self, i):\n        return self.items[i]\n    def __len__(self):\n        return len(self.items)\n\nt = Tokens([\"a\", \"b\", \"a\"])\nprint(t[0], len(t))"),
    mcq("How does `functools.cached_property` differ from `@property`?",
        ["It runs once and keeps the result on the instance",
         "It runs once and shares the result between all instances",
         "It runs again only after another attribute changes",
         "It runs again once a set time limit has passed"], 0,
        "Where could a value be stored so that normal attribute lookup finds it next time?",
        "cached_property is a non-data descriptor: after the first call the value sits in obj.__dict__, which takes priority, so the method never runs again unless you `del obj.attr`. Good for expensive stats on an immutable dataset; wrong when the inputs change, because the value goes stale. It needs a __dict__, so it fails on __slots__ classes.",
        topic="internals", level=3),
    mcq("A model keeps blocks in `self.blocks = [nn.Linear(8, 8) for _ in range(3)]`. After `model.to(\"cuda\")`, the forward pass fails with a device mismatch. Why?",
        ["nn.Module can't see layers held in a plain list",
         ".to() moves only the first layer of a plain list",
         "Layers made in a list comprehension stay on the CPU",
         ".to() has to be repeated before each forward pass"], 0,
        "Would those layers show up in model.parameters()?",
        "nn.Module's __setattr__ registers Modules and Parameters it sees directly; a Python list is just an ordinary attribute. So the layers miss .to(), .parameters() "
        "(the optimizer never trains them) and state_dict() (never saved). Wrap them: self.blocks = nn.ModuleList([...]).",
        topic="nn-module", level=3),

    # ---------------------------------------------------------------- level 4
    mcq("Why does Python rename `self.__count` to `self._Counter__count` (name mangling)?",
        ["To avoid name clashes between a class and its subclasses",
         "To make the attribute impossible to read from outside",
         "To make reading the attribute faster inside the class",
         "To keep the attribute out of files written by pickle"], 0,
        "What can go wrong when someone extends a class without reading its source?",
        "Mangling prefixes the class name, so Base's __count and Child's __count become two different attributes. It is not a security feature: anyone can still read obj._Counter__count. Use a single underscore for 'internal'; reserve double underscores for base classes meant to be subclassed by strangers.",
        topic="property-encapsulation", level=4),
    tf("An instance attribute can hide a plain method of the same name (a non-data descriptor), but it cannot hide a property (a data descriptor).", True,
       "Does the descriptor define __set__?",
       "Lookup order is: data descriptors on the class (property, which has __set__), then the instance __dict__, then non-data descriptors (functions, cached_property). "
       "So `obj.f = lambda: 1` shadows a method, while writing to obj.__dict__['area'] leaves a property in charge. That ordering is how cached_property can cache at all.",
       topic="internals", level=4,
       diagram="""
 obj.name lookup:
 1. data descriptor on type(obj)   (property)
 2. obj.__dict__['name']
 3. non-data descriptor / class attr (method)
 4. __getattr__, else AttributeError
"""),
    mcq("After `self.fc = nn.Linear(4, 2)` in a module's `__init__`, `'fc' in model.__dict__` is False, yet `model.fc` works. How?",
        ["__setattr__ puts fc in _modules, and __getattr__ finds it there",
         "__setattr__ puts fc on the class, and all models share it",
         "__init__ puts fc in __slots__, and that replaces __dict__",
         "__init__ puts fc in __dict__, but under a mangled name"], 0,
        "Where must the layer be stored, if parameters() is able to list it?",
        "nn.Module's __setattr__ routes Parameters into _parameters, Modules into _modules and buffers into _buffers, which is how parameters() and state_dict() can walk them. Normal lookup of model.fc then fails, so Python calls __getattr__, which checks those dicts. It's also why assigning layers before super().__init__() fails: those dicts don't exist yet.",
        topic="nn-module", level=4,
        code="import torch.nn as nn\n\nclass Net(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.fc = nn.Linear(4, 2)\n\nmodel = Net()\nprint(\"fc\" in model.__dict__, model.fc)"),
    mcq("A `@dataclass Run` has `created_at: datetime`. Two runs with the same hyperparameters compare unequal. What's the cleanest fix?",
        ["Give created_at a field(compare=False)",
         "Give created_at a field(repr=False)",
         "Pass eq=False to the @dataclass decorator",
         "Pass frozen=True to the @dataclass decorator"], 0,
        "field() has options that control which fields take part in generated methods.",
        "compare=False, as in `created_at: datetime = field(default_factory=datetime.now, compare=False)`, keeps the field in __init__ and __repr__ but leaves it out of __eq__ (and the ordering methods). repr=False only hides it when printing; frozen doesn't change equality; eq=False falls back to identity, so two separate runs are never equal. The same flag is useful for caches or a large tensor field.",
        topic="dataclasses", level=4),
    tf("In `class C(A, B)`, if `A.save()` does not call `super().save()`, then `B.save()` never runs for C objects, even though B is a parent of C.", True,
       "Who calls `B.save`, if anyone?",
       "The MRO is C, A, B, object. C().save() finds A.save first; only A's own super().save() would hand over to B. Cooperative multiple inheritance works only if every "
       "class in the chain calls super(). A mixin that forgets it silently disables everything after it, and nothing raises.",
       topic="inheritance", level=4),
    fill("The hook that Python calls on a parent class every time a subclass is defined, often used for plugin registries, is `_____`.", "__init_subclass__",
         "It is a dunder method defined on the parent, not on a metaclass.",
         "Define `def __init_subclass__(cls, **kwargs)` on the base; it runs once per subclass at class-definition time, so `class ResNet(Model)` can register itself in "
         "Model.registry without a decorator or metaclass. Remember to call super().__init_subclass__(**kwargs).",
         topic="methods", level=4),
    mcq("`Wrapper` delegates with `__getattr__` to the list it wraps. `w.__len__()` works, but `len(w)` raises `TypeError: object of type 'Wrapper' has no len()`. Why?",
        ["len() looks for __len__ on the type, not on the instance",
         "len() looks for __len__ in the instance's __dict__ only",
         "len() accepts only objects whose class inherits from list",
         "__getattr__ skips names that begin with two underscores"], 0,
        "w.__len__ is an ordinary attribute lookup. What does len(w) look up?",
        "Implicit dunder calls (len, +, iter, with) use type(w).__len__ and skip the instance and __getattr__, which is also faster. Explicit w.__len__ goes through normal lookup, misses, and falls back to __getattr__. Proxies and model wrappers must define __len__, __iter__ and __getitem__ by hand.",
        topic="composition", level=4,
        code="class Wrapper:\n    def __init__(self, inner):\n        self._inner = inner\n    def __getattr__(self, name):\n        return getattr(self._inner, name)\n\nw = Wrapper([1, 2, 3])\nprint(w.__len__())\ntry:\n    len(w)\nexcept TypeError as e:\n    print(e)"),

    # ---- round 3 pass 2: conceptual mcq/tf/fill
    # ---------------------------------------------------------------- level 1
    mcq("You write `p = Point` with no parentheses. What is p now?",
        ["The Point class itself, under a second name",
         "A new Point object that has default values",
         "A copy of the Point class, separate from it",
         "None, because the class was never called"], 0,
        "Parentheses are what call something.",
        "Without (), you only give the class another name, so p(2, 3) would now build a Point. Calling the class, Point(2, 3), is what creates an instance and runs __init__. Forgetting the () is a common reason for errors like 'missing 1 required positional argument: self' later on.",
        analogy="Like `const f = makeUser` in JavaScript: you passed the function around, you didn't call it.",
        topic="class-instance", level=1),
    mcq("Which method do you define so that `v1 + v2` works on your own Vector objects?",
        ["__add__", "__plus__", "add", "__sum__"], 0,
        "Dunder methods are named after the operation.",
        "a + b calls a.__add__(b). Each operator has its dunder: __sub__ for -, __mul__ for *, __eq__ for ==, __lt__ for <. That's how NumPy arrays and PyTorch tensors make + work element by element.",
        topic="dunder", level=1),
    fill("type(obj).____ gives the class name as a plain string, e.g. 'Dog'.", "__name__",
         "It is a double-underscore attribute on the class.",
         "type(obj) returns the class itself; its __name__ is the string, handy in log lines such as f'{type(model).__name__}: {n} params'. For ordinary classes obj.__class__ is the same object as type(obj).",
         topic="class-instance", level=1),
    tf("A subclass can only override methods its parent already has; it cannot add new ones.", False,
       "Is a `Dog` limited to what every `Animal` can do?",
       "A subclass gets all the parent's methods and may add its own or override existing ones: Dog(Animal) can have bark() while Animal has only speak(). The parent class knows nothing about the additions, so an Animal object still has no bark().",
       topic="inheritance", level=1),
    tf("In a dataclass, every field must be passed when you create the object, even one with a default like `lr: float = 0.01`.", False,
       "What does a default argument do in a normal function?",
       "The generated __init__ gives that parameter the default, so Config() uses lr=0.01 and Config(lr=0.1) overrides it. Only fields without a default are required, and they must come before the ones with defaults.",
       topic="dataclasses", level=1),
    mcq("In a PyTorch Dataset class, what should `__getitem__(self, i)` return?",
        ["Sample number i, usually an (input, label) pair",
         "Batch number i, usually 32 (input, label) pairs",
         "The first i samples, as a list of (input, label) pairs",
         "The label of sample i, without the input itself"], 0,
        "The DataLoader asks for one index at a time.",
        "The DataLoader calls dataset[i] for each index it picks and groups the samples into batches itself; __len__ returns the number of samples. Returning a whole batch from __getitem__ makes the loader batch your batches, giving an extra dimension.",
        topic="nn-module", level=1),
    tf("For two objects, `a == b` and `a is b` always give the same answer.", False,
       "Can two separate objects hold equal data?",
       "is checks identity, the very same object. == checks equality: by default also identity, but classes such as dataclasses compare field values, so two Point(1, 2) objects are == but not is. Use `is` for None checks and == for values.",
       diagram="""
 a = Point(1, 2)   b = Point(1, 2)   c = a
 a == b  -> True    same values (dataclass)
 a is b  -> False   two objects
 a is c  -> True    one object, two names
""",
       analogy="Two identical printed copies of a contract versus literally the same sheet of paper.",
       topic="copying", level=1),
    mcq("You get `AttributeError: 'Dog' object has no attribute 'nam'`. What's the most likely cause?",
        ["The code reads d.nam, but __init__ stored self.name",
         "The code reads d.nam, but nam is a private attribute",
         "The code reads d.nam, but d has already been deleted",
         "The code never declared nam at the top of the file"], 0,
        "Read the name inside the quotes carefully.",
        "Python looks the name up on the object and its class when that line runs and fails if it isn't there. Typos, forgetting to set an attribute in __init__, or setting it only in one branch of an if all give this error. Linters and type checkers catch many of these before you run anything.",
        topic="attributes", level=1),
    fill("The built-in that lists an object's attribute and method names, handy for exploring a model in a notebook, is ____(obj).", "dir",
         "It is a built-in, and `vars` is its narrower cousin.",
         "dir(obj) returns names, including inherited methods and dunders; vars(obj) gives only the instance's own attributes with their values. Filter out the dunders to see the useful part: [n for n in dir(m) if not n.startswith('_')].",
         topic="attributes", level=1),
    mcq("def report(shape): return shape.area(). You call report('circle') by mistake. When does Python complain?",
        ["When shape.area() runs, with an AttributeError",
         "When report is defined, with a TypeError",
         "When report is called, before its body starts",
         "Never: report('circle') quietly returns None"], 0,
        "What does Python check at the moment you pass an argument?",
        "Python doesn't check argument types at the call; it fails only when it tries a method the object doesn't have. That's the trade-off of duck typing: any object with an area() works, but mistakes surface late. Type hints plus a checker such as mypy move many of these errors to before the code runs. Here the message is: 'str' object has no attribute 'area'.",
        topic="duck-typing", level=1),
    # ---------------------------------------------------------------- level 2
    mcq("Which two methods make `with Timer() as t:` work for your own Timer class?",
        ["__enter__ and __exit__", "__init__ and __del__", "__open__ and __close__", "__start__ and __stop__"], 0,
        "One runs on the way in, one on the way out.",
        "with calls __enter__ (its return value is bound to t) and guarantees __exit__ runs when the block ends, even if the block raised. That's how open() closes files and torch.no_grad() switches gradient tracking back on. __del__ runs whenever the object happens to be collected, so it is no substitute.",
        diagram="""
 with Timer() as t:      t = Timer().__enter__()
     work()              the body runs
 (block ends / raises)   __exit__(exc_type, exc, tb)
""",
        analogy="try/finally packaged into the object, like C#'s using or Java's try-with-resources.",
        topic="dunder", level=2),
    mcq("Base class `Model` has `def predict(self, x): raise NotImplementedError`. A subclass forgets to override predict. How does that compare with making Model an abc.ABC with @abstractmethod predict?",
        ["It fails when predict is called; the ABC when an object is made",
         "It fails when an object is made; the ABC when predict is called",
         "Both of them fail as soon as an object of the subclass is made",
         "Both of them fail only when predict is called on an object"], 0,
        "Which approach is checked when the object is built?",
        "ABCs refuse to instantiate a class with unimplemented abstract methods ('Can't instantiate abstract class ...'), so even a unit test that only builds the model catches the gap. A raising base method is lighter but fails late, perhaps hours into a training run when evaluation first calls predict.",
        topic="inheritance", level=2),
    tf("A plain @dataclass generates __eq__ but not < or >, so sorting a list of them raises TypeError unless you pass order=True.", True,
       "Which comparison methods does the decorator add by default?",
       "eq=True compares all fields as a tuple; order=False leaves out the comparison operators. order=True compares fields in definition order, so the field you sort by must come first. sorted(runs, key=lambda r: r.loss) is usually clearer anyway.",
       topic="dataclasses", level=2),
    mcq("You rename `self.fc` to `self.head` in your model class. Loading an old checkpoint with load_state_dict now fails with missing and unexpected keys. Why?",
        ["The saved keys come from attribute names, which changed",
         "The saved keys come from weight shapes, which changed",
         "The checkpoint stores the class code, which changed",
         "The checkpoint works only in the session that saved it"], 0,
        "Read the key names in the error message.",
        "nn.Module names each tensor by its attribute path, e.g. 'encoder.layers.0.fc.weight'. Rename the keys while loading, for example {k.replace('fc.', 'head.', 1): v for k, v in sd.items()}, or keep the old name. strict=False would quietly skip the layer and leave it randomly initialised, which is worse than the error.",
        topic="nn-module", level=2),
    tf("The code in a class body (outside the methods) runs once, when the class statement executes, which is usually at import time.", True,
       "Put print('hi') directly in a class body and import the module.",
       "A class statement runs its body top to bottom to build the class namespace: class attributes get their values then, and each def creates a function object. So `created = time.time()` in the class body records import time, not object creation time. Per-object values belong in __init__.",
       topic="class-instance", level=2),
    tf("After `del obj.attr` removes an instance attribute, reading `obj.attr` always raises AttributeError.", False,
       "Where does lookup go when the instance has no such name?",
       "Instance attributes shadow class attributes. Deleting the instance one uncovers the class value again, such as a class-level default batch_size = 32. You get AttributeError only when neither exists.",
       topic="attributes", level=2),
    fill("Calling `SubConfig.from_dict(d)` hands the class SubConfig itself to the classmethod's first parameter. That parameter is conventionally spelled ____.", "cls",
         "Compare with how `self` is the convention for instances.",
         "cls(...) inside the method builds an object of whichever class it was called on, so Config.from_dict and SubConfig.from_dict each return their own type. It can't be called class because that word is reserved.",
         topic="methods", level=2),
    mcq("Python style favours EAFP over LBYL. What does that mean in practice?",
        ["Try the operation and catch the exception if it fails",
         "Check the key or type first, then do the operation",
         "Check with hasattr first, then call the method",
         "Avoid exceptions, because raising them is slow"], 0,
        "EAFP: easier to ask forgiveness than permission.",
        "LBYL ('look before you leap') checks first; EAFP just does it and handles the failure, e.g. try: v = d[key], except KeyError: v = 0. EAFP avoids races (a file can vanish between os.path.exists and open) and fits duck typing, since it doesn't care about the type. Keep the try block small so you don't swallow an unrelated KeyError or AttributeError from deeper code.",
        analogy="Like optimistic locking in a database: go ahead, and handle the conflict if it happens.",
        topic="duck-typing", level=2),
    mcq("A Trainer must support several loss functions. Which design scales best?",
        ["Pass the loss in: Trainer(model, loss_fn=focal_loss)",
         "Write a subclass per loss: class FocalTrainer(Trainer)",
         "Choose by name: an if/elif chain inside train_step",
         "Copy the trainer file and edit the loss in each copy"], 0,
        "Which design needs no change to Trainer when a new loss appears?",
        "Injecting the behaviour (the strategy pattern) means any callable with the right signature works, so a new loss is a new object, not a new subclass or branch. Subclass-per-variant explodes as soon as a second axis appears (optimizers, schedulers), giving CEAdamTrainer and friends. Popular trainers accept models, optimizers and callbacks as arguments for this reason.",
        diagram="""
 subclass per variant:         injection:
 Trainer                       Trainer(loss_fn, optimizer)
  |- CETrainer                   loss_fn   = CE | MSE | Focal
  |- MSETrainer                  optimizer = SGD | Adam
  `- CEAdamTrainer ... (n x m)   (n + m pieces)
""",
        topic="composition", level=2),
    mcq("A class keeps `self._items = []` and has `def items(self): return self._items`. How can a caller break the class's rules, and what's the fix?",
        ["By appending to the returned list; return a copy of it",
         "By reassigning the returned list; return a constant",
         "By sorting the returned list; rename _items to __items",
         "By looping over the returned list; return its length"], 0,
        "Does return hand back the object or a snapshot of it?",
        "Returning a mutable attribute leaks a live reference to internal state, so outside code can append to it or clear it and skip the validation in add(). Return a copy, a tuple, or a read-only view; renaming the attribute doesn't help, because the caller already holds the list. Java APIs return Collections.unmodifiableList for the same reason.",
        topic="copying", level=2),
    # ---------------------------------------------------------------- level 3
    tf("If a context manager's __exit__ returns a truthy value, an exception raised inside the with block is suppressed and execution continues after the block.", True,
       "What does a truthy return from __exit__ tell Python?",
       "A truthy return means 'handled'. That's how contextlib.suppress(FileNotFoundError) works. The trap: an __exit__ that ends with `return self` (copied from __enter__) is truthy too, so it silently swallows every error in the block. Return None or False to let exceptions propagate.",
       topic="dunder", level=3),
    mcq("A TrainConfig dataclass has 15 fields. Why declare it with @dataclass(kw_only=True) (Python 3.10+)?",
        ["Arguments must be named, so reordered fields can't swap values",
         "Fields become read-only, so nobody changes them by mistake",
         "Unknown arguments are ignored, so old configs still load",
         "Fields take less memory, so many configs can be kept"], 0,
        "What does TrainConfig(3e-4, 10, 32) rely on to be right?",
        "With 15 positional parameters, TrainConfig(3e-4, 10, 32) depends on field order, and a refactor that inserts warmup_steps shifts every value without an error. kw_only makes the generated __init__ keyword-only, and because keyword-only parameters can come in any order, fields without defaults may follow fields with defaults.",
        topic="dataclasses", level=3),
    mcq("A TokenizerConfig dataclass holds `vocab: dict` with 50,000 entries, and every log line that prints the config dumps the whole vocabulary. What's the cleanest fix?",
        ["Declare vocab with field(repr=False)",
         "Declare vocab with field(compare=False)",
         "Pass frozen=True to the decorator",
         "Add a __str__ that returns an empty string"], 0,
        "field() can take a single field out of one generated method.",
        "repr=False drops the field from __repr__ only; it is still an __init__ parameter, still compared by __eq__ and still in asdict(). compare=False affects comparing, not printing; add it too if comparing vocab is expensive. An empty __str__ hides the whole config, and frozen doesn't affect printing.",
        topic="dataclasses", level=3),
    fill("Define __eq__ and __lt__, then decorate the class with @functools.____ to have <=, > and >= filled in for you.", "total_ordering",
         "It lives in `functools`: you supply two methods and it derives the rest.",
         "total_ordering derives the missing comparisons from __lt__ (or __le__, __gt__, __ge__) plus __eq__. The derived methods are a little slower than hand-written ones; on a dataclass, order=True generates all four directly instead.",
         topic="dunder", level=3),
    mcq("CountingBag should count added items, but after adding 3 items this prints 6. What lesson does it teach?",
        ["A subclass can depend on the parent's hidden inner calls",
         "A call through super() runs the parent's method twice",
         "A counter in a subclass has to be a class attribute",
         "An overridden method runs once per class in the MRO"], 0,
        "Follow self.add inside Bag.add_many: whose add is it?",
        "Bag.add_many dispatches through self.add, which is the subclass's counting add, so each item is counted twice. If a later Bag version stops calling add there, the count breaks the other way. This is the 'fragile base class' problem. Composition is safer: hold a Bag, forward the calls, and you depend only on its public behaviour.",
        code='class Bag:\n    def __init__(self): self.items = []\n    def add(self, x): self.items.append(x)\n    def add_many(self, xs):\n        for x in xs: self.add(x)\n\nclass CountingBag(Bag):\n    def __init__(self): super().__init__(); self.count = 0\n    def add(self, x): self.count += 1; super().add(x)\n    def add_many(self, xs): self.count += len(xs); super().add_many(xs)\n\nb = CountingBag(); b.add_many([1, 2, 3]); print(b.count)',
        diagram="""
 b.add_many([1, 2, 3])
  CountingBag.add_many   count += 3
   Bag.add_many          self.add(x) three times
    CountingBag.add      count += 1   (x3)
 count == 6
""",
        topic="composition", level=3),
    mcq("Why is it a bad idea for a @property such as `model.accuracy` to run a full evaluation over the test set every time it is read?",
        ["Callers expect obj.x to be a cheap read, so they repeat it",
         "Properties run only once, so the value would become stale",
         "Properties can't call other methods, so it would fail",
         "Properties run at import time, so start-up would be slow"], 0,
        "What does `obj.x` look like to someone reading the calling code?",
        "Attribute syntax suggests a cheap read with no side effects, so hidden heavy work ends up in loops and log lines. Keep properties for cheap derived values (num_params, shape) or validated fields. For expensive but stable results, functools.cached_property is the honest middle ground; for I/O or results that depend on changing data, a method with a verb name, such as evaluate(), signals the cost at the call site.",
        analogy="Like a REST GET that secretly kicks off a batch job: allowed, but it breaks what every caller assumes.",
        topic="property-encapsulation", level=3),
    tf("A descriptor such as a property only works when it is stored on the class; assigning a property object to an instance attribute just stores the property object itself.", True,
       "Where does attribute lookup look for __get__?",
       "The descriptor protocol kicks in when lookup finds the object on type(obj). obj.p = property(...) puts it in obj.__dict__, and obj.p then returns the raw property object. Per-instance 'computed attributes' need __getattr__ or a different design.",
       topic="internals", level=3),
    mcq("MyABC.register(Plain) makes isinstance(Plain(), MyABC) True. What does registering NOT do?",
        ["Check that Plain has the abstract methods",
         "Make issubclass(Plain, MyABC) return True",
         "Record Plain as a virtual subclass of MyABC",
         "Leave the real parent classes of Plain as they were"], 0,
        "What would you see if Plain were an empty class?",
        "A virtual subclass is recorded in the ABC's registry: isinstance and issubclass say yes, but Plain's MRO is unchanged, so no default methods arrive and nothing verifies the interface. The standard library uses this to declare, for example, that tuple is a Sequence. If you want checking, inherit from the ABC or use a Protocol with a type checker.",
        topic="duck-typing", level=3),
    mcq("copy.deepcopy(trainer) fails with TypeError: cannot pickle '_thread.lock' object. Why?",
        ["deepcopy uses the pickle protocol, which rejects locks",
         "deepcopy supports lists and dicts, but not objects",
         "deepcopy needs Trainer to inherit from object explicitly",
         "deepcopy rejects objects that another thread is using"], 0,
        "How does deepcopy know how to rebuild an arbitrary object?",
        "For a class without __deepcopy__, deepcopy calls __reduce_ex__ (the pickle protocol) to learn how to rebuild the object, then deep-copies its __dict__, so a lock, socket or open file anywhere inside fails. Copy only what you need, e.g. copy.deepcopy(trainer.model) for an EMA copy, or define __deepcopy__ / __getstate__ to skip such fields.",
        code='import copy, threading\n\nclass Trainer:\n    def __init__(self):\n        self.lock = threading.Lock()\n\ntry:\n    copy.deepcopy(Trainer())\nexcept TypeError as e:\n    print(e)',
        topic="copying", level=3),
    mcq("Your custom module should add noise only while training. How does its forward know which mode it is in?",
        ["It reads self.training, which train() and eval() set",
         "It reads torch.is_grad_enabled(), which eval() sets",
         "It reads x.requires_grad, which the optimizer sets",
         "It reads a mode argument, which the DataLoader passes"], 0,
        "Dropout relies on the same flag.",
        "train(mode) walks the registered children and sets .training on each, so your module flips along with the rest of the model. Gradient mode is a separate switch: eval() doesn't disable gradients and no_grad() doesn't change .training, so testing is_grad_enabled gives the wrong behaviour in one of the two cases.",
        diagram="class Noise(nn.Module):\n    def forward(self, x):\n        if not self.training:\n            return x\n        return x + torch.randn_like(x)\n\nnet = nn.Sequential(nn.Linear(2, 2), Noise())\nnet.eval()\nnet[1].training   # False",
        topic="nn-module", level=3),
    # ---------------------------------------------------------------- level 4
    tf("Zero-argument super() relies on a hidden __class__ cell that the compiler creates for functions written inside a class body, so a function defined elsewhere and attached later (Cls.f = f) raises RuntimeError when it calls super().", True,
       "How does super() with no arguments know which class it is in?",
       "Using super() inside a class body makes the compiler give that function a __class__ closure cell, filled in once the class object exists. A function written outside has no cell: 'super(): __class__ cell not found'. Use super(Cls, self) there. The same cell explains why, in 3.13, methods of a @dataclass(slots=True) class break on zero-arg super(): the decorator builds a new class, but the cell still points at the old one.",
       topic="inheritance", level=4),
    mcq("A language model ties its output layer to its embedding with `self.head.weight = self.embed.weight`. This prints 1 ['embed.weight', 'head.weight']. What does that tell you?",
        ["The two layers share one Parameter, which is counted once",
         "The head has a copy of the weights, which will drift apart",
         "The embedding lost its weight when the head took it over",
         "The head has no weight of its own, so it isn't trained"], 0,
        "Is there one tensor here or two?",
        "Assigning a Parameter registers the same object under head; named_parameters() skips duplicates by default, so parameter counts and optimizers see one 10 x 4 tensor. state_dict keeps both keys so either name loads. .clone() would untie them. Tying saves vocab_size x d_model parameters, a big share of a small LM.",
        code='import torch.nn as nn\n\nclass LM(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.embed = nn.Embedding(10, 4)\n        self.head = nn.Linear(4, 10, bias=False)\n        self.head.weight = self.embed.weight\n\nm = LM()\nprint(len(list(m.parameters())), list(m.state_dict()))',
        diagram="""
 embed.weight --\\
                 +--> one 10 x 4 Parameter
 head.weight  --/
 parameters(): 1 tensor     state_dict(): 2 keys
""",
        topic="nn-module", level=4),
    mcq("With `class A: __slots__ = ('x',)` and `class B: __slots__ = ('y',)`, defining `class C(A, B): pass` raises TypeError: multiple bases have instance lay-out conflict. Why?",
        ["Both classes put a slot at the same fixed offset",
         "Both classes have slots, which can't be inherited",
         "Both classes must use the same names for their slots",
         "Both classes must have a __dict__ besides the slots"], 0,
        "How does Python find a slot's value without a dict?",
        "A slot is a descriptor pointing at a fixed offset in the instance. A and B both put their field right after the header, at the same offset, so one object can't satisfy both: at most one base may have non-empty slots. Mixins that declare __slots__ = () add no storage and combine fine, which is why slot-friendly mixins (including the collections.abc classes) declare empty slots.",
        diagram="""
 A instance:  [header][x]
 B instance:  [header][y]
 C(A, B):     [header][x or y?]  -> lay-out conflict
 C(A, Mixin with __slots__ = ()) -> fine
""",
        topic="internals", level=4),
    fill("A dataclass pseudo-field that is passed to __init__ and on to __post_init__ but is not stored on the object is declared as `raw_path: dataclasses.____[str]`.", "InitVar",
         "A type wrapper that marks a value as input only.",
         "InitVar fields become __init__ parameters and are handed to __post_init__ (say, to read a file and keep only the parsed result), but they aren't real fields: fields(), asdict() and __repr__ skip them, and no attribute is set.",
         topic="dataclasses", level=4),
    tf("@dataclass rejects every mutable default, so a field whose default is an instance of your own mutable class raises ValueError.", False,
       "How could the decorator tell whether an arbitrary object is mutable?",
       "The check is a heuristic: since 3.11 it rejects defaults whose type is unhashable, which catches list, dict, set and eq-only dataclasses. A plain custom class is hashable by identity, so `t: Tracker = Tracker()` is accepted and that one object is shared by every instance, as this prints True. Use field(default_factory=Tracker).",
       code='from dataclasses import dataclass\n\nclass Tracker:\n    pass\n\n@dataclass\nclass Run:\n    t: Tracker = Tracker()\n\nprint(Run().t is Run().t)',
       topic="dataclasses", level=4),
    mcq("This prints 'init ran' only once, though two Run objects exist. What is the practical consequence of deep-copied and unpickled objects skipping __init__?",
        ["They miss checks and attributes later added to __init__",
         "They fail with a TypeError if __init__ needs arguments",
         "They share one __dict__ with the object they came from",
         "They keep the methods that the class had at that time"], 0,
        "Does pickle rebuild the object by calling the class, or via __new__?",
        "The default reduce protocol rebuilds with cls.__new__(cls) and then restores __dict__, so __init__ never runs and neither does the validation or setup in it. Old pickles of a class that has since gained attributes load fine and then raise AttributeError much later. Define __setstate__ to fill defaults, or save state_dicts and plain data instead of whole objects, as PyTorch recommends.",
        code='import copy\n\nclass Run:\n    def __init__(self):\n        print("init ran")\n        self.loss = 0.5\n\nr = Run()\nr2 = copy.deepcopy(r)   # same rebuild path as pickle\nprint(r2.loss)',
        topic="copying", level=4),
    mcq("`class Plugin(metaclass=RegistryMeta)` exists, and `class Model(Plugin, abc.ABC)` raises TypeError: metaclass conflict. Why, and what is the usual modern fix?",
        ["Neither metaclass derives from the other; use __init_subclass__",
         "Both bases define __init__; call super().__init__() in each",
         "The ABC must come first; write class Model(abc.ABC, Plugin)",
         "An ABC allows no other base; drop Plugin and register Model"], 0,
        "Python must pick a single metaclass for Model. Which one?",
        "A class has one metaclass, and Python takes the most derived one among its bases; RegistryMeta and ABCMeta are unrelated, so there is none. A merged class Meta(RegistryMeta, ABCMeta) works, but every combination needs its own. __init_subclass__ (3.6+) or a class decorator covers registries and validation with no metaclass, which is why custom metaclasses are now rare outside frameworks such as ORMs.",
        topic="class-instance", level=4),
    mcq("An IterableDataset streams lines from one big file in __iter__. With DataLoader(num_workers=4), every epoch yields each sample four times. Why?",
        ["Each worker runs the whole __iter__; split the lines by worker id",
         "Each worker gets the same indices; pass shuffle=True instead",
         "Each batch is loaded by every worker; divide batch_size by 4",
         "Each worker reopens the file; open it once in __init__ instead"], 0,
        "What does each worker process actually run?",
        "Each worker process gets its own copy of the dataset. With a map-style dataset the sampler hands different indices to each worker; an IterableDataset has no indices, so each worker iterates the whole stream. torch.utils.data.get_worker_info() gives the worker id and count, so __iter__ can keep every num_workers-th line or take a disjoint set of files.",
        topic="iteration", level=4),
    fill("type(Cls.__dict__).__name__ is '____', a read-only view, which is why you write setattr(Cls, name, value) instead of Cls.__dict__[name] = value.", "mappingproxy",
         "One lowercase word; the `types` module exposes the same class.",
         "The class namespace is exposed read-only so every change goes through type.__setattr__, which also invalidates CPython's attribute lookup caches for that type. An instance's __dict__, by contrast, is an ordinary dict you can write to.",
         topic="attributes", level=4),
    mcq("Why is __del__ a poor place to release a file lock, a database connection or a GPU memory pool?",
        ["It may run long after the last use, or never",
         "It runs before __init__ has set the attributes",
         "It runs every time that any name is deleted",
         "It runs without access to self or its attributes"], 0,
        "When exactly does CPython call it?",
        "CPython calls __del__ when the refcount reaches zero, often promptly, which makes it look reliable in a quick test. But a cycle such as self.callback = self.on_done delays it until the GC runs, module globals may already be gone at shutdown, exceptions in it are only printed, and `del x` only removes one name. Deterministic cleanup belongs in __exit__ or close(); weakref.finalize is a safer fallback.",
        analogy="Like Java's finalize(): deprecated precisely because you can't say when, or whether, it will run.",
        topic="dunder", level=4),
]
