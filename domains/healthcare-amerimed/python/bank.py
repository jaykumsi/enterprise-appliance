"""Tiny framework used by every solutions/NN_topic.py file.

Each question is registered with a decorator. The decorated function body is
the instructor's reference answer; build.py copies the question text into the
student file and the body (plus its real output) into the instructor file.
"""
from textwrap import dedent

B, I, A = "Beginner", "Intermediate", "Advanced"
LEVELS = (B, I, A)
REPO = "https://github.com/tinitiateprime/python/tree/main/"


class Topic:
    def __init__(self, code, title, source, intro="", requires=()):
        self.code = code          # short ID prefix, e.g. LISTS
        self.title = title
        self.source = source      # folder in tinitiateprime/python
        self.intro = dedent(intro).strip()
        self.requires = tuple(requires)   # pip packages the solutions need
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
