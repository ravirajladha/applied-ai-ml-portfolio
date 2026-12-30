"""Find questions that only make sense to someone who sat in one particular class.

A question must stand on its own for any student: it may not lean on "the slides", "the deck",
"in class", "Session 4", "the professor", "the course" or an institute's name. This module finds
such wording. check_subject.py reports every hit as a problem.

Usage:
    python generic_wording.py llmc-rag [more slugs...]     # list the hits, one per line
    python generic_wording.py --all                         # a count per subject
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent

# Each pattern is (label, regex). Technical uses that look alike are excluded on purpose:
# "bits" (quantization), "class c" (a label), "HTTP session", "in the course of training",
# "the teacher" (the teacher model in distillation), "the filter slides over the window".
# Matching ignores case, except the institute's capitals.
_RULES = [
    ("slides", r"\b(?:the|these|those|course|lecture|class|session) slides?\b(?! (?:over|across|down|up|by|along|the window|a window|between)\b)"
               r"|\bslides?'|\bslides (?:say|list|call|name|use|give)\b|\bon the slide\b"),
    ("deck", r"\bdecks?\b"),
    ("in class", r"\b(?:in|during) (?:the |our )?class\b(?! (?:[A-Za-z0-9]|[A-Z]\w*|\d+)\b)(?!-)"),
    ("class told", r"\b(?:shown|said|worked|covered|discussed|introduced|listed|taught|given|used|seen|asked) in (?:the |our )?(?:class|lecture|session)s?\b"
                   r"|\bthe class (?:said|stressed|answer|demo|added|described|wording)\b|\bclass (?:answer|wording|demo)\b|\brevision class\b"),
    ("course", r"\b(?:the|this|our|your) course\b(?! of\b)|\bcourse (?:material|notes|slides|module|handout|rule|formula|vocab|bands?|reason|estimate|demo)s?\b"),
    ("session", r"(?-i:\bSessions? ?\d+\b)|\b(?:the|this|that|today's|last|previous) session(?:'s)? (?:deck|slides?|notes|recording)\b|\bin (?:this|today's) session\b"),
    ("module", r"\bModule \d+\b|\bM\d{1,2}(?:'s)? (?:deck|slides?|notes|rule|patterns?|taxonomy|case)\b|\bthis module\b|\bCS-?\d{1,2}\b"),
    ("lecture", r"\blectur(?:e|es|er|ers)\b"),
    ("teacher", r"\bprofessor(?:'s)?\b|\binstructor(?:'s)?\b|\bthe faculty\b"),
    ("handout", r"\bhandouts?\b|\bwebinar\b|\bthe brief\b|\bthe recap\b|\bSample QA\b|\bold[- ]batch\b|\blearner's guide\b"),
    ("institute", r"(?-i:\bBITS\b(?! (?:of|per|in|to|for|are|is)\b)(?!\s*\())|\bWILP\b|\bPilani\b|\bAIMLCZG\d*\b|\btaxila\b"),
    ("exam", r"\b(?:end|mid)[- ]?sem(?:ester)?s?\b|\bcomprehensive exam\b|\bpast[- ]papers?\b|\bquestion paper\b|\bmakeup papers?\b"
             r"|\b(?:in|for) (?:the|an) exam\b|\bthe exam's\b|\bexams? (?:tips?|style|slip|item|layout|scenarios?)\b"
             r"|\ban exam (?:asks|says)\b|\bmarking scheme\b|\b\d+-mark\b|\bthe papers'"),
    ("notes", r"\b(?:class|course|session|lecture) notes\b"),
    ("textbook", r"\b(?:our|course|prescribed) textbook\b"),
    ("taught", r"\b(?:as|was|were) taught\b"),
    ("lab", r"\b(?:the|our|course) lab (?:sheet|session|exercise|notebook|demo)s?\b|\bLab \d+\b|\bthe lab's\b|\bLab Exp\b|\bExtension [A-E]\b"),
    ("assignment", r"\b(?:our|course) assignment(?:'s)?\b|(?-i:\bAssignment \d+[A-Z]?\b)"),
]
RULES = [(label, re.compile(rx, re.I)) for label, rx in _RULES]

# The fields a student reads.
FIELDS = ("question", "hint", "explanation", "analogy", "diagram")


def find(text):
    """Every (label, matched words) in one piece of text."""
    out = []
    for label, rx in RULES:
        out += [(label, m.group(0)) for m in rx.finditer(text or "")]
    return out


def question_hits(q):
    """Every (field, label, matched words) in one question, options and accepted answers included."""
    hits = []
    for f in FIELDS:
        hits += [(f, label, words) for label, words in find(q.get(f))]
    for i, opt in enumerate(q.get("options") or []):
        hits += [(f"option {i}", label, words) for label, words in find(str(opt))]
    return hits


def lesson_hits(lesson):
    """Every (field, label, matched words) in one lesson: intro, each point, the example and the trap."""
    hits = [(f, label, words) for f in ("intro", "example", "trap") for label, words in find(lesson.get(f))]
    for i, point in enumerate(lesson.get("points") or []):
        hits += [(f"point {i + 1}", label, words) for label, words in find(point)]
    return hits


def _dirs():
    """Where subject files live: Epoch's content tree, its private course tree, or quiz-db's layout."""
    return [HERE / "subjects", HERE / "courses" / "subjects", HERE / "content" / "subjects"]


def subject_hits(slug):
    """[(question index, first 70 characters, hits)] for every question of a subject that has a hit."""
    for d in (HERE, HERE / "content"):
        if str(d) not in sys.path:
            sys.path.insert(0, str(d))
    import build_seed
    path = next(d / f"{slug}.py" for d in _dirs() if (d / f"{slug}.py").exists())
    mod = build_seed.load_subject_file(path)
    out = []
    for i, q in enumerate(mod.QUESTIONS):
        hits = question_hits(q)
        if hits:
            out.append((i, q["question"][:70], hits))
    for slug_, name in getattr(mod, "TOPICS", []):
        hits = find(name)
        if hits:
            out.append((-1, f"TOPIC {slug_}: {name}"[:70], [("topic", l, w) for l, w in hits]))
    return out


def all_slugs():
    return sorted({p.stem for d in _dirs() if d.exists() for p in d.glob("*.py")})


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--all":
        total = 0
        for slug in all_slugs():
            n = len(subject_hits(slug))
            total += n
            if n:
                print(f"{slug}: {n}")
        print(f"questions to reword: {total}")
        return 1 if total else 0
    bad = 0
    for slug in argv:
        for i, text, hits in subject_hits(slug):
            bad += 1
            words = "; ".join(sorted({f"{field}: {w!r}" for field, _, w in hits}))
            print(f"{slug} #{i}  {text!r}\n    {words}")
    print(f"questions to reword: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
