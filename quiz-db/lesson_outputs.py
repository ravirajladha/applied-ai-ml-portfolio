"""Check that every line a lesson's Python example prints is shown in a comment of that example.

  python lesson_outputs.py <slug> [<slug> ...]
  python lesson_outputs.py --all           every subject file (ladder and course packs)
  python lesson_outputs.py --all-ladder    only content/subjects/

check_subject.py runs each example and fails one that raises or prints differently on a second
run, but it does not read the comments. A lesson that says `print(x)   # 3` while the code prints
2 teaches the wrong thing, so this tool compares the two (STANDARD.md section 4, rule 6).

A printed line counts as shown when it appears, with runs of whitespace collapsed, inside the
text of the example's `#` comments as a whole value. That is loose about what surrounds it:
`# -> 2`, `# prints 2` and `# x=2, then` all show a `2`. It is strict about the value itself:
`# 12 items`, `# v1.2` and `# 2.5` do not show a `2`, and `# 0.342` does not show `0.34`, so a
comment that rounds differently from the code is reported. A short output can still be found in
an unrelated comment by accident: this catches a missing, stale or differently rounded comment,
not every wrong one.

Exit code 1 when any line needs a look.
"""
import io
import re
import sys
import tokenize
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import build_seed  # noqa: E402
import check_subject  # noqa: E402


def _squash(text):
    return " ".join(text.split())


def comment_text(example):
    """The text of every `#` comment in the example, joined into one whitespace-collapsed string."""
    try:
        parts = [tok.string.lstrip("#") for tok in tokenize.generate_tokens(io.StringIO(example).readline)
                 if tok.type == tokenize.COMMENT]
    except (tokenize.TokenError, IndentationError, SyntaxError):
        # Not tokenizable (it would not run either): fall back to everything after a line's first #.
        parts = [line.split("#", 1)[1] for line in example.splitlines() if "#" in line]
    return _squash(" ".join(parts))


def unshown_lines(example, printed):
    """The printed lines (whitespace collapsed, blank lines dropped) that no comment of the example shows."""
    shown = comment_text(example)
    lines = [_squash(line) for line in printed.splitlines()]
    return [line for line in lines if line and not _whole_value(line).search(shown)]


def _whole_value(line):
    """A pattern that finds line only where it is not part of a longer word or number.

    An edge of the line that is a letter, digit or underscore must not touch another one, nor a decimal
    point with a digit on its far side (the 2 of `1.2`, the 3 of `3.5`). A number is also not shown by
    one with a sign or a leading point attached (`-5`, `.5` for a printed 5), by one with a thousands
    comma (`1,000` for a printed 1; a comma and exactly three digits, so the list `0,1,2` shows a 0), or
    by an exponent (`1e-3` for a printed -3, `1e+3` for a printed 3). An edge that is other
    punctuation, such as the brackets of `[1, 2]`, may touch anything.
    """
    before = after = ""
    if re.match(r"\w", line[0]):
        before = r"(?<![A-Za-z0-9_])(?<!\d\.)"
        if line[0].isdigit():
            before += r"(?<![-.])"                  # "-5" and ".5" are other numbers; "- 5" and "-> 5" are not
            before += r"(?<!\d[eE]\+)"             # the 3 of "1e+3" is an exponent; the 3 of "a+3" is a value
    elif re.match(r"[-+]\d", line):
        before = r"(?<![A-Za-z0-9])"                # the -3 of "1e-3" is an exponent
    if re.match(r"\w", line[-1]):
        after = r"(?![A-Za-z0-9_])(?!\.\d)"
        if line[-1].isdigit():
            after += r"(?!,\d{3}(?!\d))"           # the 1 of "1,000"; the 0 of the list "0,1,2" is a value
    return re.compile(before + re.escape(line) + after)


def findings(example, printed, raised):
    """What needs a look in one example, as short phrases. printed and raised come from run_snippets."""
    lines = printed.splitlines()
    out = []
    if raised:      # run_snippet puts the exception's name on the last line: report the raise, not a "print"
        out.append(f"raises {lines[-1] if lines else 'an exception'} (an example must run to the end)")
        lines = lines[:-1]
    return out + [f"prints {line!r} but no comment shows it" for line in unshown_lines(example, "\n".join(lines))]


def main(argv):
    if argv == ["--all"]:
        paths = build_seed.all_subject_files()
    elif argv == ["--all-ladder"]:
        paths = sorted(build_seed.SUBJECT_DIR.glob("*.py"))
    elif argv and not argv[0].startswith("-"):
        paths = [build_seed.subject_path(slug) for slug in argv]
    else:
        print(__doc__)
        return 2
    examples = {}
    for path in paths:
        if not path.exists():
            print(f"[{path.stem}] missing {path}")
            return 2
        mod = build_seed.load_subject_file(path)
        for topic, code in check_subject.lesson_examples(mod).items():
            examples[f"{path.stem}\x1f{topic}"] = code
    runs = check_subject.run_snippets(examples)
    to_review = 0
    for key, code in examples.items():
        slug, topic = key.split("\x1f")
        printed, raised = runs[key][0]
        for finding in findings(code, printed, raised):
            print(f"[{slug} lesson {topic}] {finding}")
            to_review += 1
    print(f"examples checked: {len(examples)}, lines to review: {to_review}")
    return 1 if to_review else 0


if __name__ == "__main__":
    # A finding can hold any character an example prints; a Windows console or pipe in cp1252 must not crash on it.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
