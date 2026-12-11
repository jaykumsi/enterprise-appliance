"""Write the "Full source system" Python question topic of a company, running every answer.

    python domains/full_model/full_python_bank.py banking [brokerage ...]

The questions are in full_python/<slug>.py:

    from full_python_bank import Topic, B, I, A, E
    T = Topic("FULL", "59 · Full Source System (all 17 tables)", intro="...")

    @T.q(B, "Subtopic", '''question text''', note="optional instructor note")
    def _():
        from bank_full import ACCOUNTS     # the company's data module (see MODULES)
        ...reference answer; Expert answers repeat their acceptance checks as asserts...

Each answer runs in a fresh temporary folder; its printed output is shown in the instructor file. Answers must not
change the shared data: the build compares a snapshot after every answer and fails the answer if it did.

Output, under domains/<company>/python/:
    <module>.py                                   the company's full data as Python (python_data.py)
    questions/59_full_system.md, FULL_DATA_GUIDE.md, README.md, <module>.py   (students)
    solutions/59_full_system.md, 59_full_system.py, README.md                 (instructors)
AmeriMed's Python bank is built in the separate python-assignments project and is not handled here.
"""
import ast
import contextlib
import copy
import importlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import textwrap
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOMAINS = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(DOMAINS / 'SQL' / 'Excerises'))
from company_paths import FOLDERS   # noqa: E402
import python_data                   # noqa: E402

B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'
LEVELS = (B, I, A, E)
LETTER = {B: 'B', I: 'I', A: 'A', E: 'E'}
PER_LEVEL = {B: 15, I: 15, A: 15, E: 5}
STEM = '59_full_system'
MAX_OUT = 40
EXPERT_NOTE = ('Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and '
               'ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` '
               'passes, your answer is correct.')

# slug -> (data module name, company name)
MODULES = {
    'banking': ('harborstone_full', 'Harborstone Bank'),
    'brokerage': ('ridgeline_full', 'Ridgeline Securities'),
    'ecommerce': ('bazaar_full', 'Everyday Bazaar'),
    'oil': ('permian_full', 'Permian Ridge Energy'),
    'pharma': ('novacrest_full', 'Novacrest Pharmaceuticals'),
    'retail': ('maplemain_stores_full', 'Maple & Main Stores'),
    'retail_logistics': ('maplemain_distribution_full', 'Maple & Main Distribution'),
    'retail_supply_chain': ('maplemain_supply_full', 'Maple & Main Supply Chain'),
}


class Topic:
    def __init__(self, code, title, intro=''):
        self.code, self.title, self.intro = code, title, textwrap.dedent(intro).strip()
        self.items = []

    def q(self, level, sub, text, note=''):
        def deco(fn):
            self.items.append(dict(level=level, sub=sub, text=textwrap.dedent(text).strip(), fn=fn,
                                   note=textwrap.dedent(note).strip()))
            return fn
        return deco


def bodies(path):
    """Map first-decorator line -> dedented function body source."""
    src = path.read_text(encoding='utf-8')
    lines = src.splitlines()
    out = {}
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.FunctionDef) and node.decorator_list:
            out[node.decorator_list[0].lineno] = textwrap.dedent(
                '\n'.join(lines[node.body[0].lineno - 1:node.end_lineno])).strip()
    return out


def run(fn, module):
    data = importlib.import_module(module)
    snapshot = {k: copy.deepcopy(v) for k, v in vars(data).items() if k.isupper()}
    buf, cwd = io.StringIO(), os.getcwd()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        os.chdir(tmp)
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                result = fn()
                if result is not None:
                    print(repr(result))
            ok = True
        except BaseException:  # noqa: BLE001 - report every failure
            ok = False
            buf.write('\n' + traceback.format_exc())
        finally:
            os.chdir(cwd)
    changed = [k for k, v in snapshot.items() if getattr(data, k) != v]
    for k in changed:
        setattr(data, k, snapshot[k])
    if changed:
        ok = False
        buf.write(f'\nthe answer modified the practice data: {", ".join(changed)}')
    out = buf.getvalue().rstrip()
    for real, shown in ((tmp, '<tmp>'), (os.path.realpath(tmp), '<tmp>'), (str(Path.home()), '~')):
        out = out.replace(real, shown)
    return ok, out


def data_guide(folder, module, company):
    data = importlib.import_module(module)
    model = json.loads((DOMAINS / folder / 'sql' / 'full' / 'model.json').read_text(encoding='utf-8'))
    snake, upper = python_data.snake, lambda n: python_data.snake(n).upper()
    names = [upper(t['name']) for t in model['tables']]
    out = [f'# Full practice data — {module}.py', '', '[All topics](README.md)', '',
           f'The full {company} source system: the same {len(names)} tables and rows as the SQL Server scripts and the '
           f'lakehouse files, as Python lists of dicts. Copy [{module}.py]({module}.py) next to your answer file and use '
           f'`from {module} import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps '
           'are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.', '',
           f'**{len(names)} tables, {sum(len(getattr(data, n)) for n in names):,} rows.**', '',
           '## How the tables join', '', 'Each line is child.column -> parent.column (many children to one parent).',
           '', '```text']
    for t in model['tables']:
        for fk in t.get('fks', []):
            out.append(f'{upper(t["name"])}.{snake(fk["column"])} -> {upper(fk["parent"])}.{snake(fk["key"])}')
    out += ['```', '', '| Table | Rows | What one row is |', '|---|---:|---|']
    out += [f'| [{upper(t["name"])}](#{upper(t["name"]).lower()}) | {len(getattr(data, upper(t["name"])))} | '
            f'{t.get("purpose", "")} |' for t in model['tables']]
    out.append('')
    for t in model['tables']:
        n = upper(t['name'])
        rows = getattr(data, n)
        cols = list(rows[0]) if rows else []
        out += [f'## {n}', '', f'{len(rows)} rows. {t.get("purpose", "")}', '', 'First 5 rows:', '',
                '| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
        out += ['| ' + ' | '.join('None' if r[c] is None else str(r[c]).replace('|', '/') for c in cols) + ' |'
                for r in rows[:5]]
        out.append('')
    return '\n'.join(out)


def build(slug):
    folder = FOLDERS[slug]
    module, company = MODULES[slug]
    py = DOMAINS / folder / 'python'
    (py / 'questions').mkdir(parents=True, exist_ok=True)
    (py / 'solutions').mkdir(parents=True, exist_ok=True)
    python_data.write(folder, py, module, company)
    sys.path.insert(0, str(py))
    importlib.invalidate_caches()
    sys.modules.pop(module, None)
    spec_path = HERE / 'full_python' / f'{slug}.py'
    spec = importlib.import_module(f'full_python.{slug}')
    t = spec.T
    body = bodies(spec_path)
    counts, failures = {lv: 0 for lv in LEVELS}, []
    for it in t.items:
        counts[it['level']] += 1
        it['id'] = f"{t.code}-{LETTER[it['level']]}{counts[it['level']]:02d}"
        it['answer'] = body[it['fn'].__code__.co_firstlineno]
        ok, it['output'] = run(it['fn'], module)
        if not ok:
            failures.append((it['id'], it['output']))

    q = [f'# {t.title}', '', f'[All topics](README.md) · [Practice data](FULL_DATA_GUIDE.md)', '', t.intro, '',
         f'Put [{module}.py]({module}.py) in the same folder as your answer file and start with '
         f'`from {module} import *`. The [full data guide](FULL_DATA_GUIDE.md) lists every table, column and join.', '']
    s = [f'# {t.title} — instructor solutions', '',
         f'[Instructor index](README.md) · [Student questions](../questions/{STEM}.md) · Source: [{STEM}.py]({STEM}.py)',
         '', f'Reference answers only: any answer that produces the same result is acceptable. Output shown is from '
         f'an actual run against `{module}.py`.', '']
    for lv in LEVELS:
        q += [f'## {lv}', '']
        s += [f'## {lv}', '']
        if lv == E:
            q += [EXPERT_NOTE, '']
        for it in (x for x in t.items if x['level'] == lv):
            q += [f"### {it['id']} · {it['sub']}", '', it['text'], '']
            s += [f"### {it['id']} · {it['sub']}", '', it['text'], '', '```python', it['answer'], '```', '']
            if it['note']:
                s += [f"**Note:** {it['note']}", '']
            if it['output']:
                lines = it['output'].splitlines()
                if len(lines) > MAX_OUT:
                    lines = lines[:MAX_OUT] + [f'... ({len(lines) - MAX_OUT} more lines)']
                s += ['Output:', '', '```text', *lines, '```', '']
    total = sum(counts.values())
    row = (f'| 59 | [{t.title.split(" · ", 1)[-1]}]({STEM}.md) | {counts[B]} | {counts[I]} | {counts[A]} '
           f'| {counts[E]} |')
    table = ['| # | Topic | Beginner | Intermediate | Advanced | Expert |', '|---:|---|---:|---:|---:|---:|', row]
    readme_q = [f'# {company} — Python assignments', '',
                f'**{total} questions on the full {company} source system**, from Beginner to Expert. Expert questions '
                'are job-ready challenges with acceptance checks you run yourself.', '',
                f'Setup: Python 3.11+ and the standard library only. Copy [{module}.py]({module}.py) next to your '
                f'answers and read the [full data guide](FULL_DATA_GUIDE.md).', '', *table, '']
    readme_s = [f'# {company} — Python assignments (instructor solutions)', '',
                f'Keep this folder private. `{STEM}.md` has every question, a reference answer and the real output; '
                f'`{STEM}.py` is the runnable source (`python domains/full_model/full_python_bank.py {slug}`).', '',
                *table, '']
    w = lambda p, lines: p.write_text('\n'.join(lines), encoding='utf-8', newline='\n')  # noqa: E731
    w(py / 'questions' / f'{STEM}.md', q)
    w(py / 'solutions' / f'{STEM}.md', s)
    w(py / 'questions' / 'README.md', readme_q)
    w(py / 'solutions' / 'README.md', readme_s)
    w(py / 'questions' / 'FULL_DATA_GUIDE.md', [data_guide(folder, module, company)])
    for f in (py / f'{module}.py', py / f'{module}.json.gz'):
        if f.is_file():
            shutil.copy(f, py / 'questions' / f.name)
    shutil.copy(spec_path, py / 'solutions' / f'{STEM}.py')
    model = json.loads((DOMAINS / folder / 'sql' / 'full' / 'model.json').read_text(encoding='utf-8'))
    source = spec_path.read_text(encoding='utf-8')
    unused = [n for n in (python_data.snake(t['name']).upper() for t in model['tables'])
              if not re.search(rf'\b{n}\b', source)]
    if unused:   # every table of the source system must appear in at least one answer
        failures.append(('TABLES', 'no question uses: ' + ', '.join(unused)))
    for qid, out in failures:
        print(f'\n--- FAIL {qid}\n{out[-1500:]}')
    bad = [lv for lv in LEVELS if counts[lv] != PER_LEVEL[lv]]
    print(f'{slug}: {total} questions ' + ' '.join(f'{LETTER[lv]}{counts[lv]}' for lv in LEVELS)
          + f', {len(failures)} failures' + (f'  !! level counts off: {bad}' if bad else ''))
    return not failures and not bad


if __name__ == '__main__':
    sys.exit(0 if all([build(s) for s in sys.argv[1:]]) else 1)
