"""Tiny framework used by every solutions/NN_topic.py file.

Each question is registered with a decorator. The decorated function body is
the instructor's reference answer; build.py copies the question text into the
student file and the body (plus its real output) into the instructor file.
"""
from textwrap import dedent

B, I, A, E = "Beginner", "Intermediate", "Advanced", "Expert"
LEVELS = (B, I, A, E)
# Expected questions per level. Capstone topics hold Expert projects only.
PER_LEVEL = {B: 15, I: 15, A: 15, E: 5}
REPO = "https://github.com/tinitiateprime/python/tree/main/"


class Topic:
    def __init__(self, code, title, source, intro="", requires=(), capstone=False, data="amerimed"):
        self.data = data          # practice-data module: amerimed (small) or amerimed_full (full source system)
        self.code = code          # short ID prefix, e.g. LISTS
        self.title = title
        self.source = source      # folder in tinitiateprime/python
        self.intro = dedent(intro).strip()
        self.requires = tuple(requires)   # pip packages the solutions need
        self.capstone = capstone          # True: multi-topic Expert projects only
        self.items = []

    def q(self, level, sub, text, run=True, inputs=None, note=""):
        """Register a Python question. run=False: shown but not executed
        (needs a live database, network, mail server ...)."""
        def deco(fn):
            self.items.append(dict(level=level, sub=sub, text=dedent(text).strip(), fn=fn,
                                   run=run, inputs=inputs, note=dedent(note).strip(),
                                   lang="python", answer=None))
            return fn
        return deco

    def text(self, level, sub, text, answer, lang="bash", note=""):
        """Register a question whose answer is not Python (shell, TOML, XML ...)."""
        self.items.append(dict(level=level, sub=sub, text=dedent(text).strip(), fn=None,
                               run=False, inputs=None, note=dedent(note).strip(),
                               lang=lang, answer=dedent(answer).strip()))
