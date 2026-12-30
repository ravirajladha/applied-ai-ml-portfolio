# Question bank standard

Every subject gets two files:

| File | What it is |
|------|-----------|
| `specs/<subject-slug>.md` | **The coverage spec.** What someone must know at each level, broken into topics, plus the traps to test. Written first, before any questions. |
| `content/subjects/<subject-slug>.py` | **The question bank.** Questions that cover every topic in the spec at every level they apply to, and a short lesson per topic (section 4). |

`<subject-slug>` is the slug from `content/structure.py` (e.g. `np-arrays`).

## 1. The four levels

| Level | Name | The learner can... | Typical question |
|-------|------|--------------------|------------------|
| 1 | Amateur | say what it is, read and run simple code, recognise the basic syntax | "What does `arr.shape` give you?" |
| 2 | Intermediate | use it daily, combine two ideas, predict output of everyday code, avoid the common traps | "What does this slice + reshape print?" |
| 3 | Advanced | explain edge cases, performance, copy-vs-view, dtype and memory behaviour, choose between approaches | "Why does this loop run 100x slower than the vectorised version?" |
| 4 | Expert | reason about internals and design trade-offs, debug subtle bugs, answer senior-interview questions | "Why is `a[::2]` a view but `a[[0, 2]]` a copy, and what does that mean for strides?" |

The learner is a beginner who climbs. **Level 1 must be truly gentle** (no jargon without a one-line definition). Level 4 must be truly hard: a strong practitioner should get some wrong.

**Minimum per subject:** 15 amateur, 15 intermediate, 12 advanced, 8 expert = **50**. Aim for **60–80**. `check_subject.py` fails below the minimum.

## 2. The spec: `specs/<slug>.md`

```markdown
# <Subject name>: coverage spec

**Ladder:** <category> › <section>   ·   **Prerequisites:** <subjects to know first>
**Why it matters for AI/ML:** 2-3 lines.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `creating` | Creating arrays | np.array, zeros, ones | arange vs linspace, dtype arg | ... | ... |

(6-12 topics. Each cell says what is tested at that level, or "—" if that level doesn't apply.)

## Must-know facts
Bullet list of the 10-20 facts a master of this subject never gets wrong.

## Common traps (each one must have at least one question)
- Trap -> what actually happens.

## Interview angle
The 3-5 questions an interviewer would ask, and the one-minute answers.

## Source material
Notes from the author's course material go here when added. (Leave "To be added" for now.)
```

The `Topic slug` column must match `TOPICS` in the question bank exactly.

## 3. The question bank: `content/subjects/<slug>.py`

```python
from helpers import mcq, tf, out, fill

SUBJECT = "np-arrays"

TOPICS = [
    ("creating", "Creating arrays"),
    ("shape-dtype", "Shape, ndim and dtype"),
]

QUESTIONS = [
    mcq("Which call makes a 2x3 array of zeros?",
        ["np.zeros((2, 3))", "np.zeros(2, 3)", "np.zero([2, 3])", "np.empty(2, 3)"], 0,
        "The shape goes in as ONE argument.",
        "np.zeros takes the shape as a tuple: np.zeros((2, 3)). np.zeros(2, 3) passes 3 as dtype and fails.",
        topic="creating", level=1),
    out("import numpy as np\na = np.arange(6).reshape(2, 3)\nprint(a.shape, a.ndim)",
        ["(2, 3) 2", "(3, 2) 2", "(2, 3) 6", "6 2"], 0,
        "shape is (rows, cols); ndim counts the axes.",
        "reshape(2, 3) gives 2 rows x 3 columns: shape (2, 3), 2 dimensions.",
        topic="shape-dtype", level=1),
]
```

### Builders (from `content/helpers.py`)
- `mcq(question, [4 options], correct_index, hint, explanation, ...)`
- `tf(statement, True/False, hint, explanation, ...)`
- `out(code, [4 options], correct_index, hint, explanation, question="What does this print?", ...)`
- `fill(question_with_____, answer, hint, explanation, ...)`: answer is short exact text (≤ 40 chars), e.g. a function name. The app accepts only that text (ignoring case and extra spaces), so there must be one natural way to write it: a whole number, or a form the question fixes ("a decimal with two places"), never a word with a synonym.

Every call **must** pass `topic="<slug>"` and `level=1..4`. Optional: `code="..."` (shown with an mcq/tf/fill), `diagram="""..."""`, `analogy="..."`, `lang="text"` for non-Python code.

### Writing rules
1. **Put the correct option at index 0.** The build shuffles options deterministically.
2. **Four options for mcq/out,** all plausible. Wrong options should be the mistakes people actually make (off-by-one, view vs copy, wrong axis), not jokes.
3. **The hint nudges, it doesn't give away the answer.** One line.
4. **The explanation is the quick answer:** 1-3 lines that say why the right one is right and, where it helps, why the tempting wrong one is wrong.
5. **Diagrams:** ASCII only (shown in `<pre>`). **The app shows `diagram` only after the learner submits**, with the explanation. So a table, tree, plot or drawing the learner needs in order to answer goes in `code="""..."""` with `lang="text"`, which is shown with the question; and no stem or hint may point at a `diagram` ("in this tree", "as shown", "look at the arrows in the diagram"). A picture that gives the answer away stays in `diagram`. `check_subject.py` reports the usual wordings. Max ~10 lines, max ~60 chars wide. Use them where a picture actually helps: shapes, axes, memory, flows, curves. Aim for about 1 in 5 questions.
6. **Analogies:** real-world or SDE (the learner is a full-stack developer). Optional, about 1 in 6 questions.
7. **Code snippets:** small (≤ 12 lines), self-contained (do the imports), deterministic (seed any randomness: `np.random.default_rng(0)`, `torch.manual_seed(0)`; never print a `set` of strings). They run on **Python 3.13, NumPy 2.1, Pandas 2.2, scikit-learn 1.6, PyTorch 2.6, matplotlib 3.10**.
   - For `out(...)`, the answer must be the **exact** stdout. If the code raises, the answer is the exception class name, e.g. `"ValueError"`.
   - NumPy 2 prints scalars as `np.float64(3.0)` with `repr` but `3.0` with `print`, so **always use `print(...)`**. Inside a printed list/tuple/dict, NumPy scalars still show as `np.int64(0)`: convert with `.tolist()`, `int(...)` or `float(...)` first.
   - Every snippet is executed by `check_subject.py`; if it doesn't match, fix the answer, not the checker.
8. **Mix question types:** roughly 40% mcq, 35% out (code questions), 15% tf, 10% fill. Conceptual subjects (ML theory) can use fewer `out` questions, but still include small numeric or code ones.
9. **No duplicates** of the starter questions already in `content/q_python.py` / `content/q_ml.py`.
10. Plain English. No mention of any AI assistant or tool that wrote the content.
11. **Every question stands on its own.** Anyone learning the topic must be able to answer it, not only someone who sat in one class. `generic_wording.py <slug>` lists the wording that breaks this, and `check_subject.py` counts each hit as a problem.
    - Never refer to where the fact was taught: no "the slides", "the deck", "in class", "Session 4", "Module 3", "the course", "the professor", "the handout", "the notes", "the lab", "the assignment", "the exam", "mid-sem", "end-sem", and no institute or course code.
    - Ask about the idea, not about the source. "Which three properties do the slides list for IoT data?" becomes "Which three properties are typical of IoT data?", and the correct option must then be true in general, with distractors that are clearly wrong in general.
    - A worked example carries its own numbers: "The deck's duty-cycle example: ..." becomes "A sensor node runs on a 220 mAh cell and ...".
    - A named framework, paper, benchmark or vendor is named directly ("the 12-factor app", "MLPerf Tiny", "the Self-RAG paper"), never as something "the course" said.
    - A claim that was one teacher's opinion, a made-up number or a private list is replaced by the nearest generally accepted fact on the same topic and level.
    - Explanations teach the idea. They don't say what "the course stresses" or give exam tips.
    - Examples from India are welcome (UPI, IRCTC, rupees, Indian languages): they make a question familiar without tying it to one college.
12. **Every question teaches something a learner can use.** A beginner or a working engineer should come away knowing a concept, a reason, a trade-off, a calculation or a debugging habit. Leave out:
    - recall of an arbitrary list, count, date, version number or company statistic ("which is NOT one of the five ...", "how many services does X run");
    - anything that needs material the learner cannot see: one demo app, one project, one dataset's private details, one lab's measurements;
    - product-screen and marketing trivia that goes stale (button names, plan names, a vendor's slogan);
    - "spot the typo in this source" questions with no idea behind them;
    - a second question that tests the same fact in the same way (keep the better one);
    - anything whose answer is debatable or that you cannot stand behind as true in general.
    Prefer fixing to deleting when a small rewrite turns recall into understanding ("which list is right?" -> "why does X come before Y?").
13. Accuracy beats volume. If you're not sure a statement is true for the library versions above, check it by running code.

## 4. Lessons: `LESSONS` in the question bank

A lesson is a one-screen overview of a topic. The app shows it when the learner taps a topic, before a quiz drawn from that topic. A subject file with lessons has **one for every topic**:

```python
from helpers import mcq, tf, out, fill, lesson

LESSONS = {
    "binding": lesson(
        "A variable is a name tied to an object. Knowing that explains why data sometimes changes "
        "\"by itself\" in a notebook.",
        ["`=` binds a name to an object. It never copies.",
         "`b = a` gives one object two names: changing it through one name shows through the other.",
         "Giving `a` a new value later rebinds only `a`; `b` still names the old object.",
         "To get a separate list, copy it: `a.copy()` or `list(a)`."],
        example="""
a = [1, 2]
b = a            # same list, second name
a.append(3)
print(b)         # [1, 2, 3]
a = [9]          # a now names a new list
print(b)         # [1, 2, 3]
""",
        trap="`x = y = []` makes one list with two names, not two lists."),
}
```

`lesson(intro, points, example=None, lang="python", trap=None)`

| Part | What it is | Limit |
|------|-----------|-------|
| `intro` | Why the topic matters, in one or two lines. Say what the learner will be able to do, not "this lesson covers". | 1-300 characters |
| `points` | The facts a learner must not get wrong, drawn from the spec's must-know facts. Each is one full sentence that states the fact; a bare term is not a point. | 3 to 5 points, each at most 220 characters |
| `example` | The smallest thing that makes the idea concrete: a few lines of code with the output in comments, or a tiny worked number. Leave it out only when nothing concrete helps. | at most 12 lines of 60 characters |
| `lang` | `"python"` (the default) means the example is **run** by the checker, twice, like any snippet: it must not raise and must print the same thing both times. Use `"text"` for formulas, shell lines, SQL and diagrams. | |
| `trap` | The one mistake people most often make in this topic (the spec's Common traps), and what actually happens. | at most 260 characters |

Rules:
1. **A lesson teaches.** After reading it, a learner should be able to answer the topic's Level 1 and Level 2 questions by understanding, not by having seen the answer. Do not copy a question's wording or give one question's answer away word for word.
2. **Start gentle.** The intro and first points are for someone who has never met the topic; a later point may reach Level 3. Define a term in the same sentence that first uses it.
3. **Writing rules 10 to 13 apply:** no source wording ("the slides", "in class", "the course"), nothing that is only trivia, and nothing you cannot stand behind as true for the library versions above. If unsure, run it.
4. A Python example does its own imports and seeds any randomness. Comments that show output must match what the code really prints.
5. Backticks mark code inside a sentence, as in questions.
6. Every line a Python example prints is shown in a comment of that example, as the whole value: a comment `# 0.342` does not show a printed `0.34`, so write what the code prints, not a rounder or longer form. `lesson_outputs.py <slug>` lists the lines that are not shown.

`check_subject.py` reports each problem as `[<slug> lesson <topic>] ...` and counts it. A subject with no `LESSONS` at all passes (the course banks have none yet); a subject with lessons for only some topics does not.

## 5. Check before you call it done

```
C:/ProgramData/anaconda3/python.exe check_subject.py <slug>
C:/ProgramData/anaconda3/python.exe lesson_outputs.py <slug>
C:/ProgramData/anaconda3/python.exe build_seed.py
```

`check_subject.py` validates the structure, the topic coverage, the level minimums and the lessons, and runs every snippet and lesson example twice. Done means it prints no problems.
